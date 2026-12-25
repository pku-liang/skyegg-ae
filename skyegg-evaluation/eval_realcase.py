#!/usr/bin/env python3
"""
Real-case AE evaluation across 100/200/400 MHz.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from tqdm import tqdm
from typing import Any, Dict, List

EVAL_DIR = Path(__file__).resolve().parent
REPO_ROOT = EVAL_DIR.parent
CASE_DIR = EVAL_DIR / "case" / "real"
OUT_DIR = EVAL_DIR / "out" / "realcase"

sys.path.insert(0, str(REPO_ROOT / "skyegg-core"))
sys.path.insert(0, str(EVAL_DIR))

from xdsl.context import Context
from xdsl.dialects import affine, arith, builtin, dlti, func, llvm, math as xdsl_math, memref, scf
from xdsl.parser import Parser

from passes.eliminate_ext_trunc import EliminateExtTruncPass
from passes.eliminate_mem import EliminateMemrefPass
from passes.extract import ExtractPass
from passes.hwgen import run_hwgen
from passes.optimize_func import OptimizeFuncPass

from infra.ahls import generate_ahls_workspaces
from infra.emitc import emitc
from infra.parsers import (
    parse_ahls_quartus_js,
    parse_ahls_report_js,
    parse_quartus_sta_timing,
    parse_quartus_syn_util,
    parse_verilog_latency,
    parse_vitis_csynth_xml,
    parse_vivado_timing,
    parse_vivado_util,
)
from infra.vitis import generate_vitis_workspaces

FREQS_MHZ = [100, 200, 400]
FLOWS = ["skyegg_xilinx", "skyegg_xilinx_asap", "skyegg_altera", "skyegg_altera_asap", "vitis", "altera_hls"]
SCHEDULER = "ILPSAT"
# Prefer choosing DSP over LUT multipliers when latency is on par, reducing
# LUT usage on resource-constrained FPGAs. Automated resource-aware selection
# is left as future work (see Equation 7 in the paper).
PREFER_DSP_CASES = {"durbin-hls", "linear_interpolation", "gemm-hls", "bicg-hls"}

def _require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise RuntimeError(f"Required tool {name!r} not found in PATH")
    return path


def _require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        raise RuntimeError(f"Required environment variable {name!r} is not set")
    return val


FLOW_REQUIRED_ENVS = {
    "skyegg_xilinx": ("VIVADO_BIN",),
    "skyegg_xilinx_asap": ("VIVADO_BIN",),
    "skyegg_altera": ("AHLS_SH",),
    "skyegg_altera_asap": ("AHLS_SH",),
    "vitis": ("VITIS_BIN",),
    "altera_hls": ("AHLS_SH",),
}


def _make_ctx() -> Context:
    ctx = Context()
    for d in (builtin.Builtin, func.Func, arith.Arith, xdsl_math.Math, memref.MemRef, scf.Scf, affine.Affine, dlti.DLTI, llvm.LLVM):
        ctx.load_dialect(d)
    return ctx


def run_frontend(mlir_path: Path) -> tuple[Context, builtin.ModuleOp]:
    ctx = _make_ctx()
    module = Parser(ctx, mlir_path.read_text()).parse_module()
    for p in (ExtractPass(), EliminateMemrefPass(), EliminateExtTruncPass()):
        p.apply(ctx, module)
    return ctx, module


def _func_names(module: builtin.ModuleOp) -> List[str]:
    return [op.sym_name.data for op in module.ops if isinstance(op, func.FuncOp)]


def _run_cmd(cmd: List[str], cwd: Path, log_path: Path, timeout_s: int = 3600) -> int:
    with log_path.open("w") as lf:
        proc = subprocess.run(cmd, cwd=str(cwd), stdout=lf, stderr=subprocess.STDOUT, timeout=timeout_s)
    return proc.returncode


def run_skyegg_flow(
    case: str, freq: int, platform: str, mlir_path: Path, scheduler: str = SCHEDULER
) -> List[Dict[str, Any]]:
    flow = f"skyegg_{platform}" if scheduler == "ILPSAT" else f"skyegg_{platform}_asap"
    work = OUT_DIR / flow / f"f{freq}" / case
    done = work / ".done"
    res_file = work / "metrics.json"
    if done.exists() and res_file.exists():
        return json.loads(res_file.read_text())

    work.mkdir(parents=True, exist_ok=True)
    ctx, module = run_frontend(mlir_path)
    OptimizeFuncPass(
        target_frequency=float(freq),
        scheduler_type=scheduler,
        platform=platform,
        top_k=None if scheduler == "ILPSAT" else 3,
        prefer_dsp=(platform == "xilinx" and case in PREFER_DSP_CASES),
    ).apply(ctx, module)
    hw_dir = work / "hwgen"
    shutil.rmtree(hw_dir, ignore_errors=True)
    run_hwgen(platform, ctx, module, str(hw_dir), float(freq))

    rows: List[Dict[str, Any]] = []
    for fname in _func_names(module):
        runme = hw_dir / f"runme_{fname}.tcl"
        log = hw_dir / f"{fname}_eda.log"
        if platform == "xilinx":
            rc = _run_cmd([_require_env("VIVADO_BIN"), "-mode", "batch", "-nojournal", "-source", str(runme)], hw_dir, log)
            util = parse_vivado_util(hw_dir / f"vivado_resource_report_{fname}.rpt")
            timing = parse_vivado_timing(hw_dir / f"vivado_timing_report_{fname}.rpt", freq)
            shutil.rmtree(hw_dir / fname, ignore_errors=True)
        else:
            rc = _run_cmd([_require_env("AHLS_SH"), "quartus_sh", "-t", str(runme)], hw_dir, log, timeout_s=7200)
            proj = hw_dir / fname
            util = parse_quartus_syn_util(proj, fname)
            timing = parse_quartus_sta_timing(proj, fname, freq)
            for d in ("qdb", "dni", "db", "incremental_db", "output_files", "tmp-clearbox"):
                shutil.rmtree(proj / d, ignore_errors=True)

        rows.append({
            "case": case, "freq_mhz": freq, "flow": flow, "func": fname,
            "latency": parse_verilog_latency(hw_dir / f"{fname}.v"),
            **util, **timing, "status": "ok" if rc == 0 else f"rc={rc}",
        })

    res_file.write_text(json.dumps(rows, indent=2))
    if all(r["status"] == "ok" for r in rows):
        done.write_text("ok\n")
    return rows


def run_vitis_flow(case: str, freq: int, mlir_path: Path) -> List[Dict[str, Any]]:
    work = OUT_DIR / "vitis" / f"f{freq}" / case
    done = work / ".done"
    res_file = work / "metrics.json"
    if done.exists() and res_file.exists():
        return json.loads(res_file.read_text())

    work.mkdir(parents=True, exist_ok=True)
    _, module = run_frontend(mlir_path)
    cpp_path = work / f"{case}.cpp"
    emitc(module, cpp_path, _require_tool("mlir-opt"), _require_tool("mlir-translate"))
    hls_dir = work / "hls"
    cfgs = generate_vitis_workspaces(module, hls_dir, cpp_path, float(freq))

    rows: List[Dict[str, Any]] = []
    for cfg in cfgs:
        fname = cfg.parent.name
        rc_hls = _run_cmd(
            [_require_env("VITIS_BIN"), "-c", "--mode", "hls", "--config", str(cfg), "--work_dir", fname],
            hls_dir, hls_dir / f"{fname}_hls.log", timeout_s=1800,
        )
        csynth_xml = hls_dir / fname / "hls" / "syn" / "report" / "csynth.xml"
        csynth = parse_vitis_csynth_xml(csynth_xml)
        ok = (rc_hls == 0 and csynth["latency"] is not None)
        rows.append({
            "case": case, "freq_mhz": freq, "flow": "vitis", "func": fname,
            **csynth,
            "status": "ok" if ok else f"hls={rc_hls}",
        })

    res_file.write_text(json.dumps(rows, indent=2))
    if all(r["status"] == "ok" for r in rows):
        done.write_text("ok\n")
    return rows


def run_ahls_flow(case: str, freq: int, mlir_path: Path) -> List[Dict[str, Any]]:
    work = OUT_DIR / "altera_hls" / f"f{freq}" / case
    done = work / ".done"
    res_file = work / "metrics.json"
    if done.exists() and res_file.exists():
        return json.loads(res_file.read_text())

    work.mkdir(parents=True, exist_ok=True)
    _, module = run_frontend(mlir_path)
    cpp_path = work / f"{case}.cpp"
    emitc(module, cpp_path, _require_tool("mlir-opt"), _require_tool("mlir-translate"))
    hls_dir = work / "hls"
    projs = generate_ahls_workspaces(module, hls_dir, cpp_path, float(freq))

    rows: List[Dict[str, Any]] = []
    for proj in projs:
        fname = proj.name
        bdir = proj / f"build_{freq}MHz"
        shutil.rmtree(bdir, ignore_errors=True)
        bdir.mkdir(parents=True)

        rc_cfg = _run_cmd([_require_env("AHLS_SH"), "cmake", ".."], bdir, proj / "cmake.log", timeout_s=600)
        rc_rpt = _run_cmd([_require_env("AHLS_SH"), "cmake", "--build", ".", "--target", "report"], bdir, proj / "report.log", timeout_s=3600) if rc_cfg == 0 else -1
        rc_fpga = _run_cmd([_require_env("AHLS_SH"), "cmake", "--build", ".", "--target", "fpga"], bdir, proj / "fpga.log", timeout_s=10800) if rc_rpt == 0 else -1

        rjs = next(bdir.rglob("report_data.js"), None)
        qjs = next(bdir.glob("*.fpga.prj/reports/resources/quartus_data.js"), None) or next(bdir.rglob("quartus_data.js"), None)
        rpt_info = parse_ahls_report_js(rjs) if rjs else {"latency": None}
        fit_info = parse_ahls_quartus_js(qjs, freq) if qjs else {
            "lut": None, "ff": None, "dsp": None, "bram": None,
            "wns_ns": None, "fmax_mhz": None, "timing_met": None,
        }

        ok = (rc_cfg == 0 and rc_rpt == 0 and rc_fpga == 0)
        rows.append({
            "case": case, "freq_mhz": freq, "flow": "altera_hls", "func": fname,
            **rpt_info, **fit_info,
            "status": "ok" if ok else f"cfg={rc_cfg},rpt={rc_rpt},fpga={rc_fpga}",
        })

    res_file.write_text(json.dumps(rows, indent=2))
    if all(r["status"] == "ok" for r in rows):
        done.write_text("ok\n")
    return rows


def run_job(job: tuple[str, int, Path]) -> List[Dict[str, Any]]:
    flow, freq, mlir_path = job
    case = mlir_path.stem
    t0 = time.perf_counter()
    try:
        if flow == "skyegg_xilinx":
            rows = run_skyegg_flow(case, freq, "xilinx", mlir_path, scheduler="ILPSAT")
        elif flow == "skyegg_xilinx_asap":
            rows = run_skyegg_flow(case, freq, "xilinx", mlir_path, scheduler="ASAP")
        elif flow == "skyegg_altera":
            rows = run_skyegg_flow(case, freq, "altera", mlir_path, scheduler="ILPSAT")
        elif flow == "skyegg_altera_asap":
            rows = run_skyegg_flow(case, freq, "altera", mlir_path, scheduler="ASAP")
        elif flow == "vitis":
            rows = run_vitis_flow(case, freq, mlir_path)
        else:
            rows = run_ahls_flow(case, freq, mlir_path)
        st = "ok" if all(r["status"] == "ok" for r in rows) else "partial/fail"
        return rows
    except Exception as exc:
        tqdm.write(f"[{flow} f{freq} {case}] ERROR: {exc}")
        return [{
            "case": case, "freq_mhz": freq, "flow": flow, "func": "",
            "latency": None, "lut": None, "ff": None, "dsp": None, "bram": None,
            "wns_ns": None, "fmax_mhz": None, "timing_met": None, "status": f"error:{exc}",
        }]



def main() -> int:
    parser = argparse.ArgumentParser(description="SkyEgg real-case evaluation (100/200/400 MHz).")
    parser.add_argument("flow", nargs="?", choices=["all", *FLOWS], default="all")
    parser.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8), help="Parallel workers (default: nproc // 8)")
    args = parser.parse_args()

    flows = FLOWS if args.flow == "all" else [args.flow]
    for fl in flows:
        for env_name in FLOW_REQUIRED_ENVS[fl]:
            _require_env(env_name)
    cases = sorted(CASE_DIR.glob("*.mlir"))
    jobs = [(fl, fq, p) for fl in flows for fq in FREQS_MHZ for p in cases]
    print(f"Running {len(jobs)} jobs ({len(cases)} cases x {len(FREQS_MHZ)} freqs x {len(flows)} flows, -j {args.jobs})", flush=True)

    all_rows: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        futs = [ex.submit(run_job, j) for j in jobs]
        for fut in tqdm(as_completed(futs), total=len(futs), desc="eval-realcase"):
            all_rows.extend(fut.result())

    ok_n = sum(1 for r in all_rows if r.get("status") == "ok")
    if ok_n == len(all_rows):
        print(f"Done.", flush=True)
    else:
        print(f"ERROR: {len(all_rows) - ok_n}/{len(all_rows)} failed. Please re-run (maybe lower -j as vendor tools sometimes OOM)", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
