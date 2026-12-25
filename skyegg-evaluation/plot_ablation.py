#!/usr/bin/env python3
"""
Reproduce Figure 12 (Ablation speedup bar plot: SkyEgg vs SkyEgg Sequential vs HECTOR)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd
import seaborn as sns

EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_ABL_DIR = EVAL_DIR / "out" / "ablation"
DEFAULT_OUT = EVAL_DIR / "out"

ACCEPTED_FREQUENCIES = [100, 400]
ABLATION_CASES = [
    "bairstow", "invgauss", "landenf", "lngammaf", "randnf_pdf",
    "gelu", "geglu", "silu", "swiglu", "softmax", "layernorm", "rmsnorm",
    "durbin-hls", "jacobi-1d-hls", "jacobi-2d-hls", "gemm-hls", "gemver-hls",
    "bicg-hls", "rope", "webp_enc", "linear_interpolation",
]

MAX_SPEEDUP = 5
FIGWIDTH_SINGLE_COL = 9.0
ROW_HEIGHT = 2.8
FLOAT_ROW_SPLIT = 2
HATCH_LINEWIDTH = 0.6
LABEL_FONT_SIZE = 18
YLABEL_FONT_SIZE = 20
TITLE_FONT_SIZE = 22
OVERLAY_FONT_SIZE = 20
LEGEND_FONT_SIZE = 17
YTICK_FONT_SIZE = 13

COMPARISON_COLUMNS = [
    ("skyegg_over_ablation", "SkyEgg"),
    ("ablation_over_ablation", "SkyEgg Sequential"),
    ("ablation_over_hector", "HECTOR"),
]

COMPARISON_HATCHES = {
    "SkyEgg": "x",
    "SkyEgg Sequential": "..",
    "HECTOR": "++",
}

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
    "durbin": "int",
    "jacobi-1d": "int",
    "jacobi-2d": "int",
    "gemm": "int",
    "gemver": "int",
    "bicg": "int",
    "rope": "int",
    "webp_enc": "int",
    "linear_interpolation": "float",
}

BENCHMARK_PREFERRED_ORDER = [
    "bairstow",
    "invgauss",
    "landenf",
    "lngammaf",
    "randnf_pdf",
    "gelu",
    "geglu",
    "silu",
    "swiglu",
    "softmax",
    "layernorm",
    "rmsnorm",
    "durbin",
    "jacobi-1d",
    "jacobi-2d",
    "gemm",
    "gemver",
    "bicg",
    "rope",
    "webp_enc",
    "linear_interpolation",
]

BENCHMARK_LABELS = {
    "linear_interpolation": "lerp",
}


def _normalize_case(value: str) -> str:
    return str(value).replace("-hls", "")


def _compute_speedup(numerator: float, denominator: float) -> float:
    return (float(numerator) + 1.0) / (float(denominator) + 1.0)


def check_runner_done(abl_dir: Path) -> List[str]:
    missing: List[str] = []
    for freq in ACCEPTED_FREQUENCIES:
        for case in ABLATION_CASES:
            mp = abl_dir / f"f{freq}" / case / "metrics.json"
            if not mp.exists():
                missing.append(f"f{freq}/{case}")
                continue
            try:
                d = json.loads(mp.read_text())
            except Exception:
                missing.append(f"f{freq}/{case}")
                continue
            if (
                d.get("skyegg_cycles") is None
                or d.get("conservative_cycles") is None
                or d.get("hector_cycles") is None
            ):
                missing.append(f"f{freq}/{case}")
    return missing


def load_ablation_dataframe(abl_dir: Path) -> pd.DataFrame:
    records = []
    for freq in ACCEPTED_FREQUENCIES:
        for case in ABLATION_CASES:
            mp = abl_dir / f"f{freq}" / case / "metrics.json"
            d = json.loads(mp.read_text())
            records.append({
                "benchmark": _normalize_case(d.get("benchmark", case)),
                "frequency": int(d.get("frequency_mhz", freq)),
                "latency_initial": float(d["skyegg_cycles"]),
                "latency_ablation": float(d["conservative_cycles"]),
                "latency_hector_10ns": float(d["hector_cycles"]),
            })
    return pd.DataFrame.from_records(records)


def create_speedup_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for row in df.itertuples(index=False):
        latency_ablation = float(row.latency_ablation)
        rows.append({
            "benchmark": row.benchmark,
            "frequency": row.frequency,
            "comparison": COMPARISON_COLUMNS[0][1],
            "comparison_key": COMPARISON_COLUMNS[0][0],
            "speedup_original": _compute_speedup(latency_ablation, row.latency_initial),
            "latency_initial": row.latency_initial,
            "latency_denominator": row.latency_ablation,
        })
        rows.append({
            "benchmark": row.benchmark,
            "frequency": row.frequency,
            "comparison": COMPARISON_COLUMNS[1][1],
            "comparison_key": COMPARISON_COLUMNS[1][0],
            "speedup_original": 1.0,
            "latency_initial": row.latency_ablation,
            "latency_denominator": row.latency_ablation,
        })
        rows.append({
            "benchmark": row.benchmark,
            "frequency": row.frequency,
            "comparison": COMPARISON_COLUMNS[2][1],
            "comparison_key": COMPARISON_COLUMNS[2][0],
            "speedup_original": _compute_speedup(latency_ablation, row.latency_hector_10ns),
            "latency_initial": row.latency_hector_10ns,
            "latency_denominator": row.latency_ablation,
        })

    speedup_df = pd.DataFrame.from_records(rows)
    if speedup_df.empty:
        return speedup_df

    speedup_df["speedup"] = speedup_df["speedup_original"].clip(upper=MAX_SPEEDUP)
    speedup_df["frequency"] = pd.to_numeric(speedup_df["frequency"], errors="coerce")
    speedup_df["benchmark_type"] = speedup_df["benchmark"].map(BENCHMARK_FLOAT_OR_INT).fillna("float")
    speedup_df["benchmark_label"] = speedup_df["benchmark"].map(
        lambda b: BENCHMARK_LABELS.get(b, b)
    )
    speedup_df = speedup_df.sort_values(["frequency", "benchmark", "comparison_key"])
    return speedup_df


def plot_speedup_subplot(ax, speedup_df, title, benchmark_type):
    color_palette = sns.color_palette()
    speedup_df = speedup_df.copy()

    speedup_df["freq_comparison"] = (
        speedup_df["frequency"].astype(int).astype(str) + "MHz: " + speedup_df["comparison"]
    )
    freq_values = sorted(speedup_df["frequency"].dropna().unique())
    comparison_values = [entry[1] for entry in COMPARISON_COLUMNS]

    freq_colors = {
        100: color_palette[0],
        200: color_palette[2],
        400: color_palette[1],
    }
    color_map = {}
    for freq in freq_values:
        base_color = freq_colors.get(int(freq), "#d62728")
        base_rgb = mcolors.to_rgb(base_color)
        for i, comparison in enumerate(comparison_values):
            factor = 0.65 + i * 0.18
            adjusted_rgb = tuple(min(1.0, c * factor) for c in base_rgb)
            freq_comparison = f"{int(freq)}MHz: {comparison}"
            color_map[freq_comparison] = mcolors.to_hex(adjusted_rgb)

    order_candidates = [
        b for b in BENCHMARK_PREFERRED_ORDER
        if BENCHMARK_FLOAT_OR_INT.get(b) == benchmark_type
    ]
    available_benchmarks = list(speedup_df["benchmark"].unique())
    benchmark_order = [b for b in order_candidates if b in available_benchmarks]

    hue_order = []
    for freq in sorted(freq_values):
        for comparison in comparison_values:
            hue_order.append(f"{int(freq)}MHz: {comparison}")

    bar_width = 0.9 if benchmark_type == "int" else 0.8
    ax = sns.barplot(
        data=speedup_df,
        x="benchmark",
        y="speedup",
        hue="freq_comparison",
        hue_order=hue_order,
        palette=color_map,
        order=benchmark_order,
        width=bar_width,
        ax=ax,
    )

    ax.set_xlabel("")
    ax.set_ylabel("Speedup", fontsize=YLABEL_FONT_SIZE, fontstyle="italic")
    ax.tick_params(axis="x", labelrotation=12.5, labelsize=LABEL_FONT_SIZE)
    ax.tick_params(axis="y", labelsize=YTICK_FONT_SIZE)
    ax.set_xticks(range(len(benchmark_order)))
    ax.set_xticklabels([BENCHMARK_LABELS.get(b, b) for b in benchmark_order])
    ax.set_ylim(0, MAX_SPEEDUP)
    ax.axhline(y=1.0, color="black", linestyle="--", alpha=0.5)
    if title:
        ax.set_title(title, fontsize=TITLE_FONT_SIZE, fontweight="bold")

    for container, hue_key in zip(ax.containers, hue_order):
        rows_for_hue = speedup_df[speedup_df["freq_comparison"] == hue_key].copy()
        if rows_for_hue.empty:
            continue
        comparison = hue_key.split(": ", 1)[1]
        hatch = COMPARISON_HATCHES.get(comparison, "")
        rows_for_hue["benchmark"] = pd.Categorical(
            rows_for_hue["benchmark"], categories=benchmark_order, ordered=True
        )
        rows_for_hue = rows_for_hue.sort_values("benchmark")

        for bar, (_, row) in zip(container.patches, rows_for_hue.iterrows()):
            bar.set_hatch(hatch)
            bar.set_edgecolor("white")
            bar.set_linewidth(0.3)
            bar.set_alpha(0.98)

    if ax.get_legend() is not None:
        ax.get_legend().remove()
    return ax, color_map


def _get_benchmark_order(benchmark_type: str):
    return [
        b for b in BENCHMARK_PREFERRED_ORDER
        if BENCHMARK_FLOAT_OR_INT.get(b) == benchmark_type
    ]


def _split_sequence(items, parts):
    if not items:
        return []
    parts = max(1, int(parts))
    chunk = (len(items) + parts - 1) // parts
    return [items[i:i + chunk] for i in range(0, len(items), chunk)]


def _draw_global_legend(fig, color_map, frequencies, n_cols=2):
    legend_entries = []
    for freq in frequencies:
        for _, comp in COMPARISON_COLUMNS:
            key = f"{freq}MHz: {comp}"
            if key in color_map:
                legend_entries.append((color_map[key], freq, comp))

    if not legend_entries:
        return 0.0

    n_cols = min(n_cols, len(legend_entries))
    n_rows = (len(legend_entries) + n_cols - 1) // n_cols

    left_margin = 0.04
    right_margin = 0.02
    bottom_pad = 0.012
    line_h = LEGEND_FONT_SIZE / 72.0 / fig.get_size_inches()[1]
    row_h = line_h * 1.35
    swatch_w = 0.034
    swatch_h = row_h * 0.55
    gap = 0.012
    col_w = (1.0 - left_margin - right_margin) / n_cols

    for i, (color, freq, comp) in enumerate(legend_entries):
        col = i // n_rows
        row = i % n_rows
        x0 = left_margin + col * col_w
        y_center = bottom_pad + row_h * (n_rows - row) - row_h / 2.0

        rect = Rectangle(
            (x0, y_center - swatch_h / 2.0),
            swatch_w,
            swatch_h,
            transform=fig.transFigure,
            facecolor=color,
            edgecolor="white",
            hatch=COMPARISON_HATCHES.get(comp, ""),
            linewidth=0.4,
        )
        fig.add_artist(rect)
        fig.text(
            x0 + swatch_w + gap,
            y_center,
            f"{freq}MHz {comp}",
            ha="left",
            va="center",
            fontsize=LEGEND_FONT_SIZE,
            transform=fig.transFigure,
        )

    return bottom_pad + n_rows * row_h


def latency_plot(df: pd.DataFrame):
    speedup_df = create_speedup_dataframe(df)
    if speedup_df.empty:
        raise RuntimeError("No valid ablation rows to plot.")

    float_df = speedup_df[speedup_df["benchmark_type"] == "float"].copy()
    int_df = speedup_df[speedup_df["benchmark_type"] == "int"].copy()

    float_order = _get_benchmark_order("float")
    available_float = [b for b in float_order if b in set(float_df["benchmark"].unique())]
    float_chunks = _split_sequence(available_float, FLOAT_ROW_SPLIT)
    subplot_count = len(float_chunks) + (1 if not int_df.empty else 0)

    plt.rcParams["text.usetex"] = False
    plt.rcParams["hatch.linewidth"] = HATCH_LINEWIDTH
    sns.set_theme()
    fig, axes = plt.subplots(subplot_count, 1, figsize=(FIGWIDTH_SINGLE_COL, ROW_HEIGHT * subplot_count))
    if not isinstance(axes, np.ndarray):
        axes = [axes]

    idx = 0
    color_map = {}
    legend_freqs = []
    for chunk_idx, chunk in enumerate(float_chunks):
        chunk_df = float_df[float_df["benchmark"].isin(chunk)]
        title = "Floating-point Benchmarks" if chunk_idx == 0 else ""
        _, chunk_color_map = plot_speedup_subplot(axes[idx], chunk_df, title, "float")
        if not color_map:
            color_map = chunk_color_map
        idx += 1
        if not chunk_df.empty:
            legend_freqs.extend(sorted(chunk_df["frequency"].dropna().astype(int).unique().tolist()))

    if not int_df.empty and idx < len(axes):
        _, int_color_map = plot_speedup_subplot(axes[idx], int_df, "Integer Benchmarks", "int")
        if not color_map:
            color_map = int_color_map
        legend_freqs.extend(sorted(int_df["frequency"].dropna().astype(int).unique().tolist()))
        idx += 1

    for j in range(idx, len(axes)):
        axes[j].set_visible(False)

    freq_for_legend = sorted(set(legend_freqs), reverse=False)
    legend_bottom = 0.0
    if freq_for_legend:
        legend_bottom = _draw_global_legend(fig, color_map, freq_for_legend)
    if not int_df.empty and float_chunks:
        if len(float_chunks) >= 2:
            fig.subplots_adjust(hspace=0.3)
        else:
            fig.subplots_adjust(hspace=0.10)
    elif len(float_chunks) >= 2:
        fig.subplots_adjust(hspace=0.02)
    plt.tight_layout(rect=(0, legend_bottom, 1, 0.95), h_pad=0.02)

    if not int_df.empty and idx >= 2:
        extra_gap = 0.0175
        for ax in axes[:idx - 1]:
            pos = ax.get_position()
            ax.set_position([pos.x0, pos.y0 + extra_gap, pos.width, pos.height])

    return fig, speedup_df


def describe(series: pd.Series) -> str:
    if series.empty:
        return "mean -- / min -- / max --"
    return f"mean {series.mean():.2f}x / min {series.min():.2f}x / max {series.max():.2f}x"


def print_summary(speedup_df: pd.DataFrame) -> None:
    print("\n=== Figure 12: Ablation Speedup Summary ===")
    for freq in sorted(set(speedup_df["frequency"].dropna())):
        freq_df = speedup_df[speedup_df["frequency"] == freq]
        full_skyegg = freq_df[freq_df["comparison_key"] == COMPARISON_COLUMNS[0][0]]["speedup_original"]
        hector = freq_df[freq_df["comparison_key"] == COMPARISON_COLUMNS[2][0]]["speedup_original"]
        skyegg_vs_hector = pd.merge(
            freq_df[freq_df["comparison_key"] == COMPARISON_COLUMNS[0][0]][["benchmark", "latency_initial"]],
            freq_df[freq_df["comparison_key"] == COMPARISON_COLUMNS[2][0]][["benchmark", "latency_initial"]],
            on="benchmark",
            suffixes=("_skyegg", "_hector"),
        )
        sh_series = skyegg_vs_hector.apply(
            lambda r: _compute_speedup(r["latency_initial_hector"], r["latency_initial_skyegg"]),
            axis=1,
        )
        print(f"  @{int(freq)}MHz:")
        print(f"    SkyEgg / SkyEgg Sequential: {describe(full_skyegg)}")
        print(f"    HECTOR / SkyEgg Sequential: {describe(hector)}")
        print(f"    SkyEgg / HECTOR:            {describe(sh_series)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Figure 12 (Ablation)")
    parser.add_argument("--ablation-dir", type=Path, default=DEFAULT_ABL_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    missing = check_runner_done(args.ablation_dir)
    if missing:
        print(f"runner not yet done ({len(missing)} cases missing, e.g. {missing[:5]})")
        return 1

    df = load_ablation_dataframe(args.ablation_dir)
    fig, speedup_df = latency_plot(df)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_jpg = args.out_dir / "figure12.jpg"
    fig.savefig(out_jpg, dpi=300, bbox_inches="tight")
    plt.close(fig)

    print_summary(speedup_df)
    print(f"\nFigure 12: {out_jpg.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
