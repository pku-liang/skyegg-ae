"""Altera (Quartus) hardware IP implementations."""

from .divider import DividerIP
from .floating_point import FloatingPointAUXIP, FloatingPointIP
from .tennm_mac import TennmMacIP
from .utils import ExtUIP

__all__ = ["TennmMacIP", "DividerIP", "FloatingPointIP", "FloatingPointAUXIP", "ExtUIP"]
