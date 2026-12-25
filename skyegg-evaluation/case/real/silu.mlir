#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>) -> (), sym_name = "silu"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>):
    %0 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    "affine.for"() ({
    ^bb0(%arg2: index):
      %1 = "affine.load"(%arg0, %arg2) {map = #map} : (memref<16xf32>, index) -> f32
      %2 = "arith.negf"(%1) : (f32) -> f32
      %3 = "math.exp"(%2) : (f32) -> f32
      %4 = "arith.addf"(%3, %0) : (f32, f32) -> f32
      %5 = "arith.divf"(%1, %4) : (f32, f32) -> f32
      "affine.store"(%5, %arg1, %arg2) {map = #map} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
