from dataclasses import dataclass
from typing import List

from ..common.base import HWIP


@dataclass
class TennmMacIP(HWIP):
    """Agilex 7 DSP block via the ``tennm_mac`` primitive (Altera)."""

    mode: str
    has_preadder: bool
    latency: int
    ports_used: dict
    enabled_tiers: set
    module_name: str
    config_name: str
    packed: bool = False

    def get_latency(self) -> int:
        return self.latency

    def get_resource_name(self) -> str:
        return f"dsp_{self.mode}_{'preadd' if self.has_preadder else 'nopreadd'}"

    def get_ip_name(self) -> str:
        return f"{self.get_resource_name()}_lat{self.latency}"

    @classmethod
    def from_sched_attr_name(cls, lib_name: str, sched_attr_name: str, module_name: str) -> 'TennmMacIP':
        """Parse TennmMac_{mode}_{preadder|nopreadder}_{expr} / tier{...}."""
        if not lib_name.startswith('TennmMac_'):
            raise ValueError(f"Invalid lib_name: {lib_name}. Expected: 'TennmMac_{{mode}}_{{preadder|nopreadder}}_{{expr}}'")
        rest = lib_name[len('TennmMac_'):]
        mode = None
        for cand in ('m18x18_full', 'm18x18_sumof2'):
            if rest.startswith(cand + '_'):
                mode = cand
                remainder = rest[len(cand) + 1:]
                break
        if mode is None:
            raise ValueError(f"Unknown altera DSP mode in {lib_name}. Expected m18x18_full|m18x18_sumof2")
        if remainder.startswith('preadder_'):
            has_preadder = True
            expr = remainder[len('preadder_'):]
        elif remainder.startswith('nopreadder_'):
            has_preadder = False
            expr = remainder[len('nopreadder_'):]
        else:
            raise ValueError(f"Invalid lib_name: {lib_name}. Expected '..._{{preadder|nopreadder}}_{{expr}}'")

        packed = expr.endswith('_x2')
        if packed:
            expr = expr[: -len('_x2')]

        if sched_attr_name.endswith('tier_0'):
            latency = 0
            enabled_tiers = set()
        elif sched_attr_name.startswith('preadder_tier'):
            enabled_tiers = set(sched_attr_name.split('_')[2:])
            latency = len(enabled_tiers)
        elif sched_attr_name.startswith('no_preadder_tier'):
            enabled_tiers = set(sched_attr_name.split('_')[3:])
            latency = len(enabled_tiers)
        else:
            raise ValueError(f"Invalid sched_attr_name: {sched_attr_name}")

        ports_used = {
            "A": "A" in expr, "B": "B" in expr, "C": "C" in expr, "D": "D" in expr,
        }
        return cls(
            mode=mode, has_preadder=has_preadder, latency=latency,
            ports_used=ports_used, enabled_tiers=enabled_tiers,
            module_name=module_name, config_name=f"dsp_{mode}_lat{latency}",
            packed=packed,
        )

    def _pipeline_params(self) -> tuple[str, str, str, str]:
        """Map enabled_tiers -> (input_pipeline_clken, second_pipeline_clken, output_clken, port_clken) following the DSP profiling."""
        tiers = self.enabled_tiers
        if not tiers:
            return "no_reg", "no_reg", "no_reg", "no_reg"
        input_pipe = "0" if "3" in tiers else "no_reg"
        second_pipe = "0" if "2" in tiers else "no_reg"
        port_clken = "0"
        out_clken = "0"
        return input_pipe, second_pipe, out_clken, port_clken

    def gen_tcl(self) -> str:
        """Quartus IP Tcl — none; tennm_mac is a primitive auto-resolved by Quartus."""
        return ""

    def gen_verilog(self, instance_name: str = "uut",
                    inputs: List[str] | None = None,
                    outputs: List[str] | None = None,
                    clock_signal: str = "clk") -> str:
        """Quartus Verilog instantiation — tennm_mac primitive."""
        inputs = inputs or []
        outputs = outputs or []
        inp_pipe, snd_pipe, out_clk, port_clk = self._pipeline_params()

        if self.packed:
            if len(inputs) < 4 or len(outputs) < 2:
                raise ValueError(f"Packed TennmMacIP needs 4 inputs / 2 outputs, got {len(inputs)}/{len(outputs)}")
            params = [
                '.operation_mode("m18x18_full")',
                '.clear_type("none")',
                '.ax_width(16)', '.ax_s_width(0)', '.signed_max("false")',
                '.ay_scan_in_width(16)', '.ay_s_width(0)', '.signed_may("false")',
                '.bx_width(16)', '.by_width(16)',
                '.operand_source_may("input")', '.az_width(0)',
                '.result_a_width(32)', '.result_b_width(32)',
                f'.input_pipeline_clken("{inp_pipe}")',
                f'.second_pipeline_clken("{snd_pipe}")',
                f'.output_clken("{out_clk}")',
            ]
            for p in ("ax", "ay_scan_in", "bx", "by"):
                params.append(f'.{p}_clken("{port_clk}")')
            params += ['.az_clken("no_reg")', '.enable_clr0("false")', '.enable_clr1("false")']
            conn = [f'.clk({clock_signal})', ".ena(3'b001)", ".clr(2'b00)"]
            conn += [f'.ax({inputs[0]})', f'.ay({inputs[1]})', f'.resulta({outputs[0]})']
            conn += [f'.bx({inputs[2]})', f'.by({inputs[3]})', f'.resultb({outputs[1]})']
            conn += ['.az()', '.bz()', '.chainin()', '.negate()', '.accumulate()', '.loadconst()',
                     '.coefsela()', '.coefselb()', '.scanin()', '.scanout()', '.chainout()',
                     '.disable_scanin()', '.disable_chainout()',
                     '.cx()', '.cy()', '.dx()', '.dy()', '.dfxlfsrena()', '.dfxmisrena()']
            return "tennm_mac #(\n    " + ",\n    ".join(params) + f"\n) {instance_name} (\n    " + ",\n    ".join(conn) + "\n);"

        in_map = {"A": None, "B": None, "C": None, "D": None}
        if self.has_preadder:
            for p, i in (("A", 0), ("D", 1), ("B", 2)):
                if self.ports_used.get(p) and i < len(inputs):
                    in_map[p] = inputs[i]
        else:
            for i, p in enumerate(("A", "B", "C", "D")):
                if self.ports_used.get(p) and i < len(inputs):
                    in_map[p] = inputs[i]
        out = outputs[0] if outputs else "p"

        bottom_active = self.mode == 'm18x18_full' or (self.mode == 'm18x18_sumof2' and not self.has_preadder)
        bxw = 16 if bottom_active else 0

        params = [
            f'.operation_mode("{self.mode}")',
            '.clear_type("none")',
            '.ax_width(16)', '.ax_s_width(0)', '.signed_max("false")',
            '.ay_scan_in_width(16)', '.ay_s_width(0)', '.signed_may("false")',
        ]
        if self.has_preadder:
            params += ['.operand_source_may("preadder")', '.az_width(16)', '.preadder_subtract_a("false")']
        else:
            params += ['.operand_source_may("input")', '.az_width(0)']
        params += [f'.bx_width({bxw})', f'.by_width({bxw})']
        params += ['.result_a_width(32)', '.result_b_width(32)' if self.mode == 'm18x18_full' else '.result_b_width(0)']
        params += [
            f'.input_pipeline_clken("{inp_pipe}")',
            f'.second_pipeline_clken("{snd_pipe}")',
            f'.output_clken("{out_clk}")',
        ]
        for p in ("ax", "ay_scan_in", "bx", "by"):
            params.append(f'.{p}_clken("{port_clk}")')
        params.append(f'.az_clken("{port_clk}")' if self.has_preadder else '.az_clken("no_reg")')
        params += ['.enable_clr0("false")', '.enable_clr1("false")']

        conn = [f'.clk({clock_signal})', ".ena(3'b001)", ".clr(2'b00)"]
        if self.has_preadder:
            conn += [f'.ax({in_map["B"]})', f'.ay({in_map["A"]})', f'.az({in_map["D"]})', f'.resulta({out})']
        else:
            conn += [f'.ax({in_map["A"]})', f'.ay({in_map["B"]})', f'.resulta({out})']
        if self.mode == 'm18x18_sumof2' and not self.has_preadder:
            conn += [f'.bx({in_map["C"]})', f'.by({in_map["D"]})']
        elif bottom_active:
            conn += ['.bx(16\'d0)', '.by(16\'d0)']
        else:
            conn += ['.bx()', '.by()']
        conn += ['.chainin()', '.negate()', '.accumulate()', '.loadconst()',
                 '.coefsela()', '.coefselb()', '.scanin()', '.scanout()', '.chainout()',
                 '.disable_scanin()', '.disable_chainout()',
                 '.cx()', '.cy()', '.dx()', '.dy()', '.dfxlfsrena()', '.dfxmisrena()']

        return "tennm_mac #(\n    " + ",\n    ".join(params) + f"\n) {instance_name} (\n    " + ",\n    ".join(conn) + "\n);"

    def gen_verilog_packed(self, instance_name: str = "uut",
                           inputs1: List[str] | None = None, outputs1: List[str] | None = None,
                           inputs2: List[str] | None = None, outputs2: List[str] | None = None,
                           clock_signal: str = "clk") -> str:
        """Pack two independent A*B single multiplies into ONE m18x18_full block."""
        a1, b1 = inputs1[0], inputs1[1]
        a2, b2 = inputs2[0], inputs2[1]
        out1, out2 = outputs1[0], outputs2[0]
        inp_pipe, snd_pipe, out_clk, port_clk = self._pipeline_params()

        params = [
            '.operation_mode("m18x18_full")',
            '.clear_type("none")',
            '.ax_width(16)', '.ax_s_width(0)', '.signed_max("false")',
            '.ay_scan_in_width(16)', '.ay_s_width(0)', '.signed_may("false")',
            '.bx_width(16)', '.by_width(16)',
            '.operand_source_may("input")', '.az_width(0)',
            '.result_a_width(32)', '.result_b_width(32)',
            f'.input_pipeline_clken("{inp_pipe}")',
            f'.second_pipeline_clken("{snd_pipe}")',
            f'.output_clken("{out_clk}")',
        ]
        for p in ("ax", "ay_scan_in", "bx", "by"):
            params.append(f'.{p}_clken("{port_clk}")')
        params += ['.az_clken("no_reg")', '.enable_clr0("false")', '.enable_clr1("false")']

        conn = [f'.clk({clock_signal})', ".ena(3'b001)", ".clr(2'b00)"]
        conn += [f'.ax({a1})', f'.ay({b1})', f'.resulta({out1})']
        conn += [f'.bx({a2})', f'.by({b2})', f'.resultb({out2})']
        conn += ['.az()', '.bz()', '.chainin()', '.negate()', '.accumulate()', '.loadconst()',
                 '.coefsela()', '.coefselb()', '.scanin()', '.scanout()', '.chainout()',
                 '.disable_scanin()', '.disable_chainout()',
                 '.cx()', '.cy()', '.dx()', '.dy()', '.dfxlfsrena()', '.dfxmisrena()']

        return "tennm_mac #(\n    " + ",\n    ".join(params) + f"\n) {instance_name} (\n    " + ",\n    ".join(conn) + "\n);"

    def __str__(self) -> str:
        return f"TennmMacIP({self.get_ip_name()})"

    def __repr__(self) -> str:
        return self.__str__()
