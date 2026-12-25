#!/usr/bin/env python3
"""Altera Quartus (Agilex 7) profiling script."""

from __future__ import annotations

import argparse
import csv
import json
import os
import random
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

# Fixed AE configuration
SCRIPT_DIR = Path(__file__).resolve().parent
EXTRACT_TCL = SCRIPT_DIR / "tcl" / "extract_timing.tcl"
FP_CONFIGS = SCRIPT_DIR / "fp_configs.json"
OUT_DIR = SCRIPT_DIR / "out"
WORK_DIR = OUT_DIR / "_work"
FAMILY = "Agilex 7"
DEVICE = "AGFB027R24C2E1V"
FP_CORES_DIR = SCRIPT_DIR / "fp_cores"


def _require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        raise RuntimeError(f"Required environment variable {name!r} is not set")
    return val
STEP_TIMEOUT_S = 3600

FP_UNARY_OPS = {"exponential", "logarithm", "reciprocal", "rec_square_root", "square_root"}
FP_TERNARY_OPS = {"multiply_add"}

DSP_CONFIGS = [
    ("m18x18_full", False, "0"),
    ("m18x18_full", False, "1"),
    ("m18x18_full", False, "1_2"),
    ("m18x18_full", False, "1_2_3"),
    ("m18x18_full", True, "0"),
    ("m18x18_full", True, "1"),
    ("m18x18_full", True, "1_2_3"),
    ("m18x18_sumof2", False, "0"),
    ("m18x18_sumof2", False, "1"),
    ("m18x18_sumof2", False, "1_2"),
    ("m18x18_sumof2", False, "1_2_3"),
    ("m18x18_sumof2", True, "0"),
    ("m18x18_sumof2", True, "1"),
    ("m18x18_sumof2", True, "1_2_3"),
]

LUT_OPS = [
    ("xor", "16_16", True, "A ^ B"),
    ("and", "16_16", True, "A & B"),
    ("or", "16_16", True, "A | B"),
    ("mul", "16_16", True, "A * B"),
    ("sub", "16_16", True, "A - B"),
    ("dshl", "16_16", True, "A << B[3:0]"),
    ("neg", "16", False, "-A"),
    ("dshr", "16_16", True, "A >>> B[3:0]"),
    ("add", "16_16", True, "A + B"),
    ("rem", "16_16", True, "A % B"),
    ("div", "16_16", True, "A / B"),
    ("not", "16", False, "~A"),
    ("le", "16_16", True, "{{15{1'b0}}, (A <= B)}"),
    ("eq", "16_16", True, "{{15{1'b0}}, (A == B)}"),
    ("ge", "16_16", True, "{{15{1'b0}}, (A >= B)}"),
    ("lt", "16_16", True, "{{15{1'b0}}, (A < B)}"),
    ("gt", "16_16", True, "{{15{1'b0}}, (A > B)}"),
    ("neq", "16_16", True, "{{15{1'b0}}, (A != B)}"),
]


@dataclass
class ProfileTask:
    target: str
    case_id: str
    meta: Dict[str, object]
    top_module: str
    verilog: str
    sdc: str
    out_port: str
    in_ports: List[tuple[str, str]]
    virtual_ports: List[str]
    decimals: int = 2
    extra_sv_files: List[str] = field(default_factory=list)
    fp_cmd_args: Optional[List[str]] = None
    core_name: Optional[str] = None


def _qsf_text(top_module: str, sv_files: List[str], virtual_ports: List[str], has_clock: bool, has_areset: bool) -> str:
    lines = [
        f'set_global_assignment -name FAMILY "{FAMILY}"',
        f"set_global_assignment -name DEVICE {DEVICE}",
        f"set_global_assignment -name TOP_LEVEL_ENTITY {top_module}",
    ]
    for f in sv_files:
        ftype = "VHDL_FILE" if f.endswith((".vhdl", ".vhd")) else "SYSTEMVERILOG_FILE"
        lines.append(f"set_global_assignment -name {ftype} {f}")
    lines.append("set_global_assignment -name SDC_FILE profile.sdc")
    lines.append("set_global_assignment -name NUM_PARALLEL_PROCESSORS 8")
    lines.append("set_global_assignment -name SEED 1")
    if has_clock:
        lines.append("set_instance_assignment -name VIRTUAL_PIN ON -to clk")
    if has_areset:
        lines.append("set_instance_assignment -name VIRTUAL_PIN ON -to areset")
    for vp in virtual_ports:
        lines.append(f"set_instance_assignment -name VIRTUAL_PIN ON -to {{{vp}[*]}}")
    return "\n".join(lines) + "\n"


