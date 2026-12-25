#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
#map3 = affine_map<() -> (1)>
#map4 = affine_map<() -> (2)>
#map5 = affine_map<() -> (3)>
#map6 = affine_map<() -> (4)>
#map7 = affine_map<() -> (5)>
#map8 = affine_map<() -> (6)>
#map9 = affine_map<() -> (7)>
#map10 = affine_map<() -> (8)>
#map11 = affine_map<() -> (9)>
#map12 = affine_map<() -> (10)>
#map13 = affine_map<() -> (11)>
#map14 = affine_map<() -> (12)>
#map15 = affine_map<() -> (13)>
#map16 = affine_map<() -> (14)>
#map17 = affine_map<() -> (15)>
#map18 = affine_map<(d0) -> (d0, 0)>
#map19 = affine_map<(d0) -> (d0, 1)>
#map20 = affine_map<(d0) -> (d0, 2)>
#map21 = affine_map<(d0) -> (d0, 3)>
#map22 = affine_map<(d0) -> (d0, 4)>
#map23 = affine_map<(d0) -> (d0, 5)>
#map24 = affine_map<(d0) -> (d0, 6)>
#map25 = affine_map<(d0) -> (d0, 7)>
#map26 = affine_map<(d0) -> (d0, 8)>
#map27 = affine_map<(d0) -> (d0, 9)>
#map28 = affine_map<(d0) -> (d0, 10)>
#map29 = affine_map<(d0) -> (d0, 11)>
#map30 = affine_map<(d0) -> (d0, 12)>
#map31 = affine_map<(d0) -> (d0, 13)>
#map32 = affine_map<(d0) -> (d0, 14)>
#map33 = affine_map<(d0) -> (d0, 15)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16x16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>) -> (), sym_name = "kernel_bicg"}> ({
  ^bb0(%arg0: memref<16x16xi16>, %arg1: memref<16xi16>, %arg2: memref<16xi16>, %arg3: memref<16xi16>, %arg4: memref<16xi16>):
    %0 = "arith.constant"() <{value = 0 : i16}> : () -> i16
    "affine.for"() ({
    ^bb0(%arg5: index):
      "affine.store"(%0, %arg1, %arg5) {map = #map} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    %1 = "affine.load"(%arg3) {map = #map1} : (memref<16xi16>) -> i16
    %2 = "arith.extsi"(%1) : (i16) -> i32
    %3 = "affine.load"(%arg3) {map = #map3} : (memref<16xi16>) -> i16
    %4 = "arith.extsi"(%3) : (i16) -> i32
    %5 = "affine.load"(%arg3) {map = #map4} : (memref<16xi16>) -> i16
    %6 = "arith.extsi"(%5) : (i16) -> i32
    %7 = "affine.load"(%arg3) {map = #map5} : (memref<16xi16>) -> i16
    %8 = "arith.extsi"(%7) : (i16) -> i32
    %9 = "affine.load"(%arg3) {map = #map6} : (memref<16xi16>) -> i16
    %10 = "arith.extsi"(%9) : (i16) -> i32
    %11 = "affine.load"(%arg3) {map = #map7} : (memref<16xi16>) -> i16
    %12 = "arith.extsi"(%11) : (i16) -> i32
    %13 = "affine.load"(%arg3) {map = #map8} : (memref<16xi16>) -> i16
    %14 = "arith.extsi"(%13) : (i16) -> i32
    %15 = "affine.load"(%arg3) {map = #map9} : (memref<16xi16>) -> i16
    %16 = "arith.extsi"(%15) : (i16) -> i32
    %17 = "affine.load"(%arg3) {map = #map10} : (memref<16xi16>) -> i16
    %18 = "arith.extsi"(%17) : (i16) -> i32
    %19 = "affine.load"(%arg3) {map = #map11} : (memref<16xi16>) -> i16
    %20 = "arith.extsi"(%19) : (i16) -> i32
    %21 = "affine.load"(%arg3) {map = #map12} : (memref<16xi16>) -> i16
    %22 = "arith.extsi"(%21) : (i16) -> i32
    %23 = "affine.load"(%arg3) {map = #map13} : (memref<16xi16>) -> i16
    %24 = "arith.extsi"(%23) : (i16) -> i32
    %25 = "affine.load"(%arg3) {map = #map14} : (memref<16xi16>) -> i16
    %26 = "arith.extsi"(%25) : (i16) -> i32
    %27 = "affine.load"(%arg3) {map = #map15} : (memref<16xi16>) -> i16
    %28 = "arith.extsi"(%27) : (i16) -> i32
    %29 = "affine.load"(%arg3) {map = #map16} : (memref<16xi16>) -> i16
    %30 = "arith.extsi"(%29) : (i16) -> i32
    %31 = "affine.load"(%arg3) {map = #map17} : (memref<16xi16>) -> i16
    %32 = "arith.extsi"(%31) : (i16) -> i32
    "affine.for"() ({
    ^bb0(%arg5: index):
      %33 = "affine.load"(%arg1) {map = #map1} : (memref<16xi16>) -> i16
      %34 = "arith.extsi"(%33) : (i16) -> i32
      %35 = "affine.load"(%arg4, %arg5) {map = #map} : (memref<16xi16>, index) -> i16
      %36 = "arith.extsi"(%35) : (i16) -> i32
      %37 = "affine.load"(%arg0, %arg5) {map = #map18} : (memref<16x16xi16>, index) -> i16
      %38 = "arith.extsi"(%37) : (i16) -> i32
      %39 = "arith.muli"(%36, %38) : (i32, i32) -> i32
      %40 = "arith.addi"(%34, %39) : (i32, i32) -> i32
      %41 = "arith.trunci"(%40) : (i32) -> i16
      "affine.store"(%41, %arg1) {map = #map1} : (i16, memref<16xi16>) -> ()
      %42 = "arith.extsi"(%37) : (i16) -> i32
      %43 = "arith.muli"(%42, %2) : (i32, i32) -> i32
      %44 = "arith.trunci"(%43) : (i32) -> i16
      %45 = "affine.load"(%arg1) {map = #map3} : (memref<16xi16>) -> i16
      %46 = "arith.extsi"(%45) : (i16) -> i32
      %47 = "arith.extsi"(%35) : (i16) -> i32
      %48 = "affine.load"(%arg0, %arg5) {map = #map19} : (memref<16x16xi16>, index) -> i16
      %49 = "arith.extsi"(%48) : (i16) -> i32
      %50 = "arith.muli"(%47, %49) : (i32, i32) -> i32
      %51 = "arith.addi"(%46, %50) : (i32, i32) -> i32
      %52 = "arith.trunci"(%51) : (i32) -> i16
      "affine.store"(%52, %arg1) {map = #map3} : (i16, memref<16xi16>) -> ()
      %53 = "arith.extsi"(%44) : (i16) -> i32
      %54 = "arith.extsi"(%48) : (i16) -> i32
      %55 = "arith.muli"(%54, %4) : (i32, i32) -> i32
      %56 = "arith.addi"(%53, %55) : (i32, i32) -> i32
      %57 = "arith.trunci"(%56) : (i32) -> i16
      %58 = "affine.load"(%arg1) {map = #map4} : (memref<16xi16>) -> i16
      %59 = "arith.extsi"(%58) : (i16) -> i32
      %60 = "arith.extsi"(%35) : (i16) -> i32
      %61 = "affine.load"(%arg0, %arg5) {map = #map20} : (memref<16x16xi16>, index) -> i16
      %62 = "arith.extsi"(%61) : (i16) -> i32
      %63 = "arith.muli"(%60, %62) : (i32, i32) -> i32
      %64 = "arith.addi"(%59, %63) : (i32, i32) -> i32
      %65 = "arith.trunci"(%64) : (i32) -> i16
      "affine.store"(%65, %arg1) {map = #map4} : (i16, memref<16xi16>) -> ()
      %66 = "arith.extsi"(%57) : (i16) -> i32
      %67 = "arith.extsi"(%61) : (i16) -> i32
      %68 = "arith.muli"(%67, %6) : (i32, i32) -> i32
      %69 = "arith.addi"(%66, %68) : (i32, i32) -> i32
      %70 = "arith.trunci"(%69) : (i32) -> i16
      %71 = "affine.load"(%arg1) {map = #map5} : (memref<16xi16>) -> i16
      %72 = "arith.extsi"(%71) : (i16) -> i32
      %73 = "arith.extsi"(%35) : (i16) -> i32
      %74 = "affine.load"(%arg0, %arg5) {map = #map21} : (memref<16x16xi16>, index) -> i16
      %75 = "arith.extsi"(%74) : (i16) -> i32
      %76 = "arith.muli"(%73, %75) : (i32, i32) -> i32
      %77 = "arith.addi"(%72, %76) : (i32, i32) -> i32
      %78 = "arith.trunci"(%77) : (i32) -> i16
      "affine.store"(%78, %arg1) {map = #map5} : (i16, memref<16xi16>) -> ()
      %79 = "arith.extsi"(%70) : (i16) -> i32
      %80 = "arith.extsi"(%74) : (i16) -> i32
      %81 = "arith.muli"(%80, %8) : (i32, i32) -> i32
      %82 = "arith.addi"(%79, %81) : (i32, i32) -> i32
      %83 = "arith.trunci"(%82) : (i32) -> i16
      %84 = "affine.load"(%arg1) {map = #map6} : (memref<16xi16>) -> i16
      %85 = "arith.extsi"(%84) : (i16) -> i32
      %86 = "arith.extsi"(%35) : (i16) -> i32
      %87 = "affine.load"(%arg0, %arg5) {map = #map22} : (memref<16x16xi16>, index) -> i16
      %88 = "arith.extsi"(%87) : (i16) -> i32
      %89 = "arith.muli"(%86, %88) : (i32, i32) -> i32
      %90 = "arith.addi"(%85, %89) : (i32, i32) -> i32
      %91 = "arith.trunci"(%90) : (i32) -> i16
      "affine.store"(%91, %arg1) {map = #map6} : (i16, memref<16xi16>) -> ()
      %92 = "arith.extsi"(%83) : (i16) -> i32
      %93 = "arith.extsi"(%87) : (i16) -> i32
      %94 = "arith.muli"(%93, %10) : (i32, i32) -> i32
      %95 = "arith.addi"(%92, %94) : (i32, i32) -> i32
      %96 = "arith.trunci"(%95) : (i32) -> i16
      %97 = "affine.load"(%arg1) {map = #map7} : (memref<16xi16>) -> i16
      %98 = "arith.extsi"(%97) : (i16) -> i32
      %99 = "arith.extsi"(%35) : (i16) -> i32
      %100 = "affine.load"(%arg0, %arg5) {map = #map23} : (memref<16x16xi16>, index) -> i16
      %101 = "arith.extsi"(%100) : (i16) -> i32
      %102 = "arith.muli"(%99, %101) : (i32, i32) -> i32
      %103 = "arith.addi"(%98, %102) : (i32, i32) -> i32
      %104 = "arith.trunci"(%103) : (i32) -> i16
      "affine.store"(%104, %arg1) {map = #map7} : (i16, memref<16xi16>) -> ()
      %105 = "arith.extsi"(%96) : (i16) -> i32
      %106 = "arith.extsi"(%100) : (i16) -> i32
      %107 = "arith.muli"(%106, %12) : (i32, i32) -> i32
      %108 = "arith.addi"(%105, %107) : (i32, i32) -> i32
      %109 = "arith.trunci"(%108) : (i32) -> i16
      %110 = "affine.load"(%arg1) {map = #map8} : (memref<16xi16>) -> i16
      %111 = "arith.extsi"(%110) : (i16) -> i32
      %112 = "arith.extsi"(%35) : (i16) -> i32
      %113 = "affine.load"(%arg0, %arg5) {map = #map24} : (memref<16x16xi16>, index) -> i16
      %114 = "arith.extsi"(%113) : (i16) -> i32
      %115 = "arith.muli"(%112, %114) : (i32, i32) -> i32
      %116 = "arith.addi"(%111, %115) : (i32, i32) -> i32
      %117 = "arith.trunci"(%116) : (i32) -> i16
      "affine.store"(%117, %arg1) {map = #map8} : (i16, memref<16xi16>) -> ()
      %118 = "arith.extsi"(%109) : (i16) -> i32
      %119 = "arith.extsi"(%113) : (i16) -> i32
      %120 = "arith.muli"(%119, %14) : (i32, i32) -> i32
      %121 = "arith.addi"(%118, %120) : (i32, i32) -> i32
      %122 = "arith.trunci"(%121) : (i32) -> i16
      %123 = "affine.load"(%arg1) {map = #map9} : (memref<16xi16>) -> i16
      %124 = "arith.extsi"(%123) : (i16) -> i32
      %125 = "arith.extsi"(%35) : (i16) -> i32
      %126 = "affine.load"(%arg0, %arg5) {map = #map25} : (memref<16x16xi16>, index) -> i16
      %127 = "arith.extsi"(%126) : (i16) -> i32
      %128 = "arith.muli"(%125, %127) : (i32, i32) -> i32
      %129 = "arith.addi"(%124, %128) : (i32, i32) -> i32
      %130 = "arith.trunci"(%129) : (i32) -> i16
      "affine.store"(%130, %arg1) {map = #map9} : (i16, memref<16xi16>) -> ()
      %131 = "arith.extsi"(%122) : (i16) -> i32
      %132 = "arith.extsi"(%126) : (i16) -> i32
      %133 = "arith.muli"(%132, %16) : (i32, i32) -> i32
      %134 = "arith.addi"(%131, %133) : (i32, i32) -> i32
      %135 = "arith.trunci"(%134) : (i32) -> i16
      %136 = "affine.load"(%arg1) {map = #map10} : (memref<16xi16>) -> i16
      %137 = "arith.extsi"(%136) : (i16) -> i32
      %138 = "arith.extsi"(%35) : (i16) -> i32
      %139 = "affine.load"(%arg0, %arg5) {map = #map26} : (memref<16x16xi16>, index) -> i16
      %140 = "arith.extsi"(%139) : (i16) -> i32
      %141 = "arith.muli"(%138, %140) : (i32, i32) -> i32
      %142 = "arith.addi"(%137, %141) : (i32, i32) -> i32
      %143 = "arith.trunci"(%142) : (i32) -> i16
      "affine.store"(%143, %arg1) {map = #map10} : (i16, memref<16xi16>) -> ()
      %144 = "arith.extsi"(%135) : (i16) -> i32
      %145 = "arith.extsi"(%139) : (i16) -> i32
      %146 = "arith.muli"(%145, %18) : (i32, i32) -> i32
      %147 = "arith.addi"(%144, %146) : (i32, i32) -> i32
      %148 = "arith.trunci"(%147) : (i32) -> i16
      %149 = "affine.load"(%arg1) {map = #map11} : (memref<16xi16>) -> i16
      %150 = "arith.extsi"(%149) : (i16) -> i32
      %151 = "arith.extsi"(%35) : (i16) -> i32
      %152 = "affine.load"(%arg0, %arg5) {map = #map27} : (memref<16x16xi16>, index) -> i16
      %153 = "arith.extsi"(%152) : (i16) -> i32
      %154 = "arith.muli"(%151, %153) : (i32, i32) -> i32
      %155 = "arith.addi"(%150, %154) : (i32, i32) -> i32
      %156 = "arith.trunci"(%155) : (i32) -> i16
      "affine.store"(%156, %arg1) {map = #map11} : (i16, memref<16xi16>) -> ()
      %157 = "arith.extsi"(%148) : (i16) -> i32
      %158 = "arith.extsi"(%152) : (i16) -> i32
      %159 = "arith.muli"(%158, %20) : (i32, i32) -> i32
      %160 = "arith.addi"(%157, %159) : (i32, i32) -> i32
      %161 = "arith.trunci"(%160) : (i32) -> i16
      %162 = "affine.load"(%arg1) {map = #map12} : (memref<16xi16>) -> i16
      %163 = "arith.extsi"(%162) : (i16) -> i32
      %164 = "arith.extsi"(%35) : (i16) -> i32
      %165 = "affine.load"(%arg0, %arg5) {map = #map28} : (memref<16x16xi16>, index) -> i16
      %166 = "arith.extsi"(%165) : (i16) -> i32
      %167 = "arith.muli"(%164, %166) : (i32, i32) -> i32
      %168 = "arith.addi"(%163, %167) : (i32, i32) -> i32
      %169 = "arith.trunci"(%168) : (i32) -> i16
      "affine.store"(%169, %arg1) {map = #map12} : (i16, memref<16xi16>) -> ()
      %170 = "arith.extsi"(%161) : (i16) -> i32
      %171 = "arith.extsi"(%165) : (i16) -> i32
      %172 = "arith.muli"(%171, %22) : (i32, i32) -> i32
      %173 = "arith.addi"(%170, %172) : (i32, i32) -> i32
      %174 = "arith.trunci"(%173) : (i32) -> i16
      %175 = "affine.load"(%arg1) {map = #map13} : (memref<16xi16>) -> i16
      %176 = "arith.extsi"(%175) : (i16) -> i32
      %177 = "arith.extsi"(%35) : (i16) -> i32
      %178 = "affine.load"(%arg0, %arg5) {map = #map29} : (memref<16x16xi16>, index) -> i16
      %179 = "arith.extsi"(%178) : (i16) -> i32
      %180 = "arith.muli"(%177, %179) : (i32, i32) -> i32
      %181 = "arith.addi"(%176, %180) : (i32, i32) -> i32
      %182 = "arith.trunci"(%181) : (i32) -> i16
      "affine.store"(%182, %arg1) {map = #map13} : (i16, memref<16xi16>) -> ()
      %183 = "arith.extsi"(%174) : (i16) -> i32
      %184 = "arith.extsi"(%178) : (i16) -> i32
      %185 = "arith.muli"(%184, %24) : (i32, i32) -> i32
      %186 = "arith.addi"(%183, %185) : (i32, i32) -> i32
      %187 = "arith.trunci"(%186) : (i32) -> i16
      %188 = "affine.load"(%arg1) {map = #map14} : (memref<16xi16>) -> i16
      %189 = "arith.extsi"(%188) : (i16) -> i32
      %190 = "arith.extsi"(%35) : (i16) -> i32
      %191 = "affine.load"(%arg0, %arg5) {map = #map30} : (memref<16x16xi16>, index) -> i16
      %192 = "arith.extsi"(%191) : (i16) -> i32
      %193 = "arith.muli"(%190, %192) : (i32, i32) -> i32
      %194 = "arith.addi"(%189, %193) : (i32, i32) -> i32
      %195 = "arith.trunci"(%194) : (i32) -> i16
      "affine.store"(%195, %arg1) {map = #map14} : (i16, memref<16xi16>) -> ()
      %196 = "arith.extsi"(%187) : (i16) -> i32
      %197 = "arith.extsi"(%191) : (i16) -> i32
      %198 = "arith.muli"(%197, %26) : (i32, i32) -> i32
      %199 = "arith.addi"(%196, %198) : (i32, i32) -> i32
      %200 = "arith.trunci"(%199) : (i32) -> i16
      %201 = "affine.load"(%arg1) {map = #map15} : (memref<16xi16>) -> i16
      %202 = "arith.extsi"(%201) : (i16) -> i32
      %203 = "arith.extsi"(%35) : (i16) -> i32
      %204 = "affine.load"(%arg0, %arg5) {map = #map31} : (memref<16x16xi16>, index) -> i16
      %205 = "arith.extsi"(%204) : (i16) -> i32
      %206 = "arith.muli"(%203, %205) : (i32, i32) -> i32
      %207 = "arith.addi"(%202, %206) : (i32, i32) -> i32
      %208 = "arith.trunci"(%207) : (i32) -> i16
      "affine.store"(%208, %arg1) {map = #map15} : (i16, memref<16xi16>) -> ()
      %209 = "arith.extsi"(%200) : (i16) -> i32
      %210 = "arith.extsi"(%204) : (i16) -> i32
      %211 = "arith.muli"(%210, %28) : (i32, i32) -> i32
      %212 = "arith.addi"(%209, %211) : (i32, i32) -> i32
      %213 = "arith.trunci"(%212) : (i32) -> i16
      %214 = "affine.load"(%arg1) {map = #map16} : (memref<16xi16>) -> i16
      %215 = "arith.extsi"(%214) : (i16) -> i32
      %216 = "arith.extsi"(%35) : (i16) -> i32
      %217 = "affine.load"(%arg0, %arg5) {map = #map32} : (memref<16x16xi16>, index) -> i16
      %218 = "arith.extsi"(%217) : (i16) -> i32
      %219 = "arith.muli"(%216, %218) : (i32, i32) -> i32
      %220 = "arith.addi"(%215, %219) : (i32, i32) -> i32
      %221 = "arith.trunci"(%220) : (i32) -> i16
      "affine.store"(%221, %arg1) {map = #map16} : (i16, memref<16xi16>) -> ()
      %222 = "arith.extsi"(%213) : (i16) -> i32
      %223 = "arith.extsi"(%217) : (i16) -> i32
      %224 = "arith.muli"(%223, %30) : (i32, i32) -> i32
      %225 = "arith.addi"(%222, %224) : (i32, i32) -> i32
      %226 = "arith.trunci"(%225) : (i32) -> i16
      %227 = "affine.load"(%arg1) {map = #map17} : (memref<16xi16>) -> i16
      %228 = "arith.extsi"(%227) : (i16) -> i32
      %229 = "arith.extsi"(%35) : (i16) -> i32
      %230 = "affine.load"(%arg0, %arg5) {map = #map33} : (memref<16x16xi16>, index) -> i16
      %231 = "arith.extsi"(%230) : (i16) -> i32
      %232 = "arith.muli"(%229, %231) : (i32, i32) -> i32
      %233 = "arith.addi"(%228, %232) : (i32, i32) -> i32
      %234 = "arith.trunci"(%233) : (i32) -> i16
      "affine.store"(%234, %arg1) {map = #map17} : (i16, memref<16xi16>) -> ()
      %235 = "arith.extsi"(%226) : (i16) -> i32
      %236 = "arith.extsi"(%230) : (i16) -> i32
      %237 = "arith.muli"(%236, %32) : (i32, i32) -> i32
      %238 = "arith.addi"(%235, %237) : (i32, i32) -> i32
      %239 = "arith.trunci"(%238) : (i32) -> i16
      "affine.store"(%239, %arg2, %arg5) {map = #map} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
