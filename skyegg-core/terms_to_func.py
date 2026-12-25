"""Reconstruct xDSL FuncOp from optimized Terms."""

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from xdsl.ir import Operation, SSAValue, Block, Region
from xdsl.dialects.builtin import (
    BoolAttr, IntegerType, Float32Type, Float64Type, Float16Type,
    IntegerAttr, FloatAttr, ArrayAttr, FunctionType
)
from xdsl.dialects.arith import ConstantOp
from xdsl.dialects.func import FuncOp, ReturnOp

from dialect.skyegg import ImplOp
from func_to_terms import FuncToTerms
from scheduler import SelSchedule
from data_structures import ImplEGraph
from library import LibManager


@dataclass
class TermsToFunc:
    """Reconstruct a FuncOp from optimized Terms."""
    
    impl_egraph: ImplEGraph
    func_transform: FuncToTerms
    schedule: SelSchedule
    eclass_to_impl: Dict[str, Tuple[str, str, int, str, int]]
    lib_manager: Optional[LibManager]
    eclass_to_value: Dict[str, SSAValue]
    current_block: Optional[Block]
    
    @classmethod
    def reconstruct(cls,
                   func_transform: FuncToTerms,
                   impl_egraph: ImplEGraph,
                   schedule: SelSchedule,
                   lib_manager: LibManager) -> FuncOp:
        """Reconstruct a FuncOp from scheduled Terms."""

        eclass_to_impl = {}
        for result in schedule.results:
            if result.selected:
                eclass_to_impl[result.eclass] = (result.node_name, result.impl_name, result.impl_idx, lib_manager.get_lib(result.impl_name).attrs()[result.impl_idx].name, result.start_time)
        
        reconstructor = cls(
            impl_egraph=impl_egraph,
            func_transform=func_transform,
            schedule=schedule,
            lib_manager=lib_manager,
            eclass_to_impl=eclass_to_impl,
            eclass_to_value={},
            current_block=None
        )
        
        return reconstructor._reconstruct(func_transform)
    
    def _reconstruct(self, func_transform: FuncToTerms) -> FuncOp:
        """Perform the reconstruction."""
        original_func = func_transform.func
        func_type = original_func.function_type
        input_types = list(func_type.inputs.data)
        output_types = list(func_type.outputs.data)
        
        block = Block(arg_types=input_types)
        self.current_block = block
        
        original_block = original_func.body.block
        for i, (new_arg, orig_arg) in enumerate(zip(block.args, original_block.args)):
            if orig_arg in func_transform.ssa_to_id:
                arg_id = func_transform.ssa_to_id[orig_arg]
                if arg_id in self.impl_egraph.id_to_eclass:
                    eclass = self.impl_egraph.id_to_eclass[arg_id]
                    self.eclass_to_value[eclass] = new_arg
        
        eclass_to_node = {}
        for result in self.schedule.results:
            if result.selected:
                eclass_to_node[result.eclass] = result.node_name
        
        self._reconstruction_in_progress: Set[str] = set()
        
        output_values = []
        for root_eclass in self.impl_egraph.root_eclasses:
            value = self._reconstruct_eclass(root_eclass, eclass_to_node)
            if value:
                output_values.append(value)
        
        if output_values:
            return_op = ReturnOp(*output_values)
            block.add_op(return_op)
        
        new_func_type = FunctionType(ArrayAttr(input_types), ArrayAttr(output_types))
        new_func = FuncOp(
            original_func.sym_name.data,
            new_func_type,
            Region([block])
        )

        new_func.attributes["skyegg.optimized"] = BoolAttr.from_bool(True)
        new_func.attributes["skyegg.latency"] = IntegerAttr.from_int_and_width(self.schedule.makespan, 32)
        
        return new_func
    
    def _find_argument_eclasses(self) -> List[str]:
        """Find eclasses that correspond to function arguments."""
        arg_eclasses = []
        for eclass_name, eclass_data in self.impl_egraph.eclasses.items():
            for enode_name in eclass_data["enodes"]:
                enode = self.impl_egraph.enodes[enode_name]
                if enode["impl"] == "arg":
                    arg_eclasses.append(eclass_name)
                    break
        return arg_eclasses
    
    def _reconstruct_eclass(self, eclass_name: str, eclass_to_node: Dict[str, str]) -> Optional[SSAValue]:
        """Reconstruct an operation for an eclass."""
        if eclass_name in self.eclass_to_value:
            return self.eclass_to_value[eclass_name]
        
        if eclass_name in self._reconstruction_in_progress:
            return None
        
        if eclass_name not in eclass_to_node:
            return None
        
        impl_node_name, impl_name, attr_id, attr_name, cycle_start = self.eclass_to_impl[eclass_name]
        impl_node = self.impl_egraph.enodes[impl_node_name]

        
        self._reconstruction_in_progress.add(eclass_name)
        
        try:
            if impl_name == "arg":
                return self.eclass_to_value.get(eclass_name)
            
            elif impl_name == "lit":
                constant_op = self._create_literal_constant(
                    eclass_name, impl_node_name
                )
                if constant_op and self.current_block:
                    self.current_block.add_op(constant_op)
                    self.eclass_to_value[eclass_name] = constant_op.result
                    return constant_op.result
            
            else:
                child_values = []
                for child_eclass in impl_node["children"]:
                    child_value = self._reconstruct_eclass(child_eclass, eclass_to_node)
                    if child_value is None:
                        raise ValueError(f"Child eclass {child_eclass} of {eclass_name} cannot be reconstructed")
                    child_values.append(child_value)
                
                op = self._create_operation(eclass_name, impl_name, attr_id, attr_name, child_values, cycle_start)
                if op and self.current_block:
                    self.current_block.add_op(op)
                    if op.results:
                        value = op.results[0]
                        self.eclass_to_value[eclass_name] = value
                        return value
        finally:
            self._reconstruction_in_progress.discard(eclass_name)
        
        return None
    
    def _create_literal_constant(
        self, eclass_name: str, impl_node_name: str
    ) -> ConstantOp:
        """Create a constant, including literals introduced by rewrites."""
        id_ = self.impl_egraph.eclasses[eclass_name]["id"]
        assert id_ is not None
        ssa = self.func_transform.id_to_ssa.get(id_)
        if ssa is not None and isinstance(ssa.owner, ConstantOp):
            return ssa.owner.clone()

        literal = self.impl_egraph.literal_values.get(impl_node_name)
        if literal is None:
            raise ValueError(
                f"Literal value is unavailable for {impl_node_name}"
            )
        literal_kind, value = literal
        result_type = self.impl_egraph.eclasses[eclass_name]["dtype"]
        if literal_kind == "int" and isinstance(result_type, IntegerType):
            return ConstantOp.from_int_and_width(int(value), result_type)
        if literal_kind == "float" and isinstance(
            result_type, (Float16Type, Float32Type, Float64Type)
        ):
            return ConstantOp(FloatAttr(float(value), result_type))
        raise ValueError(
            f"Literal {value!r} is incompatible with type {result_type}"
        )
    
    def _create_operation(self, eclass_name: str, impl_name: str, attr_id: int, attr_name: str, operands: List[SSAValue], cycle_start: int) -> Optional[Operation]:
        """Create an operation from implementation name and operands."""
        
        id_ = self.impl_egraph.eclasses[eclass_name]["id"]
        assert id_ is not None
        result_type = self.impl_egraph.id_to_type[id_]
    
        return ImplOp(operands, [result_type], impl_name, attr_id, attr_name, cycle_start)