def _sdc_text(in_ports: List[str], out_port: str, freq_mhz: float, has_clock: bool) -> str:
    period = 1000.0 / freq_mhz
    in_expr = " ".join(f"{p}[*]" for p in in_ports)
    if has_clock:
        return (
            f"create_clock -name clk -period {period:.3f} [get_ports {{clk}}]\n"
            f"set_input_delay -clock clk 0.000 [get_ports {{{in_expr}}}]\n"
            f"set_output_delay -clock clk 0.000 [get_ports {{{out_port}[*]}}]\n"
        )
    return (
        f"create_clock -name vclk -period {period:.3f}\n"
        f"set_input_delay -clock vclk 0.000 [get_ports {{{in_expr}}}]\n"
        f"set_output_delay -clock vclk 0.000 [get_ports {{{out_port}[*]}}]\n"
    )


def build_fp_tasks() -> List[ProfileTask]:
    data = json.loads(FP_CONFIGS.read_text())
    tasks: List[ProfileTask] = []

    for cfg in data["altera_fp_configurations"]:
        base = cfg["base_config"]
        instr = cfg["instruction"]
        cmd = cfg["backend_command"]
        bw = int(cfg["bitwidth"])
        dsp_usage = cfg["dsp_usage"]
        hard_fp = 1 if cfg["hard_fp"] else 0
        is_unary = instr in FP_UNARY_OPS
        is_ternary = instr in FP_TERNARY_OPS
        exp_bits, man_bits = (8, 23) if bw == 32 else (11, 52) if bw == 64 else (5, 10)

        for pt in cfg["points"]:
            lat = int(pt["latency"])
            freq = int(pt["freq_mhz"])
            case_id = f"{base}_f{freq}MHz_lat{lat}"
            core_name = f"{case_id}_core"

            prebuilt_vhdl = FP_CORES_DIR / f"exp_f{freq}MHz_lat{lat}.vhdl" if instr == "exponential" else None
            if prebuilt_vhdl is not None and prebuilt_vhdl.exists():
                has_clk = lat > 0
                clk_port = "    input  logic clk,\n" if has_clk else ""
                clk_conn = ".clk(clk), " if has_clk else ""
                verilog = (
                    "module fp_profile_top (\n"
                    f"{clk_port}"
                    "    input  logic [31:0] a,\n"
                    "    output logic [31:0] result\n"
                    ");\n"
                    "    logic [33:0] _r34;\n"
                    f"    FP_EXP fp_ip ({clk_conn}.X({{2'b01, a}}), .R(_r34));\n"
                    "    assign result = _r34[31:0];\n"
                    "endmodule\n"
                )
                sdc_freq = float(freq) if freq > 0 else 50.0
                tasks.append(ProfileTask(
                    target="fp",
                    case_id=case_id,
                    meta={
                        "config_name": case_id,
                        "instruction": instr,
                        "bitwidth": bw,
                        "dsp_usage": dsp_usage,
                        "bram_usage": "default",
                        "latency": lat,
                        "freq_target_mhz": freq,
                    },
                    top_module="fp_profile_top",
                    verilog=verilog,
                    sdc=_sdc_text(["a"], "result", freq_mhz=sdc_freq, has_clock=has_clk),
                    out_port="result",
                    in_ports=[("A", "a")],
                    virtual_ports=["a", "result"],
                    decimals=2,
                    extra_sv_files=[str(prebuilt_vhdl)],
                    fp_cmd_args=None,
                    core_name=None,
                ))
                continue

            if is_unary:
                ports_decl = f"    input  logic [{bw - 1}:0] a,\n"
                ports_conn = ".a(a), .q(result)"
                in_ports = [("A", "a")]
                vports = ["a", "result"]
                sdc_in = ["a"]
            elif is_ternary:
                ports_decl = (
                    f"    input  logic [{bw - 1}:0] a,\n"
                    f"    input  logic [{bw - 1}:0] b,\n"
                    f"    input  logic [{bw - 1}:0] c,\n"
                )
                ports_conn = ".a(a), .b(b), .c(c), .q(result)"
                in_ports = [("A", "a"), ("B", "b"), ("C", "c")]
                vports = ["a", "b", "c", "result"]
                sdc_in = ["a", "b", "c"]
            else:
                ports_decl = (
                    f"    input  logic [{bw - 1}:0] a,\n"
                    f"    input  logic [{bw - 1}:0] b,\n"
                )
                ports_conn = ".a(a), .b(b), .q(result)"
                in_ports = [("A", "a"), ("B", "b")]
                vports = ["a", "b", "result"]
                sdc_in = ["a", "b"]

            verilog = (
                "module fp_profile_top (\n"
                "    input  logic clk,\n"
                "    input  logic areset,\n"
                f"{ports_decl}"
                f"    output logic [{bw - 1}:0] result\n"
                ");\n"
                f"    {core_name} fp_ip (\n"
                f"        .clk(clk), .areset(areset), {ports_conn}\n"
                "    );\n"
                "endmodule\n"
            )

            fp_cmd = [
                "/altera/ip/altera/dsp/altera_fp_functions/source/cmdPolyEval.sh",
                "/altera/quartus/dspba/backend/linux64",
                "-target", "Agilex7",
                "-frequency", str(freq),
                "-name", core_name,
                "-noChanValid",
                "-enableHardFP", str(hard_fp),
                "-printMachineReadable",
                "-preserveEntityName",
                "-lang", "SYSTEMVERILOG",
                "-correctRounding",
                cmd, str(exp_bits), str(man_bits),
            ]
            if cmd == "FPDiv":
                fp_cmd.append("0")

            tasks.append(ProfileTask(
                target="fp",
                case_id=case_id,
                meta={
                    "config_name": case_id,
                    "instruction": instr,
                    "bitwidth": bw,
                    "dsp_usage": dsp_usage,
                    "bram_usage": "default",
                    "latency": lat,
                    "freq_target_mhz": freq,
                },
                top_module="fp_profile_top",
                verilog=verilog,
                sdc=_sdc_text(sdc_in, "result", freq_mhz=float(freq), has_clock=True),
                out_port="result",
                in_ports=in_ports,
                virtual_ports=vports,
                decimals=2,
                extra_sv_files=[f"core/{core_name}.sv", "core/dspba_library_ver.sv"],
                fp_cmd_args=fp_cmd,
                core_name=core_name,
            ))

    return tasks


