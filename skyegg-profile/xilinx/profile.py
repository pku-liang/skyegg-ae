#!/usr/bin/env python3
"""Xilinx Vivado profiling script."""

from __future__ import annotations

import argparse
import csv
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from itertools import chain, combinations
from pathlib import Path
from typing import Dict, List, Optional

# Fixed AE configuration
SCRIPT_DIR = Path(__file__).resolve().parent
EXTRACT_TCL = SCRIPT_DIR / "tcl" / "extract_timing.tcl"
FP_CONFIGS = SCRIPT_DIR / "fp_configs.json"
OUT_DIR = SCRIPT_DIR / "out"
WORK_DIR = OUT_DIR / "_work"
PART = "xcku3p-ffvd900-1-i"
def _require_env(name: str) -> str:
    val = os.environ.get(name)
    if not val:
        raise RuntimeError(f"Required environment variable {name!r} is not set")
    return val
CASE_TIMEOUT_S = 3600

FP_PRECISION = {
    32: ("Single", 8, 24),
}
FP_BINARY_OPS = {"Add_Subtract", "Multiply", "Divide"}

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
    verilog: str
    xdc: str
    tcl_body: str
    out_port: str
    in_ports: List[tuple[str, str]]
    top_module: str
    has_clock: bool


def _xdc_text(in_ports: List[str], out_port: str, period_ns: float = 2.0, has_clock: bool = True) -> str:
    lines: List[str] = []
    if has_clock:
        lines.append(f"create_clock -name clk -period {period_ns} [get_ports clk]")
        for p in in_ports:
            lines.append(f"set_input_delay -clock clk -min {period_ns} [get_ports {{{p}[*]}}]")
            lines.append(f"set_input_delay -clock clk -max {period_ns} [get_ports {{{p}[*]}}]")
        lines.append(f"set_output_delay -clock clk -min {period_ns} [get_ports {{{out_port}[*]}}]")
        lines.append(f"set_output_delay -clock clk -max {period_ns} [get_ports {{{out_port}[*]}}]")
    else:
        lines.append(f"create_clock -name vclk -period {period_ns}")
        for p in in_ports:
            lines.append(f"set_input_delay -clock vclk -max 0.0 [get_ports {{{p}[*]}}]")
        lines.append(f"set_output_delay -clock vclk -max 0.0 [get_ports {{{out_port}[*]}}]")
    return "\n".join(lines) + "\n"


