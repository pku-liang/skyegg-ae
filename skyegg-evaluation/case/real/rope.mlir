#map = affine_map<(d0) -> (d0 * 2)>
#map1 = affine_map<(d0) -> (d0 * 2 + 1)>
#map2 = affine_map<() -> (0)>
#map3 = affine_map<() -> (8)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xi16>, memref<16xi16>, i16) -> (), sym_name = "rope"}> ({
  ^bb0(%arg0: memref<16xi16>, %arg1: memref<16xi16>, %arg2: i16):
    %0 = "arith.constant"() <{value = 120 : i32}> : () -> i32
    %1 = "arith.constant"() <{value = 6 : i32}> : () -> i32
    %2 = "arith.constant"() <{value = 720 : i32}> : () -> i32
    %3 = "arith.constant"() <{value = 24 : i32}> : () -> i32
    %4 = "arith.constant"() <{value = 2 : i32}> : () -> i32
    %5 = "arith.constant"() <{value = 8192 : i32}> : () -> i32
    %6 = "arith.constant"() <{value = 100 : i32}> : () -> i32
    %7 = "arith.constant"() <{value = 1000 : i32}> : () -> i32
    %8 = "arith.constant"() <{value = 13 : i32}> : () -> i32
    %9 = "arith.extsi"(%arg2) : (i16) -> i32
    %10 = "arith.shli"(%9, %8) : (i32, i32) -> i32
    "affine.for"() ({
    ^bb0(%arg3: index):
      %11 = "affine.apply"(%arg3) <{map = #map}> : (index) -> index
      %12 = "arith.index_cast"(%11) : (index) -> i32
      %13 = "arith.muli"(%12, %6) : (i32, i32) -> i32
      %14 = "arith.addi"(%13, %7) : (i32, i32) -> i32
      %15 = "arith.divsi"(%10, %14) : (i32, i32) -> i32
      %16 = "arith.trunci"(%15) : (i32) -> i16
      %17 = "arith.extsi"(%16) : (i16) -> i32
      %18 = "arith.muli"(%17, %17) : (i32, i32) -> i32
      %19 = "arith.shrsi"(%18, %8) : (i32, i32) -> i32
      %20 = "arith.trunci"(%19) : (i32) -> i16
      %21 = "arith.extsi"(%20) : (i16) -> i32
      %22 = "arith.muli"(%21, %21) : (i32, i32) -> i32
      %23 = "arith.shrsi"(%22, %8) : (i32, i32) -> i32
      %24 = "arith.trunci"(%23) : (i32) -> i16
      %25 = "arith.extsi"(%24) : (i16) -> i32
      %26 = "arith.muli"(%25, %21) : (i32, i32) -> i32
      %27 = "arith.shrsi"(%26, %8) : (i32, i32) -> i32
      %28 = "arith.trunci"(%27) : (i32) -> i16
      %29 = "arith.divsi"(%21, %4) : (i32, i32) -> i32
      %30 = "arith.subi"(%5, %29) : (i32, i32) -> i32
      %31 = "arith.divsi"(%25, %3) : (i32, i32) -> i32
      %32 = "arith.addi"(%30, %31) : (i32, i32) -> i32
      %33 = "arith.extsi"(%28) : (i16) -> i32
      %34 = "arith.divsi"(%33, %2) : (i32, i32) -> i32
      %35 = "arith.subi"(%32, %34) : (i32, i32) -> i32
      %36 = "arith.trunci"(%35) : (i32) -> i16
      %37 = "arith.muli"(%21, %17) : (i32, i32) -> i32
      %38 = "arith.shrsi"(%37, %8) : (i32, i32) -> i32
      %39 = "arith.trunci"(%38) : (i32) -> i16
      %40 = "arith.extsi"(%39) : (i16) -> i32
      %41 = "arith.muli"(%40, %21) : (i32, i32) -> i32
      %42 = "arith.shrsi"(%41, %8) : (i32, i32) -> i32
      %43 = "arith.trunci"(%42) : (i32) -> i16
      %44 = "arith.divsi"(%40, %1) : (i32, i32) -> i32
      %45 = "arith.subi"(%17, %44) : (i32, i32) -> i32
      %46 = "arith.extsi"(%43) : (i16) -> i32
      %47 = "arith.divsi"(%46, %0) : (i32, i32) -> i32
      %48 = "arith.addi"(%45, %47) : (i32, i32) -> i32
      %49 = "arith.trunci"(%48) : (i32) -> i16
      %50 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<16xi16>, index) -> i16
      %51 = "affine.load"(%arg0, %arg3) {map = #map1} : (memref<16xi16>, index) -> i16
      %52 = "arith.extsi"(%50) : (i16) -> i32
      %53 = "arith.extsi"(%36) : (i16) -> i32
      %54 = "arith.muli"(%52, %53) : (i32, i32) -> i32
      %55 = "arith.extsi"(%51) : (i16) -> i32
      %56 = "arith.extsi"(%49) : (i16) -> i32
      %57 = "arith.muli"(%55, %56) : (i32, i32) -> i32
      %58 = "arith.subi"(%54, %57) : (i32, i32) -> i32
      %59 = "arith.shrsi"(%58, %8) : (i32, i32) -> i32
      %60 = "arith.trunci"(%59) : (i32) -> i16
      "affine.store"(%60, %arg1, %arg3) {map = #map} : (i16, memref<16xi16>, index) -> ()
      %61 = "arith.muli"(%52, %56) : (i32, i32) -> i32
      %62 = "arith.muli"(%55, %53) : (i32, i32) -> i32
      %63 = "arith.addi"(%61, %62) : (i32, i32) -> i32
      %64 = "arith.shrsi"(%63, %8) : (i32, i32) -> i32
      %65 = "arith.trunci"(%64) : (i32) -> i16
      "affine.store"(%65, %arg1, %arg3) {map = #map1} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map2, step = 1 : index, upper_bound = #map3} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