def build_dsp_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    for mode, has_preadder, tiers in DSP_CONFIGS:
        pre_tag = "preadder" if has_preadder else "nopreadder"
        tier_set = set() if tiers == "0" else set(tiers.split("_"))
        lat = len(tier_set)
        case_id = f"{mode}_{pre_tag}_lat{lat}"

        if not tier_set:
            inp_pipe, snd_pipe, out_clk, port_clk = "no_reg", "no_reg", "no_reg", "no_reg"
        else:
            inp_pipe = "0" if "3" in tier_set else "no_reg"
            snd_pipe = "0" if "2" in tier_set else "no_reg"
            port_clk = "0"
            out_clk = "0"

        bottom_active = (mode == "m18x18_full") or (mode == "m18x18_sumof2" and not has_preadder)
        bxw = 16 if bottom_active else 0

        params = [
            f'.operation_mode("{mode}")',
            '.clear_type("none")',
            '.ax_width(16)', '.ax_s_width(0)', '.signed_max("false")',
            '.ay_scan_in_width(16)', '.ay_s_width(0)', '.signed_may("false")',
        ]
        if has_preadder:
            params += ['.operand_source_may("preadder")', '.az_width(16)', '.preadder_subtract_a("false")']
        else:
            params += ['.operand_source_may("input")', '.az_width(0)']
        params += [f'.bx_width({bxw})', f'.by_width({bxw})']
        params += ['.result_a_width(32)', '.result_b_width(32)' if mode == "m18x18_full" else '.result_b_width(0)']
        params += [
            f'.input_pipeline_clken("{inp_pipe}")',
            f'.second_pipeline_clken("{snd_pipe}")',
            f'.output_clken("{out_clk}")',
            f'.ax_clken("{port_clk}")',
            f'.ay_scan_in_clken("{port_clk}")',
            f'.bx_clken("{port_clk}")',
            f'.by_clken("{port_clk}")',
            f'.az_clken("{port_clk}")' if has_preadder else '.az_clken("no_reg")',
            '.enable_clr0("false")', '.enable_clr1("false")',
        ]

        conn = [".clk(clk)", ".ena(3'b001)", ".clr(2'b00)"]
        if has_preadder:
            port_decls = "    input logic [15:0] A,\n    input logic [15:0] B,\n    input logic [15:0] D,\n"
            conn += [".ax(B)", ".ay(A)", ".az(D)", ".resulta(P)"]
            in_ports = [("A", "A"), ("B", "B"), ("D", "D")]
            vports = ["A", "B", "D", "P"]
            sdc_in = ["A", "B", "D"]
        elif mode == "m18x18_sumof2":
            port_decls = (
                "    input logic [15:0] A,\n    input logic [15:0] B,\n"
                "    input logic [15:0] C,\n    input logic [15:0] D,\n"
            )
            conn += [".ax(A)", ".ay(B)", ".bx(C)", ".by(D)", ".resulta(P)"]
            in_ports = [("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")]
            vports = ["A", "B", "C", "D", "P"]
            sdc_in = ["A", "B", "C", "D"]
        else:
            port_decls = "    input logic [15:0] A,\n    input logic [15:0] B,\n"
            conn += [".ax(A)", ".ay(B)", ".bx(16'd0)", ".by(16'd0)", ".resulta(P)"]
            in_ports = [("A", "A"), ("B", "B")]
            vports = ["A", "B", "P"]
            sdc_in = ["A", "B"]

        if mode == "m18x18_full" and has_preadder:
            conn += [".bx(16'd0)", ".by(16'd0)"]
        elif not bottom_active:
            conn += [".bx()", ".by()"]

        conn += [
            ".chainin()", ".negate()", ".accumulate()", ".loadconst()",
            ".coefsela()", ".coefselb()", ".scanin()", ".scanout()", ".chainout()",
            ".disable_scanin()", ".disable_chainout()",
            ".cx()", ".cy()", ".dx()", ".dy()", ".dfxlfsrena()", ".dfxmisrena()",
        ]

        verilog = (
            "module dsp_profile_top (\n"
            "    input logic clk,\n"
            f"{port_decls}"
            "    output logic [31:0] P\n"
            ");\n"
            "    tennm_mac #(\n        "
            + ",\n        ".join(params)
            + "\n    ) uut (\n        "
            + ",\n        ".join(conn)
            + "\n    );\n"
            "endmodule\n"
        )

        tasks.append(ProfileTask(
            target="dsp",
            case_id=case_id,
            meta={"config_name": case_id, "has_preadder": str(has_preadder), "tiers": tiers},
            top_module="dsp_profile_top",
            verilog=verilog,
            sdc=_sdc_text(sdc_in, "P", freq_mhz=500.0, has_clock=(lat > 0)),
            out_port="P",
            in_ports=in_ports,
            virtual_ports=vports,
            decimals=2,
        ))

    return tasks


