#!/usr/bin/env python3
"""Ablation AE evaluation: SkyEgg vs SkyEgg Sequential vs HECTOR."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import re
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from pathlib import Path
from tqdm import tqdm
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "skyegg-core"
EVAL_DIR = REPO_ROOT / "skyegg-evaluation"
CASE_DIR = EVAL_DIR / "case" / "real"
OUT_ROOT = EVAL_DIR / "out" / "ablation"
HECTOR_BIN = EVAL_DIR / "bin" / "hector"

ABLATION_CASES = [
    "bairstow", "invgauss", "landenf", "lngammaf", "randnf_pdf",
    "gelu", "geglu", "silu", "swiglu", "softmax", "layernorm", "rmsnorm",
    "durbin-hls", "jacobi-1d-hls", "jacobi-2d-hls", "gemm-hls", "gemver-hls",
    "bicg-hls", "rope", "webp_enc", "linear_interpolation",
]


def _run_frontend(mlir_path: Path):
    sys.path.insert(0, str(CORE_DIR))
    from xdsl.context import Context
    from xdsl.dialects import affine, arith, builtin, dlti, func, llvm, math as xmath, memref, scf
    from xdsl.parser import Parser
    from passes.eliminate_ext_trunc import EliminateExtTruncPass
    from passes.eliminate_mem import EliminateMemrefPass
    from passes.extract import ExtractPass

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
    return ctx, module


def _run_skyegg(mlir_path: Path, freq: int, conservative: bool) -> Tuple[Dict[str, int], float]:
    sys.path.insert(0, str(CORE_DIR))
    from xdsl.dialects import func
    from passes.optimize_func import OptimizeFuncPass

    ctx, module = _run_frontend(mlir_path)
    t0 = time.perf_counter()
    OptimizeFuncPass(
        target_frequency=float(freq),
        scheduler_type="ILPSAT",
        conservative_mode=conservative,
        platform="xilinx",
        top_k=None,
    ).apply(ctx, module)
    elapsed = time.perf_counter() - t0

    lats: Dict[str, int] = {}
    for op in module.ops:
        if isinstance(op, func.FuncOp) and op.sym_name.data.startswith("comp_"):
            if "skyegg.latency" in op.attributes:
                lats[op.sym_name.data] = int(op.attributes["skyegg.latency"].value.data)
    return lats, elapsed



def _cpp_to_hector_c(code: str) -> str:
    """Convert emitc C++ output (cmath/cstdint/std::tuple) to pure C for hector."""
    code = code.replace("#include \"cmath\"", "#include <math.h>")
    code = code.replace("#include \"cstdint\"\n", "")
    code = code.replace("#include \"cstdint\"", "")
    code = code.replace("#include \"tuple\"\n", "")
    code = code.replace("#include \"tuple\"", "")
    code = re.sub(r"\bbool\b", "_Bool", code)
    code = re.sub(r"\bint16_t\b", "short", code)
    code = re.sub(r"\buint16_t\b", "unsigned short", code)
    code = re.sub(r"\bint32_t\b", "int", code)
    code = re.sub(r"\buint32_t\b", "unsigned int", code)
    code = re.sub(r"\bint64_t\b", "long long", code)
    code = re.sub(r"\buint64_t\b", "unsigned long long", code)
    def _rewrite_fn(m: re.Match) -> str:
        types = [t.strip() for t in m.group(1).split(",")]
        fname = m.group(2)
        params = m.group(3).strip()
        body = m.group(4)
        out_params = ", ".join(f"{t} out{i}[2]" for i, t in enumerate(types))
        all_params = f"{params}, {out_params}" if params else out_params
        def _rewrite_ret(rm: re.Match) -> str:
            vals = [v.strip() for v in rm.group(1).split(",")]
            assigns = "\n".join(f"  *out{i} = {v};" for i, v in enumerate(vals))
            return assigns + "\n  return;"
        body = re.sub(r"return\s+std::make_tuple\(([^)]*)\);", _rewrite_ret, body)
        return f"void {fname}({all_params}) {{{body}}}"
    code = re.sub(
        r"std::tuple<([^>]+)>\s+(comp_\d+)\(([^)]*)\)\s*\{([^}]*)\}",
        _rewrite_fn,
        code,
        flags=re.S,
    )
    return code



def _run_hector(mlir_path: Path, freq: int, funcs: List[str], work_dir: Path) -> Tuple[Dict[str, Optional[int]], float]:
    sys.path.insert(0, str(EVAL_DIR))
    from infra.emitc import emitc

    if not HECTOR_BIN.exists():
        return {fn: None for fn in funcs}, 0.0

    _, module = _run_frontend(mlir_path)
    c_path = work_dir / f"{mlir_path.stem}.c"
    mlir_opt = shutil.which("mlir-opt")
    mlir_translate = shutil.which("mlir-translate")
    if not mlir_opt or not mlir_translate:
        raise RuntimeError("Required tools 'mlir-opt' and 'mlir-translate' not found in PATH")
    emitc(module, c_path, mlir_opt, mlir_translate)
    c_path.write_text(_cpp_to_hector_c(c_path.read_text()))
    c_path.write_text(_cpp_to_hector_c(c_path.read_text()))

    env = os.environ.copy()
    pixi_lib = str(REPO_ROOT / ".pixi" / "envs" / "default" / "lib")
    env["LD_LIBRARY_PATH"] = pixi_lib + (":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")

    period = f"{1000.0 / float(freq):.4g}"
    def _run_fn(fn: str) -> Tuple[str, Optional[int]]:
        proc = subprocess.run(
            [str(HECTOR_BIN), str(c_path), "-f", fn, "--clock", period],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            env=env,
        )
        m = re.search(rf"{re.escape(fn)}\s+cycle\s+is\s+(\d+)", proc.stdout)
        return fn, (int(m.group(1)) if m else None)

    lats: Dict[str, Optional[int]] = {}
    t0 = time.perf_counter()
    if len(funcs) <= 1:
        for fn in funcs:
            k, v = _run_fn(fn)
            lats[k] = v
    else:
        with ThreadPoolExecutor(max_workers=len(funcs)) as ex:
            for k, v in ex.map(_run_fn, funcs):
                lats[k] = v
    return lats, time.perf_counter() - t0


def run_one(args_tuple: Tuple[str, int, bool]) -> Dict[str, Any]:
    case, freq, force = args_tuple
    work = OUT_ROOT / f"f{freq}" / case
    work.mkdir(parents=True, exist_ok=True)
    res_file = work / "metrics.json"
    if not force and res_file.exists():
        return json.loads(res_file.read_text())

    mlir_path = CASE_DIR / f"{case}.mlir"
    full_lats, full_t = _run_skyegg(mlir_path, freq, conservative=False)
    cons_lats, cons_t = _run_skyegg(mlir_path, freq, conservative=True)
    funcs = sorted(full_lats.keys())

    hec_lats, hec_t = _run_hector(mlir_path, freq, funcs, work)

    full_sum = sum(full_lats.values())
    cons_sum = sum(cons_lats.values())
    hec_vals = [v for v in hec_lats.values() if v is not None]
    hec_sum = sum(hec_vals) if (len(hec_vals) == len(funcs) and funcs) else None

    rec = {
        "frequency_mhz": freq,
        "benchmark": case,
        "skyegg_cycles": full_sum,
        "conservative_cycles": cons_sum,
        "hector_cycles": hec_sum,
        "speedup_vs_conservative": round((cons_sum + 1) / (full_sum + 1), 4),
        "speedup_vs_hector": round((hec_sum + 1) / (full_sum + 1), 4) if hec_sum is not None else None,
        "skyegg_runtime_s": round(full_t, 4),
        "conservative_runtime_s": round(cons_t, 4),
        "hector_runtime_s": round(hec_t, 4),
        "per_func_skyegg": full_lats,
        "per_func_conservative": cons_lats,
        "per_func_hector": hec_lats,
    }
    res_file.write_text(json.dumps(rec, indent=2))
    return rec


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8))
    ap.add_argument("--freqs", default="100,400")
    ap.add_argument("--cases", default="")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    freqs = [int(x) for x in args.freqs.split(",") if x.strip()]
    cases = [x.strip() for x in args.cases.split(",") if x.strip()] if args.cases else ABLATION_CASES
    tasks = [(c, f, args.force) for f in freqs for c in cases]
    print(f"Running {len(tasks)} ablation tasks ({len(cases)} cases x {freqs} MHz) with -j {args.jobs}")

    rows: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=args.jobs) as ex:
        futs = {ex.submit(run_one, t): t for t in tasks}
        for fut in tqdm(as_completed(futs), total=len(futs), desc="eval-ablation"):
            rows.append(fut.result())

    print("Done.")

if __name__ == "__main__":
    main()
