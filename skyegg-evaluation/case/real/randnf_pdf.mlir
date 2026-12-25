"builtin.module"() ({
  "func.func"() <{function_type = (f32, f32, f32) -> f32, sym_name = "randnf_pdf"}> ({
  ^bb0(%arg0: f32, %arg1: f32, %arg2: f32):
    %0 = "arith.constant"() <{value = 6.280000e+00 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 2.000000e+00 : f32}> : () -> f32
    %2 = "arith.subf"(%arg0, %arg1) : (f32, f32) -> f32
    %3 = "arith.mulf"(%arg2, %arg2) : (f32, f32) -> f32
    %4 = "arith.negf"(%2) : (f32) -> f32
    %5 = "arith.mulf"(%4, %2) : (f32, f32) -> f32
    %6 = "arith.mulf"(%3, %1) : (f32, f32) -> f32
    %7 = "arith.divf"(%5, %6) : (f32, f32) -> f32
    %8 = "math.exp"(%7) : (f32) -> f32
    %9 = "arith.mulf"(%3, %0) : (f32, f32) -> f32
    %10 = "math.sqrt"(%9) : (f32) -> f32
    %11 = "arith.divf"(%8, %10) : (f32, f32) -> f32
    "func.return"(%11) : (f32) -> ()
  }) : () -> ()
}) : () -> ()