def build_div_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    for lat in range(0, 21):
        case_id = f"div_latency_{lat}"
        has_clock = lat > 0
        clk_decl = "    input logic clk,\n" if has_clock else ""
        clk_conn = ".clock(clk), .clken(1'b1), .aclr(1'b0)" if has_clock else ""
        verilog = (
            "module div_profile_top (\n"
            f"{clk_decl}"
            "    input  logic [15:0] A,\n"
            "    input  logic [15:0] B,\n"
            "    output logic [15:0] P\n"
            ");\n"
            "    wire [15:0] remain_unused;\n"
            "    lpm_divide #(\n"
            "        .LPM_WIDTHN(16),\n"
            "        .LPM_WIDTHD(16),\n"
            f"        .LPM_PIPELINE({lat}),\n"
            '        .LPM_NREPRESENTATION("SIGNED"),\n'
            '        .LPM_DREPRESENTATION("SIGNED"),\n'
            "        .MAXIMIZE_SPEED(5)\n"
            "    ) uut (\n"
            "        .numer(A),\n"
            "        .denom(B),\n"
            "        .quotient(P),\n"
            "        .remain(remain_unused)"
            + (f",\n        {clk_conn}\n" if clk_conn else "\n")
            + "    );\n"
            "endmodule\n"
        )
        tasks.append(ProfileTask(
            target="div",
            case_id=case_id,
            meta={"config_name": case_id, "latency": lat},
            top_module="div_profile_top",
            verilog=verilog,
            sdc=_sdc_text(["A", "B"], "P", freq_mhz=500.0, has_clock=has_clock),
            out_port="P",
            in_ports=[("A", "A"), ("B", "B")],
            virtual_ports=["A", "B", "P"],
            decimals=3,
        ))
    return tasks


