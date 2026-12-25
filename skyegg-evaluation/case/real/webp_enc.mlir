#map = affine_map<(d0) -> (d0 * 32)>
#map1 = affine_map<(d0) -> (d0 * 32 + 1)>
#map2 = affine_map<(d0) -> (d0 * 32 + 2)>
#map3 = affine_map<(d0) -> (d0 * 32 + 3)>
#map4 = affine_map<(d0) -> (d0 * 4)>
#map5 = affine_map<(d0) -> (d0 * 4 + 1)>
#map6 = affine_map<(d0) -> (d0 * 4 + 2)>
#map7 = affine_map<(d0) -> (d0 * 4 + 3)>
#map8 = affine_map<() -> (0)>
#map9 = affine_map<() -> (4)>
#map10 = affine_map<(d0) -> (d0)>
#map11 = affine_map<(d0) -> (d0 + 12)>
#map12 = affine_map<(d0) -> (d0 + 4)>
#map13 = affine_map<(d0) -> (d0 + 8)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<?xi16>, memref<?xi16>, memref<?xi16>) -> (), sym_name = "FTransform"}> ({
  ^bb0(%arg0: memref<?xi16>, %arg1: memref<?xi16>, %arg2: memref<?xi16>):
    %0 = "arith.constant"() <{value = 51000 : i32}> : () -> i32
    %1 = "arith.constant"() <{value = 16 : i32}> : () -> i32
    %2 = "arith.constant"() <{value = 12000 : i32}> : () -> i32
    %3 = "arith.constant"() <{value = 7 : i32}> : () -> i32
    %4 = "arith.constant"() <{value = 937 : i32}> : () -> i32
    %5 = "arith.constant"() <{value = 9 : i32}> : () -> i32
    %6 = "arith.constant"() <{value = 1812 : i32}> : () -> i32
    %7 = "arith.constant"() <{value = 5352 : i32}> : () -> i32
    %8 = "arith.constant"() <{value = 2217 : i32}> : () -> i32
    %9 = "arith.constant"() <{value = 8 : i32}> : () -> i32
    %10 = "arith.constant"() <{value = 4 : i32}> : () -> i32
    %11 = "arith.constant"() <{value = 0 : i32}> : () -> i32
    %12 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> {var_name = "tmp"} : () -> memref<16xi16>
    "affine.for"() ({
    ^bb0(%arg3: index):
      %13 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<?xi16>, index) -> i16
      %14 = "arith.extsi"(%13) : (i16) -> i32
      %15 = "affine.load"(%arg1, %arg3) {map = #map} : (memref<?xi16>, index) -> i16
      %16 = "arith.extsi"(%15) : (i16) -> i32
      %17 = "arith.subi"(%14, %16) : (i32, i32) -> i32
      %18 = "arith.trunci"(%17) : (i32) -> i16
      %19 = "affine.load"(%arg0, %arg3) {map = #map1} : (memref<?xi16>, index) -> i16
      %20 = "arith.extsi"(%19) : (i16) -> i32
      %21 = "affine.load"(%arg1, %arg3) {map = #map1} : (memref<?xi16>, index) -> i16
      %22 = "arith.extsi"(%21) : (i16) -> i32
      %23 = "arith.subi"(%20, %22) : (i32, i32) -> i32
      %24 = "arith.trunci"(%23) : (i32) -> i16
      %25 = "affine.load"(%arg0, %arg3) {map = #map2} : (memref<?xi16>, index) -> i16
      %26 = "arith.extsi"(%25) : (i16) -> i32
      %27 = "affine.load"(%arg1, %arg3) {map = #map2} : (memref<?xi16>, index) -> i16
      %28 = "arith.extsi"(%27) : (i16) -> i32
      %29 = "arith.subi"(%26, %28) : (i32, i32) -> i32
      %30 = "arith.trunci"(%29) : (i32) -> i16
      %31 = "affine.load"(%arg0, %arg3) {map = #map3} : (memref<?xi16>, index) -> i16
      %32 = "arith.extsi"(%31) : (i16) -> i32
      %33 = "affine.load"(%arg1, %arg3) {map = #map3} : (memref<?xi16>, index) -> i16
      %34 = "arith.extsi"(%33) : (i16) -> i32
      %35 = "arith.subi"(%32, %34) : (i32, i32) -> i32
      %36 = "arith.trunci"(%35) : (i32) -> i16
      %37 = "arith.extsi"(%18) : (i16) -> i32
      %38 = "arith.extsi"(%36) : (i16) -> i32
      %39 = "arith.addi"(%37, %38) : (i32, i32) -> i32
      %40 = "arith.trunci"(%39) : (i32) -> i16
      %41 = "arith.extsi"(%24) : (i16) -> i32
      %42 = "arith.extsi"(%30) : (i16) -> i32
      %43 = "arith.addi"(%41, %42) : (i32, i32) -> i32
      %44 = "arith.trunci"(%43) : (i32) -> i16
      %45 = "arith.subi"(%41, %42) : (i32, i32) -> i32
      %46 = "arith.trunci"(%45) : (i32) -> i16
      %47 = "arith.subi"(%37, %38) : (i32, i32) -> i32
      %48 = "arith.trunci"(%47) : (i32) -> i16
      %49 = "arith.extsi"(%40) : (i16) -> i32
      %50 = "arith.extsi"(%44) : (i16) -> i32
      %51 = "arith.addi"(%49, %50) : (i32, i32) -> i32
      %52 = "arith.muli"(%51, %9) : (i32, i32) -> i32
      %53 = "arith.trunci"(%52) : (i32) -> i16
      "affine.store"(%53, %12, %arg3) {map = #map4} : (i16, memref<16xi16>, index) -> ()
      %54 = "arith.extsi"(%46) : (i16) -> i32
      %55 = "arith.muli"(%54, %8) : (i32, i32) -> i32
      %56 = "arith.extsi"(%48) : (i16) -> i32
      %57 = "arith.muli"(%56, %7) : (i32, i32) -> i32
      %58 = "arith.addi"(%55, %57) : (i32, i32) -> i32
      %59 = "arith.addi"(%58, %6) : (i32, i32) -> i32
      %60 = "arith.shrsi"(%59, %5) : (i32, i32) -> i32
      %61 = "arith.trunci"(%60) : (i32) -> i16
      "affine.store"(%61, %12, %arg3) {map = #map5} : (i16, memref<16xi16>, index) -> ()
      %62 = "arith.subi"(%49, %50) : (i32, i32) -> i32
      %63 = "arith.muli"(%62, %9) : (i32, i32) -> i32
      %64 = "arith.trunci"(%63) : (i32) -> i16
      "affine.store"(%64, %12, %arg3) {map = #map6} : (i16, memref<16xi16>, index) -> ()
      %65 = "arith.muli"(%56, %8) : (i32, i32) -> i32
      %66 = "arith.muli"(%54, %7) : (i32, i32) -> i32
      %67 = "arith.subi"(%65, %66) : (i32, i32) -> i32
      %68 = "arith.addi"(%67, %4) : (i32, i32) -> i32
      %69 = "arith.shrsi"(%68, %5) : (i32, i32) -> i32
      %70 = "arith.trunci"(%69) : (i32) -> i16
      "affine.store"(%70, %12, %arg3) {map = #map7} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map8, step = 1 : index, upper_bound = #map9} : () -> ()
    "affine.for"() ({
    ^bb0(%arg3: index):
      %13 = "affine.load"(%12, %arg3) {map = #map10} : (memref<16xi16>, index) -> i16
      %14 = "arith.extsi"(%13) : (i16) -> i32
      %15 = "affine.load"(%12, %arg3) {map = #map11} : (memref<16xi16>, index) -> i16
      %16 = "arith.extsi"(%15) : (i16) -> i32
      %17 = "arith.addi"(%14, %16) : (i32, i32) -> i32
      %18 = "arith.trunci"(%17) : (i32) -> i16
      %19 = "affine.load"(%12, %arg3) {map = #map12} : (memref<16xi16>, index) -> i16
      %20 = "arith.extsi"(%19) : (i16) -> i32
      %21 = "affine.load"(%12, %arg3) {map = #map13} : (memref<16xi16>, index) -> i16
      %22 = "arith.extsi"(%21) : (i16) -> i32
      %23 = "arith.addi"(%20, %22) : (i32, i32) -> i32
      %24 = "arith.trunci"(%23) : (i32) -> i16
      %25 = "arith.subi"(%20, %22) : (i32, i32) -> i32
      %26 = "arith.trunci"(%25) : (i32) -> i16
      %27 = "arith.subi"(%14, %16) : (i32, i32) -> i32
      %28 = "arith.trunci"(%27) : (i32) -> i16
      %29 = "arith.extsi"(%18) : (i16) -> i32
      %30 = "arith.extsi"(%24) : (i16) -> i32
      %31 = "arith.addi"(%29, %30) : (i32, i32) -> i32
      %32 = "arith.addi"(%31, %3) : (i32, i32) -> i32
      %33 = "arith.shrsi"(%32, %10) : (i32, i32) -> i32
      %34 = "arith.trunci"(%33) : (i32) -> i16
      "affine.store"(%34, %arg2, %arg3) {map = #map10} : (i16, memref<?xi16>, index) -> ()
      %35 = "arith.extsi"(%26) : (i16) -> i32
      %36 = "arith.muli"(%35, %8) : (i32, i32) -> i32
      %37 = "arith.extsi"(%28) : (i16) -> i32
      %38 = "arith.muli"(%37, %7) : (i32, i32) -> i32
      %39 = "arith.addi"(%36, %38) : (i32, i32) -> i32
      %40 = "arith.addi"(%39, %2) : (i32, i32) -> i32
      %41 = "arith.shrsi"(%40, %1) : (i32, i32) -> i32
      %42 = "arith.cmpi"(%37, %11) <{predicate = 1 : i64}> : (i32, i32) -> i1
      %43 = "arith.extui"(%42) : (i1) -> i32
      %44 = "arith.addi"(%41, %43) : (i32, i32) -> i32
      %45 = "arith.trunci"(%44) : (i32) -> i16
      "affine.store"(%45, %arg2, %arg3) {map = #map12} : (i16, memref<?xi16>, index) -> ()
      %46 = "arith.subi"(%29, %30) : (i32, i32) -> i32
      %47 = "arith.addi"(%46, %3) : (i32, i32) -> i32
      %48 = "arith.shrsi"(%47, %10) : (i32, i32) -> i32
      %49 = "arith.trunci"(%48) : (i32) -> i16
      "affine.store"(%49, %arg2, %arg3) {map = #map13} : (i16, memref<?xi16>, index) -> ()
      %50 = "arith.muli"(%37, %8) : (i32, i32) -> i32
      %51 = "arith.muli"(%35, %7) : (i32, i32) -> i32
      %52 = "arith.subi"(%50, %51) : (i32, i32) -> i32
      %53 = "arith.addi"(%52, %0) : (i32, i32) -> i32
      %54 = "arith.shrui"(%53, %1) : (i32, i32) -> i32
      %55 = "arith.trunci"(%54) : (i32) -> i16
      "affine.store"(%55, %arg2, %arg3) {map = #map11} : (i16, memref<?xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map8, step = 1 : index, upper_bound = #map9} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
