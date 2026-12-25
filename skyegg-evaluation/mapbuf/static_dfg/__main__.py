from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from .driver import optimize_file, optimize_file_job


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path, help="MLIR file or corpus directory")
    parser.add_argument("-o", "--output", type=Path, help="output for a single input")
    parser.add_argument("--output-dir", type=Path, help="output directory for a corpus")
    parser.add_argument("--clock-period", type=float, default=4.0, help="target ns")
    parser.add_argument("--timeout", type=float)
    parser.add_argument("--verbose-solver", action="store_true")
    parser.add_argument(
        "-j", "--jobs", type=int, default=1,
        help="parallel files for a corpus directory (each solver remains single-threaded)"
    )
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("--jobs must be at least 1")

    if args.input.is_dir():
        output_dir = args.output_dir or args.input / "mapbuf_scheduled"
        output_dir.mkdir(parents=True, exist_ok=True)
        inputs = sorted(path for path in args.input.glob("*.mlir")
                        if "affine-reduced" not in path.name)
        work = [(path, output_dir / path.name, args.clock_period, args.timeout,
                 args.verbose_solver) for path in inputs]
        if args.jobs == 1:
            results = map(optimize_file_job, work)
            for path, destination in results:
                print(f"{path.name} -> {destination}")
        else:
            with ProcessPoolExecutor(max_workers=args.jobs) as executor:
                futures = [executor.submit(optimize_file_job, item) for item in work]
                for future in as_completed(futures):
                    path, destination = future.result()
                    print(f"{path.name} -> {destination}", flush=True)
        return
    destination = args.output
    text = optimize_file(args.input, destination, clock_period=args.clock_period,
                         timeout=args.timeout, verbose=args.verbose_solver)
    if destination is None:
        print(text, end="")


if __name__ == "__main__":
    main()
