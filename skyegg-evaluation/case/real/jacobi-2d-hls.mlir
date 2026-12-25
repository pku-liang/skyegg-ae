#map = affine_map<(d0, d1) -> (d0 + 1, d1 + 1)>
#map1 = affine_map<(d0, d1) -> (d0 + 1, d1)>
#map2 = affine_map<(d0, d1) -> (d0 + 1, d1 + 2)>
#map3 = affine_map<(d0, d1) -> (d0 + 2, d1 + 1)>
#map4 = affine_map<(d0, d1) -> (d0, d1 + 1)>
#map5 = affine_map<() -> (0)>
#map6 = affine_map<() -> (28)>
#map7 = affine_map<() -> (20)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<30x30xi16>, memref<30x30xi16>) -> (), sym_name = "kernel_jacobi_2d"}> ({
  ^bb0(%arg0: memref<30x30xi16>, %arg1: memref<30x30xi16>):
    %0 = "arith.constant"() <{value = 5 : i32}> : () -> i32
    "affine.for"() ({
    ^bb0(%arg2: index):
      "affine.for"() ({
      ^bb0(%arg3: index):
        "affine.for"() ({
        ^bb0(%arg4: index):
          %1 = "affine.load"(%arg0, %arg3, %arg4) {map = #map} : (memref<30x30xi16>, index, index) -> i16
          %2 = "arith.extsi"(%1) : (i16) -> i32
          %3 = "affine.load"(%arg0, %arg3, %arg4) {map = #map1} : (memref<30x30xi16>, index, index) -> i16
          %4 = "arith.extsi"(%3) : (i16) -> i32
          %5 = "arith.addi"(%2, %4) : (i32, i32) -> i32
          %6 = "affine.load"(%arg0, %arg3, %arg4) {map = #map2} : (memref<30x30xi16>, index, index) -> i16
          %7 = "arith.extsi"(%6) : (i16) -> i32
          %8 = "arith.addi"(%5, %7) : (i32, i32) -> i32
          %9 = "affine.load"(%arg0, %arg3, %arg4) {map = #map3} : (memref<30x30xi16>, index, index) -> i16
          %10 = "arith.extsi"(%9) : (i16) -> i32
          %11 = "arith.addi"(%8, %10) : (i32, i32) -> i32
          %12 = "affine.load"(%arg0, %arg3, %arg4) {map = #map4} : (memref<30x30xi16>, index, index) -> i16
          %13 = "arith.extsi"(%12) : (i16) -> i32
          %14 = "arith.addi"(%11, %13) : (i32, i32) -> i32
          %15 = "arith.divsi"(%14, %0) : (i32, i32) -> i32
          %16 = "arith.trunci"(%15) : (i32) -> i16
          "affine.store"(%16, %arg1, %arg3, %arg4) {map = #map} : (i16, memref<30x30xi16>, index, index) -> ()
          "affine.yield"() : () -> ()
        }) {lower_bound = #map5, step = 1 : index, upper_bound = #map6} : () -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map5, step = 1 : index, upper_bound = #map6} : () -> ()
      "affine.for"() ({
      ^bb0(%arg3: index):
        "affine.for"() ({
        ^bb0(%arg4: index):
          %1 = "affine.load"(%arg1, %arg3, %arg4) {map = #map} : (memref<30x30xi16>, index, index) -> i16
          %2 = "arith.extsi"(%1) : (i16) -> i32
          %3 = "affine.load"(%arg1, %arg3, %arg4) {map = #map1} : (memref<30x30xi16>, index, index) -> i16
          %4 = "arith.extsi"(%3) : (i16) -> i32
          %5 = "arith.addi"(%2, %4) : (i32, i32) -> i32
          %6 = "affine.load"(%arg1, %arg3, %arg4) {map = #map2} : (memref<30x30xi16>, index, index) -> i16
          %7 = "arith.extsi"(%6) : (i16) -> i32
          %8 = "arith.addi"(%5, %7) : (i32, i32) -> i32
          %9 = "affine.load"(%arg1, %arg3, %arg4) {map = #map3} : (memref<30x30xi16>, index, index) -> i16
          %10 = "arith.extsi"(%9) : (i16) -> i32
          %11 = "arith.addi"(%8, %10) : (i32, i32) -> i32
          %12 = "affine.load"(%arg1, %arg3, %arg4) {map = #map4} : (memref<30x30xi16>, index, index) -> i16
          %13 = "arith.extsi"(%12) : (i16) -> i32
          %14 = "arith.addi"(%11, %13) : (i32, i32) -> i32
          %15 = "arith.divsi"(%14, %0) : (i32, i32) -> i32
          %16 = "arith.trunci"(%15) : (i32) -> i16
          "affine.store"(%16, %arg0, %arg3, %arg4) {map = #map} : (i16, memref<30x30xi16>, index, index) -> ()
          "affine.yield"() : () -> ()
        }) {lower_bound = #map5, step = 1 : index, upper_bound = #map6} : () -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map5, step = 1 : index, upper_bound = #map6} : () -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map5, step = 1 : index, upper_bound = #map7} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
