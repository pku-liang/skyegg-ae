#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>, memref<16xf32>) -> (), sym_name = "swiglu"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>, %arg2: memref<16xf32>):
    %0 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    "affine.for"() ({
    ^bb0(%arg3: index):
      %1 = "affine.load"(%arg1, %arg3) {map = #map} : (memref<16xf32>, index) -> f32
      %2 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<16xf32>, index) -> f32
      %3 = "arith.negf"(%2) : (f32) -> f32
      %4 = "math.exp"(%3) : (f32) -> f32
      %5 = "arith.addf"(%4, %0) : (f32, f32) -> f32
      %6 = "arith.divf"(%2, %5) : (f32, f32) -> f32
      %7 = "arith.mulf"(%1, %6) : (f32, f32) -> f32
      "affine.store"(%7, %arg2, %arg3) {map = #map} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
