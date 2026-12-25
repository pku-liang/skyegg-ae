"""Altera HLS (AHLS) project generation."""

import re
import shutil
from pathlib import Path

FLOAT_TYPES = {"float", "double"}


def parse_args(args_str: str):
    """Split an argument list on top-level commas; return [(type, name), ...]."""
    args, depth, cur = [], 0, ""
    for ch in args_str:
        if ch in "([<":
            depth += 1
        elif ch in ")]>":
            depth -= 1
        if ch == "," and depth == 0:
            args.append(cur.strip()); cur = ""
        else:
            cur += ch
    if cur.strip():
        args.append(cur.strip())
    out = []
    for a in args:
        m = re.match(r"^(.*?)\s+([A-Za-z_]\w*)$", a)
        out.append((m.group(1).strip(), m.group(2)) if m else (a, a))
    return out


def parse_return(ret_str: str):
    ret_str = ret_str.strip()
    m = re.match(r"std::tuple<(.*)>", ret_str)
    if m:
        return ("tuple", [e[0].strip() for e in parse_args(m.group(1))])
    return ("scalar", ret_str)


def load_comp_functions(src: str):
    """Return list of dicts describing each comp_N function."""
    funcs = []
    for m in re.finditer(
        r"^\s*([\w:<>, ]+?)\s+(comp_\d+)\s*\(([^)]*)\)\s*\{", src, re.M,
    ):
        ret_str = m.group(1).strip()
        kind, ret = parse_return(ret_str)
        funcs.append({
            "name": m.group(2),
            "args": parse_args(m.group(3)),
            "ret_kind": kind,
            "ret_types": ret,
        })
    return funcs


def _camel(name: str) -> str:
    return "".join(w.capitalize() for w in re.split(r"[-_.]", name))


def _default(t: str) -> str:
    t = t.strip()
    if t in FLOAT_TYPES:
        return "1.5f" if t == "float" else "1.5"
    if t == "bool":
        return "true"
    return "1"


def _parse_fn(t: str, idx: int) -> str:
    t = t.strip()
    if t in FLOAT_TYPES:
        return f"({t})std::strtod(argv[{idx}], nullptr)"
    if t == "bool":
        return f"std::strtoul(argv[{idx}], nullptr, 0) != 0"
    return f"({t})std::strtoll(argv[{idx}], nullptr, 0)"


def gen_main(proj_name: str, funcs, cpp_filename: str) -> str:
    """SYCL host main.cpp wrapping every comp_N as a single_task kernel."""
    P = _camel(proj_name)
    A = []
    A += [
        "#include <cstdlib>", "#include <cstdint>", "#include <cstring>",
        "#include <iostream>", "#include <tuple>", "",
        "#include <sycl/ext/altera/fpga_extensions.hpp>", "#include <sycl/sycl.hpp>", "",
        "// Generated component function(s).",
        f'#include "{cpp_filename}"', "",
    ]
    for f in funcs:
        A.append(f"class {P}{f['name'].title()}Kernel;")
    A += [
        "", "int main(int argc, char *argv[]) {", "  try {",
        "#if FPGA_SIMULATOR",
        "    auto selector = sycl::ext::altera::fpga_simulator_selector_v;",
        "#elif FPGA_HARDWARE",
        "    auto selector = sycl::ext::altera::fpga_selector_v;",
        "#else",
        "    auto selector = sycl::ext::altera::fpga_emulator_selector_v;",
        "#endif", "",
        "    sycl::queue q(selector,",
        "                  sycl::property_list{",
        "                      sycl::property::queue::enable_profiling()});", "",
    ]

    seen, arg_defaults = [], {}
    for f in funcs:
        for t, n in f["args"]:
            if n not in seen:
                seen.append(n); arg_defaults[n] = (t, _default(t))
    A.append("    // Runtime scalar inputs (defaults; override via argv).")
    for i, (n, (t, dv)) in enumerate(arg_defaults.items(), start=1):
        A.append(f"    {t} {n} = argc > {i} ? {_parse_fn(t, i)} : {dv};")
    A.append("")

    for f in funcs:
        nm, args_call = f["name"], ", ".join(n for _, n in f["args"])
        kname = f"{P}{nm.title()}Kernel"
        A.append(f"    // ---- {nm} ----")
        if f["ret_kind"] == "scalar":
            rt = f["ret_types"]
            A.append(f"    {rt} *out_{nm} = sycl::malloc_shared<{rt}>(1, q);")
            A.append(f'    if (out_{nm} == nullptr) {{ std::cerr << "USM allocation failed" << std::endl; return 1; }}')
            A.append(f"    *out_{nm} = 0;")
            A.append(f"    auto ev_{nm} = q.single_task<{kname}>(")
            A.append(f"        [=]() [[intel::kernel_args_restrict]] {{")
            A.append(f"          *out_{nm} = {nm}({args_call});")
            A.append(f"        }});")
            A.append(f"    ev_{nm}.wait();")
            A.append(f'    std::cout << "{nm} = " << *out_{nm} << std::endl;')
        else:
            for k, rt in enumerate(f["ret_types"]):
                A.append(f"    {rt} *out_{nm}_{k} = sycl::malloc_shared<{rt}>(1, q);")
                A.append(f'    if (out_{nm}_{k} == nullptr) {{ std::cerr << "USM allocation failed" << std::endl; return 1; }}')
                A.append(f"    *out_{nm}_{k} = 0;")
            A.append(f"    auto ev_{nm} = q.single_task<{kname}>(")
            A.append(f"        [=]() [[intel::kernel_args_restrict]] {{")
            A.append(f"          auto r = {nm}({args_call});")
            for k, _ in enumerate(f["ret_types"]):
                A.append(f"          *out_{nm}_{k} = std::get<{k}>(r);")
            A.append(f"        }});")
            A.append(f"    ev_{nm}.wait();")
            A.append(f'    std::cout << "{nm} = "')
            for k, _ in enumerate(f["ret_types"]):
                A.append(f'        << " " << *out_{nm}_{k}')
            A.append('        << std::endl;')
        A.append("")

    A += [
        "    return 0;",
        "  } catch (sycl::exception const &e) {",
        '    std::cerr << "Caught a synchronous SYCL exception: " << e.what()',
        "              << std::endl;",
        "    return 1;",
        "  }",
        "}",
    ]
    return "\n".join(A) + "\n"