def build_lut_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    for op, widths, is_binary, expr in LUT_OPS:
        if is_binary:
            verilog = (
                "module lut_profile_top (\n"
                "    input  logic signed [15:0] A,\n"
                "    input  logic signed [15:0] B,\n"
                "    output logic signed [15:0] P\n"
                ");\n"
                f"    assign P = {expr};\n"
                "endmodule\n"
            )
            in_ports = [("A", "A"), ("B", "B")]
            vports = ["A", "B", "P"]
            sdc_in = ["A", "B"]
        else:
            verilog = (
                "module lut_profile_top (\n"
                "    input  logic signed [15:0] A,\n"
                "    output logic signed [15:0] P\n"
                ");\n"
                f"    assign P = {expr};\n"
                "endmodule\n"
            )
            in_ports = [("A", "A")]
            vports = ["A", "P"]
            sdc_in = ["A"]

        tasks.append(ProfileTask(
            target="lut",
            case_id=f"lut_{op}",
            meta={"operation": op, "widths": widths, "is_binary": is_binary},
            top_module="lut_profile_top",
            verilog=verilog,
            sdc=_sdc_text(sdc_in, "P", freq_mhz=100.0, has_clock=False),
            out_port="P",
            in_ports=in_ports,
            virtual_ports=vports,
            decimals=3,
        ))
    return tasks


