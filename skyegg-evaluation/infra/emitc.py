"""MLIR-to-C emission pipeline via the emitc dialect."""

import pathlib
import re
import shutil
import subprocess
import tempfile

from xdsl.dialects.builtin import ModuleOp
from xdsl.dialects.func import FuncOp

from debug import dbg_print, DebugMode


def _insert_pragma_hls_pipeline(code: str) -> str:
    """Insert ``#pragma HLS PIPELINE`` after every opening brace line."""
    result = []
    for line in code.splitlines():
        result.append(line)
        if "{" in line and not line.strip().startswith("//"):
            result.append("#pragma HLS PIPELINE")
    return "\n".join(result)


def emitc(
    module: ModuleOp,
    c_path: pathlib.Path,
    mlir_opt: str,
    mlir_translate: str,
) -> None:
    """Convert an MLIR kernel module to C via the emitc dialect."""
    c_path.parent.mkdir(parents=True, exist_ok=True)

    if not mlir_opt:
        mlir_opt = shutil.which("mlir-opt") or ""
    if not mlir_translate:
        mlir_translate = shutil.which("mlir-translate") or ""
    assert mlir_opt
    assert mlir_translate

    tmpdir = pathlib.Path(tempfile.mkdtemp())
    try:
        kernel_path_patch = tmpdir / "kernel_patch.mlir"
        content = (
            'emitc.include "cmath"\n'
            + 'emitc.include "cstdint"\n'
            + 'emitc.include "tuple"\n'
            + str(module)
        )
        kernel_path_patch.write_text(content)

        result = subprocess.run(
            [
                mlir_opt,
                str(kernel_path_patch),
                "-convert-arith-to-emitc",
                "--convert-math-to-libm",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        emitc_ir = result.stdout

        emitc_path_patch = tmpdir / "emitc_patch.mlir"
        patched_lines = []
        for line in emitc_ir.splitlines(keepends=True):
            if line.strip().startswith("func.func private"):
                continue
            patched_lines.append(
                re.sub(
                    r"(%\d+\s*=\s*)call\s+@([^\(]+)(\([^\)]*\)\s*:\s*\([^\)]*\)\s*->\s*[^\s]+)",
                    r'\1emitc.call_opaque "\2"\3',
                    line,
                )
            )
        emitc_path_patch.write_text("".join(patched_lines))

        result = subprocess.run(
            [mlir_translate, "-mlir-to-cpp", str(emitc_path_patch)],
            capture_output=True,
            text=True,
            check=True,
        )
        c_path.write_text(_insert_pragma_hls_pipeline(result.stdout))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)

    functions = []
    for op in module.ops:
        if isinstance(op, FuncOp):
            func_name = op.sym_name
            functions.append(func_name)

    functions_path = c_path.with_suffix(".functions.txt")
    functions_path.write_text("\n".join([func.data for func in functions]))

    dbg_print(DebugMode.COMMON, f"Emit c file {c_path} with functions in {functions_path}")