def build_fp_tasks() -> List[ProfileTask]:
    data = json.loads(FP_CONFIGS.read_text())
    tasks: List[ProfileTask] = []
    global_id = 1

    for cfg in data["floating_point_ip_configurations"]:
        instr = cfg["instruction"]
        bw = int(cfg["bitwidth"])
        dsp_usage = cfg["dsp_usage"]
        bram_usage = cfg["bram_usage"]
        min_lat = int(cfg.get("min_latency", 0))
        max_lat = int(cfg["max_latency"])
        is_binary = instr in FP_BINARY_OPS
        prec_type, exp_w, frac_w = FP_PRECISION[bw]

        for lat in range(min_lat, max_lat + 1):
            cid_num = f"{global_id:04d}"
            global_id += 1
            config_name = f"{instr.lower()}_{bw}bit_{dsp_usage.lower()}_{bram_usage.lower()}_{cid_num}_lat{lat}"
            ip_name = f"fp_ip_{cid_num}_lat{lat}"
            has_clock = lat > 0

            clk_conn = "    .aclk(clk),\n" if has_clock else ""
            if is_binary:
                verilog = (
                    f"module fp(\n"
                    f"  input clk,\n"
                    f"  input [{bw - 1}:0] a,\n"
                    f"  input [{bw - 1}:0] b,\n"
                    f"  output [{bw - 1}:0] result\n"
                    f");\n"
                    f"  {ip_name} uut (\n"
                    f"{clk_conn}"
                    f"    .s_axis_a_tvalid(1'b1),\n"
                    f"    .s_axis_a_tdata(a),\n"
                    f"    .s_axis_b_tvalid(1'b1),\n"
                    f"    .s_axis_b_tdata(b),\n"
                    f"    .m_axis_result_tvalid(),\n"
                    f"    .m_axis_result_tdata(result)\n"
                    f"  );\n"
                    f"endmodule\n"
                )
                in_ports = [("A", "a"), ("B", "b")]
                xdc_in = ["a", "b"]
            else:
                verilog = (
                    f"module fp(\n"
                    f"  input clk,\n"
                    f"  input [{bw - 1}:0] a,\n"
                    f"  output [{bw - 1}:0] result\n"
                    f");\n"
                    f"  {ip_name} uut (\n"
                    f"{clk_conn}"
                    f"    .s_axis_a_tvalid(1'b1),\n"
                    f"    .s_axis_a_tdata(a),\n"
                    f"    .m_axis_result_tvalid(),\n"
                    f"    .m_axis_result_tdata(result)\n"
                    f"  );\n"
                    f"endmodule\n"
                )
                in_ports = [("A", "a")]
                xdc_in = ["a"]

            ip_props = [
                f"CONFIG.Operation_Type {instr}",
                f"CONFIG.A_Precision_Type {prec_type}",
                f"CONFIG.C_A_Exponent_Width {exp_w}",
                f"CONFIG.C_A_Fraction_Width {frac_w}",
                f"CONFIG.Result_Precision_Type {prec_type}",
                f"CONFIG.C_Result_Exponent_Width {exp_w}",
                f"CONFIG.C_Result_Fraction_Width {frac_w}",
            ]
            if instr == "Add_Subtract":
                ip_props.append("CONFIG.Add_Sub_Value {Add}")
            if dsp_usage != "default":
                ip_props.append(f"CONFIG.C_Mult_Usage {{{dsp_usage}}}")
            if bram_usage in ("Full_Usage", "No_Usage"):
                ip_props.append(f"CONFIG.C_BRAM_Usage {{{bram_usage}}}")
            ip_props.extend([
                f"CONFIG.C_Latency {{{lat}}}",
                "CONFIG.Maximum_Latency {false}",
                "CONFIG.C_Rate {1}",
                "CONFIG.Flow_Control {NonBlocking}",
                "CONFIG.Has_RESULT_TREADY {false}",
            ])

            props_str = " \\\n    ".join(ip_props)
            tcl_body = (
                f"create_ip -name floating_point -vendor xilinx.com -library ip -version 7.1 -module_name {ip_name}\n"
                f"set_property -dict [list \\\n    {props_str} \\\n] [get_ips {ip_name}]\n"
                f"generate_target all [get_ips {ip_name}]\n"
                f"create_ip_run [get_ips {ip_name}]\n"
                f"launch_run {ip_name}_synth_1\n"
                f"wait_on_run {ip_name}_synth_1\n"
            )

            tasks.append(ProfileTask(
                target="fp",
                case_id=config_name,
                meta={
                    "sort_key": cid_num,
                    "config_name": config_name,
                    "instruction": instr.lower(),
                    "bitwidth": bw,
                    "dsp_usage": dsp_usage.lower(),
                    "bram_usage": bram_usage.lower(),
                    "latency": lat,
                },
                verilog=verilog,
                xdc=_xdc_text(xdc_in, "result", period_ns=2.0, has_clock=True),
                tcl_body=tcl_body,
                out_port="result",
                in_ports=in_ports,
                top_module="fp",
                has_clock=has_clock,
            ))

    return tasks


