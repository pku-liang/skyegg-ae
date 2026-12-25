#map = affine_map<() -> ()>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<(d0) -> (d0 + 1)>
#map3 = affine_map<() -> (15)>
#map4 = affine_map<(d0) -> (d0)>
#map5 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>) -> (), sym_name = "softmax"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>):
    %0 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %1 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<f32>
    %2 = "llvm.mlir.undef"() : () -> f32
    "affine.store"(%2, %1) {map = #map} : (f32, memref<f32>) -> ()
    %3 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<f32>
    %4 = "affine.load"(%arg0) {map = #map1} : (memref<16xf32>) -> f32
    "affine.store"(%4, %3) {map = #map} : (f32, memref<f32>) -> ()
    "affine.for"() ({
    ^bb0(%arg2: index):
      %7 = "affine.load"(%arg0, %arg2) {map = #map2} : (memref<16xf32>, index) -> f32
      %8 = "affine.load"(%3) {map = #map} : (memref<f32>) -> f32
      %9 = "arith.cmpf"(%7, %8) <{predicate = 2 : i64}> : (f32, f32) -> i1
      "scf.if"(%9) ({
        %10 = "affine.load"(%arg0, %arg2) {map = #map2} : (memref<16xf32>, index) -> f32
        "affine.store"(%10, %3) {map = #map} : (f32, memref<f32>) -> ()
        "scf.yield"() : () -> ()
      }, {
      }) : (i1) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map3} : () -> ()
    "affine.store"(%0, %1) {map = #map} : (f32, memref<f32>) -> ()
    %5 = "affine.load"(%3) {map = #map} : (memref<f32>) -> f32
    "affine.for"() ({
    ^bb0(%arg2: index):
      %7 = "affine.load"(%arg0, %arg2) {map = #map4} : (memref<16xf32>, index) -> f32
      %8 = "arith.subf"(%7, %5) : (f32, f32) -> f32
      %9 = "math.exp"(%8) : (f32) -> f32
      "affine.store"(%9, %arg1, %arg2) {map = #map4} : (f32, memref<16xf32>, index) -> ()
      %10 = "affine.load"(%1) {map = #map} : (memref<f32>) -> f32
      %11 = "arith.addf"(%10, %9) : (f32, f32) -> f32
      "affine.store"(%11, %1) {map = #map} : (f32, memref<f32>) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map5} : () -> ()
    %6 = "affine.load"(%1) {map = #map} : (memref<f32>) -> f32
    "affine.for"() ({
    ^bb0(%arg2: index):
      %7 = "affine.load"(%arg1, %arg2) {map = #map4} : (memref<16xf32>, index) -> f32
      %8 = "arith.divf"(%7, %6) : (f32, f32) -> f32
      "affine.store"(%8, %arg1, %arg2) {map = #map4} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map5} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
