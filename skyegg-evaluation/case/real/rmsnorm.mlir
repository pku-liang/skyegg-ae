#map = affine_map<() -> ()>
#map1 = affine_map<(d0) -> (d0)>
#map2 = affine_map<() -> (0)>
#map3 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>, memref<16xf32>) -> (), sym_name = "rmsnorm"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>, %arg2: memref<16xf32>):
    %0 = "arith.constant"() <{value = 1.600000e+01 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 9.99999974E-6 : f32}> : () -> f32
    %3 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<f32>
    "affine.store"(%1, %3) {map = #map} : (f32, memref<f32>) -> ()
    "affine.for"() ({
    ^bb0(%arg3: index):
      %8 = "affine.load"(%arg0, %arg3) {map = #map1} : (memref<16xf32>, index) -> f32
      %9 = "arith.mulf"(%8, %8) : (f32, f32) -> f32
      %10 = "affine.load"(%3) {map = #map} : (memref<f32>) -> f32
      %11 = "arith.addf"(%10, %9) : (f32, f32) -> f32
      "affine.store"(%11, %3) {map = #map} : (f32, memref<f32>) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    %4 = "affine.load"(%3) {map = #map} : (memref<f32>) -> f32
    %5 = "arith.divf"(%4, %0) : (f32, f32) -> f32
    %6 = "arith.addf"(%5, %2) : (f32, f32) -> f32
    %7 = "math.sqrt"(%6) : (f32) -> f32
    "affine.store"(%7, %3) {map = #map} : (f32, memref<f32>) -> ()
    "affine.for"() ({
    ^bb0(%arg3: index):
      %8 = "affine.load"(%arg1, %arg3) {map = #map1} : (memref<16xf32>, index) -> f32
      %9 = "affine.load"(%arg0, %arg3) {map = #map1} : (memref<16xf32>, index) -> f32
      %10 = "arith.divf"(%9, %7) : (f32, f32) -> f32
      %11 = "arith.mulf"(%8, %10) : (f32, f32) -> f32
      "affine.store"(%11, %arg2, %arg3) {map = #map1} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
