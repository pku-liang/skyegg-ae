from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def parse_verilog_latency(v_path: Path) -> Optional[int]:
    if not v_path.exists():
        return None
    m = re.search(r"//\s*Latency:\s*(\d+)", v_path.read_text(errors="ignore"))
    return int(m.group(1)) if m else None


def parse_vivado_util(rpt_path: Path) -> Dict[str, Optional[int]]:
    res: Dict[str, Optional[int]] = {"lut": None, "ff": None, "dsp": None, "bram": None}
    if not rpt_path.exists():
        return res
    txt = rpt_path.read_text(errors="ignore")
    patterns = {
        "lut": r"\|\s*CLB LUTs\*?\s*\|\s*(\d+)\s*\|",
        "ff": r"\|\s*CLB Registers\s*\|\s*(\d+)\s*\|",
        "dsp": r"\|\s*DSPs\s*\|\s*(\d+)\s*\|",
        "bram": r"\|\s*Block RAM Tile\s*\|\s*([0-9.]+)\s*\|",
    }
    for k, pat in patterns.items():
        m = re.search(pat, txt)
        if m:
            val = float(m.group(1))
            res[k] = int(val) if val.is_integer() else val
    if res["lut"] is None:
        # Fallback for report_utilization -hierarchical
        for line in txt.splitlines():
            if "(top)" in line:
                cols = [c.strip() for c in line.split("|")]
                if len(cols) >= 12 and not cols[1].startswith("("):
                    res["lut"] = int(cols[3])
                    res["ff"] = int(cols[7])
                    ramb36, ramb18 = int(cols[8]), int(cols[9])
                    bram = ramb36 + 0.5 * ramb18
                    res["bram"] = int(bram) if bram.is_integer() else bram
                    res["dsp"] = int(cols[11])
                    break
    return res


def parse_vivado_timing(rpt_path: Path, target_freq_mhz: float) -> Dict[str, Any]:
    out: Dict[str, Any] = {"wns_ns": None, "fmax_mhz": None, "timing_met": None}
    if not rpt_path.exists():
        return out
    txt = rpt_path.read_text(errors="ignore")
    m = re.search(r"WNS\(ns\)\s+TNS\(ns\).*?\n[-\s]+\n\s*(-?[0-9.]+)", txt, re.S)
    if not m:
        m = re.search(r"Slack\s*\((?:MET|VIOLATED)\)\s*:\s*(-?[0-9.]+)ns", txt)
    if m:
        wns = float(m.group(1))
        period = 1000.0 / target_freq_mhz
        eff = period - wns
        out["wns_ns"] = round(wns, 3)
        out["fmax_mhz"] = round(1000.0 / eff, 2) if eff > 0 else None
        out["timing_met"] = wns >= 0.0
    elif "All user specified timing constraints are met" in txt:
        out["timing_met"] = True
    return out


def parse_vitis_csynth_xml(xml_path: Path) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "latency": None, "lut": None, "ff": None, "dsp": None, "bram": None,
        "wns_ns": None, "fmax_mhz": None, "timing_met": None,
    }
    if not xml_path.exists():
        return out
    root = ET.parse(xml_path).getroot()
    for tag in ("Average-caseLatency", "Worst-caseLatency", "Best-caseLatency"):
        el = root.find(f".//SummaryOfOverallLatency/{tag}")
        if el is not None and el.text and el.text.strip().isdigit():
            out["latency"] = int(el.text.strip())
            break
    res = root.find("AreaEstimates/Resources")
    if res is not None:
        for k, tag in (("lut", "LUT"), ("ff", "FF"), ("dsp", "DSP"), ("bram", "BRAM_18K")):
            v = res.findtext(tag)
            if v is not None and v.strip().isdigit():
                out[k] = int(v.strip())
    tgt_s = root.findtext(".//SummaryOfTimingAnalysis/TargetClockPeriod") or root.findtext(".//UserAssignments/TargetClockPeriod")
    est_s = root.findtext(".//SummaryOfTimingAnalysis/EstimatedClockPeriod")
    if tgt_s and est_s:
        try:
            tgt, est = float(tgt_s), float(est_s)
            wns = tgt - est
            out["wns_ns"] = round(wns, 3)
            out["fmax_mhz"] = round(1000.0 / est, 2) if est > 0 else None
            out["timing_met"] = wns >= 0.0
        except ValueError:
            pass
    return out


