#map = affine_map<() -> ()>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (1)>
#map3 = affine_map<() -> (2)>
#map4 = affine_map<() -> (3)>
#map5 = affine_map<() -> (4)>
#map6 = affine_map<() -> (5)>
#map7 = affine_map<() -> (6)>
#map8 = affine_map<() -> (7)>
#map9 = affine_map<() -> (8)>
#map10 = affine_map<() -> (9)>
#map11 = affine_map<() -> (10)>
#map12 = affine_map<() -> (11)>
#map13 = affine_map<() -> (12)>
#map14 = affine_map<() -> (13)>
#map15 = affine_map<() -> (14)>
#map16 = affine_map<() -> (15)>
#map17 = affine_map<(d0) -> (d0)>
#map18 = affine_map<() -> (16)>
#map19 = affine_map<(d0) -> (0, d0)>
#map20 = affine_map<(d0) -> (1, d0)>
#map21 = affine_map<(d0) -> (2, d0)>
#map22 = affine_map<(d0) -> (3, d0)>
#map23 = affine_map<(d0) -> (4, d0)>
#map24 = affine_map<(d0) -> (5, d0)>
#map25 = affine_map<(d0) -> (6, d0)>
#map26 = affine_map<(d0) -> (7, d0)>
#map27 = affine_map<(d0) -> (8, d0)>
#map28 = affine_map<(d0) -> (9, d0)>
#map29 = affine_map<(d0) -> (10, d0)>
#map30 = affine_map<(d0) -> (11, d0)>
#map31 = affine_map<(d0) -> (12, d0)>
#map32 = affine_map<(d0) -> (13, d0)>
#map33 = affine_map<(d0) -> (14, d0)>
#map34 = affine_map<(d0) -> (15, d0)>
#map35 = affine_map<(d0) -> (d0, 0)>
#map36 = affine_map<(d0) -> (d0, 1)>
#map37 = affine_map<(d0) -> (d0, 2)>
#map38 = affine_map<(d0) -> (d0, 3)>
#map39 = affine_map<(d0) -> (d0, 4)>
#map40 = affine_map<(d0) -> (d0, 5)>
#map41 = affine_map<(d0) -> (d0, 6)>
#map42 = affine_map<(d0) -> (d0, 7)>
#map43 = affine_map<(d0) -> (d0, 8)>
#map44 = affine_map<(d0) -> (d0, 9)>
#map45 = affine_map<(d0) -> (d0, 10)>
#map46 = affine_map<(d0) -> (d0, 11)>
#map47 = affine_map<(d0) -> (d0, 12)>
#map48 = affine_map<(d0) -> (d0, 13)>
#map49 = affine_map<(d0) -> (d0, 14)>
#map50 = affine_map<(d0) -> (d0, 15)>
"builtin.module"() ({
  "func.func"() <{function_type = (i16, i16, memref<16x16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>, memref<16xi16>) -> (), sym_name = "kernel_gemver"}> ({
  ^bb0(%arg0: i16, %arg1: i16, %arg2: memref<16x16xi16>, %arg3: memref<16xi16>, %arg4: memref<16xi16>, %arg5: memref<16xi16>, %arg6: memref<16xi16>, %arg7: memref<16xi16>, %arg8: memref<16xi16>, %arg9: memref<16xi16>, %arg10: memref<16xi16>):
    %0 = "arith.constant"() <{value = 15 : i16}> : () -> i16
    %1 = "arith.constant"() <{value = 15 : index}> : () -> index
    %2 = "llvm.mlir.undef"() : () -> i16
    %3 = "memref.alloca"() <{operandSegmentSizes = array<i32: 0, 0>}> : () -> memref<i16>
    "affine.store"(%2, %3) {map = #map} : (i16, memref<i16>) -> ()
    %4 = "affine.load"(%arg4) {map = #map1} : (memref<16xi16>) -> i16
    %5 = "arith.extsi"(%4) : (i16) -> i32
    %6 = "affine.load"(%arg6) {map = #map1} : (memref<16xi16>) -> i16
    %7 = "arith.extsi"(%6) : (i16) -> i32
    %8 = "affine.load"(%arg4) {map = #map2} : (memref<16xi16>) -> i16
    %9 = "arith.extsi"(%8) : (i16) -> i32
    %10 = "affine.load"(%arg6) {map = #map2} : (memref<16xi16>) -> i16
    %11 = "arith.extsi"(%10) : (i16) -> i32
    %12 = "affine.load"(%arg4) {map = #map3} : (memref<16xi16>) -> i16
    %13 = "arith.extsi"(%12) : (i16) -> i32
    %14 = "affine.load"(%arg6) {map = #map3} : (memref<16xi16>) -> i16
    %15 = "arith.extsi"(%14) : (i16) -> i32
    %16 = "affine.load"(%arg4) {map = #map4} : (memref<16xi16>) -> i16
    %17 = "arith.extsi"(%16) : (i16) -> i32
    %18 = "affine.load"(%arg6) {map = #map4} : (memref<16xi16>) -> i16
    %19 = "arith.extsi"(%18) : (i16) -> i32
    %20 = "affine.load"(%arg4) {map = #map5} : (memref<16xi16>) -> i16
    %21 = "arith.extsi"(%20) : (i16) -> i32
    %22 = "affine.load"(%arg6) {map = #map5} : (memref<16xi16>) -> i16
    %23 = "arith.extsi"(%22) : (i16) -> i32
    %24 = "affine.load"(%arg4) {map = #map6} : (memref<16xi16>) -> i16
    %25 = "arith.extsi"(%24) : (i16) -> i32
    %26 = "affine.load"(%arg6) {map = #map6} : (memref<16xi16>) -> i16
    %27 = "arith.extsi"(%26) : (i16) -> i32
    %28 = "affine.load"(%arg4) {map = #map7} : (memref<16xi16>) -> i16
    %29 = "arith.extsi"(%28) : (i16) -> i32
    %30 = "affine.load"(%arg6) {map = #map7} : (memref<16xi16>) -> i16
    %31 = "arith.extsi"(%30) : (i16) -> i32
    %32 = "affine.load"(%arg4) {map = #map8} : (memref<16xi16>) -> i16
    %33 = "arith.extsi"(%32) : (i16) -> i32
    %34 = "affine.load"(%arg6) {map = #map8} : (memref<16xi16>) -> i16
    %35 = "arith.extsi"(%34) : (i16) -> i32
    %36 = "affine.load"(%arg4) {map = #map9} : (memref<16xi16>) -> i16
    %37 = "arith.extsi"(%36) : (i16) -> i32
    %38 = "affine.load"(%arg6) {map = #map9} : (memref<16xi16>) -> i16
    %39 = "arith.extsi"(%38) : (i16) -> i32
    %40 = "affine.load"(%arg4) {map = #map10} : (memref<16xi16>) -> i16
    %41 = "arith.extsi"(%40) : (i16) -> i32
    %42 = "affine.load"(%arg6) {map = #map10} : (memref<16xi16>) -> i16
    %43 = "arith.extsi"(%42) : (i16) -> i32
    %44 = "affine.load"(%arg4) {map = #map11} : (memref<16xi16>) -> i16
    %45 = "arith.extsi"(%44) : (i16) -> i32
    %46 = "affine.load"(%arg6) {map = #map11} : (memref<16xi16>) -> i16
    %47 = "arith.extsi"(%46) : (i16) -> i32
    %48 = "affine.load"(%arg4) {map = #map12} : (memref<16xi16>) -> i16
    %49 = "arith.extsi"(%48) : (i16) -> i32
    %50 = "affine.load"(%arg6) {map = #map12} : (memref<16xi16>) -> i16
    %51 = "arith.extsi"(%50) : (i16) -> i32
    %52 = "affine.load"(%arg4) {map = #map13} : (memref<16xi16>) -> i16
    %53 = "arith.extsi"(%52) : (i16) -> i32
    %54 = "affine.load"(%arg6) {map = #map13} : (memref<16xi16>) -> i16
    %55 = "arith.extsi"(%54) : (i16) -> i32
    %56 = "affine.load"(%arg4) {map = #map14} : (memref<16xi16>) -> i16
    %57 = "arith.extsi"(%56) : (i16) -> i32
    %58 = "affine.load"(%arg6) {map = #map14} : (memref<16xi16>) -> i16
    %59 = "arith.extsi"(%58) : (i16) -> i32
    %60 = "affine.load"(%arg4) {map = #map15} : (memref<16xi16>) -> i16
    %61 = "arith.extsi"(%60) : (i16) -> i32
    %62 = "affine.load"(%arg6) {map = #map15} : (memref<16xi16>) -> i16
    %63 = "arith.extsi"(%62) : (i16) -> i32
    %64 = "affine.load"(%arg4) {map = #map16} : (memref<16xi16>) -> i16
    %65 = "arith.extsi"(%64) : (i16) -> i32
    %66 = "affine.load"(%arg6) {map = #map16} : (memref<16xi16>) -> i16
    %67 = "arith.extsi"(%66) : (i16) -> i32
    "affine.for"() ({
    ^bb0(%arg11: index):
      %229 = "affine.load"(%3) {map = #map} : (memref<i16>) -> i16
      %230 = "arith.extui"(%229) : (i16) -> i32
      %231 = "arith.index_cast"(%230) : (i32) -> index
      %232 = "memref.load"(%arg2, %arg11, %231) : (memref<16x16xi16>, index, index) -> i16
      %233 = "affine.load"(%arg3, %arg11) {map = #map17} : (memref<16xi16>, index) -> i16
      %234 = "arith.extsi"(%233) : (i16) -> i32
      %235 = "affine.load"(%arg5, %arg11) {map = #map17} : (memref<16xi16>, index) -> i16
      %236 = "arith.extsi"(%235) : (i16) -> i32
      %237 = "arith.extsi"(%232) : (i16) -> i32
      %238 = "arith.muli"(%234, %5) : (i32, i32) -> i32
      %239 = "arith.addi"(%237, %238) : (i32, i32) -> i32
      %240 = "arith.muli"(%236, %7) : (i32, i32) -> i32
      %241 = "arith.addi"(%239, %240) : (i32, i32) -> i32
      %242 = "arith.trunci"(%241) : (i32) -> i16
      %243 = "arith.extsi"(%242) : (i16) -> i32
      %244 = "arith.muli"(%234, %9) : (i32, i32) -> i32
      %245 = "arith.addi"(%243, %244) : (i32, i32) -> i32
      %246 = "arith.muli"(%236, %11) : (i32, i32) -> i32
      %247 = "arith.addi"(%245, %246) : (i32, i32) -> i32
      %248 = "arith.trunci"(%247) : (i32) -> i16
      %249 = "arith.extsi"(%248) : (i16) -> i32
      %250 = "arith.muli"(%234, %13) : (i32, i32) -> i32
      %251 = "arith.addi"(%249, %250) : (i32, i32) -> i32
      %252 = "arith.muli"(%236, %15) : (i32, i32) -> i32
      %253 = "arith.addi"(%251, %252) : (i32, i32) -> i32
      %254 = "arith.trunci"(%253) : (i32) -> i16
      %255 = "arith.extsi"(%254) : (i16) -> i32
      %256 = "arith.muli"(%234, %17) : (i32, i32) -> i32
      %257 = "arith.addi"(%255, %256) : (i32, i32) -> i32
      %258 = "arith.muli"(%236, %19) : (i32, i32) -> i32
      %259 = "arith.addi"(%257, %258) : (i32, i32) -> i32
      %260 = "arith.trunci"(%259) : (i32) -> i16
      %261 = "arith.extsi"(%260) : (i16) -> i32
      %262 = "arith.muli"(%234, %21) : (i32, i32) -> i32
      %263 = "arith.addi"(%261, %262) : (i32, i32) -> i32
      %264 = "arith.muli"(%236, %23) : (i32, i32) -> i32
      %265 = "arith.addi"(%263, %264) : (i32, i32) -> i32
      %266 = "arith.trunci"(%265) : (i32) -> i16
      %267 = "arith.extsi"(%266) : (i16) -> i32
      %268 = "arith.muli"(%234, %25) : (i32, i32) -> i32
      %269 = "arith.addi"(%267, %268) : (i32, i32) -> i32
      %270 = "arith.muli"(%236, %27) : (i32, i32) -> i32
      %271 = "arith.addi"(%269, %270) : (i32, i32) -> i32
      %272 = "arith.trunci"(%271) : (i32) -> i16
      %273 = "arith.extsi"(%272) : (i16) -> i32
      %274 = "arith.muli"(%234, %29) : (i32, i32) -> i32
      %275 = "arith.addi"(%273, %274) : (i32, i32) -> i32
      %276 = "arith.muli"(%236, %31) : (i32, i32) -> i32
      %277 = "arith.addi"(%275, %276) : (i32, i32) -> i32
      %278 = "arith.trunci"(%277) : (i32) -> i16
      %279 = "arith.extsi"(%278) : (i16) -> i32
      %280 = "arith.muli"(%234, %33) : (i32, i32) -> i32
      %281 = "arith.addi"(%279, %280) : (i32, i32) -> i32
      %282 = "arith.muli"(%236, %35) : (i32, i32) -> i32
      %283 = "arith.addi"(%281, %282) : (i32, i32) -> i32
      %284 = "arith.trunci"(%283) : (i32) -> i16
      %285 = "arith.extsi"(%284) : (i16) -> i32
      %286 = "arith.muli"(%234, %37) : (i32, i32) -> i32
      %287 = "arith.addi"(%285, %286) : (i32, i32) -> i32
      %288 = "arith.muli"(%236, %39) : (i32, i32) -> i32
      %289 = "arith.addi"(%287, %288) : (i32, i32) -> i32
      %290 = "arith.trunci"(%289) : (i32) -> i16
      %291 = "arith.extsi"(%290) : (i16) -> i32
      %292 = "arith.muli"(%234, %41) : (i32, i32) -> i32
      %293 = "arith.addi"(%291, %292) : (i32, i32) -> i32
      %294 = "arith.muli"(%236, %43) : (i32, i32) -> i32
      %295 = "arith.addi"(%293, %294) : (i32, i32) -> i32
      %296 = "arith.trunci"(%295) : (i32) -> i16
      %297 = "arith.extsi"(%296) : (i16) -> i32
      %298 = "arith.muli"(%234, %45) : (i32, i32) -> i32
      %299 = "arith.addi"(%297, %298) : (i32, i32) -> i32
      %300 = "arith.muli"(%236, %47) : (i32, i32) -> i32
      %301 = "arith.addi"(%299, %300) : (i32, i32) -> i32
      %302 = "arith.trunci"(%301) : (i32) -> i16
      %303 = "arith.extsi"(%302) : (i16) -> i32
      %304 = "arith.muli"(%234, %49) : (i32, i32) -> i32
      %305 = "arith.addi"(%303, %304) : (i32, i32) -> i32
      %306 = "arith.muli"(%236, %51) : (i32, i32) -> i32
      %307 = "arith.addi"(%305, %306) : (i32, i32) -> i32
      %308 = "arith.trunci"(%307) : (i32) -> i16
      %309 = "arith.extsi"(%308) : (i16) -> i32
      %310 = "arith.muli"(%234, %53) : (i32, i32) -> i32
      %311 = "arith.addi"(%309, %310) : (i32, i32) -> i32
      %312 = "arith.muli"(%236, %55) : (i32, i32) -> i32
      %313 = "arith.addi"(%311, %312) : (i32, i32) -> i32
      %314 = "arith.trunci"(%313) : (i32) -> i16
      %315 = "arith.extsi"(%314) : (i16) -> i32
      %316 = "arith.muli"(%234, %57) : (i32, i32) -> i32
      %317 = "arith.addi"(%315, %316) : (i32, i32) -> i32
      %318 = "arith.muli"(%236, %59) : (i32, i32) -> i32
      %319 = "arith.addi"(%317, %318) : (i32, i32) -> i32
      %320 = "arith.trunci"(%319) : (i32) -> i16
      %321 = "arith.extsi"(%320) : (i16) -> i32
      %322 = "arith.muli"(%234, %61) : (i32, i32) -> i32
      %323 = "arith.addi"(%321, %322) : (i32, i32) -> i32
      %324 = "arith.muli"(%236, %63) : (i32, i32) -> i32
      %325 = "arith.addi"(%323, %324) : (i32, i32) -> i32
      %326 = "arith.trunci"(%325) : (i32) -> i16
      "affine.store"(%0, %3) {map = #map} : (i16, memref<i16>) -> ()
      %327 = "arith.extsi"(%326) : (i16) -> i32
      %328 = "arith.muli"(%234, %65) : (i32, i32) -> i32
      %329 = "arith.addi"(%327, %328) : (i32, i32) -> i32
      %330 = "arith.muli"(%236, %67) : (i32, i32) -> i32
      %331 = "arith.addi"(%329, %330) : (i32, i32) -> i32
      %332 = "arith.trunci"(%331) : (i32) -> i16
      "memref.store"(%332, %arg2, %arg11, %1) : (i16, memref<16x16xi16>, index, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map18} : () -> ()
    %68 = "arith.extsi"(%arg1) : (i16) -> i32
    %69 = "affine.load"(%arg9) {map = #map1} : (memref<16xi16>) -> i16
    %70 = "arith.extsi"(%69) : (i16) -> i32
    %71 = "affine.load"(%arg9) {map = #map2} : (memref<16xi16>) -> i16
    %72 = "arith.extsi"(%71) : (i16) -> i32
    %73 = "affine.load"(%arg9) {map = #map3} : (memref<16xi16>) -> i16
    %74 = "arith.extsi"(%73) : (i16) -> i32
    %75 = "affine.load"(%arg9) {map = #map4} : (memref<16xi16>) -> i16
    %76 = "arith.extsi"(%75) : (i16) -> i32
    %77 = "affine.load"(%arg9) {map = #map5} : (memref<16xi16>) -> i16
    %78 = "arith.extsi"(%77) : (i16) -> i32
    %79 = "affine.load"(%arg9) {map = #map6} : (memref<16xi16>) -> i16
    %80 = "arith.extsi"(%79) : (i16) -> i32
    %81 = "affine.load"(%arg9) {map = #map7} : (memref<16xi16>) -> i16
    %82 = "arith.extsi"(%81) : (i16) -> i32
    %83 = "affine.load"(%arg9) {map = #map8} : (memref<16xi16>) -> i16
    %84 = "arith.extsi"(%83) : (i16) -> i32
    %85 = "affine.load"(%arg9) {map = #map9} : (memref<16xi16>) -> i16
    %86 = "arith.extsi"(%85) : (i16) -> i32
    %87 = "affine.load"(%arg9) {map = #map10} : (memref<16xi16>) -> i16
    %88 = "arith.extsi"(%87) : (i16) -> i32
    %89 = "affine.load"(%arg9) {map = #map11} : (memref<16xi16>) -> i16
    %90 = "arith.extsi"(%89) : (i16) -> i32
    %91 = "affine.load"(%arg9) {map = #map12} : (memref<16xi16>) -> i16
    %92 = "arith.extsi"(%91) : (i16) -> i32
    %93 = "affine.load"(%arg9) {map = #map13} : (memref<16xi16>) -> i16
    %94 = "arith.extsi"(%93) : (i16) -> i32
    %95 = "affine.load"(%arg9) {map = #map14} : (memref<16xi16>) -> i16
    %96 = "arith.extsi"(%95) : (i16) -> i32
    %97 = "affine.load"(%arg9) {map = #map15} : (memref<16xi16>) -> i16
    %98 = "arith.extsi"(%97) : (i16) -> i32
    %99 = "affine.load"(%arg9) {map = #map16} : (memref<16xi16>) -> i16
    %100 = "arith.extsi"(%99) : (i16) -> i32
    "affine.for"() ({
    ^bb0(%arg11: index):
      "affine.store"(%0, %3) {map = #map} : (i16, memref<i16>) -> ()
      %229 = "affine.load"(%arg8, %arg11) {map = #map17} : (memref<16xi16>, index) -> i16
      %230 = "arith.extsi"(%229) : (i16) -> i32
      %231 = "affine.load"(%arg2, %arg11) {map = #map19} : (memref<16x16xi16>, index) -> i16
      %232 = "arith.extsi"(%231) : (i16) -> i32
      %233 = "arith.muli"(%68, %232) : (i32, i32) -> i32
      %234 = "arith.muli"(%233, %70) : (i32, i32) -> i32
      %235 = "arith.addi"(%230, %234) : (i32, i32) -> i32
      %236 = "arith.trunci"(%235) : (i32) -> i16
      %237 = "arith.extsi"(%236) : (i16) -> i32
      %238 = "affine.load"(%arg2, %arg11) {map = #map20} : (memref<16x16xi16>, index) -> i16
      %239 = "arith.extsi"(%238) : (i16) -> i32
      %240 = "arith.muli"(%68, %239) : (i32, i32) -> i32
      %241 = "arith.muli"(%240, %72) : (i32, i32) -> i32
      %242 = "arith.addi"(%237, %241) : (i32, i32) -> i32
      %243 = "arith.trunci"(%242) : (i32) -> i16
      %244 = "arith.extsi"(%243) : (i16) -> i32
      %245 = "affine.load"(%arg2, %arg11) {map = #map21} : (memref<16x16xi16>, index) -> i16
      %246 = "arith.extsi"(%245) : (i16) -> i32
      %247 = "arith.muli"(%68, %246) : (i32, i32) -> i32
      %248 = "arith.muli"(%247, %74) : (i32, i32) -> i32
      %249 = "arith.addi"(%244, %248) : (i32, i32) -> i32
      %250 = "arith.trunci"(%249) : (i32) -> i16
      %251 = "arith.extsi"(%250) : (i16) -> i32
      %252 = "affine.load"(%arg2, %arg11) {map = #map22} : (memref<16x16xi16>, index) -> i16
      %253 = "arith.extsi"(%252) : (i16) -> i32
      %254 = "arith.muli"(%68, %253) : (i32, i32) -> i32
      %255 = "arith.muli"(%254, %76) : (i32, i32) -> i32
      %256 = "arith.addi"(%251, %255) : (i32, i32) -> i32
      %257 = "arith.trunci"(%256) : (i32) -> i16
      %258 = "arith.extsi"(%257) : (i16) -> i32
      %259 = "affine.load"(%arg2, %arg11) {map = #map23} : (memref<16x16xi16>, index) -> i16
      %260 = "arith.extsi"(%259) : (i16) -> i32
      %261 = "arith.muli"(%68, %260) : (i32, i32) -> i32
      %262 = "arith.muli"(%261, %78) : (i32, i32) -> i32
      %263 = "arith.addi"(%258, %262) : (i32, i32) -> i32
      %264 = "arith.trunci"(%263) : (i32) -> i16
      %265 = "arith.extsi"(%264) : (i16) -> i32
      %266 = "affine.load"(%arg2, %arg11) {map = #map24} : (memref<16x16xi16>, index) -> i16
      %267 = "arith.extsi"(%266) : (i16) -> i32
      %268 = "arith.muli"(%68, %267) : (i32, i32) -> i32
      %269 = "arith.muli"(%268, %80) : (i32, i32) -> i32
      %270 = "arith.addi"(%265, %269) : (i32, i32) -> i32
      %271 = "arith.trunci"(%270) : (i32) -> i16
      %272 = "arith.extsi"(%271) : (i16) -> i32
      %273 = "affine.load"(%arg2, %arg11) {map = #map25} : (memref<16x16xi16>, index) -> i16
      %274 = "arith.extsi"(%273) : (i16) -> i32
      %275 = "arith.muli"(%68, %274) : (i32, i32) -> i32
      %276 = "arith.muli"(%275, %82) : (i32, i32) -> i32
      %277 = "arith.addi"(%272, %276) : (i32, i32) -> i32
      %278 = "arith.trunci"(%277) : (i32) -> i16
      %279 = "arith.extsi"(%278) : (i16) -> i32
      %280 = "affine.load"(%arg2, %arg11) {map = #map26} : (memref<16x16xi16>, index) -> i16
      %281 = "arith.extsi"(%280) : (i16) -> i32
      %282 = "arith.muli"(%68, %281) : (i32, i32) -> i32
      %283 = "arith.muli"(%282, %84) : (i32, i32) -> i32
      %284 = "arith.addi"(%279, %283) : (i32, i32) -> i32
      %285 = "arith.trunci"(%284) : (i32) -> i16
      %286 = "arith.extsi"(%285) : (i16) -> i32
      %287 = "affine.load"(%arg2, %arg11) {map = #map27} : (memref<16x16xi16>, index) -> i16
      %288 = "arith.extsi"(%287) : (i16) -> i32
      %289 = "arith.muli"(%68, %288) : (i32, i32) -> i32
      %290 = "arith.muli"(%289, %86) : (i32, i32) -> i32
      %291 = "arith.addi"(%286, %290) : (i32, i32) -> i32
      %292 = "arith.trunci"(%291) : (i32) -> i16
      %293 = "arith.extsi"(%292) : (i16) -> i32
      %294 = "affine.load"(%arg2, %arg11) {map = #map28} : (memref<16x16xi16>, index) -> i16
      %295 = "arith.extsi"(%294) : (i16) -> i32
      %296 = "arith.muli"(%68, %295) : (i32, i32) -> i32
      %297 = "arith.muli"(%296, %88) : (i32, i32) -> i32
      %298 = "arith.addi"(%293, %297) : (i32, i32) -> i32
      %299 = "arith.trunci"(%298) : (i32) -> i16
      %300 = "arith.extsi"(%299) : (i16) -> i32
      %301 = "affine.load"(%arg2, %arg11) {map = #map29} : (memref<16x16xi16>, index) -> i16
      %302 = "arith.extsi"(%301) : (i16) -> i32
      %303 = "arith.muli"(%68, %302) : (i32, i32) -> i32
      %304 = "arith.muli"(%303, %90) : (i32, i32) -> i32
      %305 = "arith.addi"(%300, %304) : (i32, i32) -> i32
      %306 = "arith.trunci"(%305) : (i32) -> i16
      %307 = "arith.extsi"(%306) : (i16) -> i32
      %308 = "affine.load"(%arg2, %arg11) {map = #map30} : (memref<16x16xi16>, index) -> i16
      %309 = "arith.extsi"(%308) : (i16) -> i32
      %310 = "arith.muli"(%68, %309) : (i32, i32) -> i32
      %311 = "arith.muli"(%310, %92) : (i32, i32) -> i32
      %312 = "arith.addi"(%307, %311) : (i32, i32) -> i32
      %313 = "arith.trunci"(%312) : (i32) -> i16
      %314 = "arith.extsi"(%313) : (i16) -> i32
      %315 = "affine.load"(%arg2, %arg11) {map = #map31} : (memref<16x16xi16>, index) -> i16
      %316 = "arith.extsi"(%315) : (i16) -> i32
      %317 = "arith.muli"(%68, %316) : (i32, i32) -> i32
      %318 = "arith.muli"(%317, %94) : (i32, i32) -> i32
      %319 = "arith.addi"(%314, %318) : (i32, i32) -> i32
      %320 = "arith.trunci"(%319) : (i32) -> i16
      %321 = "arith.extsi"(%320) : (i16) -> i32
      %322 = "affine.load"(%arg2, %arg11) {map = #map32} : (memref<16x16xi16>, index) -> i16
      %323 = "arith.extsi"(%322) : (i16) -> i32
      %324 = "arith.muli"(%68, %323) : (i32, i32) -> i32
      %325 = "arith.muli"(%324, %96) : (i32, i32) -> i32
      %326 = "arith.addi"(%321, %325) : (i32, i32) -> i32
      %327 = "arith.trunci"(%326) : (i32) -> i16
      %328 = "arith.extsi"(%327) : (i16) -> i32
      %329 = "affine.load"(%arg2, %arg11) {map = #map33} : (memref<16x16xi16>, index) -> i16
      %330 = "arith.extsi"(%329) : (i16) -> i32
      %331 = "arith.muli"(%68, %330) : (i32, i32) -> i32
      %332 = "arith.muli"(%331, %98) : (i32, i32) -> i32
      %333 = "arith.addi"(%328, %332) : (i32, i32) -> i32
      %334 = "arith.trunci"(%333) : (i32) -> i16
      %335 = "arith.extsi"(%334) : (i16) -> i32
      %336 = "affine.load"(%arg2, %arg11) {map = #map34} : (memref<16x16xi16>, index) -> i16
      %337 = "arith.extsi"(%336) : (i16) -> i32
      %338 = "arith.muli"(%68, %337) : (i32, i32) -> i32
      %339 = "arith.muli"(%338, %100) : (i32, i32) -> i32
      %340 = "arith.addi"(%335, %339) : (i32, i32) -> i32
      %341 = "arith.trunci"(%340) : (i32) -> i16
      "affine.store"(%341, %arg8, %arg11) {map = #map17} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map18} : () -> ()
    %101 = "affine.load"(%arg8) {map = #map1} : (memref<16xi16>) -> i16
    %102 = "arith.extsi"(%101) : (i16) -> i32
    %103 = "affine.load"(%arg10) {map = #map1} : (memref<16xi16>) -> i16
    %104 = "arith.extsi"(%103) : (i16) -> i32
    %105 = "arith.addi"(%102, %104) : (i32, i32) -> i32
    %106 = "arith.trunci"(%105) : (i32) -> i16
    "affine.store"(%106, %arg8) {map = #map1} : (i16, memref<16xi16>) -> ()
    %107 = "affine.load"(%arg8) {map = #map2} : (memref<16xi16>) -> i16
    %108 = "arith.extsi"(%107) : (i16) -> i32
    %109 = "affine.load"(%arg10) {map = #map2} : (memref<16xi16>) -> i16
    %110 = "arith.extsi"(%109) : (i16) -> i32
    %111 = "arith.addi"(%108, %110) : (i32, i32) -> i32
    %112 = "arith.trunci"(%111) : (i32) -> i16
    "affine.store"(%112, %arg8) {map = #map2} : (i16, memref<16xi16>) -> ()
    %113 = "affine.load"(%arg8) {map = #map3} : (memref<16xi16>) -> i16
    %114 = "arith.extsi"(%113) : (i16) -> i32
    %115 = "affine.load"(%arg10) {map = #map3} : (memref<16xi16>) -> i16
    %116 = "arith.extsi"(%115) : (i16) -> i32
    %117 = "arith.addi"(%114, %116) : (i32, i32) -> i32
    %118 = "arith.trunci"(%117) : (i32) -> i16
    "affine.store"(%118, %arg8) {map = #map3} : (i16, memref<16xi16>) -> ()
    %119 = "affine.load"(%arg8) {map = #map4} : (memref<16xi16>) -> i16
    %120 = "arith.extsi"(%119) : (i16) -> i32
    %121 = "affine.load"(%arg10) {map = #map4} : (memref<16xi16>) -> i16
    %122 = "arith.extsi"(%121) : (i16) -> i32
    %123 = "arith.addi"(%120, %122) : (i32, i32) -> i32
    %124 = "arith.trunci"(%123) : (i32) -> i16
    "affine.store"(%124, %arg8) {map = #map4} : (i16, memref<16xi16>) -> ()
    %125 = "affine.load"(%arg8) {map = #map5} : (memref<16xi16>) -> i16
    %126 = "arith.extsi"(%125) : (i16) -> i32
    %127 = "affine.load"(%arg10) {map = #map5} : (memref<16xi16>) -> i16
    %128 = "arith.extsi"(%127) : (i16) -> i32
    %129 = "arith.addi"(%126, %128) : (i32, i32) -> i32
    %130 = "arith.trunci"(%129) : (i32) -> i16
    "affine.store"(%130, %arg8) {map = #map5} : (i16, memref<16xi16>) -> ()
    %131 = "affine.load"(%arg8) {map = #map6} : (memref<16xi16>) -> i16
    %132 = "arith.extsi"(%131) : (i16) -> i32
    %133 = "affine.load"(%arg10) {map = #map6} : (memref<16xi16>) -> i16
    %134 = "arith.extsi"(%133) : (i16) -> i32
    %135 = "arith.addi"(%132, %134) : (i32, i32) -> i32
    %136 = "arith.trunci"(%135) : (i32) -> i16
    "affine.store"(%136, %arg8) {map = #map6} : (i16, memref<16xi16>) -> ()
    %137 = "affine.load"(%arg8) {map = #map7} : (memref<16xi16>) -> i16
    %138 = "arith.extsi"(%137) : (i16) -> i32
    %139 = "affine.load"(%arg10) {map = #map7} : (memref<16xi16>) -> i16
    %140 = "arith.extsi"(%139) : (i16) -> i32
    %141 = "arith.addi"(%138, %140) : (i32, i32) -> i32
    %142 = "arith.trunci"(%141) : (i32) -> i16
    "affine.store"(%142, %arg8) {map = #map7} : (i16, memref<16xi16>) -> ()
    %143 = "affine.load"(%arg8) {map = #map8} : (memref<16xi16>) -> i16
    %144 = "arith.extsi"(%143) : (i16) -> i32
    %145 = "affine.load"(%arg10) {map = #map8} : (memref<16xi16>) -> i16
    %146 = "arith.extsi"(%145) : (i16) -> i32
    %147 = "arith.addi"(%144, %146) : (i32, i32) -> i32
    %148 = "arith.trunci"(%147) : (i32) -> i16
    "affine.store"(%148, %arg8) {map = #map8} : (i16, memref<16xi16>) -> ()
    %149 = "affine.load"(%arg8) {map = #map9} : (memref<16xi16>) -> i16
    %150 = "arith.extsi"(%149) : (i16) -> i32
    %151 = "affine.load"(%arg10) {map = #map9} : (memref<16xi16>) -> i16
    %152 = "arith.extsi"(%151) : (i16) -> i32
    %153 = "arith.addi"(%150, %152) : (i32, i32) -> i32
    %154 = "arith.trunci"(%153) : (i32) -> i16
    "affine.store"(%154, %arg8) {map = #map9} : (i16, memref<16xi16>) -> ()
    %155 = "affine.load"(%arg8) {map = #map10} : (memref<16xi16>) -> i16
    %156 = "arith.extsi"(%155) : (i16) -> i32
    %157 = "affine.load"(%arg10) {map = #map10} : (memref<16xi16>) -> i16
    %158 = "arith.extsi"(%157) : (i16) -> i32
    %159 = "arith.addi"(%156, %158) : (i32, i32) -> i32
    %160 = "arith.trunci"(%159) : (i32) -> i16
    "affine.store"(%160, %arg8) {map = #map10} : (i16, memref<16xi16>) -> ()
    %161 = "affine.load"(%arg8) {map = #map11} : (memref<16xi16>) -> i16
    %162 = "arith.extsi"(%161) : (i16) -> i32
    %163 = "affine.load"(%arg10) {map = #map11} : (memref<16xi16>) -> i16
    %164 = "arith.extsi"(%163) : (i16) -> i32
    %165 = "arith.addi"(%162, %164) : (i32, i32) -> i32
    %166 = "arith.trunci"(%165) : (i32) -> i16
    "affine.store"(%166, %arg8) {map = #map11} : (i16, memref<16xi16>) -> ()
    %167 = "affine.load"(%arg8) {map = #map12} : (memref<16xi16>) -> i16
    %168 = "arith.extsi"(%167) : (i16) -> i32
    %169 = "affine.load"(%arg10) {map = #map12} : (memref<16xi16>) -> i16
    %170 = "arith.extsi"(%169) : (i16) -> i32
    %171 = "arith.addi"(%168, %170) : (i32, i32) -> i32
    %172 = "arith.trunci"(%171) : (i32) -> i16
    "affine.store"(%172, %arg8) {map = #map12} : (i16, memref<16xi16>) -> ()
    %173 = "affine.load"(%arg8) {map = #map13} : (memref<16xi16>) -> i16
    %174 = "arith.extsi"(%173) : (i16) -> i32
    %175 = "affine.load"(%arg10) {map = #map13} : (memref<16xi16>) -> i16
    %176 = "arith.extsi"(%175) : (i16) -> i32
    %177 = "arith.addi"(%174, %176) : (i32, i32) -> i32
    %178 = "arith.trunci"(%177) : (i32) -> i16
    "affine.store"(%178, %arg8) {map = #map13} : (i16, memref<16xi16>) -> ()
    %179 = "affine.load"(%arg8) {map = #map14} : (memref<16xi16>) -> i16
    %180 = "arith.extsi"(%179) : (i16) -> i32
    %181 = "affine.load"(%arg10) {map = #map14} : (memref<16xi16>) -> i16
    %182 = "arith.extsi"(%181) : (i16) -> i32
    %183 = "arith.addi"(%180, %182) : (i32, i32) -> i32
    %184 = "arith.trunci"(%183) : (i32) -> i16
    "affine.store"(%184, %arg8) {map = #map14} : (i16, memref<16xi16>) -> ()
    %185 = "affine.load"(%arg8) {map = #map15} : (memref<16xi16>) -> i16
    %186 = "arith.extsi"(%185) : (i16) -> i32
    %187 = "affine.load"(%arg10) {map = #map15} : (memref<16xi16>) -> i16
    %188 = "arith.extsi"(%187) : (i16) -> i32
    %189 = "arith.addi"(%186, %188) : (i32, i32) -> i32
    %190 = "arith.trunci"(%189) : (i32) -> i16
    "affine.store"(%190, %arg8) {map = #map15} : (i16, memref<16xi16>) -> ()
    %191 = "affine.load"(%arg8) {map = #map16} : (memref<16xi16>) -> i16
    %192 = "arith.extsi"(%191) : (i16) -> i32
    %193 = "affine.load"(%arg10) {map = #map16} : (memref<16xi16>) -> i16
    %194 = "arith.extsi"(%193) : (i16) -> i32
    %195 = "arith.addi"(%192, %194) : (i32, i32) -> i32
    %196 = "arith.trunci"(%195) : (i32) -> i16
    "affine.store"(%196, %arg8) {map = #map16} : (i16, memref<16xi16>) -> ()
    %197 = "arith.extsi"(%arg0) : (i16) -> i32
    %198 = "affine.load"(%arg8) {map = #map1} : (memref<16xi16>) -> i16
    %199 = "arith.extsi"(%198) : (i16) -> i32
    %200 = "affine.load"(%arg8) {map = #map2} : (memref<16xi16>) -> i16
    %201 = "arith.extsi"(%200) : (i16) -> i32
    %202 = "affine.load"(%arg8) {map = #map3} : (memref<16xi16>) -> i16
    %203 = "arith.extsi"(%202) : (i16) -> i32
    %204 = "affine.load"(%arg8) {map = #map4} : (memref<16xi16>) -> i16
    %205 = "arith.extsi"(%204) : (i16) -> i32
    %206 = "affine.load"(%arg8) {map = #map5} : (memref<16xi16>) -> i16
    %207 = "arith.extsi"(%206) : (i16) -> i32
    %208 = "affine.load"(%arg8) {map = #map6} : (memref<16xi16>) -> i16
    %209 = "arith.extsi"(%208) : (i16) -> i32
    %210 = "affine.load"(%arg8) {map = #map7} : (memref<16xi16>) -> i16
    %211 = "arith.extsi"(%210) : (i16) -> i32
    %212 = "affine.load"(%arg8) {map = #map8} : (memref<16xi16>) -> i16
    %213 = "arith.extsi"(%212) : (i16) -> i32
    %214 = "affine.load"(%arg8) {map = #map9} : (memref<16xi16>) -> i16
    %215 = "arith.extsi"(%214) : (i16) -> i32
    %216 = "affine.load"(%arg8) {map = #map10} : (memref<16xi16>) -> i16
    %217 = "arith.extsi"(%216) : (i16) -> i32
    %218 = "affine.load"(%arg8) {map = #map11} : (memref<16xi16>) -> i16
    %219 = "arith.extsi"(%218) : (i16) -> i32
    %220 = "affine.load"(%arg8) {map = #map12} : (memref<16xi16>) -> i16
    %221 = "arith.extsi"(%220) : (i16) -> i32
    %222 = "affine.load"(%arg8) {map = #map13} : (memref<16xi16>) -> i16
    %223 = "arith.extsi"(%222) : (i16) -> i32
    %224 = "affine.load"(%arg8) {map = #map14} : (memref<16xi16>) -> i16
    %225 = "arith.extsi"(%224) : (i16) -> i32
    %226 = "affine.load"(%arg8) {map = #map15} : (memref<16xi16>) -> i16
    %227 = "arith.extsi"(%226) : (i16) -> i32
    %228 = "arith.extsi"(%196) : (i16) -> i32
    "affine.for"() ({
    ^bb0(%arg11: index):
      "affine.store"(%0, %3) {map = #map} : (i16, memref<i16>) -> ()
      %229 = "affine.load"(%arg7, %arg11) {map = #map17} : (memref<16xi16>, index) -> i16
      %230 = "arith.extsi"(%229) : (i16) -> i32
      %231 = "affine.load"(%arg2, %arg11) {map = #map35} : (memref<16x16xi16>, index) -> i16
      %232 = "arith.extsi"(%231) : (i16) -> i32
      %233 = "arith.muli"(%197, %232) : (i32, i32) -> i32
      %234 = "arith.muli"(%233, %199) : (i32, i32) -> i32
      %235 = "arith.addi"(%230, %234) : (i32, i32) -> i32
      %236 = "arith.trunci"(%235) : (i32) -> i16
      %237 = "arith.extsi"(%236) : (i16) -> i32
      %238 = "affine.load"(%arg2, %arg11) {map = #map36} : (memref<16x16xi16>, index) -> i16
      %239 = "arith.extsi"(%238) : (i16) -> i32
      %240 = "arith.muli"(%197, %239) : (i32, i32) -> i32
      %241 = "arith.muli"(%240, %201) : (i32, i32) -> i32
      %242 = "arith.addi"(%237, %241) : (i32, i32) -> i32
      %243 = "arith.trunci"(%242) : (i32) -> i16
      %244 = "arith.extsi"(%243) : (i16) -> i32
      %245 = "affine.load"(%arg2, %arg11) {map = #map37} : (memref<16x16xi16>, index) -> i16
      %246 = "arith.extsi"(%245) : (i16) -> i32
      %247 = "arith.muli"(%197, %246) : (i32, i32) -> i32
      %248 = "arith.muli"(%247, %203) : (i32, i32) -> i32
      %249 = "arith.addi"(%244, %248) : (i32, i32) -> i32
      %250 = "arith.trunci"(%249) : (i32) -> i16
      %251 = "arith.extsi"(%250) : (i16) -> i32
      %252 = "affine.load"(%arg2, %arg11) {map = #map38} : (memref<16x16xi16>, index) -> i16
      %253 = "arith.extsi"(%252) : (i16) -> i32
      %254 = "arith.muli"(%197, %253) : (i32, i32) -> i32
      %255 = "arith.muli"(%254, %205) : (i32, i32) -> i32
      %256 = "arith.addi"(%251, %255) : (i32, i32) -> i32
      %257 = "arith.trunci"(%256) : (i32) -> i16
      %258 = "arith.extsi"(%257) : (i16) -> i32
      %259 = "affine.load"(%arg2, %arg11) {map = #map39} : (memref<16x16xi16>, index) -> i16
      %260 = "arith.extsi"(%259) : (i16) -> i32
      %261 = "arith.muli"(%197, %260) : (i32, i32) -> i32
      %262 = "arith.muli"(%261, %207) : (i32, i32) -> i32
      %263 = "arith.addi"(%258, %262) : (i32, i32) -> i32
      %264 = "arith.trunci"(%263) : (i32) -> i16
      %265 = "arith.extsi"(%264) : (i16) -> i32
      %266 = "affine.load"(%arg2, %arg11) {map = #map40} : (memref<16x16xi16>, index) -> i16
      %267 = "arith.extsi"(%266) : (i16) -> i32
      %268 = "arith.muli"(%197, %267) : (i32, i32) -> i32
      %269 = "arith.muli"(%268, %209) : (i32, i32) -> i32
      %270 = "arith.addi"(%265, %269) : (i32, i32) -> i32
      %271 = "arith.trunci"(%270) : (i32) -> i16
      %272 = "arith.extsi"(%271) : (i16) -> i32
      %273 = "affine.load"(%arg2, %arg11) {map = #map41} : (memref<16x16xi16>, index) -> i16
      %274 = "arith.extsi"(%273) : (i16) -> i32
      %275 = "arith.muli"(%197, %274) : (i32, i32) -> i32
      %276 = "arith.muli"(%275, %211) : (i32, i32) -> i32
      %277 = "arith.addi"(%272, %276) : (i32, i32) -> i32
      %278 = "arith.trunci"(%277) : (i32) -> i16
      %279 = "arith.extsi"(%278) : (i16) -> i32
      %280 = "affine.load"(%arg2, %arg11) {map = #map42} : (memref<16x16xi16>, index) -> i16
      %281 = "arith.extsi"(%280) : (i16) -> i32
      %282 = "arith.muli"(%197, %281) : (i32, i32) -> i32
      %283 = "arith.muli"(%282, %213) : (i32, i32) -> i32
      %284 = "arith.addi"(%279, %283) : (i32, i32) -> i32
      %285 = "arith.trunci"(%284) : (i32) -> i16
      %286 = "arith.extsi"(%285) : (i16) -> i32
      %287 = "affine.load"(%arg2, %arg11) {map = #map43} : (memref<16x16xi16>, index) -> i16
      %288 = "arith.extsi"(%287) : (i16) -> i32
      %289 = "arith.muli"(%197, %288) : (i32, i32) -> i32
      %290 = "arith.muli"(%289, %215) : (i32, i32) -> i32
      %291 = "arith.addi"(%286, %290) : (i32, i32) -> i32
      %292 = "arith.trunci"(%291) : (i32) -> i16
      %293 = "arith.extsi"(%292) : (i16) -> i32
      %294 = "affine.load"(%arg2, %arg11) {map = #map44} : (memref<16x16xi16>, index) -> i16
      %295 = "arith.extsi"(%294) : (i16) -> i32
      %296 = "arith.muli"(%197, %295) : (i32, i32) -> i32
      %297 = "arith.muli"(%296, %217) : (i32, i32) -> i32
      %298 = "arith.addi"(%293, %297) : (i32, i32) -> i32
      %299 = "arith.trunci"(%298) : (i32) -> i16
      %300 = "arith.extsi"(%299) : (i16) -> i32
      %301 = "affine.load"(%arg2, %arg11) {map = #map45} : (memref<16x16xi16>, index) -> i16
      %302 = "arith.extsi"(%301) : (i16) -> i32
      %303 = "arith.muli"(%197, %302) : (i32, i32) -> i32
      %304 = "arith.muli"(%303, %219) : (i32, i32) -> i32
      %305 = "arith.addi"(%300, %304) : (i32, i32) -> i32
      %306 = "arith.trunci"(%305) : (i32) -> i16
      %307 = "arith.extsi"(%306) : (i16) -> i32
      %308 = "affine.load"(%arg2, %arg11) {map = #map46} : (memref<16x16xi16>, index) -> i16
      %309 = "arith.extsi"(%308) : (i16) -> i32
      %310 = "arith.muli"(%197, %309) : (i32, i32) -> i32
      %311 = "arith.muli"(%310, %221) : (i32, i32) -> i32
      %312 = "arith.addi"(%307, %311) : (i32, i32) -> i32
      %313 = "arith.trunci"(%312) : (i32) -> i16
      %314 = "arith.extsi"(%313) : (i16) -> i32
      %315 = "affine.load"(%arg2, %arg11) {map = #map47} : (memref<16x16xi16>, index) -> i16
      %316 = "arith.extsi"(%315) : (i16) -> i32
      %317 = "arith.muli"(%197, %316) : (i32, i32) -> i32
      %318 = "arith.muli"(%317, %223) : (i32, i32) -> i32
      %319 = "arith.addi"(%314, %318) : (i32, i32) -> i32
      %320 = "arith.trunci"(%319) : (i32) -> i16
      %321 = "arith.extsi"(%320) : (i16) -> i32
      %322 = "affine.load"(%arg2, %arg11) {map = #map48} : (memref<16x16xi16>, index) -> i16
      %323 = "arith.extsi"(%322) : (i16) -> i32
      %324 = "arith.muli"(%197, %323) : (i32, i32) -> i32
      %325 = "arith.muli"(%324, %225) : (i32, i32) -> i32
      %326 = "arith.addi"(%321, %325) : (i32, i32) -> i32
      %327 = "arith.trunci"(%326) : (i32) -> i16
      %328 = "arith.extsi"(%327) : (i16) -> i32
      %329 = "affine.load"(%arg2, %arg11) {map = #map49} : (memref<16x16xi16>, index) -> i16
      %330 = "arith.extsi"(%329) : (i16) -> i32
      %331 = "arith.muli"(%197, %330) : (i32, i32) -> i32
      %332 = "arith.muli"(%331, %227) : (i32, i32) -> i32
      %333 = "arith.addi"(%328, %332) : (i32, i32) -> i32
      %334 = "arith.trunci"(%333) : (i32) -> i16
      %335 = "arith.extsi"(%334) : (i16) -> i32
      %336 = "affine.load"(%arg2, %arg11) {map = #map50} : (memref<16x16xi16>, index) -> i16
      %337 = "arith.extsi"(%336) : (i16) -> i32
      %338 = "arith.muli"(%197, %337) : (i32, i32) -> i32
      %339 = "arith.muli"(%338, %228) : (i32, i32) -> i32
      %340 = "arith.addi"(%335, %339) : (i32, i32) -> i32
      %341 = "arith.trunci"(%340) : (i32) -> i16
      "affine.store"(%341, %arg7, %arg11) {map = #map17} : (i16, memref<16xi16>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map18} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
