#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<(d0) -> (d0 + 1)>
#map2 = affine_map<(d0) -> (d0 + 2)>
#map3 = affine_map<() -> (0)>
#map4 = affine_map<() -> (118)>
#map5 = affine_map<() -> (40)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<120xi16>, memref<120xi16>) -> (), sym_name = "kernel_jacobi_1d"}> ({
  ^bb0(%arg0: memref<120xi16>, %arg1: memref<120xi16>):
    %0 = "arith.constant"() <{value = 3 : i32}> : () -> i32
    "affine.for"() ({
    ^bb0(%arg2: index):
      "affine.for"() ({
      ^bb0(%arg3: index):
        %1 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<120xi16>, index) -> i16
        %2 = "arith.extsi"(%1) : (i16) -> i32
        %3 = "affine.load"(%arg0, %arg3) {map = #map1} : (memref<120xi16>, index) -> i16
        %4 = "arith.extsi"(%3) : (i16) -> i32
        %5 = "arith.addi"(%2, %4) : (i32, i32) -> i32
        %6 = "affine.load"(%arg0, %arg3) {map = #map2} : (memref<120xi16>, index) -> i16
        %7 = "arith.extsi"(%6) : (i16) -> i32
        %8 = "arith.addi"(%5, %7) : (i32, i32) -> i32
        %9 = "arith.divsi"(%8, %0) : (i32, i32) -> i32
        %10 = "arith.trunci"(%9) : (i32) -> i16
        "affine.store"(%10, %arg1, %arg3) {map = #map1} : (i16, memref<120xi16>, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map3, step = 1 : index, upper_bound = #map4} : () -> ()
      "affine.for"() ({
      ^bb0(%arg3: index):
        %1 = "affine.load"(%arg1, %arg3) {map = #map} : (memref<120xi16>, index) -> i16
        %2 = "arith.extsi"(%1) : (i16) -> i32
        %3 = "affine.load"(%arg1, %arg3) {map = #map1} : (memref<120xi16>, index) -> i16
        %4 = "arith.extsi"(%3) : (i16) -> i32
        %5 = "arith.addi"(%2, %4) : (i32, i32) -> i32
        %6 = "affine.load"(%arg1, %arg3) {map = #map2} : (memref<120xi16>, index) -> i16
        %7 = "arith.extsi"(%6) : (i16) -> i32
        %8 = "arith.addi"(%5, %7) : (i32, i32) -> i32
        %9 = "arith.divsi"(%8, %0) : (i32, i32) -> i32
        %10 = "arith.trunci"(%9) : (i32) -> i16
        "affine.store"(%10, %arg0, %arg3) {map = #map1} : (i16, memref<120xi16>, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map3, step = 1 : index, upper_bound = #map4} : () -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map3, step = 1 : index, upper_bound = #map5} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
