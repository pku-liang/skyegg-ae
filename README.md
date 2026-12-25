# SkyEgg Artifact Evaluation

## Installation

1. Install [Pixi](https://pixi.sh):

```bash
curl -fsSL https://pixi.sh/install.sh | sh
```

2. Install the vendor toolchains:
   - **Xilinx**: AMD Xilinx Vivado and Vitis HLS 2024.1 with Kintex UltraScale+ device support.
   - **Altera**: Altera Quartus Prime Pro 2026.1 and Altera HLS IP Gen Compiler 2026.1 with Agilex 7 device support. Install Quartus inside `ahls`'s Apptainer container under `/altera` rather than externally.

   Set `VIVADO_BIN`, `VITIS_BIN`, and `AHLS_SH` in the `[activation.env]` section of `pixi.toml`.

3. Clone the repository, install Python/MLIR dependencies, and run the smoke test:

```bash
git clone https://github.com/pku-liang/skyegg-ae.git skyegg-ae && cd skyegg-ae
pixi install
pixi run smoke-test
```

You will see `SkyEgg smoke-test check passed!` if the installation succeeds.

## Running Experiments

By default, the number of parallel jobs (`JOBS`) is set to the number of CPU cores divided by 8 (`nproc / 8`). Pass `-j JOBS` to override it if memory is limited.

1. **(Optional)** Regenerate the target FPGA library with the profiling scripts. This step can take several hours; we recommend skipping it (the pre-profiled library is already provided in the artifact):

```bash
pixi run profile
```

2. Reproduce Figure 8 and Table 3 (comparison with Vitis HLS and Altera HLS) by running (~3 hour):

```bash
pixi run eval-realcase [-j JOBS]
pixi run plot-realcase
```

In case of an interruption, rerun the evaluation. Completed cases will be skipped.

**Expected results:** SkyEgg achieves speedups of ≥3.12× over Vitis HLS and ≥3.17× over Altera HLS. Resource ratios and timing-closure counts may deviate slightly from Table 3 (up to about 0.1 in the ratio and a few timing cases).

3. Reproduce Figure 10 (comparison of SkyEgg with MapBuf) by running (~5 min):

```bash
pixi run eval-mapbuf [-j JOBS]
pixi run plot-mapbuf
```

**Expected results:** SkyEgg outperforms or is on par with MapBuf in all cases.

4. Evaluate representative cases of Figure 11 (solver runtime) by running (~15 min):

```bash
pixi run eval-scalability [-j JOBS]
pixi run plot-scalability
```

**Expected results:** SkyEgg's heuristic solver finishes all synthetic cases in seconds, whereas ILP times out on most floating-point cases. ILP+Warm solves almost all cases within the per-case timeout and is faster than ILP whenever both complete. Runtimes may vary with platform and system load.

5. Reproduce Figure 12 (ablation study) by running (~10 min):

```bash
pixi run eval-ablation [-j JOBS]
pixi run plot-ablation
```

**Expected results:** Relative to `Sequential`, SkyEgg is ≥3.52× faster at 100 MHz and ≥2.34× faster at 400 MHz.
