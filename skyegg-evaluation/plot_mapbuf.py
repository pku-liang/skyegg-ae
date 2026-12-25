#!/usr/bin/env python3
"""
Reproduce Figure 10 (MapBuf comparison scatter plot)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

EVAL_DIR = Path(__file__).resolve().parent
DEFAULT_MAPBUF_DIR = EVAL_DIR / "out" / "mapbuf"
DEFAULT_OUT = EVAL_DIR / "out"

FIGSIZE = (5.2, 2.7)
AXIS_MAX = 20
FREQS = [100, 200, 400]
MAPBUF_CASES = [
    "bicg-hls", "durbin-hls", "gemm-hls", "gemver-hls",
    "jacobi-1d-hls", "jacobi-2d-hls", "linear_interpolation",
    "rope", "webp_enc",
]


def check_runner_done(mapbuf_dir: Path) -> List[str]:
    missing: List[str] = []
    for freq in FREQS:
        for case in MAPBUF_CASES:
            if not (mapbuf_dir / f"f{freq}" / case / "metrics.json").exists():
                missing.append(f"f{freq}/{case}")
    return missing


def load_dataframe(mapbuf_dir: Path) -> pd.DataFrame:
    rows = []
    for freq in FREQS:
        for case in MAPBUF_CASES:
            mp = mapbuf_dir / f"f{freq}" / case / "metrics.json"
            if mp.exists():
                rows.extend(json.loads(mp.read_text()))
    return pd.DataFrame(rows)


def main() -> int:
    parser = argparse.ArgumentParser(description="Reproduce Figure 10 (MapBuf comparison)")
    parser.add_argument("--mapbuf-dir", type=Path, default=DEFAULT_MAPBUF_DIR)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    missing = check_runner_done(args.mapbuf_dir)
    if missing:
        print(f"runner not yet done ({len(missing)} cases missing, e.g. {missing[:5]})")
        return 1

    df = load_dataframe(args.mapbuf_dir)
    df = df[df["frequency_mhz"].isin(FREQS)]

    grouped = (
        df.groupby(["frequency_mhz", "mapbuf_cycles", "skyegg_ilpsat_cycles"])
        .size()
        .reset_index(name="count")
    )
    pos_stats = (
        df.groupby(["mapbuf_cycles", "skyegg_ilpsat_cycles"])
        .agg(total=("skyegg_ilpsat_cycles", "size"), nfreq=("frequency_mhz", "nunique"))
        .reset_index()
    )
    grouped = grouped.merge(pos_stats, on=["mapbuf_cycles", "skyegg_ilpsat_cycles"])
    collide = pos_stats[pos_stats["nfreq"] > 1]

    plt.rcParams["text.usetex"] = False
    sns.set_theme()
    fig, ax = plt.subplots(figsize=FIGSIZE)

    hi = AXIS_MAX
    ax.plot([0, hi], [0, hi], "k--", linewidth=1.0)

    palette = sns.color_palette("deep", n_colors=len(FREQS))
    markers = {100: "^", 200: "s", 400: "o"}
    for freq, color in zip(FREQS, palette):
        sub = grouped[grouped["frequency_mhz"] == freq]
        if sub.empty:
            continue
        ax.scatter(
            sub["mapbuf_cycles"], sub["skyegg_ilpsat_cycles"],
            s=55, facecolors="none", edgecolors=color, linewidths=1.5,
            marker=markers[freq], label=f"{freq}MHz",
        )
        for _, r in sub[(sub["count"] > 1) & (sub["nfreq"] == 1)].iterrows():
            ax.text(
                r["mapbuf_cycles"] + 0.25, r["skyegg_ilpsat_cycles"] + 0.15,
                str(int(r["count"])), fontsize=10, ha="left", va="bottom", color="black",
            )
    for _, r in collide[collide["total"] > 1].iterrows():
        ax.text(
            r["mapbuf_cycles"] + 0.25, r["skyegg_ilpsat_cycles"] + 0.15,
            str(int(r["total"])), fontsize=10, ha="left", va="bottom", color="black",
        )

    comparison_arrow = dict(
        arrowstyle="-|>", color="0.25", linewidth=1.1,
        shrinkA=0, shrinkB=0, mutation_scale=10,
    )
    ax.annotate("", xy=(9.5, 14.5), xytext=(12, 12), arrowprops=comparison_arrow)
    ax.annotate("", xy=(14.5, 9.5), xytext=(12, 12), arrowprops=comparison_arrow)
    ax.text(
        10.4, 13.8, "MapBuf is better", fontsize=10.5, fontstyle="italic",
        rotation=-44, rotation_mode="anchor", transform_rotates_text=True,
        ha="center", va="bottom", color="0.2",
    )
    ax.text(
        14.4, 9.2, "SkyEgg is better", fontsize=10.5, fontstyle="italic",
        rotation=-44, rotation_mode="anchor", transform_rotates_text=True,
        ha="center", va="top", color="0.2",
    )

    inset = ax.inset_axes([0.08, 0.55, 0.26, 0.27])
    inset_lo, inset_hi = -0.5, 2.5
    for freq, color in zip(FREQS, palette):
        sub = grouped[grouped["frequency_mhz"] == freq]
        if sub.empty:
            continue
        inset.scatter(
            sub["mapbuf_cycles"], sub["skyegg_ilpsat_cycles"],
            s=55, facecolors="none", edgecolors=color, linewidths=1.5,
            marker=markers[freq],
        )
        # Annotate overlapping points with their multiplicity (single-freq here, multi-freq below).
        in_range = (sub["mapbuf_cycles"] <= inset_hi) & (sub["skyegg_ilpsat_cycles"] <= inset_hi)
        for _, r in sub[in_range & (sub["count"] > 1) & (sub["nfreq"] == 1)].iterrows():
            inset.text(
                r["mapbuf_cycles"] + 0.10, r["skyegg_ilpsat_cycles"] + 0.05,
                str(int(r["count"])), fontsize=10, ha="left", va="bottom", color="black",
            )
    collide_in_range = (collide["mapbuf_cycles"] <= inset_hi) & (collide["skyegg_ilpsat_cycles"] <= inset_hi)
    for _, r in collide[collide_in_range & (collide["total"] > 1)].iterrows():
        inset.text(
            r["mapbuf_cycles"] + 0.10, r["skyegg_ilpsat_cycles"] + 0.05,
            str(int(r["total"])), fontsize=10, ha="left", va="bottom", color="black",
        )
    inset.plot([0, 2.5], [0, 2.5], "k--", linewidth=0.8)
    inset.set_xlim(inset_lo, inset_hi)
    inset.set_ylim(inset_lo, inset_hi)
    inset.set_xticks([0, 1, 2])
    inset.set_yticks([0, 1, 2])
    inset.tick_params(labelsize=12, pad=1)
    for spine in inset.spines.values():
        spine.set_edgecolor("0.5")
        spine.set_linewidth(1.2)
    ax.indicate_inset_zoom(inset)

    ax.set_xlabel("MapBuf latency (cycles)", fontsize=13, fontstyle="italic")
    ax.set_ylabel("SkyEgg latency (cycles)", fontsize=13, fontstyle="italic")
    ax.tick_params(labelsize=12)
    ax.set_xlim(-0.5, hi)
    ax.set_ylim(-0.5, hi)
    ax.set_xticks(range(0, hi + 1, 2))
    ax.set_yticks(range(0, hi + 1, 2))
    ax.legend(
        loc="upper left", ncol=3, fontsize=10, scatterpoints=1, markerscale=1.0,
        frameon=True, facecolor="white", edgecolor="0.5", framealpha=1.0,
        borderpad=0.2, handletextpad=0.3, columnspacing=0.6, labelspacing=0.1,
    )

    args.out_dir.mkdir(parents=True, exist_ok=True)
    out_jpg = args.out_dir / "figure10.jpg"
    fig.subplots_adjust(left=0.13, right=0.96, top=0.97, bottom=0.20)
    fig.savefig(out_jpg, dpi=300)
    plt.close(fig)

    print("\n=== Figure 10: MapBuf vs SkyEgg Summary ===")
    for f in FREQS:
        sub = df[df["frequency_mhz"] == f]
        m = int(sub["mapbuf_cycles"].sum())
        s = int(sub["skyegg_ilpsat_cycles"].sum())
        faster = int((sub["skyegg_ilpsat_cycles"] < sub["mapbuf_cycles"]).sum())
        tie = int((sub["skyegg_ilpsat_cycles"] == sub["mapbuf_cycles"]).sum())
        slower = len(sub) - faster - tie
        print(f"  {f}MHz: MapBuf={m} SkyEgg={s} speedup={(m + 1) / (s + 1):.2f}x | faster={faster} tie={tie} slower={slower}")
    print(f"\nFigure 10: {out_jpg.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
