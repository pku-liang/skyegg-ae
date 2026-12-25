from dataclasses import dataclass
import json
from typing import Dict, List, Mapping, Optional, Tuple, TypedDict

import networkx as nx
from xdsl.ir import Attribute, Operation

from debug import DebugMode, dbg_print
from func_to_terms import FuncToTerms, type_string_to_xdsl_type


class ENodeDict(TypedDict):
    children: list[str]
    cost: float
    eclass: str
    op: str
    subsumed: bool


class EClassDict(TypedDict):
    type: str


class EGraphDict(TypedDict):
    nodes: dict[str, ENodeDict]
    root_eclasses: list[str]
    class_data: dict[str, EClassDict]


@dataclass(frozen=True)
class AcyclicProjectionStats:
    eclasses_before: int
    eclasses_after: int
    enodes_before: int
    enodes_after: int
    rank_rejected_enodes: int
    cyclic_sccs: int
    largest_cyclic_scc: int


def project_acyclic_impl_egraph(
    impl_egraph: "ImplEGraph",
    initial_depth_by_id: Mapping[int, int],
) -> AcyclicProjectionStats:
    """Project mapping e-nodes onto a depth-guided acyclic implementation DAG."""

    enodes_before = len(impl_egraph.enodes)
    eclasses_before = len(impl_egraph.eclasses)
    initial_depth: dict[str, int] = {}
    for value_id, eclass in impl_egraph.id_to_eclass.items():
        if value_id not in initial_depth_by_id:
            continue
        depth = initial_depth_by_id[value_id]
        initial_depth[eclass] = min(initial_depth.get(eclass, depth), depth)

    dependency_graph = nx.DiGraph()
    dependency_graph.add_nodes_from(impl_egraph.eclasses)
    for node in impl_egraph.enodes.values():
        dependency_graph.add_edges_from(
            (child, node["eclass"]) for child in node["children"]
        )

    components = list(nx.strongly_connected_components(dependency_graph))
    component_of = {
        eclass: component_id
        for component_id, component in enumerate(components)
        for eclass in component
    }
    cyclic_components = {
        component_id
        for component_id, component in enumerate(components)
        if len(component) > 1
        or any(dependency_graph.has_edge(eclass, eclass) for eclass in component)
    }

    local_rank: dict[str, int] = {}
    for component_id in cyclic_components:
        remaining = set(components[component_id])
        while remaining:
            ready = [
                eclass
                for eclass in remaining
                if any(
                    all(
                        component_of[child] != component_id or child in local_rank
                        for child in impl_egraph.enodes[node]["children"]
                    )
                    for node in impl_egraph.eclasses[eclass]["enodes"]
                )
            ]
            if not ready:
                break
            eclass = min(
                ready,
                key=lambda item: (initial_depth.get(item, float("inf")), item),
            )
            local_rank[eclass] = len(components[component_id]) - len(remaining)
            remaining.remove(eclass)

    compatible = {
        name
        for name, node in impl_egraph.enodes.items()
        if component_of[node["eclass"]] not in cyclic_components
        or all(
            component_of[child] != component_of[node["eclass"]]
            or (
                child in local_rank
                and node["eclass"] in local_rank
                and local_rank[child] < local_rank[node["eclass"]]
            )
            for child in node["children"]
        )
    }

    finite: set[str] = set()
    while True:
        newly_finite = {
            eclass
            for eclass, data in impl_egraph.eclasses.items()
            if eclass not in finite
            and any(
                node_name in compatible
                and all(
                    child in finite
                    for child in impl_egraph.enodes[node_name]["children"]
                )
                for node_name in data["enodes"]
            )
        }
        if not newly_finite:
            break
        finite.update(newly_finite)

    missing_roots = sorted(set(impl_egraph.root_eclasses) - finite)
    if missing_roots:
        raise ValueError(
            "Acyclic projection found no finite implementation for output "
            + ", ".join(missing_roots)
        )
    compatible = {
        name
        for name in compatible
        if impl_egraph.enodes[name]["eclass"] in finite
        and all(child in finite for child in impl_egraph.enodes[name]["children"])
    }
    rank_rejected = enodes_before - len(compatible)

    live: set[str] = set()
    worklist = list(impl_egraph.root_eclasses)
    while worklist:
        eclass = worklist.pop()
        if eclass in live:
            continue
        live.add(eclass)
        for node_name in impl_egraph.eclasses[eclass]["enodes"]:
            if node_name in compatible:
                worklist.extend(impl_egraph.enodes[node_name]["children"])

    impl_egraph.enodes = {
        name: node
        for name, node in impl_egraph.enodes.items()
        if name in compatible and node["eclass"] in live
    }
    impl_egraph.eclasses = {
        name: data for name, data in impl_egraph.eclasses.items() if name in live
    }
    for data in impl_egraph.eclasses.values():
        data["enodes"] = [name for name in data["enodes"] if name in impl_egraph.enodes]
        if not data["enodes"]:
            raise ValueError(
                f"Acyclic projection removed every producer for {data['name']}"
            )

    impl_egraph.id_to_eclass = {
        value_id: eclass
        for value_id, eclass in impl_egraph.id_to_eclass.items()
        if eclass in live
    }
    impl_egraph.unimplemented_enodes = {
        eclass: nodes
        for eclass, nodes in impl_egraph.unimplemented_enodes.items()
        if eclass in live
    }
    impl_egraph.literal_values = {
        name: value
        for name, value in impl_egraph.literal_values.items()
        if name in impl_egraph.enodes
    }

    return AcyclicProjectionStats(
        eclasses_before=eclasses_before,
        eclasses_after=len(impl_egraph.eclasses),
        enodes_before=enodes_before,
        enodes_after=len(impl_egraph.enodes),
        rank_rejected_enodes=rank_rejected,
        cyclic_sccs=len(cyclic_components),
        largest_cyclic_scc=max(
            (len(components[index]) for index in cyclic_components), default=0
        ),
    )