def build_dsp_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    all_tiers = [1, 2, 3, 4, 5, 6]
    tier_subsets = list(chain.from_iterable(combinations(all_tiers, r) for r in range(len(all_tiers) + 1)))

    for has_preadder in (False, True):
        design_type = "preadder" if has_preadder else "no_preadder"
        instruction = "(A+D)*B+C" if has_preadder else "A*B+C"

        for tiers in tier_subsets:
            tiers_str = "_".join(str(t) for t in tiers) if tiers else "0"
            config_name = f"{design_type}_tier_{tiers_str}"
            has_clock = len(tiers) > 0
            clk_conn = "        .CLK(clk),\n" if has_clock else ""

            if has_preadder:
                verilog = (
                    "module dsp(\n"
                    "    input clk,\n"
                    "    input [17:0] A,\n"
                    "    input [17:0] B,\n"
                    "    input [47:0] C,\n"
                    "    input [17:0] D,\n"
                    "    output [47:0] P\n"
                    ");\n"
                    "    dsp_macro_0 uut(\n"
                    f"{clk_conn}"
                    "        .A(A), .B(B), .C(C), .D(D), .P(P)\n"
                    "    );\n"
                    "endmodule\n"
                )
            else:
                verilog = (
                    "module dsp(\n"
                    "    input clk,\n"
                    "    input [26:0] A,\n"
                    "    input [17:0] B,\n"
                    "    input [47:0] C,\n"
                    "    input [26:0] D,\n"
                    "    output [47:0] P\n"
                    ");\n"
                    "    dsp_macro_0 uut(\n"
                    f"{clk_conn}"
                    "        .A(A), .B(B), .C(C), .P(P)\n"
                    "    );\n"
                    "endmodule\n"
                )

            tier_props = ["CONFIG.pipeline_options {By_Tier}"]
            for t in all_tiers:
                tier_props.append(f"CONFIG.tier_{t} {{{'true' if t in tiers else 'false'}}}")

            tcl_body = (
                "create_ip -name dsp_macro -vendor xilinx.com -library ip -version 1.0 -module_name dsp_macro_0\n"
                f"set_property -dict [list CONFIG.instruction1 {{{instruction}}} {' '.join(tier_props)}] [get_ips dsp_macro_0]\n"
                "generate_target all [get_ips dsp_macro_0]\n"
                "create_ip_run [get_ips dsp_macro_0]\n"
                "launch_run dsp_macro_0_synth_1\n"
                "wait_on_run dsp_macro_0_synth_1\n"
            )

            tasks.append(ProfileTask(
                target="dsp",
                case_id=config_name,
                meta={"config_name": config_name, "has_preadder": str(has_preadder), "tiers": tiers_str},
                verilog=verilog,
                xdc=_xdc_text(["A", "B", "C", "D"], "P", period_ns=2.0, has_clock=True),
                tcl_body=tcl_body,
                out_port="P",
                in_ports=[("A", "A"), ("B", "B"), ("C", "C"), ("D", "D")],
                top_module="dsp",
                has_clock=has_clock,
            ))

    return tasks


def build_div_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    for lat in range(0, 21):
        config_name = f"div_latency_{lat}"
        has_clock = lat > 0
        clk_port = "    input clk,\n" if has_clock else ""
        clk_conn = "        .aclk(clk),\n" if has_clock else ""
        verilog = (
            "module div(\n"
            f"{clk_port}"
            "    input [15:0] A,\n"
            "    input [15:0] B,\n"
            "    output [15:0] P\n"
            ");\n"
            "    wire [31:0] P_ext;\n"
            "    div_gen_0 uut (\n"
            f"{clk_conn}"
            "        .s_axis_divisor_tvalid(1'b1),\n"
            "        .s_axis_divisor_tdata(A),\n"
            "        .s_axis_dividend_tvalid(1'b1),\n"
            "        .s_axis_dividend_tdata(B),\n"
            "        .m_axis_dout_tvalid(),\n"
            "        .m_axis_dout_tdata(P_ext)\n"
            "    );\n"
            "    assign P = P_ext[31:16];\n"
            "endmodule\n"
        )
        tcl_body = (
            "create_ip -name div_gen -vendor xilinx.com -library ip -version 5.1 -module_name div_gen_0\n"
            "set_property -dict [list \\\n"
            "    CONFIG.fractional_width {16} \\\n"
            f"    CONFIG.latency {{{lat}}} \\\n"
            "    CONFIG.latency_configuration {Manual} \\\n"
            "    CONFIG.remainder_type {Remainder} \\\n"
            "] [get_ips div_gen_0]\n"
            "generate_target all [get_ips div_gen_0]\n"
            "create_ip_run [get_ips div_gen_0]\n"
            "launch_run div_gen_0_synth_1\n"
            "wait_on_run div_gen_0_synth_1\n"
        )
        tasks.append(ProfileTask(
            target="div",
            case_id=config_name,
            meta={"config_name": config_name, "latency": lat},
            verilog=verilog,
            xdc=_xdc_text(["A", "B"], "P", period_ns=2.0, has_clock=has_clock),
            tcl_body=tcl_body,
            out_port="P",
            in_ports=[("A", "A"), ("B", "B")],
            top_module="div",
            has_clock=has_clock,
        ))
    return tasks


