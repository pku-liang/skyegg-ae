#!/usr/bin/env python3
"""SkyEgg AE smoke test."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CORE_DIR = REPO_ROOT / "skyegg-core"

XILINX_PART = "xcku3p-ffvd900-1-i"
ALTERA_FAMILY = "Agilex 7"
ALTERA_DEVICE = "AGFB027R24C2E1V"

MINIMAL_MLIR = """\
#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (4)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<4xi16>, memref<4xi16>, memref<4xi16>) -> (), sym_name = "add_ab"}> ({
  ^bb0(%arg0: memref<4xi16>, %arg1: memref<4xi16>, %arg2: memref<4xi16>):
    "affine.for"() ({
    ^bb0(%arg3: index):
      %0 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<4xi16>, index) -> i16
      %1 = "affine.load"(%arg1, %arg3) {map = #map} : (memref<4xi16>, index) -> i16
      %2 = "arith.addi"(%0, %1) <{overflowFlags = #arith.overflow<none>}> : (i16, i16) -> i16
      %3 = "arith.addi"(%2, %0) <{overflowFlags = #arith.overflow<none>}> : (i16, i16) -> i16
      %4 = "arith.addi"(%3, %1) <{overflowFlags = #arith.overflow<none>}> : (i16, i16) -> i16
      "affine.store"(%4, %arg2, %arg3) {map = #map} : (i16, memref<4xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
"""

MINIMAL_VERILOG = """\
module smoke_add (
  input  wire        clk,
  input  wire [15:0] a,
  input  wire [15:0] b,
  output reg  [15:0] y
);
  always @(posedge clk) begin
    y <= a + b;
  end
endmodule
"""


def _require_env(name: str) -> str:
    val = os.environ.get(name, "").strip()
    if not val:
        raise RuntimeError(
            f"Required environment variable {name} is not set (configure it in pixi.toml [activation.env] or your shell)."
        )
    return val


def _run_cmd(
    cmd: list[str],
    *,
    label: str,
    cwd: Path | None = None,
    timeout: int = 180,
    check: bool = True,
) -> str:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd) if cwd else None,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError:
        raise RuntimeError(f"{label}: executable not found ({cmd[0]}).") from None
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"{label}: timed out after {timeout}s ({' '.join(cmd)}).") from None

    if check and proc.returncode != 0:
        tail = "\n".join(proc.stdout.splitlines()[-15:])
        raise RuntimeError(
            f"{label} failed (exit code {proc.returncode}): {' '.join(cmd)}\n{tail}"
        )
    if not proc.stdout.strip():
        raise RuntimeError(f"{label}: command produced no output ({' '.join(cmd)}).")
    return proc.stdout


def _first_nonempty_line(text: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if s:
            return s
    return "(no output)"


def check_skyegg_pipeline() -> None:
    print("[1/3] Running SkyEgg end-to-end on minimal `a + b` MLIR ...")
    sys.path.insert(0, str(CORE_DIR))
    try:
        from xdsl.context import Context
        from xdsl.dialects import affine, arith, builtin, dlti, func, llvm, math as xmath, memref, scf
        from xdsl.parser import Parser
        from passes.eliminate_ext_trunc import EliminateExtTruncPass
        from passes.eliminate_mem import EliminateMemrefPass
        from passes.extract import ExtractPass
        from passes.hwgen import HardwareGenPass
        from passes.optimize_func import OptimizeFuncPass
    except Exception as exc:
        raise RuntimeError(f"SkyEgg Python environment import failed: {exc}") from None

    ctx = Context()
    for d in (
        arith.Arith, affine.Affine, builtin.Builtin, func.Func,
        memref.MemRef, scf.Scf, xmath.Math, dlti.DLTI, llvm.LLVM,
    ):
        ctx.load_dialect(d)

    try:
        module = Parser(ctx, MINIMAL_MLIR).parse_module()
        for p in (
            ExtractPass(),
            EliminateMemrefPass(),
            EliminateExtTruncPass(),
        ):
            p.apply(ctx, module)

        OptimizeFuncPass(
            target_frequency=200.0,
            scheduler_type="ILPSAT",
            platform="xilinx",
            top_k=None,
        ).apply(ctx, module)
    except Exception as exc:
        raise RuntimeError(f"SkyEgg compiler pipeline failed on minimal MLIR: {exc}") from None

    comp_funcs = [
        op for op in module.ops
        if isinstance(op, func.FuncOp) and op.sym_name.data.startswith("comp_")
    ]
    if not comp_funcs or "skyegg.latency" not in comp_funcs[0].attributes:
        raise RuntimeError("SkyEgg OptimizeFuncPass did not produce a scheduled comp_* function.")
    lat = int(comp_funcs[0].attributes["skyegg.latency"].value.data)

    with tempfile.TemporaryDirectory(prefix="skyegg_smoke_") as tmp:
        hw_dir = Path(tmp) / "hwgen"
        try:
            HardwareGenPass(
                artifact_path=str(hw_dir),
                target_frequency=200.0,
                platform="xilinx",
            ).apply(ctx, module)
        except Exception as exc:
            raise RuntimeError(f"SkyEgg HardwareGenPass failed: {exc}") from None
        sv_files = list(hw_dir.rglob("*.sv")) + list(hw_dir.rglob("*.v"))
        if not sv_files:
            raise RuntimeError("SkyEgg HardwareGenPass did not generate any Verilog/SystemVerilog files.")
        print(f"      OK (latency={lat} cycles, generated {len(sv_files)} RTL file(s))")


def check_eda_tools() -> tuple[str, str, str]:
    print("[2/3] Checking EDA tools (--help & version) ...")
    vivado_bin = _require_env("VIVADO_BIN")
    vitis_bin = _require_env("VITIS_BIN")
    ahls_sh = _require_env("AHLS_SH")

    # Vivado
    _run_cmd([vivado_bin, "-help"], label="Vivado (-help)", check=False)
    vivado_ver = _first_nonempty_line(
        _run_cmd([vivado_bin, "-version"], label="Vivado (-version)")
    )
    print(f"      Vivado : {vivado_ver}")

    # Vitis (v++)
    _run_cmd([vitis_bin, "--help"], label="Vitis HLS v++ (--help)")
    vitis_ver = _first_nonempty_line(
        _run_cmd([vitis_bin, "--version"], label="Vitis HLS v++ (--version)")
    )
    print(f"      Vitis  : {vitis_ver}")

    # Quartus (via AHLS_SH)
    _run_cmd([ahls_sh, "quartus_sh", "--help"], label="Quartus quartus_sh (--help)", check=False)
    quartus_out = _run_cmd([ahls_sh, "quartus_sh", "--version"], label="Quartus quartus_sh (--version)")
    quartus_ver = " ".join(l.strip() for l in quartus_out.splitlines()[:2] if l.strip())
    print(f"      Quartus: {quartus_ver}")

    # Altera HLS (via AHLS_SH)
    _run_cmd([ahls_sh, "ahls", "--help"], label="Altera HLS ahls (--help)")
    ahls_ver = _first_nonempty_line(
        _run_cmd([ahls_sh, "ahls", "--version"], label="Altera HLS ahls (--version)")
    )
    print(f"      AHLS   : {ahls_ver}")

    # Verify Quartus / DSPBA paths under /altera inside the AHLS_SH environment
    for flag, path in (
        ("-x", "/altera/ip/altera/dsp/altera_fp_functions/source/cmdPolyEval.sh"),
        ("-d", "/altera/quartus/dspba/backend/linux64"),
        ("-f", "/altera/quartus/dspba/backend/Libraries/sv/base/dspba_library_ver.sv"),
    ):
        proc = subprocess.run([ahls_sh, "test", flag, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if proc.returncode != 0:
            raise RuntimeError(
                f"Quartus software is not properly installed at default location (/altera in apptainer), {path} file not found"
            )
    print("      Altera : /altera (cmdPolyEval.sh + dspba backend) OK")

    # MLIR (from Pixi PATH)
    mlir_opt = shutil.which("mlir-opt")
    if not mlir_opt:
        raise RuntimeError("MLIR tool `mlir-opt` not found in PATH (run via `pixi run smoke-test`).")
    print(f"      MLIR   : {_first_nonempty_line(_run_cmd([mlir_opt, '--version'], label='MLIR mlir-opt (--version)'))}")

    return vivado_bin, vitis_bin, ahls_sh


def check_device_licenses(vivado_bin: str, ahls_sh: str) -> None:
    print("[3/3] Checking FPGA device licenses ...")
    with tempfile.TemporaryDirectory(prefix="skyegg_lic_") as tmp:
        tmp_dir = Path(tmp)
        v_file = tmp_dir / "smoke_add.v"
        v_file.write_text(MINIMAL_VERILOG)

        # 1. Xilinx xcku3p-ffvd900-1-i license checkout via synth_design
        xil_tcl = tmp_dir / "check_xilinx.tcl"
        xil_tcl.write_text(
            f"read_verilog {v_file}\n"
            f"synth_design -top smoke_add -part {XILINX_PART}\n"
            f"exit\n"
        )
        _run_cmd(
            [vivado_bin, "-mode", "batch", "-nojournal", "-nolog", "-source", str(xil_tcl)],
            label=f"Xilinx device license checkout ({XILINX_PART})",
            cwd=tmp_dir,
        )
        print(f"      Xilinx ({XILINX_PART}): license checkout OK")

        # 2. Altera Agilex 7 (AGFB027R24C2E1V) license checkout via quartus_syn
        alt_dir = tmp_dir / "altera"
        alt_dir.mkdir()
        (alt_dir / "smoke_add.v").write_text(MINIMAL_VERILOG)
        alt_tcl = alt_dir / "check_altera.tcl"
        alt_tcl.write_text(
            f'project_new smoke_add -overwrite -family "{ALTERA_FAMILY}" -device {ALTERA_DEVICE}\n'
            f"set_global_assignment -name TOP_LEVEL_ENTITY smoke_add\n"
            f"set_global_assignment -name VERILOG_FILE smoke_add.v\n"
            f"project_close\n"
        )
        _run_cmd(
            [ahls_sh, "quartus_sh", "-t", str(alt_tcl)],
            label=f"Altera project setup ({ALTERA_FAMILY} / {ALTERA_DEVICE})",
            cwd=alt_dir,
        )
        _run_cmd(
            [ahls_sh, "quartus_syn", "--read_settings_files=on", "--write_settings_files=off", "smoke_add", "-c", "smoke_add"],
            label=f"Altera device license checkout ({ALTERA_FAMILY} / {ALTERA_DEVICE})",
            cwd=alt_dir,
        )
        print(f"      Altera ({ALTERA_FAMILY} / {ALTERA_DEVICE}): license checkout OK")


def main() -> int:
    try:
        check_skyegg_pipeline()
        vivado_bin, _vitis_bin, ahls_sh = check_eda_tools()
        check_device_licenses(vivado_bin, ahls_sh)
    except Exception as exc:
        print(f"\nSkyEgg smoke-test FAILED: {exc}", file=sys.stderr)
        return 1
    print("\nSkyEgg smoke-test check passed!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
