"""Hardware IP factory."""

from typing import Any

from .common.base import HWIP
from .common.lut_operations import LUTBasicOp

__all__ = ["HWIP", "LUTBasicOp", "create_ip"]


def create_ip(lib_name: str, sched_attr_name: str, module_name: str, platform: str = "xilinx") -> Any:
    """Create the platform-specific IP instance for a skyegg lib name."""
    if lib_name.startswith('LUT_'):
        ip = LUTBasicOp.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        ip.dsp_block_attr = 'multstyle="logic"' if platform == "altera" else 'USE_DSP="no"'
        return ip

    if platform == "altera":
        if lib_name.startswith('TennmMac_'):
            from .altera.tennm_mac import TennmMacIP
            return TennmMacIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        if lib_name.startswith('FPAUX_'):
            from .altera.floating_point import FloatingPointAUXIP
            return FloatingPointAUXIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        if lib_name.startswith('FP_'):
            from .altera.floating_point import FloatingPointIP
            return FloatingPointIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        if lib_name.startswith('Div_'):
            from .altera.divider import DividerIP
            return DividerIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        if lib_name.startswith('ExtU_'):
            from .altera.utils import ExtUIP
            return ExtUIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
        raise NotImplementedError(f"{lib_name} not supported for altera hardware generation!")

    if lib_name.startswith('DSP48_'):
        from .xilinx.dsp48 import DSP48IP
        return DSP48IP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
    if lib_name.startswith('FPAUX_'):
        from .xilinx.floating_point import FloatingPointAUXIP
        return FloatingPointAUXIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
    if lib_name.startswith('FP_'):
        from .xilinx.floating_point import FloatingPointIP
        return FloatingPointIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
    if lib_name.startswith('Div_'):
        from .xilinx.divider import DividerIP
        return DividerIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
    if lib_name.startswith('ExtU_'):
        from .xilinx.utils import ExtUIP
        return ExtUIP.from_sched_attr_name(lib_name, sched_attr_name, module_name)
    raise NotImplementedError(f"{lib_name} not supported for xilinx hardware generation!")
