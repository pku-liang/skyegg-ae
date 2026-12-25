#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>) -> (), sym_name = "gelu"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>):
    %0 = "arith.constant"() <{value = 5.000000e-01 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 2.000000e+00 : f32}> : () -> f32
    %3 = "arith.constant"() <{value = 4.471500e-02 : f32}> : () -> f32
    %4 = "arith.constant"() <{value = 0.797884583 : f32}> : () -> f32
    "affine.for"() ({
    ^bb0(%arg2: index):
      %5 = "affine.load"(%arg0, %arg2) {map = #map} : (memref<16xf32>, index) -> f32
      %6 = "arith.mulf"(%5, %0) : (f32, f32) -> f32
      %7 = "arith.mulf"(%5, %3) : (f32, f32) -> f32
      %8 = "arith.mulf"(%7, %5) : (f32, f32) -> f32
      %9 = "arith.mulf"(%8, %5) : (f32, f32) -> f32
      %10 = "arith.addf"(%5, %9) : (f32, f32) -> f32
      %11 = "arith.mulf"(%10, %4) : (f32, f32) -> f32
      %12 = "arith.mulf"(%11, %2) : (f32, f32) -> f32
      %13 = "math.exp"(%12) : (f32) -> f32
      %14 = "arith.subf"(%13, %1) : (f32, f32) -> f32
      %15 = "arith.addf"(%13, %1) : (f32, f32) -> f32
      %16 = "arith.divf"(%14, %15) : (f32, f32) -> f32
      %17 = "arith.addf"(%16, %1) : (f32, f32) -> f32
      %18 = "arith.mulf"(%6, %17) : (f32, f32) -> f32
      "affine.store"(%18, %arg1, %arg2) {map = #map} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