def parse_quartus_syn_util(project_dir: Path, sym_name: str) -> Dict[str, Optional[int]]:
    res: Dict[str, Optional[int]] = {"lut": None, "ff": None, "dsp": None, "bram": None}
    summary = project_dir / f"{sym_name}.fit.summary"
    if not summary.exists():
        summary = project_dir / f"{sym_name}.syn.summary"
    if not summary.exists():
        return res
    txt = summary.read_text(errors="ignore")
    for k, pat in (
        ("lut", r"(?:Logic utilization(?: estimate)? \(in ALMs\)|ALMs needed[^:]*)\s*:\s*([\d,]+)"),
        ("ff", r"Total(?: dedicated logic)? registers\s*:\s*([\d,]+)"),
        ("dsp", r"(?:Total DSP Blocks|Estimated DSP Blocks[^:]*)\s*:\s*([\d,]+)"),
        ("bram", r"Total RAM Blocks\s*:\s*([\d,]+)"),
    ):
        m = re.search(pat, txt)
        if m:
            res[k] = int(m.group(1).replace(",", ""))
    return res


def parse_quartus_sta_timing(project_dir: Path, sym_name: str, target_freq_mhz: float) -> Dict[str, Any]:
    out: Dict[str, Any] = {"wns_ns": None, "fmax_mhz": None, "timing_met": None}
    summary = project_dir / f"{sym_name}.sta.summary"
    if not summary.exists():
        return out
    slacks = []
    in_setup = False
    for line in summary.read_text(errors="ignore").splitlines():
        if re.match(r"Type\s*:\s*.*Setup\s+'clk'", line):
            in_setup = True
        elif line.startswith("Type"):
            in_setup = False
        elif in_setup:
            m = re.match(r"Slack\s*:\s*(-?[0-9.]+)", line)
            if m:
                slacks.append(float(m.group(1)))
    if slacks:
        wns = min(slacks)
        period = 1000.0 / target_freq_mhz
        eff = period - wns
        out["wns_ns"] = round(wns, 3)
        out["fmax_mhz"] = round(1000.0 / eff, 2) if eff > 0 else None
        out["timing_met"] = wns >= 0.0
    return out


def parse_ahls_report_js(report_js: Path) -> Dict[str, Any]:
    out: Dict[str, Any] = {"latency": None}
    if not report_js.exists():
        return out
    with report_js.open("r", errors="ignore") as f:
        data = f.read(512 * 1024)
    m_bb = re.search(r'"name"\s*:\s*"[A-Za-z0-9_]+Kernel\.B0"', data)
    if m_bb:
        lm = re.search(r'"Latency"\s*:\s*"?([0-9]+)', data[m_bb.start():m_bb.start() + 2000])
        if lm:
            out["latency"] = int(lm.group(1))
    if out["latency"] is None:
        block_nd = report_js.parent / "json" / "block.ndjson"
        if block_nd.exists():
            ends = [float(x) for x in re.findall(r'"end"\s*:\s*"?([0-9.]+)"?', block_nd.read_text(errors="ignore"))]
            if ends:
                out["latency"] = int(round(max(ends)))
    if out["latency"] is None:
        m_lat = re.search(r'"latency"\s*:\s*(\d+)', data)
        if m_lat:
            out["latency"] = int(m_lat.group(1))
    return out


_AHLS_MEM_KW = re.compile(
    r"llvm_fpga_mem|bursting|fifo|coalescer|req_|ack_|addr_match|"
    r"ram_|lfsr|staging|gen_ram|altdpram|mlab|pending_write|stall_out"
)


