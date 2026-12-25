#map = affine_map<() -> (0)>
"builtin.module"() ({
  "func.func"() <{function_type = (i16, i16, i16, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>) -> (), sym_name = "comp_0"}> ({
  ^bb0(%arg0: i16, %arg1: i16, %arg2: i16, %arg3: memref<?xi16>, %arg4: memref<?xi16>, %arg5: memref<?xi16>, %arg6: memref<?xi16>, %arg7: memref<?xi16>, %arg8: memref<?xi16>, %arg9: memref<?xi16>, %arg10: memref<?xi16>, %arg11: memref<?xi16>, %arg12: memref<?xi16>):
    %0 = "arith.constant"() <{value = -521 : i32}> : () -> i32
    %1 = "arith.constant"() <{value = -991 : i32}> : () -> i32
    %2 = "arith.constant"() <{value = -163 : i32}> : () -> i32
    %3 = "arith.constant"() <{value = -853 : i32}> : () -> i32
    %4 = "arith.constant"() <{value = -761 : i32}> : () -> i32
    %5 = "arith.constant"() <{value = -1229 : i32}> : () -> i32
    %6 = "arith.constant"() <{value = -31 : i32}> : () -> i32
    %7 = "arith.constant"() <{value = -673 : i32}> : () -> i32
    %8 = "arith.constant"() <{value = -599 : i32}> : () -> i32
    %9 = "arith.constant"() <{value = -256 : i32}> : () -> i32
    %10 = "arith.constant"() <{value = -887 : i32}> : () -> i32
    %11 = "arith.constant"() <{value = -79 : i32}> : () -> i32
    %12 = "arith.constant"() <{value = 613 : i32}> : () -> i32
    %13 = "arith.constant"() <{value = 251 : i32}> : () -> i32
    %14 = "arith.constant"() <{value = 409 : i32}> : () -> i32
    %15 = "arith.constant"() <{value = 433 : i32}> : () -> i32
    %16 = "arith.constant"() <{value = 23 : i32}> : () -> i32
    %17 = "arith.constant"() <{value = 89 : i32}> : () -> i32
    %18 = "arith.constant"() <{value = 1163 : i32}> : () -> i32
    %19 = "arith.constant"() <{value = 373 : i32}> : () -> i32
    %20 = "arith.constant"() <{value = 919 : i32}> : () -> i32
    %21 = "arith.constant"() <{value = 11 : i32}> : () -> i32
    %22 = "arith.constant"() <{value = 557 : i32}> : () -> i32
    %23 = "arith.constant"() <{value = 839 : i32}> : () -> i32
    %24 = "arith.constant"() <{value = 149 : i32}> : () -> i32
    %25 = "arith.constant"() <{value = 317 : i32}> : () -> i32
    %26 = "arith.constant"() <{value = 179 : i32}> : () -> i32
    %27 = "arith.constant"() <{value = 491 : i32}> : () -> i32
    %28 = "arith.constant"() <{value = 479 : i32}> : () -> i32
    %29 = "arith.constant"() <{value = 1229 : i32}> : () -> i32
    %30 = "arith.constant"() <{value = 31 : i32}> : () -> i32
    %31 = "arith.constant"() <{value = 1031 : i32}> : () -> i32
    %32 = "arith.constant"() <{value = 773 : i32}> : () -> i32
    %33 = "arith.constant"() <{value = 1291 : i32}> : () -> i32
    %34 = "arith.constant"() <{value = 79 : i32}> : () -> i32
    %35 = "arith.constant"() <{value = 761 : i32}> : () -> i32
    %36 = "arith.constant"() <{value = 383 : i32}> : () -> i32
    %37 = "arith.constant"() <{value = 100 : i32}> : () -> i32
    %38 = "arith.constant"() <{value = 1049 : i32}> : () -> i32
    %39 = "arith.constant"() <{value = 991 : i32}> : () -> i32
    %40 = "arith.constant"() <{value = 787 : i32}> : () -> i32
    %41 = "arith.constant"() <{value = 127 : i32}> : () -> i32
    %42 = "arith.constant"() <{value = 967 : i32}> : () -> i32
    %43 = "arith.constant"() <{value = 821 : i32}> : () -> i32
    %44 = "arith.constant"() <{value = 347 : i32}> : () -> i32
    %45 = "arith.constant"() <{value = 256 : i32}> : () -> i32
    %46 = "arith.andi"(%arg0, %arg1) : (i16, i16) -> i16
    %47 = "arith.andi"(%arg1, %arg0) : (i16, i16) -> i16
    %48 = "arith.extsi"(%arg2) : (i16) -> i32
    %49 = "arith.xori"(%48, %45) : (i32, i32) -> i32
    %50 = "arith.trunci"(%49) : (i32) -> i16
    %51 = "arith.extsi"(%arg0) : (i16) -> i32
    %52 = "arith.extsi"(%arg1) : (i16) -> i32
    %53 = "arith.divsi"(%51, %52) : (i32, i32) -> i32
    %54 = "arith.trunci"(%53) : (i32) -> i16
    %55 = "arith.addi"(%52, %44) : (i32, i32) -> i32
    %56 = "arith.trunci"(%55) : (i32) -> i16
    %57 = "arith.andi"(%48, %43) : (i32, i32) -> i32
    %58 = "arith.trunci"(%57) : (i32) -> i16
    %59 = "arith.muli"(%48, %52) : (i32, i32) -> i32
    %60 = "arith.trunci"(%59) : (i32) -> i16
    %61 = "arith.andi"(%arg1, %arg2) : (i16, i16) -> i16
    %62 = "arith.extsi"(%61) : (i16) -> i32
    %63 = "arith.addi"(%62, %0) : (i32, i32) -> i32
    %64 = "arith.trunci"(%63) : (i32) -> i16
    %65 = "arith.ori"(%51, %42) : (i32, i32) -> i32
    %66 = "arith.trunci"(%65) : (i32) -> i16
    %67 = "arith.extsi"(%46) : (i16) -> i32
    %68 = "arith.divsi"(%67, %48) : (i32, i32) -> i32
    %69 = "arith.trunci"(%68) : (i32) -> i16
    %70 = "arith.extsi"(%54) : (i16) -> i32
    %71 = "arith.divsi"(%70, %51) : (i32, i32) -> i32
    %72 = "arith.trunci"(%71) : (i32) -> i16
    %73 = "arith.extsi"(%58) : (i16) -> i32
    %74 = "arith.extsi"(%56) : (i16) -> i32
    %75 = "arith.addi"(%73, %74) : (i32, i32) -> i32
    %76 = "arith.trunci"(%75) : (i32) -> i16
    %77 = "arith.ori"(%67, %41) : (i32, i32) -> i32
    %78 = "arith.trunci"(%77) : (i32) -> i16
    %79 = "arith.extsi"(%60) : (i16) -> i32
    %80 = "arith.andi"(%79, %40) : (i32, i32) -> i32
    %81 = "arith.trunci"(%80) : (i32) -> i16
    %82 = "arith.extsi"(%50) : (i16) -> i32
    %83 = "arith.addi"(%82, %1) : (i32, i32) -> i32
    %84 = "arith.trunci"(%83) : (i32) -> i16
    %85 = "arith.extsi"(%72) : (i16) -> i32
    %86 = "arith.addi"(%85, %2) : (i32, i32) -> i32
    %87 = "arith.trunci"(%86) : (i32) -> i16
    %88 = "arith.ori"(%72, %84) : (i16, i16) -> i16
    %89 = "arith.extsi"(%69) : (i16) -> i32
    %90 = "arith.divsi"(%89, %38) : (i32, i32) -> i32
    %91 = "arith.trunci"(%90) : (i32) -> i16
    %92 = "arith.extsi"(%81) : (i16) -> i32
    %93 = "arith.extsi"(%47) : (i16) -> i32
    %94 = "arith.muli"(%92, %93) : (i32, i32) -> i32
    %95 = "arith.trunci"(%94) : (i32) -> i16
    %96 = "arith.extsi"(%84) : (i16) -> i32
    %97 = "arith.muli"(%79, %96) : (i32, i32) -> i32
    %98 = "arith.trunci"(%97) : (i32) -> i16
    %99 = "arith.divsi"(%85, %37) : (i32, i32) -> i32
    %100 = "arith.trunci"(%99) : (i32) -> i16
    %101 = "arith.addi"(%93, %3) : (i32, i32) -> i32
    %102 = "arith.trunci"(%101) : (i32) -> i16
    %103 = "arith.addi"(%93, %36) : (i32, i32) -> i32
    %104 = "arith.trunci"(%103) : (i32) -> i16
    %105 = "arith.ori"(%66, %100) : (i16, i16) -> i16
    %106 = "arith.addi"(%96, %2) : (i32, i32) -> i32
    %107 = "arith.trunci"(%106) : (i32) -> i16
    %108 = "arith.extsi"(%78) : (i16) -> i32
    %109 = "arith.extsi"(%91) : (i16) -> i32
    %110 = "arith.muli"(%108, %109) : (i32, i32) -> i32
    %111 = "arith.trunci"(%110) : (i32) -> i16
    %112 = "arith.divsi"(%85, %89) : (i32, i32) -> i32
    %113 = "arith.trunci"(%112) : (i32) -> i16
    %114 = "arith.addi"(%85, %4) : (i32, i32) -> i32
    %115 = "arith.trunci"(%114) : (i32) -> i16
    %116 = "arith.extsi"(%88) : (i16) -> i32
    %117 = "arith.xori"(%116, %34) : (i32, i32) -> i32
    %118 = "arith.trunci"(%117) : (i32) -> i16
    %119 = "arith.addi"(%109, %33) : (i32, i32) -> i32
    %120 = "arith.trunci"(%119) : (i32) -> i16
    %121 = "arith.extsi"(%102) : (i16) -> i32
    %122 = "arith.xori"(%121, %32) : (i32, i32) -> i32
    %123 = "arith.trunci"(%122) : (i32) -> i16
    %124 = "arith.extsi"(%64) : (i16) -> i32
    %125 = "arith.addi"(%124, %0) : (i32, i32) -> i32
    %126 = "arith.trunci"(%125) : (i32) -> i16
    %127 = "arith.extsi"(%76) : (i16) -> i32
    %128 = "arith.divsi"(%127, %31) : (i32, i32) -> i32
    %129 = "arith.trunci"(%128) : (i32) -> i16
    %130 = "arith.ori"(%109, %30) : (i32, i32) -> i32
    %131 = "arith.trunci"(%130) : (i32) -> i16
    %132 = "arith.xori"(%123, %105) : (i16, i16) -> i16
    %133 = "arith.extsi"(%98) : (i16) -> i32
    %134 = "arith.addi"(%133, %5) : (i32, i32) -> i32
    %135 = "arith.trunci"(%134) : (i32) -> i16
    %136 = "arith.extsi"(%87) : (i16) -> i32
    %137 = "arith.xori"(%136, %28) : (i32, i32) -> i32
    %138 = "arith.trunci"(%137) : (i32) -> i16
    %139 = "arith.andi"(%113, %105) : (i16, i16) -> i16
    %140 = "arith.extsi"(%104) : (i16) -> i32
    %141 = "arith.extsi"(%111) : (i16) -> i32
    %142 = "arith.divsi"(%140, %141) : (i32, i32) -> i32
    %143 = "arith.trunci"(%142) : (i32) -> i16
    %144 = "arith.andi"(%140, %35) : (i32, i32) -> i32
    %145 = "arith.trunci"(%144) : (i32) -> i16
    %146 = "arith.extsi"(%129) : (i16) -> i32
    %147 = "arith.addi"(%146, %6) : (i32, i32) -> i32
    %148 = "arith.trunci"(%147) : (i32) -> i16
    %149 = "arith.extsi"(%95) : (i16) -> i32
    %150 = "arith.addi"(%149, %7) : (i32, i32) -> i32
    %151 = "arith.trunci"(%150) : (i32) -> i16
    %152 = "arith.addi"(%146, %8) : (i32, i32) -> i32
    %153 = "arith.trunci"(%152) : (i32) -> i16
    %154 = "arith.extsi"(%151) : (i16) -> i32
    %155 = "arith.extsi"(%138) : (i16) -> i32
    %156 = "arith.divsi"(%154, %155) : (i32, i32) -> i32
    %157 = "arith.trunci"(%156) : (i32) -> i16
    %158 = "arith.extsi"(%105) : (i16) -> i32
    %159 = "arith.addi"(%146, %158) : (i32, i32) -> i32
    %160 = "arith.trunci"(%159) : (i32) -> i16
    %161 = "arith.extsi"(%139) : (i16) -> i32
    %162 = "arith.addi"(%161, %9) : (i32, i32) -> i32
    %163 = "arith.trunci"(%162) : (i32) -> i16
    %164 = "arith.ori"(%129, %132) : (i16, i16) -> i16
    %165 = "arith.andi"(%155, %27) : (i32, i32) -> i32
    %166 = "arith.trunci"(%165) : (i32) -> i16
    %167 = "arith.extsi"(%132) : (i16) -> i32
    %168 = "arith.ori"(%167, %26) : (i32, i32) -> i32
    %169 = "arith.trunci"(%168) : (i32) -> i16
    %170 = "arith.extsi"(%131) : (i16) -> i32
    %171 = "arith.muli"(%170, %141) : (i32, i32) -> i32
    %172 = "arith.trunci"(%171) : (i32) -> i16
    %173 = "arith.extsi"(%107) : (i16) -> i32
    %174 = "arith.divsi"(%173, %25) : (i32, i32) -> i32
    %175 = "arith.trunci"(%174) : (i32) -> i16
    %176 = "arith.andi"(%115, %126) : (i16, i16) -> i16
    %177 = "arith.andi"(%118, %120) : (i16, i16) -> i16
    %178 = "arith.extsi"(%120) : (i16) -> i32
    %179 = "arith.extsi"(%126) : (i16) -> i32
    %180 = "arith.divsi"(%178, %179) : (i32, i32) -> i32
    %181 = "arith.trunci"(%180) : (i32) -> i16
    %182 = "arith.divsi"(%179, %24) : (i32, i32) -> i32
    %183 = "arith.trunci"(%182) : (i32) -> i16
    %184 = "arith.extsi"(%172) : (i16) -> i32
    %185 = "arith.andi"(%184, %23) : (i32, i32) -> i32
    %186 = "arith.trunci"(%185) : (i32) -> i16
    %187 = "arith.extsi"(%183) : (i16) -> i32
    %188 = "arith.extsi"(%181) : (i16) -> i32
    %189 = "arith.muli"(%187, %188) : (i32, i32) -> i32
    %190 = "arith.trunci"(%189) : (i32) -> i16
    %191 = "arith.andi"(%145, %153) : (i16, i16) -> i16
    %192 = "arith.extsi"(%145) : (i16) -> i32
    %193 = "arith.subi"(%187, %192) : (i32, i32) -> i32
    %194 = "arith.trunci"(%193) : (i32) -> i16
    %195 = "arith.ori"(%188, %22) : (i32, i32) -> i32
    %196 = "arith.trunci"(%195) : (i32) -> i16
    %197 = "arith.extsi"(%176) : (i16) -> i32
    %198 = "arith.addi"(%197, %21) : (i32, i32) -> i32
    %199 = "arith.trunci"(%198) : (i32) -> i16
    %200 = "arith.extsi"(%153) : (i16) -> i32
    %201 = "arith.divsi"(%200, %20) : (i32, i32) -> i32
    %202 = "arith.trunci"(%201) : (i32) -> i16
    %203 = "arith.extsi"(%175) : (i16) -> i32
    %204 = "arith.muli"(%184, %203) : (i32, i32) -> i32
    %205 = "arith.trunci"(%204) : (i32) -> i16
    %206 = "arith.xori"(%135, %143) : (i16, i16) -> i16
    %207 = "arith.extsi"(%143) : (i16) -> i32
    %208 = "arith.muli"(%207, %19) : (i32, i32) -> i32
    %209 = "arith.trunci"(%208) : (i32) -> i16
    %210 = "arith.extsi"(%148) : (i16) -> i32
    %211 = "arith.addi"(%210, %10) : (i32, i32) -> i32
    %212 = "arith.trunci"(%211) : (i32) -> i16
    %213 = "arith.andi"(%169, %206) : (i16, i16) -> i16
    %214 = "arith.xori"(%203, %29) : (i32, i32) -> i32
    %215 = "arith.trunci"(%214) : (i32) -> i16
    %216 = "arith.extsi"(%169) : (i16) -> i32
    %217 = "arith.divsi"(%216, %18) : (i32, i32) -> i32
    %218 = "arith.trunci"(%217) : (i32) -> i16
    %219 = "arith.extsi"(%163) : (i16) -> i32
    %220 = "arith.addi"(%188, %219) : (i32, i32) -> i32
    %221 = "arith.trunci"(%220) : (i32) -> i16
    %222 = "arith.extsi"(%212) : (i16) -> i32
    %223 = "arith.addi"(%222, %39) : (i32, i32) -> i32
    %224 = "arith.trunci"(%223) : (i32) -> i16
    %225 = "arith.andi"(%222, %17) : (i32, i32) -> i32
    %226 = "arith.trunci"(%225) : (i32) -> i16
    %227 = "arith.xori"(%212, %172) : (i16, i16) -> i16
    %228 = "arith.extsi"(%190) : (i16) -> i32
    %229 = "arith.divsi"(%228, %16) : (i32, i32) -> i32
    %230 = "arith.trunci"(%229) : (i32) -> i16
    %231 = "arith.extsi"(%157) : (i16) -> i32
    %232 = "arith.muli"(%231, %15) : (i32, i32) -> i32
    %233 = "arith.trunci"(%232) : (i32) -> i16
    %234 = "arith.ori"(%160, %186) : (i16, i16) -> i16
    %235 = "arith.extsi"(%164) : (i16) -> i32
    %236 = "arith.extsi"(%191) : (i16) -> i32
    %237 = "arith.divsi"(%235, %236) : (i32, i32) -> i32
    %238 = "arith.trunci"(%237) : (i32) -> i16
    %239 = "arith.extsi"(%166) : (i16) -> i32
    %240 = "arith.addi"(%239, %11) : (i32, i32) -> i32
    %241 = "arith.trunci"(%240) : (i32) -> i16
    %242 = "arith.extsi"(%177) : (i16) -> i32
    %243 = "arith.xori"(%242, %32) : (i32, i32) -> i32
    %244 = "arith.trunci"(%243) : (i32) -> i16
    %245 = "arith.extsi"(%209) : (i16) -> i32
    %246 = "arith.ori"(%245, %14) : (i32, i32) -> i32
    %247 = "arith.trunci"(%246) : (i32) -> i16
    %248 = "arith.extsi"(%230) : (i16) -> i32
    %249 = "arith.ori"(%248, %15) : (i32, i32) -> i32
    %250 = "arith.trunci"(%249) : (i32) -> i16
    %251 = "arith.extsi"(%233) : (i16) -> i32
    %252 = "arith.addi"(%251, %248) : (i32, i32) -> i32
    %253 = "arith.trunci"(%252) : (i32) -> i16
    %254 = "arith.extsi"(%221) : (i16) -> i32
    %255 = "arith.muli"(%254, %32) : (i32, i32) -> i32
    %256 = "arith.trunci"(%255) : (i32) -> i16
    %257 = "arith.extsi"(%213) : (i16) -> i32
    %258 = "arith.addi"(%254, %257) : (i32, i32) -> i32
    %259 = "arith.trunci"(%258) : (i32) -> i16
    %260 = "arith.extsi"(%218) : (i16) -> i32
    %261 = "arith.xori"(%260, %13) : (i32, i32) -> i32
    %262 = "arith.trunci"(%261) : (i32) -> i16
    %263 = "arith.extsi"(%215) : (i16) -> i32
    %264 = "arith.divsi"(%263, %12) : (i32, i32) -> i32
    %265 = "arith.trunci"(%264) : (i32) -> i16
    %266 = "arith.extsi"(%206) : (i16) -> i32
    %267 = "arith.divsi"(%266, %263) : (i32, i32) -> i32
    %268 = "arith.trunci"(%267) : (i32) -> i16
    %269 = "arith.andi"(%194, %199) : (i16, i16) -> i16
    %270 = "arith.ori"(%196, %199) : (i16, i16) -> i16
    %271 = "arith.ori"(%199, %202) : (i16, i16) -> i16
    %272 = "arith.ori"(%202, %205) : (i16, i16) -> i16
    %273 = "arith.extsi"(%205) : (i16) -> i32
    %274 = "arith.addi"(%273, %11) : (i32, i32) -> i32
    %275 = "arith.trunci"(%274) : (i32) -> i16
    %276 = "arith.extsi"(%224) : (i16) -> i32
    %277 = "arith.extsi"(%226) : (i16) -> i32
    %278 = "arith.muli"(%276, %277) : (i32, i32) -> i32
    %279 = "arith.trunci"(%278) : (i32) -> i16
    %280 = "arith.ori"(%227, %234) : (i16, i16) -> i16
    %281 = "arith.extsi"(%238) : (i16) -> i32
    %282 = "arith.extsi"(%241) : (i16) -> i32
    %283 = "arith.muli"(%281, %282) : (i32, i32) -> i32
    %284 = "arith.trunci"(%283) : (i32) -> i16
    %285 = "arith.extsi"(%244) : (i16) -> i32
    %286 = "arith.extsi"(%247) : (i16) -> i32
    %287 = "arith.divsi"(%285, %286) : (i32, i32) -> i32
    %288 = "arith.trunci"(%287) : (i32) -> i16
    %289 = "arith.ori"(%250, %253) : (i16, i16) -> i16
    %290 = "arith.extsi"(%256) : (i16) -> i32
    %291 = "arith.extsi"(%259) : (i16) -> i32
    %292 = "arith.addi"(%290, %291) : (i32, i32) -> i32
    %293 = "arith.trunci"(%292) : (i32) -> i16
    %294 = "arith.andi"(%262, %265) : (i16, i16) -> i16
    %295 = "arith.andi"(%268, %269) : (i16, i16) -> i16
    %296 = "arith.extsi"(%270) : (i16) -> i32
    %297 = "arith.extsi"(%271) : (i16) -> i32
    %298 = "arith.subi"(%296, %297) : (i32, i32) -> i32
    %299 = "arith.trunci"(%298) : (i32) -> i16
    %300 = "arith.xori"(%272, %275) : (i16, i16) -> i16
    "affine.store"(%279, %arg3) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%280, %arg4) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%284, %arg5) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%288, %arg6) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%289, %arg7) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%293, %arg8) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%294, %arg9) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%295, %arg10) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%299, %arg11) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%300, %arg12) {map = #map} : (i16, memref<?xi16>) -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