def build_lut_tasks() -> List[ProfileTask]:
    tasks: List[ProfileTask] = []
    for op, widths, is_binary, expr in LUT_OPS:
        if is_binary:
            verilog = (
                "module lut_op(\n"
                "    input signed [15:0] A,\n"
                "    input signed [15:0] B,\n"
                "    output signed [15:0] P\n"
                ");\n"
                f"    assign P = {expr};\n"
                "endmodule\n"
            )
            in_ports = [("A", "A"), ("B", "B")]
            xdc_in = ["A", "B"]
        else:
            verilog = (
                "module lut_op(\n"
                "    input signed [15:0] A,\n"
                "    output signed [15:0] P\n"
                ");\n"
                f"    assign P = {expr};\n"
                "endmodule\n"
            )
            in_ports = [("A", "A")]
            xdc_in = ["A"]

        tasks.append(ProfileTask(
            target="lut",
            case_id=f"lut_{op}",
            meta={"operation": op, "widths": widths, "is_binary": is_binary},
            verilog=verilog,
            xdc=_xdc_text(xdc_in, "P", period_ns=10.0, has_clock=False),
            tcl_body="",
            out_port="P",
            in_ports=in_ports,
            top_module="lut_op",
            has_clock=False,
        ))
    return tasks


def parse_kv_file(path: Path) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for line in path.read_text().splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def run_single_task(task: ProfileTask) -> tuple[ProfileTask, bool, Optional[Dict[str, str]], float, str]:
    t0 = time.perf_counter()
    case_dir = WORK_DIR / task.target / task.case_id
    metrics_file = case_dir / "metrics.kv"
    done_marker = case_dir / ".done"

    if done_marker.exists() and metrics_file.exists():
        return task, True, parse_kv_file(metrics_file), 0.0, "skipped"

    case_dir.mkdir(parents=True, exist_ok=True)
    proj_dir = case_dir / "proj"
    shutil.rmtree(proj_dir, ignore_errors=True)
    metrics_file.unlink(missing_ok=True)

    v_path = case_dir / "top.v"
    xdc_path = case_dir / "constraints.xdc"
    tcl_path = case_dir / "run.tcl"
    log_path = case_dir / "vivado.log"

    v_path.write_text(task.verilog)
    xdc_path.write_text(task.xdc)

    in_ports_tcl = " ".join(f"{{{lbl} {pname}}}" for lbl, pname in task.in_ports)
    has_clk_int = 1 if task.has_clock else 0

    tcl = (
        "set_param general.maxThreads 2\n"
        f"source {{{EXTRACT_TCL}}}\n"
        f"create_project {task.case_id} {{{proj_dir}}} -part {PART} -force\n"
        f"add_files -norecurse {{{v_path}}}\n"
        "update_compile_order -fileset sources_1\n"
        f"set_property top {task.top_module} [current_fileset]\n"
        f"{task.tcl_body}"
        f"add_files -fileset constrs_1 -norecurse {{{xdc_path}}}\n"
        "set_property -name {STEPS.SYNTH_DESIGN.ARGS.MORE OPTIONS} -value {-mode out_of_context} -objects [get_runs synth_1]\n"
        "launch_runs synth_1 -jobs 2\n"
        "wait_on_runs synth_1\n"
        "open_run synth_1\n"
        "set_param general.maxThreads 2\n"
        "\n"
        f"skyegg_extract_timing {{{metrics_file}}} {{{task.out_port}}} [list {in_ports_tcl}] {has_clk_int} 100\n"
        "exit\n"
    )
    tcl_path.write_text(tcl)

    try:
        proc = subprocess.run(
            [_require_env("VIVADO_BIN"), "-mode", "batch", "-nojournal", "-source", str(tcl_path), "-log", str(log_path)],
            cwd=str(case_dir),
            capture_output=True,
            text=True,
            timeout=CASE_TIMEOUT_S,
        )
        ok = proc.returncode == 0 and metrics_file.exists()
        err_msg = "" if ok else f"rc={proc.returncode}"
    except subprocess.TimeoutExpired:
        ok = False
        err_msg = f"timeout({CASE_TIMEOUT_S}s)"

    dt = time.perf_counter() - t0
    if ok:
        done_marker.write_text("ok\n")
        metrics = parse_kv_file(metrics_file)
        shutil.rmtree(proj_dir, ignore_errors=True)
        shutil.rmtree(case_dir / ".Xil", ignore_errors=True)
        return task, True, metrics, dt, "ok"

    return task, False, None, dt, err_msg


