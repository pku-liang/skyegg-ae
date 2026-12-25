#map = affine_map<(d0, d1) -> (d0, d1)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
#map3 = affine_map<(d0) -> (d0, 0)>
#map4 = affine_map<(d0) -> (d0, 1)>
#map5 = affine_map<(d0) -> (d0, 2)>
#map6 = affine_map<(d0) -> (d0, 3)>
#map7 = affine_map<(d0) -> (d0, 4)>
#map8 = affine_map<(d0) -> (d0, 5)>
#map9 = affine_map<(d0) -> (d0, 6)>
#map10 = affine_map<(d0) -> (d0, 7)>
#map11 = affine_map<(d0) -> (d0, 8)>
#map12 = affine_map<(d0) -> (d0, 9)>
#map13 = affine_map<(d0) -> (d0, 10)>
#map14 = affine_map<(d0) -> (d0, 11)>
#map15 = affine_map<(d0) -> (d0, 12)>
#map16 = affine_map<(d0) -> (d0, 13)>
#map17 = affine_map<(d0) -> (d0, 14)>
#map18 = affine_map<(d0) -> (d0, 15)>
"builtin.module"() ({
  "func.func"() <{function_type = (i16, i16, memref<16x16xi16>, memref<16x16xi16>, memref<16x16xi16>) -> (), sym_name = "kernel_gemm"}> ({
  ^bb0(%arg0: i16, %arg1: i16, %arg2: memref<16x16xi16>, %arg3: memref<16x16xi16>, %arg4: memref<16x16xi16>):
    %0 = "arith.extsi"(%arg1) : (i16) -> i32
    %1 = "arith.extsi"(%arg0) : (i16) -> i32
    "affine.for"() ({
    ^bb0(%arg5: index):
      "affine.for"() ({
      ^bb0(%arg6: index):
        %2 = "affine.load"(%arg2, %arg5, %arg6) {map = #map} : (memref<16x16xi16>, index, index) -> i16
        %3 = "arith.extsi"(%2) : (i16) -> i32
        %4 = "arith.muli"(%3, %0) : (i32, i32) -> i32
        %5 = "arith.trunci"(%4) : (i32) -> i16
        "affine.store"(%5, %arg2, %arg5, %arg6) {map = #map} : (i16, memref<16x16xi16>, index, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
      "affine.for"() ({
      ^bb0(%arg6: index):
        %2 = "affine.load"(%arg2, %arg5) {map = #map3} : (memref<16x16xi16>, index) -> i16
        %3 = "arith.extsi"(%2) : (i16) -> i32
        %4 = "affine.load"(%arg3, %arg5, %arg6) {map = #map} : (memref<16x16xi16>, index, index) -> i16
        %5 = "arith.extsi"(%4) : (i16) -> i32
        %6 = "arith.muli"(%1, %5) : (i32, i32) -> i32
        %7 = "affine.load"(%arg4, %arg6) {map = #map3} : (memref<16x16xi16>, index) -> i16
        %8 = "arith.extsi"(%7) : (i16) -> i32
        %9 = "arith.muli"(%6, %8) : (i32, i32) -> i32
        %10 = "arith.addi"(%3, %9) : (i32, i32) -> i32
        %11 = "arith.trunci"(%10) : (i32) -> i16
        "affine.store"(%11, %arg2, %arg5) {map = #map3} : (i16, memref<16x16xi16>, index) -> ()
        %12 = "affine.load"(%arg2, %arg5) {map = #map4} : (memref<16x16xi16>, index) -> i16
        %13 = "arith.extsi"(%12) : (i16) -> i32
        %14 = "arith.extsi"(%4) : (i16) -> i32
        %15 = "arith.muli"(%1, %14) : (i32, i32) -> i32
        %16 = "affine.load"(%arg4, %arg6) {map = #map4} : (memref<16x16xi16>, index) -> i16
        %17 = "arith.extsi"(%16) : (i16) -> i32
        %18 = "arith.muli"(%15, %17) : (i32, i32) -> i32
        %19 = "arith.addi"(%13, %18) : (i32, i32) -> i32
        %20 = "arith.trunci"(%19) : (i32) -> i16
        "affine.store"(%20, %arg2, %arg5) {map = #map4} : (i16, memref<16x16xi16>, index) -> ()
        %21 = "affine.load"(%arg2, %arg5) {map = #map5} : (memref<16x16xi16>, index) -> i16
        %22 = "arith.extsi"(%21) : (i16) -> i32
        %23 = "arith.extsi"(%4) : (i16) -> i32
        %24 = "arith.muli"(%1, %23) : (i32, i32) -> i32
        %25 = "affine.load"(%arg4, %arg6) {map = #map5} : (memref<16x16xi16>, index) -> i16
        %26 = "arith.extsi"(%25) : (i16) -> i32
        %27 = "arith.muli"(%24, %26) : (i32, i32) -> i32
        %28 = "arith.addi"(%22, %27) : (i32, i32) -> i32
        %29 = "arith.trunci"(%28) : (i32) -> i16
        "affine.store"(%29, %arg2, %arg5) {map = #map5} : (i16, memref<16x16xi16>, index) -> ()
        %30 = "affine.load"(%arg2, %arg5) {map = #map6} : (memref<16x16xi16>, index) -> i16
        %31 = "arith.extsi"(%30) : (i16) -> i32
        %32 = "arith.extsi"(%4) : (i16) -> i32
        %33 = "arith.muli"(%1, %32) : (i32, i32) -> i32
        %34 = "affine.load"(%arg4, %arg6) {map = #map6} : (memref<16x16xi16>, index) -> i16
        %35 = "arith.extsi"(%34) : (i16) -> i32
        %36 = "arith.muli"(%33, %35) : (i32, i32) -> i32
        %37 = "arith.addi"(%31, %36) : (i32, i32) -> i32
        %38 = "arith.trunci"(%37) : (i32) -> i16
        "affine.store"(%38, %arg2, %arg5) {map = #map6} : (i16, memref<16x16xi16>, index) -> ()
        %39 = "affine.load"(%arg2, %arg5) {map = #map7} : (memref<16x16xi16>, index) -> i16
        %40 = "arith.extsi"(%39) : (i16) -> i32
        %41 = "arith.extsi"(%4) : (i16) -> i32
        %42 = "arith.muli"(%1, %41) : (i32, i32) -> i32
        %43 = "affine.load"(%arg4, %arg6) {map = #map7} : (memref<16x16xi16>, index) -> i16
        %44 = "arith.extsi"(%43) : (i16) -> i32
        %45 = "arith.muli"(%42, %44) : (i32, i32) -> i32
        %46 = "arith.addi"(%40, %45) : (i32, i32) -> i32
        %47 = "arith.trunci"(%46) : (i32) -> i16
        "affine.store"(%47, %arg2, %arg5) {map = #map7} : (i16, memref<16x16xi16>, index) -> ()
        %48 = "affine.load"(%arg2, %arg5) {map = #map8} : (memref<16x16xi16>, index) -> i16
        %49 = "arith.extsi"(%48) : (i16) -> i32
        %50 = "arith.extsi"(%4) : (i16) -> i32
        %51 = "arith.muli"(%1, %50) : (i32, i32) -> i32
        %52 = "affine.load"(%arg4, %arg6) {map = #map8} : (memref<16x16xi16>, index) -> i16
        %53 = "arith.extsi"(%52) : (i16) -> i32
        %54 = "arith.muli"(%51, %53) : (i32, i32) -> i32
        %55 = "arith.addi"(%49, %54) : (i32, i32) -> i32
        %56 = "arith.trunci"(%55) : (i32) -> i16
        "affine.store"(%56, %arg2, %arg5) {map = #map8} : (i16, memref<16x16xi16>, index) -> ()
        %57 = "affine.load"(%arg2, %arg5) {map = #map9} : (memref<16x16xi16>, index) -> i16
        %58 = "arith.extsi"(%57) : (i16) -> i32
        %59 = "arith.extsi"(%4) : (i16) -> i32
        %60 = "arith.muli"(%1, %59) : (i32, i32) -> i32
        %61 = "affine.load"(%arg4, %arg6) {map = #map9} : (memref<16x16xi16>, index) -> i16
        %62 = "arith.extsi"(%61) : (i16) -> i32
        %63 = "arith.muli"(%60, %62) : (i32, i32) -> i32
        %64 = "arith.addi"(%58, %63) : (i32, i32) -> i32
        %65 = "arith.trunci"(%64) : (i32) -> i16
        "affine.store"(%65, %arg2, %arg5) {map = #map9} : (i16, memref<16x16xi16>, index) -> ()
        %66 = "affine.load"(%arg2, %arg5) {map = #map10} : (memref<16x16xi16>, index) -> i16
        %67 = "arith.extsi"(%66) : (i16) -> i32
        %68 = "arith.extsi"(%4) : (i16) -> i32
        %69 = "arith.muli"(%1, %68) : (i32, i32) -> i32
        %70 = "affine.load"(%arg4, %arg6) {map = #map10} : (memref<16x16xi16>, index) -> i16
        %71 = "arith.extsi"(%70) : (i16) -> i32
        %72 = "arith.muli"(%69, %71) : (i32, i32) -> i32
        %73 = "arith.addi"(%67, %72) : (i32, i32) -> i32
        %74 = "arith.trunci"(%73) : (i32) -> i16
        "affine.store"(%74, %arg2, %arg5) {map = #map10} : (i16, memref<16x16xi16>, index) -> ()
        %75 = "affine.load"(%arg2, %arg5) {map = #map11} : (memref<16x16xi16>, index) -> i16
        %76 = "arith.extsi"(%75) : (i16) -> i32
        %77 = "arith.extsi"(%4) : (i16) -> i32
        %78 = "arith.muli"(%1, %77) : (i32, i32) -> i32
        %79 = "affine.load"(%arg4, %arg6) {map = #map11} : (memref<16x16xi16>, index) -> i16
        %80 = "arith.extsi"(%79) : (i16) -> i32
        %81 = "arith.muli"(%78, %80) : (i32, i32) -> i32
        %82 = "arith.addi"(%76, %81) : (i32, i32) -> i32
        %83 = "arith.trunci"(%82) : (i32) -> i16
        "affine.store"(%83, %arg2, %arg5) {map = #map11} : (i16, memref<16x16xi16>, index) -> ()
        %84 = "affine.load"(%arg2, %arg5) {map = #map12} : (memref<16x16xi16>, index) -> i16
        %85 = "arith.extsi"(%84) : (i16) -> i32
        %86 = "arith.extsi"(%4) : (i16) -> i32
        %87 = "arith.muli"(%1, %86) : (i32, i32) -> i32
        %88 = "affine.load"(%arg4, %arg6) {map = #map12} : (memref<16x16xi16>, index) -> i16
        %89 = "arith.extsi"(%88) : (i16) -> i32
        %90 = "arith.muli"(%87, %89) : (i32, i32) -> i32
        %91 = "arith.addi"(%85, %90) : (i32, i32) -> i32
        %92 = "arith.trunci"(%91) : (i32) -> i16
        "affine.store"(%92, %arg2, %arg5) {map = #map12} : (i16, memref<16x16xi16>, index) -> ()
        %93 = "affine.load"(%arg2, %arg5) {map = #map13} : (memref<16x16xi16>, index) -> i16
        %94 = "arith.extsi"(%93) : (i16) -> i32
        %95 = "arith.extsi"(%4) : (i16) -> i32
        %96 = "arith.muli"(%1, %95) : (i32, i32) -> i32
        %97 = "affine.load"(%arg4, %arg6) {map = #map13} : (memref<16x16xi16>, index) -> i16
        %98 = "arith.extsi"(%97) : (i16) -> i32
        %99 = "arith.muli"(%96, %98) : (i32, i32) -> i32
        %100 = "arith.addi"(%94, %99) : (i32, i32) -> i32
        %101 = "arith.trunci"(%100) : (i32) -> i16
        "affine.store"(%101, %arg2, %arg5) {map = #map13} : (i16, memref<16x16xi16>, index) -> ()
        %102 = "affine.load"(%arg2, %arg5) {map = #map14} : (memref<16x16xi16>, index) -> i16
        %103 = "arith.extsi"(%102) : (i16) -> i32
        %104 = "arith.extsi"(%4) : (i16) -> i32
        %105 = "arith.muli"(%1, %104) : (i32, i32) -> i32
        %106 = "affine.load"(%arg4, %arg6) {map = #map14} : (memref<16x16xi16>, index) -> i16
        %107 = "arith.extsi"(%106) : (i16) -> i32
        %108 = "arith.muli"(%105, %107) : (i32, i32) -> i32
        %109 = "arith.addi"(%103, %108) : (i32, i32) -> i32
        %110 = "arith.trunci"(%109) : (i32) -> i16
        "affine.store"(%110, %arg2, %arg5) {map = #map14} : (i16, memref<16x16xi16>, index) -> ()
        %111 = "affine.load"(%arg2, %arg5) {map = #map15} : (memref<16x16xi16>, index) -> i16
        %112 = "arith.extsi"(%111) : (i16) -> i32
        %113 = "arith.extsi"(%4) : (i16) -> i32
        %114 = "arith.muli"(%1, %113) : (i32, i32) -> i32
        %115 = "affine.load"(%arg4, %arg6) {map = #map15} : (memref<16x16xi16>, index) -> i16
        %116 = "arith.extsi"(%115) : (i16) -> i32
        %117 = "arith.muli"(%114, %116) : (i32, i32) -> i32
        %118 = "arith.addi"(%112, %117) : (i32, i32) -> i32
        %119 = "arith.trunci"(%118) : (i32) -> i16
        "affine.store"(%119, %arg2, %arg5) {map = #map15} : (i16, memref<16x16xi16>, index) -> ()
        %120 = "affine.load"(%arg2, %arg5) {map = #map16} : (memref<16x16xi16>, index) -> i16
        %121 = "arith.extsi"(%120) : (i16) -> i32
        %122 = "arith.extsi"(%4) : (i16) -> i32
        %123 = "arith.muli"(%1, %122) : (i32, i32) -> i32
        %124 = "affine.load"(%arg4, %arg6) {map = #map16} : (memref<16x16xi16>, index) -> i16
        %125 = "arith.extsi"(%124) : (i16) -> i32
        %126 = "arith.muli"(%123, %125) : (i32, i32) -> i32
        %127 = "arith.addi"(%121, %126) : (i32, i32) -> i32
        %128 = "arith.trunci"(%127) : (i32) -> i16
        "affine.store"(%128, %arg2, %arg5) {map = #map16} : (i16, memref<16x16xi16>, index) -> ()
        %129 = "affine.load"(%arg2, %arg5) {map = #map17} : (memref<16x16xi16>, index) -> i16
        %130 = "arith.extsi"(%129) : (i16) -> i32
        %131 = "arith.extsi"(%4) : (i16) -> i32
        %132 = "arith.muli"(%1, %131) : (i32, i32) -> i32
        %133 = "affine.load"(%arg4, %arg6) {map = #map17} : (memref<16x16xi16>, index) -> i16
        %134 = "arith.extsi"(%133) : (i16) -> i32
        %135 = "arith.muli"(%132, %134) : (i32, i32) -> i32
        %136 = "arith.addi"(%130, %135) : (i32, i32) -> i32
        %137 = "arith.trunci"(%136) : (i32) -> i16
        "affine.store"(%137, %arg2, %arg5) {map = #map17} : (i16, memref<16x16xi16>, index) -> ()
        %138 = "affine.load"(%arg2, %arg5) {map = #map18} : (memref<16x16xi16>, index) -> i16
        %139 = "arith.extsi"(%138) : (i16) -> i32
        %140 = "arith.extsi"(%4) : (i16) -> i32
        %141 = "arith.muli"(%1, %140) : (i32, i32) -> i32
        %142 = "affine.load"(%arg4, %arg6) {map = #map18} : (memref<16x16xi16>, index) -> i16
        %143 = "arith.extsi"(%142) : (i16) -> i32
        %144 = "arith.muli"(%141, %143) : (i32, i32) -> i32
        %145 = "arith.addi"(%139, %144) : (i32, i32) -> i32
        %146 = "arith.trunci"(%145) : (i32) -> i16
        "affine.store"(%146, %arg2, %arg5) {map = #map18} : (i16, memref<16x16xi16>, index) -> ()
        "affine.yield"() : () -> ()
      }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