def _ahls_kernel_compute(fit_rpt: Path) -> Dict[str, Dict[str, float]]:
    rows: List[Tuple[int, str, float, int]] = []
    in_tbl = False
    try:
        fh = fit_rpt.open("r", errors="ignore")
    except OSError:
        return {}
    with fh:
        for raw in fh:
            if "ALMs needed" in raw and "Dedicated Logic Registers" in raw:
                in_tbl = True
                continue
            if not in_tbl:
                continue
            s = raw.strip()
            if s.startswith("+--"):
                continue
            if s == "":
                in_tbl = False
                continue
            if not s.startswith(";"):
                continue
            parts = raw.split(";")
            if len(parts) < 9:
                continue
            m = re.match(r"^([0-9.]+)", parts[2].strip())
            if not m:
                continue
            p1 = parts[1]
            depth = len(p1) - len(p1.lstrip(" "))
            name = p1.strip().strip("|").strip()
            rows.append((depth, name, float(m.group(1)), int(parts[8].strip().split()[0])))
    out: Dict[str, Dict[str, float]] = {}
    for i, (_, n, _, _) in enumerate(rows):
        if not n.endswith("Kernel_inst_0"):
            continue
        sidx = next((j for j in range(i, len(rows)) if "stall_region" in rows[j][1]), None)
        if sidx is None:
            continue
        sdepth, s_alm, s_reg = rows[sidx][0], rows[sidx][2], rows[sidx][3]
        mem_alm = mem_reg = 0.0
        for k in range(sidx + 1, len(rows)):
            kd, kn, ka, kr = rows[k]
            if kd <= sdepth:
                break
            if kd == sdepth + 3 and _AHLS_MEM_KW.search(kn):
                mem_alm += ka
                mem_reg += kr
        out[n[:-len("_inst_0")]] = {"reg": round(s_reg - mem_reg, 1), "alm": round(s_alm - mem_alm, 1)}
    return out


def _find_ahls_fit_rpt(base: Path) -> Optional[Path]:
    cur = base
    for _ in range(6):
        for sub in (cur, cur / "quartus_compile"):
            rpt = sub / "quartus_compile.fit.rpt"
            if rpt.exists():
                return rpt
        if cur.parent == cur:
            break
        cur = cur.parent
    return None


def parse_ahls_quartus_js(quartus_js: Path, target_freq_mhz: float) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "lut": None, "ff": None, "dsp": None, "bram": None,
        "wns_ns": None, "fmax_mhz": None, "timing_met": None,
    }
    if not quartus_js.exists():
        return out
    data = quartus_js.read_text(errors="ignore")
    m = re.search(r'"clock"\s*:\s*"?([0-9.]+)', data)
    if m:
        fmax = float(m.group(1))
        period = 1000.0 / target_freq_mhz
        out["fmax_mhz"] = round(fmax, 2)
        out["wns_ns"] = round(period - (1000.0 / fmax), 3) if fmax > 0 else None
        out["timing_met"] = fmax >= target_freq_mhz
    kernels = []
    for km in re.finditer(
        r'\{"type"\s*:\s*"([^"]+)"[^{]*?"name"\s*:\s*"([^"]+)"[^{]*?"alm"\s*:\s*"?([0-9.]+)"?'
        r'[^{]*?"alut"\s*:\s*"?([0-9]+)"?[^{]*?"reg"\s*:\s*"?([0-9]+)"?[^{]*?"dsp"\s*:\s*"?([0-9]+)"?'
        r'[^{]*?"ram"\s*:\s*"?([0-9]+)"?',
        data,
    ):
        typ, name, alm, _, reg, dsp, ram = km.groups()
        if typ != "system":
            kernels.append({"name": name, "alm": float(alm), "reg": float(reg), "dsp": int(dsp), "ram": int(ram)})
    fit_rpt = _find_ahls_fit_rpt(quartus_js.parent)
    compute = _ahls_kernel_compute(fit_rpt) if fit_rpt else {}
    if kernels:
        k = kernels[0]
        c = compute.get(k["name"], {})
        out["lut"] = c.get("alm", k["alm"])
        out["ff"] = c.get("reg", k["reg"])
        out["dsp"] = k["dsp"]
        out["bram"] = k["ram"]
    return out
