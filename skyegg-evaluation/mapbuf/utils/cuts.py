"""Cut representation used by the typed static-DFG flow.

The legacy LUT6 flow used an unordered set of leaves.  Static operator cuts are
port aware, so their order and complete timing characterization are part of the
identity.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Cut:
    root: str
    leaves: tuple[str, ...]
    impl: str
    function: str
    input_delays: tuple[float, ...]
    output_delay: float
    latency: int

    def __init__(
        self,
        root: str,
        leaves,
        *,
        impl: str,
        function: str,
        input_delays,
        output_delay: float,
        latency: int,
    ) -> None:
        ordered_leaves = tuple(leaves)
        ordered_delays = tuple(float(value) for value in input_delays)
        if len(ordered_leaves) != len(ordered_delays):
            raise ValueError("Cut leaves and input_delays must have equal length")
        if not impl or not function:
            raise ValueError("A typed DFG cut requires impl and function")
        if latency < 0:
            raise ValueError("Cut latency cannot be negative")
        object.__setattr__(self, "root", root)
        object.__setattr__(self, "leaves", ordered_leaves)
        object.__setattr__(self, "impl", impl)
        object.__setattr__(self, "function", function)
        object.__setattr__(self, "input_delays", ordered_delays)
        object.__setattr__(self, "output_delay", float(output_delay))
        object.__setattr__(self, "latency", int(latency))

    def __str__(self) -> str:
        return (
            f"{self.root}->{','.join(self.leaves)}"
            f"[{self.impl}:{self.function}:L{self.latency}]"
        )

    def size(self) -> int:
        return len(self.leaves)