_CMAKE_TPL = """set(CMAKE_CXX_COMPILER ahls)

cmake_minimum_required(VERSION 3.7.2)

project({target} CXX)

set(SOURCE_FILES src/main.cpp)
set(TARGET_NAME {target})

set(FPGA_DEVICE "{device}")
set(CLOCK_TARGET {freq}MHz)
set(SEED {seed})

set(USER_FPGA_FLAGS;-Xsseed=${{SEED}};-Xsclock=${{CLOCK_TARGET}})
set(USER_FPGA_FLAGS ${{USER_FPGA_FLAGS}};-Xsoptimize=latency)
set(USER_FPGA_FLAGS ${{USER_FPGA_FLAGS}};-Xsregister-map-wrapper-type=low-latency)
set(USER_FPGA_FLAGS ${{USER_FPGA_FLAGS}};-Xssfc-exit-fifo-type=zero-latency)
set(USER_FPGA_FLAGS ${{USER_FPGA_FLAGS}};-Xsno-hardware-kernel-invocation-queue)
# Align FP hardware IP rounding with IEEE-754 RNE (0.5 ULP), matching SkyEgg and Vitis HLS
set(USER_FPGA_FLAGS ${{USER_FPGA_FLAGS}};-Xsrounding=ieee)

add_executable(report ${{SOURCE_FILES}})
target_compile_options(report PRIVATE -DFPGA_HARDWARE)
target_link_libraries(report PRIVATE
    -Xshardware -Xstarget=${{FPGA_DEVICE}} ${{USER_FPGA_FLAGS}} -fsycl-link=early)
set_target_properties(report PROPERTIES OUTPUT_NAME ${{TARGET_NAME}}.report)

add_executable(fpga ${{SOURCE_FILES}})
target_compile_options(fpga PRIVATE -DFPGA_HARDWARE)
target_link_libraries(fpga PRIVATE
    -Xshardware -Xstarget=${{FPGA_DEVICE}} ${{USER_FPGA_FLAGS}}
    -reuse-exe=${{CMAKE_BINARY_DIR}}/${{TARGET_NAME}}.fpga)
set_target_properties(fpga PROPERTIES OUTPUT_NAME ${{TARGET_NAME}}.fpga)
"""


def gen_cmake(target_name: str, freq_mhz: int, device: str = "Agilex7", seed: int = 1) -> str:
    """CMakeLists with target clock / device / seed baked in (no cmake -D needed)."""
    return _CMAKE_TPL.format(target=target_name, freq=freq_mhz, device=device, seed=seed)


def generate_ahls_project(dest: Path, name: str, kernel_cpp: Path, freq_mhz: int,
                          device: str = "Agilex7", seed: int = 1) -> Path:
    """Create an AHLS project for a SkyEgg kernel."""
    proj_dir = dest / name
    src_dir = proj_dir / "src"
    src_dir.mkdir(parents=True, exist_ok=True)

    kernel_src = kernel_cpp.read_text()
    funcs = [f for f in load_comp_functions(kernel_src) if f["name"] == name]
    cpp_name = name.replace("-", "_") + ".cpp"

    shutil.copy(kernel_cpp, src_dir / cpp_name)
    (src_dir / "main.cpp").write_text(gen_main(name, funcs, cpp_name))
    (proj_dir / "CMakeLists.txt").write_text(gen_cmake(name.replace("-", "_"), freq_mhz, device, seed))
    return proj_dir


def generate_ahls_workspaces(
    module,
    hls_dir: Path,
    c_source_path: Path,
    target_frequency: float,
) -> list[Path]:
    from xdsl.dialects import func

    hls_dir.mkdir(parents=True, exist_ok=True)
    projects: list[Path] = []
    for op in module.ops:
        if isinstance(op, func.FuncOp):
            func_name = op.sym_name.data
            proj = generate_ahls_project(
                hls_dir, func_name, Path(c_source_path), freq_mhz=int(round(target_frequency))
            )
            projects.append(proj)
    return projects
