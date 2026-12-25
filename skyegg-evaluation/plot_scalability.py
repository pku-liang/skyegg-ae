#!/usr/bin/env python3
"""
Reproduce Figure 11 (Scalability runtime scatter plot)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import LogFormatterMathtext, LogLocator, MultipleLocator
import pandas as pd
import seaborn as sns

EVAL_DIR = Path(__file__).resolve().parent
CASE_DIR = EVAL_DIR / "case" / "synth"
DEFAULT_SCAL_DIR = EVAL_DIR / "out" / "scalability"
DEFAULT_OUT = EVAL_DIR / "out"

SCHEDULERS = ["ilpsat", "cpsatfast", "asap"]
SCHED_TO_ALGO = {
    "ILPSAT": "ilp",
    "CPSATFAST": "hinted_ilp",
    "ASAP": "asap",
}


def check_runner_done(scal_dir: Path) -> List[str]:
    cases = sorted(p.stem for p in CASE_DIR.glob("*.mlir"))
    missing: List[str] = []
    for sched in SCHEDULERS:
        for case in cases:
            if not (scal_dir / sched / f"{case}.json").exists():
                missing.append(f"{sched}/{case}")
    return missing


def load_dataframe(scal_dir: Path) -> pd.DataFrame:
    valid_cases = {p.stem for p in CASE_DIR.glob("*.mlir")}
    rows = []
    op_count_by_case = {}
    for sched in SCHEDULERS:
        sdir = scal_dir / sched
        if not sdir.exists():
            continue
        for jp in sorted(sdir.glob("*.json")):
            if jp.stem not in valid_cases:
                continue
            d = json.loads(jp.read_text())
            if d.get("op_count", 0) > 0:
                op_count_by_case[d["case"]] = d["op_count"]
            rows.append(d)

    parsed = []
    for d in rows:
        algo = SCHED_TO_ALGO.get(d["scheduler"].upper(), d["scheduler"].lower())
        is_to = d.get("status") != "ok"
        rt = float(d.get("schedule_runtime_s") or d.get("total_runtime_s") or 900.0)
        parsed.append({
            "case": d["case"],
            "id": int(d["case_id"]),
            "type": d["kind"],
            "algo": algo,
            "nodecount": int(d.get("op_count") or op_count_by_case.get(d["case"], 0)),
            "runtime": rt,
            "timeout": is_to,
        })
    return pd.DataFrame(parsed)


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Figure 11 (Scalability)")
    parser.add_argument("--scal-dir", type=Path, default=DEFAULT_SCAL_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    missing = check_runner_done(args.scal_dir)
    if missing:
        print(f"runner not yet done ({len(missing)} cases missing, e.g. {missing[:5]})")
        return 1

    df = load_dataframe(args.scal_dir)
    timeout_vals = df[df["timeout"]]["runtime"]
    timeout_sec = float(timeout_vals.max()) if not timeout_vals.empty else 900.0
    timeout_label = f"{int(round(timeout_sec / 60))}-min timeout"

    sns.set_style("darkgrid")
    plt.rcParams["figure.dpi"] = 100
    plt.rcParams["text.usetex"] = False

    palette = {
        "asap": "#2E86AB",
        "ilp": "#A23B72",
        "hinted_ilp": "#E69F00",
    }
    markers = {"asap": "o", "ilp": "^", "hinted_ilp": "D"}

    int_df = df[df["type"] == "int"]
    float_df = df[df["type"] == "float"]
    fig, axes = plt.subplots(1, 2, figsize=(13.6, 5.8), sharey=True)

    def plot_runtime_panel(ax, panel_df, panel_name, panel_tag, point_size):
        no_timeout = panel_df[~panel_df["timeout"]]
        timeout = panel_df[panel_df["timeout"]]
        marker_sizes = {
            "asap": point_size,
            "ilp": point_size * 1.35,
            "hinted_ilp": point_size * 0.78,
        }

        if not no_timeout.empty:
            sns.scatterplot(
                data=no_timeout, x="nodecount", y="runtime",
                hue="algo", style="algo", size="algo",
                palette=palette, markers=markers, sizes=marker_sizes,
                alpha=0.75, ax=ax, legend=False,
            )
        if not timeout.empty:
            for algo in timeout["algo"].unique():
                algo_timeout = timeout[timeout["algo"] == algo]
                ax.scatter(
                    algo_timeout["nodecount"], algo_timeout["runtime"],
                    marker=markers[algo], s=marker_sizes[algo],
                    color=palette[algo], alpha=0.85,
                    edgecolors="white", linewidths=0.8,
                )

        ax.set_xlabel("# of Arith Op", fontsize=27)
        ax.set_ylabel("Runtime (sec)", fontsize=29, labelpad=-1)
        ax.set_yscale("log")
        ax.xaxis.set_major_locator(MultipleLocator(100))
        ax.set_xlim(right=500)
        ax.yaxis.set_major_locator(LogLocator(base=10, numticks=15))
        ax.yaxis.set_major_formatter(LogFormatterMathtext(base=10))
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=tuple(range(2, 10))))
        ax.tick_params(axis="both", which="major", labelsize=26)
        ax.grid(True, alpha=0.5, which="both")

        ax.axhline(y=timeout_sec, color="red", linestyle="--", alpha=0.5, linewidth=4)
        if panel_tag == "a":
            ax.text(
                0.02, 0.925, timeout_label, transform=ax.transAxes,
                ha="left", va="top", color="red", alpha=0.5, fontsize=27,
            )
        ax.text(
            0.5, -0.34, f"({panel_tag}) {panel_name}",
            transform=ax.transAxes, ha="center", va="top",
            fontsize=30, fontweight="bold", fontfamily="serif",
        )

    plot_runtime_panel(axes[0], int_df, "Integer Cases", "a", 130)
    plot_runtime_panel(axes[1], float_df, "Float Cases", "b", 150)

    # Single-row legend centered at the bottom below both subplots
    legend_handles = [
        Line2D([0], [0], marker=markers["ilp"], color="none",
               markerfacecolor=palette["ilp"], markeredgecolor="white",
               markersize=14, alpha=0.85, label="ILP"),
        Line2D([0], [0], marker=markers["hinted_ilp"], color="none",
               markerfacecolor=palette["hinted_ilp"], markeredgecolor="white",
               markersize=11, alpha=0.85, label="ILP+Warm"),
        Line2D([0], [0], marker=markers["asap"], color="none",
               markerfacecolor=palette["asap"], markeredgecolor="white",
               markersize=12, alpha=0.85, label="Heuristic"),
    ]
    fig.legend(
        handles=legend_handles,
        loc="lower center",
        bbox_to_anchor=(0.52, -0.02),
        ncol=3,
        fontsize=24,
        handlelength=1.0,
        handletextpad=0.35,
        columnspacing=1.5,
        frameon=True,
        facecolor="white",
        edgecolor="0.5",
    )
    fig.subplots_adjust(bottom=0.40, wspace=0.11)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_jpg = args.out_dir / "figure11.jpg"
    fig.savefig(out_jpg, dpi=300, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    print("\n=== Figure 11: Scalability Summary ===")
    for kind in ("int", "float"):
        for algo, name in (("ilp", "ILP"), ("hinted_ilp", "ILP+Warm"), ("asap", "Heuristic")):
            sub = df[(df["type"] == kind) & (df["algo"] == algo)]
            ok = sub[~sub["timeout"]]
            max_ops = int(ok["nodecount"].max()) if not ok.empty else 0
            mean_s = f"{ok['runtime'].mean():.2f}s" if not ok.empty else "--"
            print(f"  {kind.upper():<5} {name:<9}: {len(ok):2d}/{len(sub)} ok | max_ok_ops={max_ops} | mean_ok={mean_s}")
    print(f"\nFigure 11: {out_jpg.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