class ImplEGraph:
    @dataclass
    class ImplENode(TypedDict):
        name: str
        impl: str
        children: List[str]
        eclass: str

    @dataclass
    class ImplEClass(TypedDict):
        name: str
        id: Optional[int]
        dtype: Optional[Attribute]
        enodes: List[str]

    enodes: Dict[str, ImplENode]
    eclasses: Dict[str, ImplEClass]
    root_eclasses: List[str]
    id_to_eclass: Dict[int, str]
    id_to_type: Dict[int, Attribute]
    unimplemented_enodes: Dict[str, List[str]]
    ids_by_result_eclass: Dict[str, List[int]]
    literal_values: Dict[str, Tuple[str, int | float]]
    max_id: int

    def _get_boxed_inner(self, node_name: str, egraph_dict: EGraphDict) -> str:
        name = egraph_dict["nodes"][node_name]["op"].strip('"').rstrip('"')
        if name.startswith("Boxed(") and name.endswith(")"):
            name = name[len("Boxed(") : -1].strip('"').rstrip('"')
        return name

    def _get_args(self, node_name: str, egraph_dict: EGraphDict) -> List[str]:
        vec_node = egraph_dict["nodes"][node_name]
        assert vec_node["op"] == "Vec"
        return [egraph_dict["nodes"][child]["eclass"] for child in vec_node["children"]]

    def _add_impl_node(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ):
        impl = self._get_boxed_inner(node_json["children"][0], egraph_dict)
        args = self._get_args(node_json["children"][1], egraph_dict)
        eclass = node_json["eclass"]
        impl_enode = self.ImplENode(
            name=node_name, impl=impl, children=args, eclass=eclass
        )
        self.enodes[node_name] = impl_enode
        assert eclass in self.eclasses
        self.eclasses[eclass]["enodes"].append(node_name)

    def _add_arg_node(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ):
        impl = "arg"
        args: List[str] = []
        eclass = node_json["eclass"]
        impl_enode = self.ImplENode(
            name=node_name, impl=impl, children=args, eclass=eclass
        )
        self.enodes[node_name] = impl_enode
        assert eclass in self.eclasses
        self.eclasses[eclass]["enodes"].append(node_name)

    def _add_lit_node(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ):
        impl = "lit"
        args: List[str] = []
        eclass = node_json["eclass"]
        impl_enode = self.ImplENode(
            name=node_name, impl=impl, children=args, eclass=eclass
        )
        self.enodes[node_name] = impl_enode
        assert eclass in self.eclasses
        self.eclasses[eclass]["enodes"].append(node_name)

        literal_node = egraph_dict["nodes"][node_json["children"][0]]
        literal_kind = literal_node["op"].removeprefix("LitTerm.")
        if literal_kind not in ("int", "float"):
            return
        primitive_node = egraph_dict["nodes"][literal_node["children"][0]]
        raw_value = primitive_node["op"]
        value: int | float
        if literal_kind == "int":
            value = int(raw_value)
        else:
            if raw_value.startswith("Boxed(OrderedFloat(") and raw_value.endswith("))"):
                raw_value = raw_value[len("Boxed(OrderedFloat(") : -2]
            elif raw_value.startswith("OrderedFloat(") and raw_value.endswith(")"):
                raw_value = raw_value[len("OrderedFloat(") : -1]
            value = float(raw_value)
        self.literal_values[node_name] = (literal_kind, value)

    def _add_unimplemented_node(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ):
        eclass = node_json["eclass"]
        if eclass not in self.unimplemented_enodes:
            self.unimplemented_enodes[eclass] = []
        self.unimplemented_enodes[eclass].append(node_name)

    def _add_impl_eclass(self, class_name: str, class_json: EClassDict):
        self.eclasses[class_name] = self.ImplEClass(
            name=class_name, id=None, dtype=None, enodes=[]
        )

    def _split_id_of(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ) -> Tuple[List[int], str, str]:
        assert node_json["op"] == "id_of"
        node = node_json["children"][0]
        cls = egraph_dict["nodes"][node]["eclass"]
        result_eclass = node_json["eclass"]
        ids = self.ids_by_result_eclass.get(result_eclass, [])
        if not ids:
            raise ValueError(f"No SSA IDs found for {node_name}")
        return ids, node, cls

    def _mark_impl_eclass(self, ids: List[int], node: str, cls: str):
        assert cls in self.eclasses
        id = min(ids)
        current_id = self.eclasses[cls]["id"]
        if current_id is None:
            self.eclasses[cls]["id"] = id
        else:
            self.eclasses[cls]["id"] = min(current_id, id)
        self.max_id = max(self.max_id, *ids)
        for original_id in ids:
            self.id_to_eclass[original_id] = cls

    def _get_node_dtype(
        self, node_name: str, node_json: ENodeDict, egraph_dict: EGraphDict
    ) -> Optional[Attribute]:
        last_child_name = node_json["children"][-1]
        return type_string_to_xdsl_type(
            self._get_boxed_inner(last_child_name, egraph_dict)
        )

    def _set_eclass_dtype(self, eclass_name: str, dtype: Attribute):
        if self.eclasses[eclass_name]["dtype"] is not None:
            assert self.eclasses[eclass_name]["dtype"] == dtype
        else:
            self.eclasses[eclass_name]["dtype"] = dtype

    def __init__(
        self,
        egraph_dict: EGraphDict,
        func_transform: FuncToTerms,
        require_all_implemented: bool = True,
    ):
        self.enodes = {}
        self.eclasses = {}
        self.root_eclasses = []
        self.id_to_eclass = {}
        self.id_to_type = {}
        self.unimplemented_enodes = {}
        self.literal_values = {}
        id_result_eclasses = {
            node_json["eclass"]
            for node_json in egraph_dict["nodes"].values()
            if node_json["op"] == "id_of"
        }
        self.ids_by_result_eclass = {}
        for node_json in egraph_dict["nodes"].values():
            result_eclass = node_json["eclass"]
            if result_eclass not in id_result_eclasses or node_json["op"] != "Vec":
                continue
            self.ids_by_result_eclass.setdefault(result_eclass, []).extend(
                int(egraph_dict["nodes"][child]["eclass"].removeprefix("i64-"))
                for child in node_json["children"]
            )
        self.max_id = 0

        for class_name, class_json in egraph_dict["class_data"].items():
            class_ty = class_json["type"]
            if class_ty == "Term":
                self._add_impl_eclass(class_name, class_json)

        for node_name, node_json in egraph_dict["nodes"].items():
            op = node_json["op"]
            if op.startswith("Term."):
                op = op[len("Term.") :]
                if op.startswith("impl"):
                    self._add_impl_node(node_name, node_json, egraph_dict)
                elif op.startswith("arg"):
                    self._add_arg_node(node_name, node_json, egraph_dict)
                elif op.startswith("lit"):
                    self._add_lit_node(node_name, node_json, egraph_dict)
                else:
                    self._add_unimplemented_node(node_name, node_json, egraph_dict)
                dtype = self._get_node_dtype(node_name, node_json, egraph_dict)
                if dtype is not None:
                    self._set_eclass_dtype(node_json["eclass"], dtype)
            elif op.startswith("id_of"):
                ids, node, cls = self._split_id_of(node_name, node_json, egraph_dict)
                self._mark_impl_eclass(ids, node, cls)

            else:
                pass

        for eclass_name, eclass_data in self.eclasses.items():
            if eclass_data["id"] is None:
                self.max_id += 1
                eclass_data["id"] = self.max_id
                self.id_to_eclass[self.max_id] = eclass_name
            final_id = eclass_data["id"]
            assert final_id is not None
            dtype = eclass_data["dtype"]
            if final_id not in self.id_to_type and dtype is not None:
                self.id_to_type[final_id] = dtype
            else:
                assert self.id_to_type[final_id] == dtype

        for output_term in func_transform.output_terms:
            output_id = func_transform.get_id_of_term(output_term)
            if output_id is not None:
                self.root_eclasses.append(self.id_to_eclass[output_id])
            else:
                raise ValueError(f"output_id is not found for {output_term}")

        def childrens(enode_name: str) -> str:
            enode = self.enodes[enode_name]
            return ", ".join([child for child in enode["children"]])

        for eclass_name, eclass_data in self.eclasses.items():
            id = eclass_data["id"]
            assert id is not None
            enodes = eclass_data["enodes"]
            if len(enodes) == 0:
                if require_all_implemented:
                    unimplemented = ", ".join(
                        self.unimplemented_enodes.get(eclass_name, [])
                    )
                    raise ValueError(
                        f"Eclass {id} {eclass_name} has no impl-enodes, unimplemented enodes: {unimplemented}"
                    )
                continue
            enode_str = ", ".join(
                [
                    f"{enode_name} {{{childrens(enode_name)}}}"
                    for enode_name in eclass_data["enodes"]
                ]
            )
            if id in func_transform.id_to_ssa:
                ssa = func_transform.id_to_ssa[id]
                dbg_print(
                    DebugMode.EGRAPH,
                    f"Eclass {id} {eclass_name}: {enode_str}; Op: {ssa.owner if isinstance(ssa.owner, Operation) else 'BlockArg'}",
                )
            else:
                dbg_print(
                    DebugMode.EGRAPH,
                    f"Eclass {id} {eclass_name}: {enode_str}; Generated by rewrites",
                )

    def __str__(self):
        dct = {
            "enodes": self.enodes,
            "eclasses": self.eclasses,
            "root_eclasses": self.root_eclasses,
        }
        return json.dumps(dct, indent=2)
