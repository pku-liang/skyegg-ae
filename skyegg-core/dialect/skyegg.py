"""Define the SkyEgg dialect."""

from __future__ import annotations
from typing import Sequence
from xdsl.dialects.builtin import IntegerAttr, StringAttr, Attribute
from xdsl.ir import SSAValue
from xdsl.irdl import (
    IRDLOperation,
    attr_def,
    irdl_op_definition,
    traits_def,
    var_operand_def,
    var_result_def
)
from xdsl.traits import Pure

@irdl_op_definition
class ImplOp(IRDLOperation):
    """Implementation operation."""
    name = "skyegg.impl"

    lib_name = attr_def(StringAttr)
    attr_name = attr_def(StringAttr)
    attr_id = attr_def(IntegerAttr)
    cycle_start = attr_def(IntegerAttr)

    ops = var_operand_def()
    result = var_result_def()

    traits = traits_def(Pure())

    def __init__(self, ops: Sequence[SSAValue], result_types: Sequence[Attribute], lib_name: str, attr_id: int, attr_name: str, cycle_start: int) -> None:
        super().__init__(
            operands=[ops],
            result_types=result_types,
            attributes={
                "lib_name": StringAttr(lib_name),
                "attr_id": IntegerAttr.from_int_and_width(attr_id, 32),
                "attr_name": StringAttr(attr_name),
                "cycle_start": IntegerAttr.from_int_and_width(cycle_start, 32),
            }
        )
