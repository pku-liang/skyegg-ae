#map = affine_map<() -> (0)>
#map1 = affine_map<()[s0] -> (s0)>
"builtin.module"() ({
  "func.func"() <{function_type = (f32, i32) -> f32, sym_name = "lngammaf"}> ({
  ^bb0(%arg0: f32, %arg1: i32):
    %0 = "arith.constant"() <{value = 3.600000e+02 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 1.200000e+01 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 6.280000e+00 : f32}> : () -> f32
    %3 = "arith.constant"() <{value = 5.000000e-01 : f32}> : () -> f32
    %4 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %5 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %6 = "arith.index_cast"(%arg1) : (i32) -> index
    %7:2 = "affine.for"(%6, %5, %arg0) ({
    ^bb0(%arg2: index, %arg3: f32, %arg4: f32):
      %24 = "math.log"(%arg4) : (f32) -> f32
      %25 = "arith.subf"(%arg3, %24) : (f32, f32) -> f32
      %26 = "arith.addf"(%arg4, %4) : (f32, f32) -> f32
      "affine.yield"(%25, %26) : (f32, f32) -> ()
    }) {lower_bound = #map, step = 1 : index, upper_bound = #map1} : (index, f32, f32) -> (f32, f32)
    %8 = "arith.divf"(%2, %7#1) : (f32, f32) -> f32
    %9 = "math.log"(%8) : (f32) -> f32
    %10 = "arith.mulf"(%9, %3) : (f32, f32) -> f32
    %11 = "arith.addf"(%7#0, %10) : (f32, f32) -> f32
    %12 = "math.log"(%7#1) : (f32) -> f32
    %13 = "arith.subf"(%12, %4) : (f32, f32) -> f32
    %14 = "arith.mulf"(%7#1, %13) : (f32, f32) -> f32
    %15 = "arith.addf"(%11, %14) : (f32, f32) -> f32
    %16 = "arith.mulf"(%7#1, %1) : (f32, f32) -> f32
    %17 = "arith.divf"(%4, %16) : (f32, f32) -> f32
    %18 = "arith.mulf"(%7#1, %0) : (f32, f32) -> f32
    %19 = "arith.mulf"(%18, %7#1) : (f32, f32) -> f32
    %20 = "arith.mulf"(%19, %7#1) : (f32, f32) -> f32
    %21 = "arith.divf"(%4, %20) : (f32, f32) -> f32
    %22 = "arith.subf"(%17, %21) : (f32, f32) -> f32
    %23 = "arith.addf"(%15, %22) : (f32, f32) -> f32
    "func.return"(%23) : (f32) -> ()
  }) : () -> ()
}) : () -> ()
