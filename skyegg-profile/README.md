# skyegg-profile

Post-P&R timing profiling for Xilinx Vivado (`xcku3p-ffvd900-1-i`) and Altera Quartus (Agilex 7 `AGFB027R24C2E1V`).

```bash
# Run both backends (from repo root)
pixi run profile

# Or run individually
pixi run python skyegg-profile/xilinx/profile.py [all|fp|dsp|div|lut] [-j 4]
pixi run python skyegg-profile/altera/profile.py [all|fp|dsp|div|lut] [-j 4]
```

Tool paths (`VIVADO_BIN`, `AHLS_SH`) are configured in `pixi.toml`.
