"""End-to-end xDSL -> MapBuf MILP -> SkyEgg scheduled MLIR driver."""

from __future__ import annotations

from pathlib import Path

from mapbuf.io.read_mlir import function_to_agraph, module_functions, parse_mlir_module
from mapbuf.io.write_skyegg_mlir import emit_module

from .cuts import generate_cuts
from .library import OperatorLibrary
from .optimizer import TargetTiming, optimize_static_dfg


def optimize_file_job(
    arguments: tuple[Path, Path, float, float | None, bool]
) -> tuple[Path, Path]:
    """Pickle-safe corpus worker for spawn-based multiprocessing platforms."""
    path, destination, clock_period, timeout, verbose = arguments
    optimize_file(path, destination, clock_period=clock_period,
                  timeout=timeout, verbose=verbose)
    return path, destination


def optimize_file(
    input_path: str | Path,
    output_path: str | Path | None = None,
    *,
    clock_period: float = 4.0,
    timeout: float | None = None,
    verbose: bool = False,
) -> str:
    module = parse_mlir_module(input_path)
    target = TargetTiming(clock_period)
    results = []
    for function in module_functions(module):
        # Each function gets fresh graph, cut set, variables, model, and solution.
        graph = function_to_agraph(function)
        library = OperatorLibrary(clock_period)
        cutset = generate_cuts(graph, library)
        solution = optimize_static_dfg(
            graph, cutset, target, timeout=timeout, verbose=verbose,
        )
        results.append((graph, cutset, solution))
    output = emit_module(results)
    if output_path is not None:
        Path(output_path).write_text(output)
    return output
