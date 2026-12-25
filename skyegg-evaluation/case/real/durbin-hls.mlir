#map = affine_map<() -> ()>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<(d0, d1) -> (-d0 + d1)>
#map3 = affine_map<(d0) -> (d0)>
#map4 = affine_map<(d0) -> (d0 + 1)>
#map5 = affine_map<() -> (39)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<40xi16>, memref<40xi16>) -> (), sym_name = "kernel_durbin"}> ({
  ^bb0(%arg0: memref<40xi16>, %arg1: memref<40xi16>):
    %0 = "arith.constant"() <{value = 0 : i16}> : () -> i16
    %1 = "arith.constant"() <{value = 1 : i32}> : () -> i32
    %2 = "arith.constant"() <{value = 1 : i16}> : () -> i16
    %3 = "arith.constant"() <{value = 0 : i32}> : () -> i32
    %4 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<i16>
    %5 = "llvm.mlir.undef"() : () -> i16
    "affine.store"(%5, %4) {map = #map} : (i16, memref<i16>) -> ()
    %6 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<i16>
    %7 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<i16>
    %8 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> {var_name = "z"} : () -> memref<40xi16>
    %9 = "affine.load"(%arg0) {map = #map1} : (memref<40xi16>) -> i16
    %10 = "arith.extsi"(%9) : (i16) -> i32
    %11 = "arith.subi"(%3, %10) : (i32, i32) -> i32
    %12 = "arith.trunci"(%11) : (i32) -> i16
    "affine.store"(%12, %arg1) {map = #map1} : (i16, memref<40xi16>) -> ()
    "affine.store"(%2, %6) {map = #map} : (i16, memref<i16>) -> ()
    %13 = "arith.extsi"(%9) : (i16) -> i32
    %14 = "arith.subi"(%3, %13) : (i32, i32) -> i32
    %15 = "arith.trunci"(%14) : (i32) -> i16
    "affine.store"(%15, %7) {map = #map} : (i16, memref<i16>) -> ()
    "affine.for"() ({
    ^bb0(%arg2: index):
      %16 = "affine.load"(%7) {map = #map} : (memref<i16>) -> i16
      %17 = "arith.extsi"(%16) : (i16) -> i32
      %18 = "arith.muli"(%17, %17) : (i32, i32) -> i32
      %19 = "arith.subi"(%1, %18) : (i32, i32) -> i32
      %20 = "affine.load"(%6) {map = #map} : (memref<i16>) -> i16
      %21 = "arith.extsi"(%20) : (i16) -> i32
      %22 = "arith.muli"(%19, %21) : (i32, i32) -> i32
      %23 = "arith.trunci"(%22) : (i32) -> i16
      "affine.store"(%23, %6) {map = #map} : (i16, memref<i16>) -> ()
      "affine.store"(%0, %4) {map = #map} : (i16, memref<i16>) -> ()
      "affine.for"(%arg2) ({
      ^bb0(%arg3: index):
        %34 = "affine.load"(%arg0, %arg3, %arg2) {map = #map2} : (memref<40xi16>, index, index) -> i16
        %35 = "arith.extsi"(%34) : (i16) -> i32
        %36 = "affine.load"(%arg1, %arg3) {map = #map3} : (memref<40xi16>, index) -> i16
        %37 = "arith.extsi"(%36) : (i16) -> i32
        %38 = "arith.muli"(%35, %37) : (i32, i32) -> i32
        %39 = "affine.load"(%4) {map = #map} : (memref<i16>) -> i16
        %40 = "arith.trunci"(%38) : (i32) -> i16
        %41 = "arith.addi"(%39, %40) : (i16, i16) -> i16
        "affine.store"(%41, %4) {map = #map} : (i16, memref<i16>) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map1, step = 1 : index, upper_bound = #map4} : (index) -> ()
      %24 = "affine.load"(%arg0, %arg2) {map = #map4} : (memref<40xi16>, index) -> i16
      %25 = "arith.extsi"(%24) : (i16) -> i32
      %26 = "affine.load"(%4) {map = #map} : (memref<i16>) -> i16
      %27 = "arith.extsi"(%26) : (i16) -> i32
      %28 = "arith.addi"(%25, %27) : (i32, i32) -> i32
      %29 = "arith.subi"(%3, %28) : (i32, i32) -> i32
      %30 = "arith.extsi"(%23) : (i16) -> i32
      %31 = "arith.divsi"(%29, %30) : (i32, i32) -> i32
      %32 = "arith.trunci"(%31) : (i32) -> i16
      "affine.store"(%32, %7) {map = #map} : (i16, memref<i16>) -> ()
      %33 = "arith.extsi"(%32) : (i16) -> i32
      "affine.for"(%arg2) ({
      ^bb0(%arg3: index):
        %34 = "affine.load"(%arg1, %arg3) {map = #map3} : (memref<40xi16>, index) -> i16
        %35 = "arith.extsi"(%34) : (i16) -> i32
        %36 = "affine.load"(%arg1, %arg3, %arg2) {map = #map2} : (memref<40xi16>, index, index) -> i16
        %37 = "arith.extsi"(%36) : (i16) -> i32
        %38 = "arith.muli"(%33, %37) : (i32, i32) -> i32
        %39 = "arith.addi"(%35, %38) : (i32, i32) -> i32
        %40 = "arith.trunci"(%39) : (i32) -> i16
        "affine.store"(%40, %8, %arg3) {map = #map3} : (i16, memref<40xi16>, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map1, step = 1 : index, upper_bound = #map4} : (index) -> ()
      "affine.for"(%arg2) ({
      ^bb0(%arg3: index):
        %34 = "affine.load"(%8, %arg3) {map = #map3} : (memref<40xi16>, index) -> i16
        "affine.store"(%34, %arg1, %arg3) {map = #map3} : (i16, memref<40xi16>, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map1, step = 1 : index, upper_bound = #map4} : (index) -> ()
      "affine.store"(%32, %arg1, %arg2) {map = #map4} : (i16, memref<40xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map5} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