def write_target_csv(target: str, results: List[tuple[ProfileTask, Dict[str, str]]]) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if target == "fp":
        out_path = OUT_DIR / "fp_timing.csv"
        fieldnames = [
            "config_name", "instruction", "bitwidth", "dsp_usage", "bram_usage", "latency",
            "output_timing_P_delay_ns", "min_cycle_timing_delay_ns",
            "input_timing_A_delay_ns", "input_timing_B_delay_ns",
            "direct_path_A_to_P_delay_ns", "direct_path_B_to_P_delay_ns",
        ]
        results.sort(key=lambda x: str(x[0].meta["sort_key"]))
        rows = [
            {
                "config_name": t.meta["config_name"],
                "instruction": t.meta["instruction"],
                "bitwidth": t.meta["bitwidth"],
                "dsp_usage": t.meta["dsp_usage"],
                "bram_usage": t.meta["bram_usage"],
                "latency": t.meta["latency"],
                "output_timing_P_delay_ns": m.get("output_timing", ""),
                "min_cycle_timing_delay_ns": m.get("min_cycle_timing", ""),
                "input_timing_A_delay_ns": m.get("input_timing_A", ""),
                "input_timing_B_delay_ns": m.get("input_timing_B", ""),
                "direct_path_A_to_P_delay_ns": m.get("direct_path_A_to_P", ""),
                "direct_path_B_to_P_delay_ns": m.get("direct_path_B_to_P", ""),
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
        results.sort(key=lambda x: str(x[0].meta["config_name"]))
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
        results.sort(key=lambda x: str(x[0].meta["config_name"]))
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
    _require_env("VIVADO_BIN")
    parser = argparse.ArgumentParser(description="SkyEgg Xilinx Vivado post-P&R profiling.")
    parser.add_argument("target", nargs="?", choices=["all", "fp", "dsp", "div", "lut"], default="all")
    parser.add_argument("-j", "--jobs", type=int, default=max(1, (os.cpu_count() or 8) // 8), help="Parallel workers (default: nproc // 8)")
    args = parser.parse_args()

    targets = ["fp", "dsp", "div", "lut"] if args.target == "all" else [args.target]
    builders = {"fp": build_fp_tasks, "dsp": build_dsp_tasks, "div": build_div_tasks, "lut": build_lut_tasks}

    overall_fail = 0
    for tgt in targets:
        tasks = builders[tgt]()
        print(f"[xilinx/{tgt}] {len(tasks)} cases ({args.jobs} workers, part={PART})", flush=True)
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

        csv_path = write_target_csv(tgt, ok_results)
        print(f"[xilinx/{tgt}] Wrote {len(ok_results)} rows -> {csv_path}", flush=True)
        overall_fail += len(fails)

    return 1 if overall_fail else 0


if __name__ == "__main__":
    sys.exit(main())
