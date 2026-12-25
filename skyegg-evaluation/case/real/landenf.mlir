#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<()[s0] -> (s0)>
"builtin.module"() ({
  "func.func"() <{function_type = (f32, i32, memref<?xf32>) -> (), sym_name = "landenf"}> ({
  ^bb0(%arg0: f32, %arg1: i32, %arg2: memref<?xf32>):
    %0 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %1 = "arith.index_cast"(%arg1) : (i32) -> index
    %2 = "affine.for"(%1, %arg0) ({
    ^bb0(%arg3: index, %arg4: f32):
      %3 = "arith.mulf"(%arg4, %arg4) : (f32, f32) -> f32
      %4 = "arith.subf"(%0, %3) : (f32, f32) -> f32
      %5 = "math.sqrt"(%4) : (f32) -> f32
      %6 = "arith.subf"(%0, %5) : (f32, f32) -> f32
      %7 = "arith.addf"(%5, %0) : (f32, f32) -> f32
      %8 = "arith.divf"(%6, %7) : (f32, f32) -> f32
      "affine.store"(%8, %arg2, %arg3) {map = #map} : (f32, memref<?xf32>, index) -> ()
      "affine.yield"(%8) : (f32) -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : (index, f32) -> f32
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
