#map = affine_map<() -> ()>
#map1 = affine_map<(d0) -> (d0)>
#map2 = affine_map<() -> (0)>
#map3 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>, memref<16xf32>, memref<16xf32>) -> (), sym_name = "layernorm"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>, %arg2: memref<16xf32>, %arg3: memref<16xf32>):
    %0 = "arith.constant"() <{value = 1.600000e+01 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 9.99999974E-6 : f32}> : () -> f32
    %3 = "llvm.mlir.undef"() : () -> f32
    %4 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<f32>
    "affine.store"(%3, %4) {map = #map} : (f32, memref<f32>) -> ()
    %5 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<f32>
    "affine.store"(%1, %5) {map = #map} : (f32, memref<f32>) -> ()
    "affine.for"() ({
    ^bb0(%arg4: index):
      %12 = "affine.load"(%arg0, %arg4) {map = #map1} : (memref<16xf32>, index) -> f32
      %13 = "affine.load"(%5) {map = #map} : (memref<f32>) -> f32
      %14 = "arith.addf"(%13, %12) : (f32, f32) -> f32
      "affine.store"(%14, %5) {map = #map} : (f32, memref<f32>) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    %6 = "affine.load"(%5) {map = #map} : (memref<f32>) -> f32
    %7 = "arith.divf"(%6, %0) : (f32, f32) -> f32
    "affine.store"(%7, %5) {map = #map} : (f32, memref<f32>) -> ()
    "affine.store"(%1, %4) {map = #map} : (f32, memref<f32>) -> ()
    "affine.for"() ({
    ^bb0(%arg4: index):
      %12 = "affine.load"(%arg0, %arg4) {map = #map1} : (memref<16xf32>, index) -> f32
      %13 = "arith.subf"(%12, %7) : (f32, f32) -> f32
      %14 = "arith.mulf"(%13, %13) : (f32, f32) -> f32
      %15 = "affine.load"(%4) {map = #map} : (memref<f32>) -> f32
      %16 = "arith.addf"(%15, %14) : (f32, f32) -> f32
      "affine.store"(%16, %4) {map = #map} : (f32, memref<f32>) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    %8 = "affine.load"(%4) {map = #map} : (memref<f32>) -> f32
    %9 = "arith.divf"(%8, %0) : (f32, f32) -> f32
    "affine.store"(%9, %4) {map = #map} : (f32, memref<f32>) -> ()
    %10 = "arith.addf"(%9, %2) : (f32, f32) -> f32
    %11 = "math.sqrt"(%10) : (f32) -> f32
    "affine.for"() ({
    ^bb0(%arg4: index):
      %12 = "affine.load"(%arg1, %arg4) {map = #map1} : (memref<16xf32>, index) -> f32
      %13 = "affine.load"(%arg0, %arg4) {map = #map1} : (memref<16xf32>, index) -> f32
      %14 = "arith.subf"(%13, %7) : (f32, f32) -> f32
      %15 = "arith.divf"(%14, %11) : (f32, f32) -> f32
      %16 = "arith.mulf"(%12, %15) : (f32, f32) -> f32
      %17 = "affine.load"(%arg2, %arg4) {map = #map1} : (memref<16xf32>, index) -> f32
      %18 = "arith.addf"(%16, %17) : (f32, f32) -> f32
      "affine.store"(%18, %arg3, %arg4) {map = #map1} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