def parse_kv_file(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for line in path.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def _run_cmd(cmd: List[str], cwd: Path, log_fp, timeout_s: int = STEP_TIMEOUT_S) -> int:
    proc = subprocess.run(cmd, cwd=str(cwd), stdout=log_fp, stderr=subprocess.STDOUT, timeout=timeout_s)
    return proc.returncode


def run_single_task(task: ProfileTask) -> tuple[ProfileTask, bool, Optional[Dict[str, str]], float, str]:
    t0 = time.perf_counter()
    case_dir = WORK_DIR / task.target / task.case_id
    metrics_file = case_dir / "metrics.kv"
    done_marker = case_dir / ".done"

    if done_marker.exists() and metrics_file.exists():
        return task, True, parse_kv_file(metrics_file), 0.0, "skipped"

    case_dir.mkdir(parents=True, exist_ok=True)
    for d in ("qdb", "dni", "db", "incremental_db", "output_files", "tmp-clearbox", "core"):
        shutil.rmtree(case_dir / d, ignore_errors=True)
    metrics_file.unlink(missing_ok=True)

    (case_dir / "top.sv").write_text(task.verilog)
    (case_dir / "profile.sdc").write_text(task.sdc)
    (case_dir / f"{task.case_id}.qpf").write_text(f'PROJECT_REVISION = "{task.case_id}"\n')
    sv_files = ["top.sv"] + task.extra_sv_files
    (case_dir / f"{task.case_id}.qsf").write_text(
        _qsf_text(task.top_module, sv_files, task.virtual_ports, has_clock=("input  logic clk" in task.verilog or "input logic clk" in task.verilog), has_areset=("input  logic areset" in task.verilog or "input logic areset" in task.verilog))
    )

    log_path = case_dir / "quartus.log"
    in_ports_csv = ",".join(f"{lbl}:{pname}" for lbl, pname in task.in_ports)

    try:
        with log_path.open("w") as log_fp:
            if task.fp_cmd_args is not None:
                core_dir = case_dir / "core"
                core_dir.mkdir(parents=True, exist_ok=True)
                rc = _run_cmd(
                    [_require_env("AHLS_SH"), "cp", "-f", "/altera/quartus/dspba/backend/Libraries/sv/base/dspba_library_ver.sv", str(core_dir)],
                    cwd=case_dir, log_fp=log_fp, timeout_s=60,
                )
                if rc != 0:
                    return task, False, None, time.perf_counter() - t0, f"copy_lib_rc={rc}"

                gen_ok = False
                for _ in range(10):
                    rc = _run_cmd([_require_env("AHLS_SH")] + task.fp_cmd_args, cwd=core_dir, log_fp=log_fp, timeout_s=180)
                    if rc == 0 and (core_dir / f"{task.core_name}.sv").exists():
                        gen_ok = True
                        break
                    time.sleep(random.uniform(0.2, 3.0))
                if not gen_ok:
                    return task, False, None, time.perf_counter() - t0, "cmdPolyEval_failed"

            for step_name, cmd in (
                ("syn", [_require_env("AHLS_SH"), "quartus_syn", task.case_id, "-c", task.case_id]),
                ("fit", [_require_env("AHLS_SH"), "quartus_fit", task.case_id, "-c", task.case_id]),
                ("sta", [
                    _require_env("AHLS_SH"), "quartus_sta", "-t", str(EXTRACT_TCL),
                    task.case_id, str(metrics_file), task.out_port, in_ports_csv, str(task.decimals),
                ]),
            ):
                rc = _run_cmd(cmd, cwd=case_dir, log_fp=log_fp)
                if rc != 0:
                    return task, False, None, time.perf_counter() - t0, f"{step_name}_rc={rc}"

        ok = metrics_file.exists()
        err_msg = "" if ok else "missing_metrics"
    except subprocess.TimeoutExpired:
        ok = False
        err_msg = f"timeout({STEP_TIMEOUT_S}s)"

    dt = time.perf_counter() - t0
    if ok:
        done_marker.write_text("ok\n")
        metrics = parse_kv_file(metrics_file)
        for d in ("qdb", "dni", "db", "incremental_db", "output_files", "tmp-clearbox", "core"):
            shutil.rmtree(case_dir / d, ignore_errors=True)
        for p in list(case_dir.glob("*.rpt")) + list(case_dir.glob("*.pin")):
            p.unlink(missing_ok=True)
        return task, True, metrics, dt, "ok"

    return task, False, None, dt, err_msg


def write_target_csv(target: str, results: List[tuple[ProfileTask, Dict[str, str]]]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if target == "fp":
        out_path = OUT_DIR / "fp_timing.csv"
        fieldnames = [
            "config_name", "instruction", "bitwidth", "dsp_usage", "bram_usage", "latency",
            "freq_target_mhz",
            "output_timing_P_delay_ns", "min_cycle_timing_delay_ns",
            "input_timing_A_delay_ns", "input_timing_B_delay_ns", "input_timing_C_delay_ns",
            "direct_path_A_to_P_delay_ns", "direct_path_B_to_P_delay_ns", "direct_path_C_to_P_delay_ns",
        ]
        rows = [
            {
                "config_name": t.meta["config_name"],
                "instruction": t.meta["instruction"],
                "bitwidth": t.meta["bitwidth"],
                "dsp_usage": t.meta["dsp_usage"],
                "bram_usage": t.meta["bram_usage"],
                "latency": t.meta["latency"],
                "freq_target_mhz": t.meta["freq_target_mhz"],
                "output_timing_P_delay_ns": m.get("output_timing", ""),
                "min_cycle_timing_delay_ns": m.get("min_cycle_timing", ""),
                "input_timing_A_delay_ns": m.get("input_timing_A", ""),
                "input_timing_B_delay_ns": m.get("input_timing_B", ""),
                "input_timing_C_delay_ns": m.get("input_timing_C", ""),
                "direct_path_A_to_P_delay_ns": m.get("direct_path_A_to_P", ""),
                "direct_path_B_to_P_delay_ns": m.get("direct_path_B_to_P", ""),
                "direct_path_C_to_P_delay_ns": m.get("direct_path_C_to_P", ""),
            }
            for t, m in results
        ]
    elif target == "dsp":
        out_path = OUT_DIR / "dsp_timing.csv"
        fieldnames = [
            "config_name", "has_preadder", "tiers",
            "output_timing_delay_ns", "min_cycle_timing_delay_ns",
            "input_timing_A_delay_ns", "input_timing_B_delay_ns",
            "input_timing_C_delay_ns", "input_timing_D_delay_ns",
            "direct_path_A_to_P_delay_ns", "direct_path_B_to_P_delay_ns",
            "direct_path_C_to_P_delay_ns", "direct_path_D_to_P_delay_ns",
        ]
        rows = [
            {
                "config_name": t.meta["config_name"],
                "has_preadder": t.meta["has_preadder"],
                "tiers": t.meta["tiers"],
                "output_timing_delay_ns": m.get("output_timing", ""),
                "min_cycle_timing_delay_ns": m.get("min_cycle_timing", ""),
                "input_timing_A_delay_ns": m.get("input_timing_A", ""),
                "input_timing_B_delay_ns": m.get("input_timing_B", ""),
                "input_timing_C_delay_ns": m.get("input_timing_C", ""),
                "input_timing_D_delay_ns": m.get("input_timing_D", ""),
                "direct_path_A_to_P_delay_ns": m.get("direct_path_A_to_P", ""),
                "direct_path_B_to_P_delay_ns": m.get("direct_path_B_to_P", ""),
                "direct_path_C_to_P_delay_ns": m.get("direct_path_C_to_P", ""),
                "direct_path_D_to_P_delay_ns": m.get("direct_path_D_to_P", ""),
            }
            for t, m in results
        ]
    elif target == "div":
        out_path = OUT_DIR / "div_int.csv"
        fieldnames = [
            "config_name", "latency",
            "output_timing_delay_ns", "min_cycle_timing_delay_ns",
            "input_timing_A_delay_ns", "input_timing_B_delay_ns",
            "direct_path_A_to_P_delay_ns", "direct_path_B_to_P_delay_ns",
        ]
        rows = [
            {
                "config_name": t.meta["config_name"],
                "latency": t.meta["latency"],
                "output_timing_delay_ns": m.get("output_timing", ""),
                "min_cycle_timing_delay_ns": m.get("min_cycle_timing", ""),
                "input_timing_A_delay_ns": m.get("input_timing_A", ""),
                "input_timing_B_delay_ns": m.get("input_timing_B", ""),
                "direct_path_A_to_P_delay_ns": m.get("direct_path_A_to_P", ""),
                "direct_path_B_to_P_delay_ns": m.get("direct_path_B_to_P", ""),
            }
            for t, m in results
        ]
    else:
        out_path = OUT_DIR / "lut_timing.csv"
        fieldnames = ["operation", "widths", "A_to_P_max_delay_ns", "B_to_P_max_delay_ns"]
        rows = [
            {
                "operation": t.meta["operation"],
                "widths": t.meta["widths"],
                "A_to_P_max_delay_ns": m.get("direct_path_A_to_P", ""),
                "B_to_P_max_delay_ns": m.get("direct_path_B_to_P", "") if t.meta["is_binary"] else "",
            }
            for t, m in results
        ]

    with out_path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return out_path


def main() -> int:
    _require_env("AHLS_SH")
    parser = argparse.ArgumentParser(description="SkyEgg Altera Quartus (Agilex 7) profiling.")
    parser.add_argument("target", nargs="?", choices=["all", "fp", "dsp", "div", "lut"], default="all")
    parser.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8), help="Parallel workers (default: nproc // 8)")
    args = parser.parse_args()

    targets = ["fp", "dsp", "div", "lut"] if args.target == "all" else [args.target]
    builders = {"fp": build_fp_tasks, "dsp": build_dsp_tasks, "div": build_div_tasks, "lut": build_lut_tasks}

    overall_fail = 0
    for tgt in targets:
        tasks = builders[tgt]()
        order_idx = {t.case_id: i for i, t in enumerate(tasks)}
        print(f"[altera/{tgt}] {len(tasks)} cases ({args.jobs} workers, device={DEVICE})", flush=True)
        t_start = time.perf_counter()
        ok_results: List[tuple[ProfileTask, Dict[str, str]]] = []
        fails: List[str] = []

        with ThreadPoolExecutor(max_workers=args.jobs) as ex:
            futs = [ex.submit(run_single_task, t) for t in tasks]
            for i, fut in enumerate(as_completed(futs), 1):
                task, ok, metrics, dt, status = fut.result()
                if ok and metrics is not None:
                    ok_results.append((task, metrics))
                else:
                    fails.append(f"{task.case_id} ({status})")
                    print(f"  FAIL {task.case_id}: {status} ({dt:.1f}s)", flush=True)
                if i % 10 == 0 or i == len(tasks):
                    print(
                        f"  [{tgt}] {i}/{len(tasks)} (ok={len(ok_results)}, fail={len(fails)}) "
                        f"[{time.perf_counter() - t_start:.1f}s]",
                        flush=True,
                    )

        ok_results.sort(key=lambda x: order_idx[x[0].case_id])
        csv_path = write_target_csv(tgt, ok_results)
        print(f"[altera/{tgt}] Wrote {len(ok_results)} rows -> {csv_path}", flush=True)
        overall_fail += len(fails)

    return 1 if overall_fail else 0


if __name__ == "__main__":
    sys.exit(main())
