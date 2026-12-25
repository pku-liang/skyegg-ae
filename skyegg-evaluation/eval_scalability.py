#!/usr/bin/env python3
"""Scalability AE evaluation on synthetic benchmarks."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from tqdm import tqdm
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "skyegg-core"
CASE_DIR = REPO_ROOT / "skyegg-evaluation" / "case" / "synth"
OUT_ROOT = REPO_ROOT / "skyegg-evaluation" / "out" / "scalability"

TARGET_FREQ = 200.0
TOP_K = 3


def parse_case_meta(name: str) -> Tuple[str, int]:
    m = re.match(r"([fi])case(\d+)_", name)
    if not m:
        return "unknown", 0
    return ("float" if m.group(1) == "f" else "int"), int(m.group(2))


def run_single_worker(mlir_path: Path, scheduler: str) -> Dict[str, Any]:
    """Executed inside an isolated child process so timeouts kill cleanly."""
    sys.path.insert(0, str(CORE_DIR))
    from xdsl.context import Context
    from xdsl.dialects import affine, arith, builtin, dlti, func, llvm, math as xmath, memref, scf
    from xdsl.parser import Parser
    from passes.eliminate_ext_trunc import EliminateExtTruncPass
    from passes.eliminate_mem import EliminateMemrefPass
    from passes.extract import ExtractPass
    from passes.optimize_func import OptimizeFuncPass

    case = mlir_path.stem
    kind, case_id = parse_case_meta(case)
    t0 = time.perf_counter()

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

    # Count compute ops in extracted comp_* functions before optimization
    op_count = 0
    for op in module.ops:
        if isinstance(op, func.FuncOp) and op.sym_name.data.startswith("comp_"):
            op_count += sum(
                1 for o in op.walk()
                if o.name.startswith(("arith.", "math.")) and o.name != "arith.constant"
            )

    try:
        OptimizeFuncPass(
            target_frequency=TARGET_FREQ,
            scheduler_type=scheduler,
            platform="xilinx",
            top_k=TOP_K,
        ).apply(ctx, module)
    except TimeoutError:
        t_limit = float(os.environ.get("SKYEGG_CPSAT_TIMEOUT", "900"))
        return {
            "case": case,
            "kind": kind,
            "case_id": case_id,
            "op_count": op_count,
            "scheduler": scheduler,
            "freq_mhz": int(TARGET_FREQ),
            "top_k": TOP_K,
            "latency": None,
            "schedule_runtime_s": t_limit,
            "egraph_runtime_s": None,
            "total_runtime_s": round(time.perf_counter() - t0, 4),
            "status": "timeout",
        }

    total_s = time.perf_counter() - t0
    lat_sum = 0
    sched_s = 0.0
    egraph_s = 0.0
    for op in module.ops:
        if isinstance(op, func.FuncOp) and op.sym_name.data.startswith("comp_"):
            if "skyegg.latency" in op.attributes:
                lat_sum += int(op.attributes["skyegg.latency"].value.data)
            if "skyegg.schedule.runtime" in op.attributes:
                sched_s += float(op.attributes["skyegg.schedule.runtime"].value.data)
            if "skyegg.egraph.runtime" in op.attributes:
                egraph_s += float(op.attributes["skyegg.egraph.runtime"].value.data)

    return {
        "case": case,
        "kind": kind,
        "case_id": case_id,
        "op_count": op_count,
        "scheduler": scheduler,
        "freq_mhz": int(TARGET_FREQ),
        "top_k": TOP_K,
        "latency": lat_sum,
        "schedule_runtime_s": round(sched_s, 4),
        "egraph_runtime_s": round(egraph_s, 4),
        "total_runtime_s": round(total_s, 4),
        "status": "ok",
    }


def run_case_subprocess(args_tuple: Tuple[str, str, int, bool]) -> Dict[str, Any]:
    mlir_str, scheduler, timeout_s, force = args_tuple
    mlir_path = Path(mlir_str)
    case = mlir_path.stem
    kind, case_id = parse_case_meta(case)
    out_dir = OUT_ROOT / scheduler.lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    res_file = out_dir / f"{case}.json"

    if not force and res_file.exists():
        return json.loads(res_file.read_text())

    cmd = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--_worker",
        mlir_str,
        scheduler,
        str(res_file),
    ]
    env = os.environ.copy()
    env.setdefault("SKYEGG_CPSAT_WORKERS", "6")
    env.setdefault("SKYEGG_SCIP_WORKERS", env["SKYEGG_CPSAT_WORKERS"])
    env["SKYEGG_SCIP_TIGHT_BIGM"] = "1"
    env["SKYEGG_CPSAT_TIMEOUT"] = str(timeout_s)
    env["SKYEGG_SCIP_TIMEOUT"] = str(timeout_s)
    t0 = time.perf_counter()
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout_s + 600,
            env=env,
        )
        if proc.returncode == 0 and res_file.exists():
            return json.loads(res_file.read_text())
        rec = {
            "case": case,
            "kind": kind,
            "case_id": case_id,
            "op_count": 0,
            "scheduler": scheduler,
            "freq_mhz": int(TARGET_FREQ),
            "top_k": TOP_K,
            "latency": None,
            "schedule_runtime_s": None,
            "egraph_runtime_s": None,
            "total_runtime_s": round(time.perf_counter() - t0, 4),
            "status": f"error(rc={proc.returncode})",
        }
    except subprocess.TimeoutExpired:
        rec = {
            "case": case,
            "kind": kind,
            "case_id": case_id,
            "op_count": 0,
            "scheduler": scheduler,
            "freq_mhz": int(TARGET_FREQ),
            "top_k": TOP_K,
            "latency": None,
            "schedule_runtime_s": float(timeout_s),
            "egraph_runtime_s": None,
            "total_runtime_s": float(timeout_s),
            "status": "timeout",
        }
    res_file.write_text(json.dumps(rec, indent=2))
    return rec


def main() -> None:
    if len(sys.argv) >= 5 and sys.argv[1] == "--_worker":
        mlir_path, scheduler, out_path = Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
        rec = run_single_worker(mlir_path, scheduler)
        out_path.write_text(json.dumps(rec, indent=2))
        return

    ap = argparse.ArgumentParser()
    ap.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8))
    ap.add_argument("--timeout", type=int, default=900, help="Per-case timeout in seconds")
    ap.add_argument("--schedulers", default="ILPSAT,CPSATFAST,ASAP", help="Comma-separated schedulers")
    ap.add_argument("--kind", choices=["all", "int", "float"], default="all")
    ap.add_argument("--cases", default="", help="Optional comma-separated case names")
    ap.add_argument("--force", action="store_true", help="Ignore cached results")
    args = ap.parse_args()

    schedulers = [s.strip() for s in args.schedulers.split(",") if s.strip()]
    mlirs = sorted(CASE_DIR.glob("*.mlir"), key=lambda p: parse_case_meta(p.stem))
    if args.kind != "all":
        mlirs = [p for p in mlirs if parse_case_meta(p.stem)[0] == args.kind]
    if args.cases:
        want = set(c.strip() for c in args.cases.split(",") if c.strip())
        mlirs = [p for p in mlirs if p.stem in want]

    tasks = [(str(p), s, args.timeout, args.force) for s in schedulers for p in mlirs]
    print(f"Running {len(tasks)} tasks ({len(mlirs)} cases x {schedulers}) with -j {args.jobs}, timeout={args.timeout}s")

    rows: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(run_case_subprocess, t): t for t in tasks}
        for fut in tqdm(as_completed(futs), total=len(futs), desc="eval-scalability"):
            rows.append(fut.result())

    print("Done.")

if __name__ == "__main__":
    main()
