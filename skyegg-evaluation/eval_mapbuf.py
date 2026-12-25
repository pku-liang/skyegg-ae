#!/usr/bin/env python3
"""MapBuf vs SkyEgg comparison on Xilinx Int benchmarks."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from tqdm import tqdm
from typing import Any, Dict, List, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "skyegg-core"
EVAL_DIR = REPO_ROOT / "skyegg-evaluation"
CASE_DIR = EVAL_DIR / "case" / "real"
OUT_ROOT = EVAL_DIR / "out" / "mapbuf"

MAPBUF_CASES = [
    "bicg-hls",
    "durbin-hls",
    "gemm-hls",
    "gemver-hls",
    "jacobi-1d-hls",
    "jacobi-2d-hls",
    "linear_interpolation",
    "rope",
    "webp_enc",
]


def _extract_comp_mlir(mlir_path: Path) -> Tuple[Any, Any, str]:
    sys.path.insert(0, str(CORE_DIR))
    from xdsl.context import Context
    from xdsl.dialects import affine, arith, builtin, dlti, func, llvm, math as xmath, memref, scf
    from xdsl.parser import Parser
    from xdsl.printer import Printer
    from passes.eliminate_ext_trunc import EliminateExtTruncPass
    from passes.eliminate_mem import EliminateMemrefPass
    from passes.extract import ExtractPass
    import io

    ctx = Context()
    for d in (arith.Arith, affine.Affine, builtin.Builtin, func.Func, memref.MemRef, scf.Scf, xmath.Math, dlti.DLTI, llvm.LLVM):
        ctx.load_dialect(d)
    module = Parser(ctx, mlir_path.read_text()).parse_module()
    for p in (
        ExtractPass(),
        EliminateMemrefPass(),
        EliminateExtTruncPass(),
    ):
        p.apply(ctx, module)

    # Keep only pure integer compute comp_* functions (no memref/scf/affine)
    for op in list(module.ops):
        if not isinstance(op, func.FuncOp) or not op.sym_name.data.startswith("comp_"):
            module.body.block.erase_op(op)
            continue
        has_cf = any(
            o.name.startswith(("memref.", "affine.", "scf.")) or o.name == "func.call"
            for o in op.walk()
        )
        if has_cf or len(op.body.blocks) != 1:
            module.body.block.erase_op(op)

    buf = io.StringIO()
    Printer(stream=buf).print_op(module)
    return ctx, module, buf.getvalue()


def _parse_latencies_from_mlir(mlir_text: str) -> Dict[str, int]:
    lats: Dict[str, int] = {}
    for m in re.finditer(r"func\.func\s+@(comp_\d+)\([^)]*\)[^\n]*skyegg\.latency\s*=\s*(\d+)", mlir_text):
        lats[m.group(1)] = int(m.group(2))
    return lats


def run_one(args_tuple: Tuple[str, int, float | None, bool]) -> List[Dict[str, Any]]:
    case, freq, timeout_s, force = args_tuple
    work = OUT_ROOT / f"f{freq}" / case
    work.mkdir(parents=True, exist_ok=True)
    res_file = work / "metrics.json"
    if not force and res_file.exists():
        return json.loads(res_file.read_text())

    sys.path.insert(0, str(CORE_DIR))
    sys.path.insert(0, str(EVAL_DIR))
    from xdsl.dialects import func
    from passes.optimize_func import OptimizeFuncPass
    from mapbuf.static_dfg.driver import optimize_file

    mlir_path = CASE_DIR / f"{case}.mlir"
    ctx, module, comp_mlir_text = _extract_comp_mlir(mlir_path)
    comp_mlir_path = work / f"{case}_extracted.mlir"
    comp_mlir_path.write_text(comp_mlir_text)

    # 1. Run MapBuf static DFG optimizer
    t0 = time.perf_counter()
    mb_out_path = work / f"{case}_mapbuf.mlir"
    mb_mlir = optimize_file(
        comp_mlir_path,
        mb_out_path,
        clock_period=1000.0 / float(freq),
        timeout=timeout_s,
    )
    mb_time = time.perf_counter() - t0
    mb_lats = _parse_latencies_from_mlir(mb_mlir)

    t1 = time.perf_counter()
    OptimizeFuncPass(
        target_frequency=float(freq),
        scheduler_type="ILPSAT",
        platform="xilinx",
        top_k=None,
    ).apply(ctx, module)
    sky_time = time.perf_counter() - t1

    sky_lats: Dict[str, int] = {}
    for op in module.ops:
        if isinstance(op, func.FuncOp) and op.sym_name.data.startswith("comp_"):
            if "skyegg.latency" in op.attributes:
                sky_lats[op.sym_name.data] = int(op.attributes["skyegg.latency"].value.data)

    rows: List[Dict[str, Any]] = []
    for fn in sorted(set(mb_lats) | set(sky_lats)):
        mc = mb_lats.get(fn)
        sc = sky_lats.get(fn)
        rows.append({
            "frequency_mhz": freq,
            "benchmark": case,
            "function": fn,
            "mapbuf_cycles": mc,
            "skyegg_ilpsat_cycles": sc,
            "cycle_delta_mapbuf_minus_skyegg": (mc - sc) if (mc is not None and sc is not None) else None,
            "mapbuf_runtime_s": round(mb_time, 4),
            "skyegg_runtime_s": round(sky_time, 4),
        })
    res_file.write_text(json.dumps(rows, indent=2))
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8))
    ap.add_argument("--freqs", default="100,200,400")
    ap.add_argument("--cases", default="")
    ap.add_argument("--timeout", type=float, default=None)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    freqs = [int(x) for x in args.freqs.split(",") if x.strip()]
    cases = [x.strip() for x in args.cases.split(",") if x.strip()] if args.cases else MAPBUF_CASES
    tasks = [(c, f, args.timeout, args.force) for f in freqs for c in cases]
    print(f"Running {len(tasks)} MapBuf vs SkyEgg tasks with -j {args.jobs}")

    all_rows: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(run_one, t): t for t in tasks}
        for fut in tqdm(as_completed(futs), total=len(futs), desc="eval-mapbuf"):
            all_rows.extend(fut.result())

    print("Done.")

if __name__ == "__main__":
    main()
