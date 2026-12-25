#map = affine_map<()[s0] -> (s0 - 1)>
#map1 = affine_map<()[s0] -> (s0)>
"builtin.module"() ({
  "func.func"() <{function_type = (i16, i16, i16, i16, memref<?xi16>, memref<?xi16>, memref<?xi16>, i16, i16) -> i16, sym_name = "linearInterpolation2D"}> ({
  ^bb0(%arg0: i16, %arg1: i16, %arg2: i16, %arg3: i16, %arg4: memref<?xi16>, %arg5: memref<?xi16>, %arg6: memref<?xi16>, %arg7: i16, %arg8: i16):
    %0 = "arith.constant"() <{value = -1 : i32}> : () -> i32
    %1 = "arith.constant"() <{value = 512 : i32}> : () -> i32
    %2 = "arith.extui"(%arg7) : (i16) -> i32
    %3 = "arith.index_cast"(%2) : (i32) -> index
    %4 = "affine.load"(%arg4, %3) {map = #map} : (memref<?xi16>, index) -> i16
    %5 = "arith.extui"(%arg8) : (i16) -> i32
    %6 = "arith.index_cast"(%5) : (i32) -> index
    %7 = "affine.load"(%arg5, %6) {map = #map} : (memref<?xi16>, index) -> i16
    %8 = "arith.extsi"(%arg8) : (i16) -> i32
    %9 = "arith.addi"(%8, %0) : (i32, i32) -> i32
    %10 = "arith.extsi"(%arg2) : (i16) -> i32
    %11 = "arith.muli"(%9, %10) : (i32, i32) -> i32
    %12 = "arith.extsi"(%arg7) : (i16) -> i32
    %13 = "arith.addi"(%12, %0) : (i32, i32) -> i32
    %14 = "arith.addi"(%11, %13) : (i32, i32) -> i32
    %15 = "arith.index_cast"(%14) : (i32) -> index
    %16 = "affine.load"(%arg6, %15) {map = #map1} : (memref<?xi16>, index) -> i16
    %17 = "arith.addi"(%11, %12) : (i32, i32) -> i32
    %18 = "arith.index_cast"(%17) : (i32) -> index
    %19 = "affine.load"(%arg6, %18) {map = #map1} : (memref<?xi16>, index) -> i16
    %20 = "arith.muli"(%8, %10) : (i32, i32) -> i32
    %21 = "arith.addi"(%20, %13) : (i32, i32) -> i32
    %22 = "arith.index_cast"(%21) : (i32) -> index
    %23 = "affine.load"(%arg6, %22) {map = #map1} : (memref<?xi16>, index) -> i16
    %24 = "arith.addi"(%20, %12) : (i32, i32) -> i32
    %25 = "arith.index_cast"(%24) : (i32) -> index
    %26 = "affine.load"(%arg6, %25) {map = #map1} : (memref<?xi16>, index) -> i16
    %27 = "arith.extsi"(%arg0) : (i16) -> i32
    %28 = "arith.extsi"(%4) : (i16) -> i32
    %29 = "arith.subi"(%27, %28) : (i32, i32) -> i32
    %30 = "affine.load"(%arg4, %3) {map = #map1} : (memref<?xi16>, index) -> i16
    %31 = "arith.extsi"(%30) : (i16) -> i32
    %32 = "arith.subi"(%31, %28) : (i32, i32) -> i32
    %33 = "arith.divsi"(%29, %32) : (i32, i32) -> i32
    %34 = "arith.trunci"(%33) : (i32) -> i16
    %35 = "arith.extsi"(%arg1) : (i16) -> i32
    %36 = "arith.extsi"(%7) : (i16) -> i32
    %37 = "arith.subi"(%35, %36) : (i32, i32) -> i32
    %38 = "affine.load"(%arg5, %3) {map = #map1} : (memref<?xi16>, index) -> i16
    %39 = "arith.extsi"(%38) : (i16) -> i32
    %40 = "arith.subi"(%39, %36) : (i32, i32) -> i32
    %41 = "arith.divsi"(%37, %40) : (i32, i32) -> i32
    %42 = "arith.trunci"(%41) : (i32) -> i16
    %43 = "arith.extsi"(%34) : (i16) -> i32
    %44 = "arith.subi"(%1, %43) : (i32, i32) -> i32
    %45 = "arith.extsi"(%42) : (i16) -> i32
    %46 = "arith.subi"(%1, %45) : (i32, i32) -> i32
    %47 = "arith.muli"(%44, %46) : (i32, i32) -> i32
    %48 = "arith.extsi"(%16) : (i16) -> i32
    %49 = "arith.muli"(%47, %48) : (i32, i32) -> i32
    %50 = "arith.muli"(%43, %46) : (i32, i32) -> i32
    %51 = "arith.extsi"(%19) : (i16) -> i32
    %52 = "arith.muli"(%50, %51) : (i32, i32) -> i32
    %53 = "arith.addi"(%49, %52) : (i32, i32) -> i32
    %54 = "arith.muli"(%44, %45) : (i32, i32) -> i32
    %55 = "arith.extsi"(%23) : (i16) -> i32
    %56 = "arith.muli"(%54, %55) : (i32, i32) -> i32
    %57 = "arith.addi"(%53, %56) : (i32, i32) -> i32
    %58 = "arith.muli"(%43, %45) : (i32, i32) -> i32
    %59 = "arith.extsi"(%26) : (i16) -> i32
    %60 = "arith.muli"(%58, %59) : (i32, i32) -> i32
    %61 = "arith.addi"(%57, %60) : (i32, i32) -> i32
    %62 = "arith.trunci"(%61) : (i32) -> i16
    "func.return"(%62) : (i16) -> ()
  }) : () -> ()
}) : () -> ()
