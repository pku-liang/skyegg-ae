from enum import Enum
from typing import List

class DebugMode(Enum):
    COMMON = "COMMON"
    IR = "IR"
    EGRAPH = "EGRAPH"
    SCHEDULER = "SCHEDULER"
    CHAINING = "CHAINING"

    def __str__(self):
        return self.value

class Debugger:
    debug_modes: List[DebugMode] = []
    def enable_debug_mode(self, debug_mode: DebugMode):
        if debug_mode not in self.debug_modes:
            self.debug_modes.append(debug_mode)
    def debug_mode_enabled(self, debug_mode: DebugMode) -> bool:
        return debug_mode in self.debug_modes
    def debug_print(self, debug_mode: DebugMode, *args, **kwargs):
        if debug_mode in self.debug_modes:
            print(f"{debug_mode}: ", end="")
            print(*args, **kwargs)


DEBUGGER = Debugger()

def dbg_print(debug_mode: DebugMode, *args, **kwargs):
    DEBUGGER.debug_print(debug_mode, *args, **kwargs)
    
