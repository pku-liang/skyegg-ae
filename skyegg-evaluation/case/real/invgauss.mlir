#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>) -> f32, sym_name = "liquid_invgauss"}> ({
  ^bb0(%arg0: memref<16xf32>):
    %0 = "arith.constant"() <{value = 1.500000e+00 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %3:2 = "affine.for"(%1, %2) ({
    ^bb0(%arg1: index, %arg2: f32, %arg3: f32):
      %7 = "affine.load"(%arg0, %arg1) {map = #map} : (memref<16xf32>, index) -> f32
      %8 = "arith.subf"(%7, %1) : (f32, f32) -> f32
      %9 = "arith.mulf"(%8, %8) : (f32, f32) -> f32
      %10 = "arith.mulf"(%arg2, %arg2) : (f32, f32) -> f32
      %11 = "arith.divf"(%9, %10) : (f32, f32) -> f32
      %12 = "arith.addf"(%arg3, %11) : (f32, f32) -> f32
      %13 = "arith.mulf"(%arg2, %0) : (f32, f32) -> f32
      "affine.yield"(%13, %12) : (f32, f32) -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : (f32, f32) -> (f32, f32)
    %4 = "arith.negf"(%3#1) : (f32) -> f32
    %5 = "math.exp"(%4) : (f32) -> f32
    %6 = "arith.subf"(%1, %5) : (f32, f32) -> f32
    "func.return"(%6) : (f32) -> ()
  }) : () -> ()
}) : () -> ()
