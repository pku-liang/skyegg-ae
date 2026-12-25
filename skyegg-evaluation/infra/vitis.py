import pathlib
from xdsl.dialects import builtin, func

DEFAULT_PART = "xcku3p-ffvd900-1-i"


def generate_vitis_workspaces(
    module: builtin.ModuleOp,
    hls_dir: pathlib.Path,
    c_source_path: pathlib.Path,
    target_frequency: float,
    part: str = DEFAULT_PART,
) -> list[pathlib.Path]:
    hls_dir.mkdir(parents=True, exist_ok=True)
    configs: list[pathlib.Path] = []
    for op in module.ops:
        if isinstance(op, func.FuncOp):
            func_name = op.sym_name.data
            func_dir = hls_dir / func_name
            func_dir.mkdir(parents=True, exist_ok=True)
            cfg = func_dir / "hls_config.cfg"
            cfg.write_text(
                f"part={part}\n\n"
                "[hls]\n"
                "flow_target=vivado\n"
                "package.output.format=rtl\n"
                f"syn.top={func_name}\n"
                # Allow Vitis HLS to use any feasible register insertion
                "syn.schedule.enable_dsp_full_reg=0\n"
                f"clock={1000 / target_frequency}ns\n"
                f"syn.file={c_source_path.absolute()}\n"
                "csim.code_analyzer=1\n"
            )
            configs.append(cfg)
    return configs
