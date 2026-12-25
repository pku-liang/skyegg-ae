#!/usr/bin/env python3
"""
Reproduce Figure 8 and Table 3
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import List, Optional

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import pandas as pd
import seaborn as sns

EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_OUT = EVAL_DIR / "out"

FREQS = [100, 200, 400]

BENCHMARK_FLOAT_OR_INT = {
    "bairstow": "float",
    "invgauss": "float",
    "landenf": "float",
    "lngammaf": "float",
    "randnf_pdf": "float",
    "gelu": "float",
    "geglu": "float",
    "silu": "float",
    "swiglu": "float",
    "softmax": "float",
    "layernorm": "float",
    "rmsnorm": "float",
    "rope": "int",
    "durbin": "int",
    "jacobi-1d": "int",
    "jacobi-2d": "int",
    "bicg16": "int",
    "gemm16": "int",
    "gemver16": "int",
    "lerp": "int",
    "webp_enc": "int",
}

AE_TO_PAPER_NAME = {
    "durbin-hls": "durbin",
    "jacobi-1d-hls": "jacobi-1d",
    "jacobi-2d-hls": "jacobi-2d",
    "bicg-hls": "bicg16",
    "gemm-hls": "gemm16",
    "gemver-hls": "gemver16",
    "linear_interpolation": "lerp",
}

HATCH_LINEWIDTH = 0.2
SOLVER_HATCHES = {"Heuristic": "xxxx", "ILP": ".."}
SOLVER_BAR_HATCHES = {"Heuristic": "x", "ILP": "."}
COMBINED_FIGSIZE = (15, 5.6)
XILINX_MAX_SPEEDUP = 5
XILINX_Y_MAX = 5.5
ALTERA_YLIMITS = {"float": (0.8, 2.1), "int": (0.0, 13.0)}


def gmean(vals: List[Optional[float]]) -> float:
    valid = [v for v in vals if v is not None and v > 0]
    if not valid:
        return float("nan")
    return math.exp(sum(math.log(v) for v in valid) / len(valid))


def resource_ratio(skyegg_val: float, base_val: float) -> Optional[float]:
    if skyegg_val == 0 and base_val == 0:
        return 1.0
    if skyegg_val == 0 or base_val == 0:
        return None
    return skyegg_val / base_val


def load_aggregated(realcase_dir: Path) -> pd.DataFrame:
    rows = []
    for flow in EXPECTED_FLOWS:
        for freq in FREQS:
            fdir = realcase_dir / flow / f"f{freq}"
            if not fdir.exists():
                continue
            for cdir in sorted(fdir.iterdir()):
                mp = cdir / "metrics.json"
                if mp.exists():
                    rows.extend(json.loads(mp.read_text()))
    df = pd.DataFrame(rows)
    df["benchmark"] = df["case"].map(lambda c: AE_TO_PAPER_NAME.get(c, c))
    df = df[df["benchmark"].isin(BENCHMARK_FLOAT_OR_INT)].copy()
    for col in ("latency", "lut", "ff", "dsp"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if "status" in df.columns:
        bad_status = df["status"].fillna("") != "ok"
    else:
        bad_status = pd.Series(False, index=df.index)
    missing_rows = df[df["latency"].isna() | bad_status]
    if not missing_rows.empty:
        for _, r in missing_rows.iterrows():
            print(
                f"WARNING: missing/failed metrics for {r['flow']} f{int(r['freq_mhz'])} "
                f"{r['benchmark']} ({r.get('func', '?')}): "
                f"status={r.get('status')}, latency={r['latency']}",
                file=sys.stderr,
            )
        df.loc[bad_status, "timing_met"] = False

    def _agg_timing(s: pd.Series) -> bool:
        for v in s:
            if pd.isna(v):
                continue
            if str(v).strip().lower() == "false":
                return False
        return True

    agg = (
        df.groupby(["benchmark", "freq_mhz", "flow"], as_index=False)
        .agg(
            latency=("latency", "sum"),
            lut=("lut", "sum"),
            ff=("ff", "sum"),
            dsp=("dsp", "sum"),
            timing_met=("timing_met", _agg_timing),
        )
    )
    agg["benchmark_type"] = agg["benchmark"].map(BENCHMARK_FLOAT_OR_INT)
    return agg


def _agg_table3_group(agg: pd.DataFrame, s_flow: str, b_flow: str, freq: int, bench_list: List[str]):
    rf, rl, rd = [], [], []
    ts = tv = 0
    tot = len(bench_list)
    sub_s = agg[(agg["flow"] == s_flow) & (agg["freq_mhz"] == freq)].set_index("benchmark")
    sub_b = agg[(agg["flow"] == b_flow) & (agg["freq_mhz"] == freq)].set_index("benchmark")
    for b in bench_list:
        if b in sub_b.index and bool(sub_b.loc[b]["timing_met"]):
            tv += 1
        if b not in sub_s.index or b not in sub_b.index:
            continue
        rs, rb = sub_s.loc[b], sub_b.loc[b]
        rf.append(resource_ratio(rs["ff"], rb["ff"]))
        rl.append(resource_ratio(rs["lut"], rb["lut"]))
        rd.append(resource_ratio(rs["dsp"], rb["dsp"]))
        if bool(rs["timing_met"]):
            ts += 1
    if not rf:
        return (float("nan"), float("nan"), float("nan"), "N/A", f"{tv}/{tot}")
    return (gmean(rf), gmean(rl), gmean(rd), f"{ts}/{tot}", f"{tv}/{tot}")


def _fmt(v: float) -> str:
    return "  N/A" if math.isnan(v) else f"{v:5.2f}"


def _fmt_timing(s: str) -> str:
    # Match the paper: show met/total, and the number of failing cases in parentheses.
    met, tot = (int(x) for x in s.split("/"))
    if met == tot:
        return s
    return f"{s} ({tot - met} fail)"


def print_table3(agg: pd.DataFrame) -> None:
    int_benches = [b for b, t in BENCHMARK_FLOAT_OR_INT.items() if t == "int"]
    flt_benches = [b for b, t in BENCHMARK_FLOAT_OR_INT.items() if t == "float"]
    print("\n=== Table 3: Resource Utilization (Geomean SkyEgg / Vendor HLS) & Timing Closure ===")
    print(
        "Note: Results may vary by ~10% (or ~0.1) from the paper. "
        "This table is for reference only, as this work does not target minimizing "
        "individual resource usage (see detailed discussion in Section 7.2.3). "
        "T_S/T_V show cases meeting timing as met/total, with failing cases in parentheses."
    )
    for kind_label, bench_list in (("Integer (9 cases)", int_benches), ("Float (12 cases)", flt_benches)):
        print(f"\n[{kind_label}]")
        header = (
            f"{'Vendor':<7} | {'Freq':<6} | "
            f"{'H-FF':>5} {'H-LUT':>5} {'H-DSP':>5} {'T_S':>5} | "
            f"{'I-FF':>5} {'I-LUT':>5} {'I-DSP':>5} {'T_S':>5} | {'T_V':>5}"
        )
        print(header)
        print("-" * len(header))
        for vendor, s_ilp, s_asap, b_flow in (
            ("Xilinx", "skyegg_xilinx", "skyegg_xilinx_asap", "vitis"),
            ("Altera", "skyegg_altera", "skyegg_altera_asap", "altera_hls"),
        ):
            for freq in FREQS:
                h_ff, h_lut, h_dsp, h_ts, _ = _agg_table3_group(agg, s_asap, b_flow, freq, bench_list)
                i_ff, i_lut, i_dsp, i_ts, tv = _agg_table3_group(agg, s_ilp, b_flow, freq, bench_list)
                print(
                    f"{vendor:<7} | {freq:>3}MHz | "
                    f"{_fmt(h_ff)} {_fmt(h_lut)} {_fmt(h_dsp)} {h_ts:>5} | "
                    f"{_fmt(i_ff)} {_fmt(i_lut)} {_fmt(i_dsp)} {i_ts:>5} | {_fmt_timing(tv):<16}"
                )


def build_speedup_df(agg: pd.DataFrame, s_ilp: str, s_asap: str, b_flow: str, clip_max: float | None = None) -> pd.DataFrame:
    rows = []
    for solver_display, s_flow in (("Heuristic", s_asap), ("ILP", s_ilp)):
        sub_s = agg[agg["flow"] == s_flow]
        sub_b = agg[agg["flow"] == b_flow]
        if sub_s.empty or sub_b.empty:
            continue
        merged = sub_s.merge(
            sub_b[["benchmark", "freq_mhz", "latency"]],
            on=["benchmark", "freq_mhz"],
            suffixes=("_skyegg", "_base"),
        )
        for _, r in merged.iterrows():
            if not bool(r["timing_met"]):
                print(
                    f"WARNING: timing not met for {s_flow} f{int(r['freq_mhz'])} "
                    f"{r['benchmark']}",
                    file=sys.stderr,
                )
            sp_orig = (float(r["latency_base"]) + 1.0) / (float(r["latency_skyegg"]) + 1.0)
            rows.append({
                "benchmark": r["benchmark"],
                "frequency": int(r["freq_mhz"]),
                "solver_display": solver_display,
                "speedup_original": sp_orig,
                "speedup": min(sp_orig, clip_max) if clip_max is not None else sp_orig,
                "benchmark_type": BENCHMARK_FLOAT_OR_INT[r["benchmark"]],
            })
    df = pd.DataFrame(rows)
    if not df.empty:
        df = df.sort_values(["benchmark", "frequency", "solver_display"])
    return df


def _build_color_map_and_hue_order(speedup_df: pd.DataFrame):
    color_palette = sns.color_palette()
    freq_values = sorted(speedup_df["frequency"].unique())
    solver_values = sorted(speedup_df["solver_display"].unique())
    hue_order = [f"{int(freq)}MHz: {solver}" for freq in freq_values for solver in solver_values]
    freq_colors = {100: color_palette[0], 200: color_palette[1], 400: color_palette[2]}
    color_map = {}
    for freq in freq_values:
        base_rgb = mcolors.to_rgb(freq_colors.get(freq, "#d62728"))
        for i, solver in enumerate(solver_values):
            factor = 0.7 + (i * 0.3 / max(1, len(solver_values) - 1))
            adjusted_rgb = tuple(min(1, c * factor) if i == 0 else c * factor for c in base_rgb)
            color_map[f"{int(freq)}MHz: {solver}"] = mcolors.to_hex(adjusted_rgb)
    return hue_order, color_map


def _draw_xilinx_ax(ax, speedup_df: pd.DataFrame) -> None:
    df = speedup_df.copy()
    df["freq_solver"] = df["frequency"].astype(str) + "MHz: " + df["solver_display"]
    hue_order, color_map = _build_color_map_and_hue_order(df)
    benchmark_order = [b for b in BENCHMARK_FLOAT_OR_INT if b in df["benchmark"].unique()]

    sns.barplot(
        data=df, x="benchmark", y="speedup", hue="freq_solver",
        hue_order=hue_order, palette=color_map, order=benchmark_order, ax=ax,
    )
    for container, hue_key in zip(ax.containers, hue_order):
        rows_for_hue = df[df["freq_solver"] == hue_key].copy()
        if rows_for_hue.empty:
            continue
        solver = hue_key.split(": ", 1)[1]
        hatch = SOLVER_BAR_HATCHES.get(solver, "")
        rows_for_hue["benchmark"] = pd.Categorical(rows_for_hue["benchmark"], categories=benchmark_order, ordered=True)
        rows_for_hue = rows_for_hue.sort_values("benchmark")
        for bar, (_, _) in zip(container.patches, rows_for_hue.iterrows()):
            bar.set_hatch(hatch)
            bar.set_edgecolor("white")
            bar.set_linewidth(0.3)
            bar.set_alpha(0.98)

    ax.set_xlabel("")
    ax.set_ylabel("Over VitisHLS", fontsize=16, fontstyle="italic")
    ax.tick_params(axis="x", labelrotation=20, labelsize=16)
    ax.tick_params(axis="y", labelsize=16)
    ax.set_ylim(0, XILINX_Y_MAX)
    ax.axhline(y=1, color="black", linestyle="--", alpha=0.5)
    if ax.get_legend() is not None:
        ax.get_legend().remove()

    float_count = df.loc[df["benchmark_type"] == "float", "benchmark"].nunique()
    total_count = df["benchmark"].nunique()
    ax.axvline(float_count - 0.5, color="0.35", linewidth=1.3, linestyle=(0, (1, 1)), dash_capstyle="round")
    text_kw = dict(transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=16,
                   fontstyle="italic")
    ax.text((float_count - 1) / 2, 0.98, "Floating-point, Xilinx FPGA", **text_kw)
    ax.text((float_count + total_count - 1) / 2, 0.98, "Integer, Xilinx FPGA", **text_kw)


def _draw_altera_panel(ax, sub_df: pd.DataFrame, benchmark_type: str, benchmark_order: List[str]):
    df = sub_df.copy()
    df["freq_solver"] = df["frequency"].astype(str) + "MHz: " + df["solver_display"]
    hue_order, color_map = _build_color_map_and_hue_order(df)

    sns.barplot(
        data=df, x="benchmark", y="speedup", hue="freq_solver",
        hue_order=hue_order, palette=color_map, order=benchmark_order, ax=ax,
    )
    ylim_top = ALTERA_YLIMITS[benchmark_type][1]
    for container, hue_key in zip(ax.containers, hue_order):
        rows_for_hue = df[df["freq_solver"] == hue_key].copy()
        if rows_for_hue.empty:
            continue
        solver = hue_key.split(": ", 1)[1]
        hatch = SOLVER_BAR_HATCHES.get(solver, "")
        rows_for_hue["benchmark"] = pd.Categorical(rows_for_hue["benchmark"], categories=benchmark_order, ordered=True)
        rows_for_hue = rows_for_hue.sort_values("benchmark")
        for bar, (_, row) in zip(container.patches, rows_for_hue.iterrows()):
            bar.set_hatch(hatch)
            bar.set_edgecolor("white")
            bar.set_linewidth(0.3)
            bar.set_alpha(0.98)

    ax.set_xlabel("")
    ax.set_ylabel("Over AHLS", fontsize=16, fontstyle="italic")
    ax.tick_params(axis="x", labelrotation=20, labelsize=16)
    ax.tick_params(axis="y", labelsize=16)
    ax.set_ylim(*ALTERA_YLIMITS[benchmark_type])

    legend_handles = []
    for hue_key in hue_order:
        if df[df["freq_solver"] == hue_key].empty:
            continue
        solver = hue_key.split(": ", 1)[1]
        legend_handles.append(
            Patch(facecolor=color_map[hue_key], edgecolor="white",
                  hatch=SOLVER_HATCHES.get(solver, ""), linewidth=0.3, label=hue_key)
        )
    if ax.get_legend() is not None:
        ax.get_legend().remove()
    return legend_handles


def _draw_altera_ax(ax_float, speedup_df: pd.DataFrame):
    float_df = speedup_df[speedup_df["benchmark_type"] == "float"].copy()
    int_df = speedup_df[speedup_df["benchmark_type"] == "int"].copy()
    benchmark_order = [b for b in BENCHMARK_FLOAT_OR_INT if b in speedup_df["benchmark"].unique()]
    float_count = float_df["benchmark"].nunique()
    total_count = len(benchmark_order)

    ax_int = ax_float.twinx()
    handles_float = _draw_altera_panel(ax_float, float_df, "float", benchmark_order)
    _draw_altera_panel(ax_int, int_df, "int", benchmark_order)

    ax_float.set_xticks(range(total_count), benchmark_order)
    ax_float.set_xlim(-0.5, total_count - 0.5)
    ax_float.tick_params(axis="x", labelrotation=20, labelsize=16)
    ax_int.tick_params(axis="x", bottom=False, labelbottom=False)
    ax_float.set_ylabel("Over AHLS", fontsize=16, fontstyle="italic")
    ax_int.set_ylabel("")

    ax_float.grid(False)
    ax_int.grid(False)
    group_left, group_split, group_right = -0.5, float_count - 0.5, total_count - 0.5
    for y in ax_float.get_yticks():
        ax_float.hlines(y, group_left, group_split, color="white", linewidth=1.0, zorder=0)
    for y in ax_int.get_yticks():
        ax_int.hlines(y, group_split, group_right, color="white", linewidth=1.0, zorder=0)

    split_fraction = float_count / total_count
    ax_float.axhline(y=1, xmin=0, xmax=split_fraction, color="black", linestyle="--", alpha=0.5)
    ax_int.axhline(y=1, xmin=split_fraction, xmax=1, color="black", linestyle="--", alpha=0.5)
    ax_float.axvline(float_count - 0.5, color="0.35", linewidth=1.3, linestyle=(0, (1, 1)), dash_capstyle="round")

    split_transform = ax_float.get_xaxis_transform()
    arrow_y_bottom, arrow_y_top, arrow_color = 0.70, 0.84, "0.25"
    for sign in (-1, 1):
        ax_float.plot([group_split + sign * 0.12, group_split + sign * 0.12],
                      [arrow_y_bottom, arrow_y_top], color=arrow_color, linewidth=1.1,
                      transform=split_transform, clip_on=False)
        ax_float.annotate(
            "", xy=(group_split + sign * 0.85, arrow_y_top),
            xytext=(group_split + sign * 0.12, arrow_y_top),
            xycoords=split_transform, textcoords=split_transform,
            arrowprops=dict(arrowstyle="-|>", color=arrow_color, linewidth=1.1,
                            shrinkA=0, shrinkB=0, mutation_scale=10),
        )

    text_kw = dict(transform=ax_float.get_xaxis_transform(), ha="center", va="top", fontsize=16,
                   fontstyle="italic")
    ax_float.text((float_count - 1) / 2, 0.98, "Floating-point, Altera FPGA", **text_kw)
    int_x = benchmark_order.index("jacobi-2d") if "jacobi-2d" in benchmark_order else (float_count + total_count - 1) / 2
    ax_float.text(int_x, 0.98, "Integer, Altera FPGA", **text_kw)
    return handles_float


def plot_figure8_combined(sp_xil: pd.DataFrame, sp_alt: pd.DataFrame, out_pdf: Path) -> None:
    if sp_xil.empty or sp_alt.empty:
        return
    plt.rcParams["text.usetex"] = False
    plt.rcParams["hatch.linewidth"] = HATCH_LINEWIDTH
    sns.set_theme()

    fig, (ax_xil, ax_alt) = plt.subplots(2, 1, figsize=COMBINED_FIGSIZE)
    _draw_xilinx_ax(ax_xil, sp_xil)
    handles = _draw_altera_ax(ax_alt, sp_alt)

    fig.legend(
        handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.01),
        ncol=len(handles), fontsize=15, frameon=True, fancybox=False,
        facecolor="white", edgecolor="0.5", framealpha=1.0,
        borderpad=0.3, handletextpad=0.4, columnspacing=0.8,
    )
    plt.tight_layout(rect=(0, 0.08, 1, 1), h_pad=0.6)
    plt.savefig(out_pdf, dpi=300, bbox_inches="tight", pad_inches=0.04)
    plt.close(fig)


def print_latency_summary(sp_xil: pd.DataFrame, sp_alt: pd.DataFrame) -> None:
    print("\n=== Figure 8: Average Latency Speedup (Mean) ===")
    for label, df in (("Over Vitis HLS", sp_xil), ("Over Altera HLS", sp_alt)):
        i_mean = df[df["solver_display"] == "ILP"]["speedup_original"].mean()
        print(f"  {label:<16}: {i_mean:.2f}x")


EXPECTED_FLOWS = [
    "skyegg_xilinx", "skyegg_xilinx_asap",
    "skyegg_altera", "skyegg_altera_asap",
    "vitis", "altera_hls",
]
PAPER_TO_AE_NAME = {v: k for k, v in AE_TO_PAPER_NAME.items()}


def check_runner_done(realcase_dir: Path) -> List[str]:
    missing: List[str] = []
    for flow in EXPECTED_FLOWS:
        for freq in FREQS:
            for p_name in BENCHMARK_FLOAT_OR_INT:
                ae_name = PAPER_TO_AE_NAME.get(p_name, p_name)
                if not (realcase_dir / flow / f"f{freq}" / ae_name / ".done").exists():
                    missing.append(f"{flow}/f{freq}/{ae_name}")
    return missing




def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Figure 8 and Table 3")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT, help="Output directory for Figure 8 JPG")
    parser.add_argument("--realcase-dir", type=Path, default=EVAL_DIR / "out" / "realcase", help="Directory with per-case .done markers")
    args = parser.parse_args()

    missing = check_runner_done(args.realcase_dir)
    if missing:
        print(f"runner not yet done ({len(missing)} cases missing .done, e.g. {missing[:5]})")
        return 1

    agg = load_aggregated(args.realcase_dir)
    print_table3(agg)

    sp_xil = build_speedup_df(agg, "skyegg_xilinx", "skyegg_xilinx_asap", "vitis", clip_max=XILINX_MAX_SPEEDUP)
    sp_alt = build_speedup_df(agg, "skyegg_altera", "skyegg_altera_asap", "altera_hls", clip_max=None)
    print_latency_summary(sp_xil, sp_alt)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    fig8_pdf = args.out_dir / "figure8.jpg"
    plot_figure8_combined(sp_xil, sp_alt, fig8_pdf)
    print(f"\nFigure 8: {fig8_pdf.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
