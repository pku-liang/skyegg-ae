#map = affine_map<() -> (0)>
"builtin.module"() ({
  "func.func"() <{function_type = (i16, i16, i16, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>, memref<?xi16>) -> (), sym_name = "comp_0"}> ({
  ^bb0(%arg0: i16, %arg1: i16, %arg2: i16, %arg3: memref<?xi16>, %arg4: memref<?xi16>, %arg5: memref<?xi16>, %arg6: memref<?xi16>, %arg7: memref<?xi16>, %arg8: memref<?xi16>, %arg9: memref<?xi16>, %arg10: memref<?xi16>):
    %0 = "arith.constant"() <{value = -541 : i32}> : () -> i32
    %1 = "arith.constant"() <{value = -433 : i32}> : () -> i32
    %2 = "arith.constant"() <{value = -751 : i32}> : () -> i32
    %3 = "arith.constant"() <{value = -1229 : i32}> : () -> i32
    %4 = "arith.constant"() <{value = -1093 : i32}> : () -> i32
    %5 = "arith.constant"() <{value = -953 : i32}> : () -> i32
    %6 = "arith.constant"() <{value = -17 : i32}> : () -> i32
    %7 = "arith.constant"() <{value = -877 : i32}> : () -> i32
    %8 = "arith.constant"() <{value = -1109 : i32}> : () -> i32
    %9 = "arith.constant"() <{value = 359 : i32}> : () -> i32
    %10 = "arith.constant"() <{value = 19 : i32}> : () -> i32
    %11 = "arith.constant"() <{value = 79 : i32}> : () -> i32
    %12 = "arith.constant"() <{value = 521 : i32}> : () -> i32
    %13 = "arith.constant"() <{value = 73 : i32}> : () -> i32
    %14 = "arith.constant"() <{value = 631 : i32}> : () -> i32
    %15 = "arith.constant"() <{value = 479 : i32}> : () -> i32
    %16 = "arith.constant"() <{value = 83 : i32}> : () -> i32
    %17 = "arith.constant"() <{value = 941 : i32}> : () -> i32
    %18 = "arith.constant"() <{value = 383 : i32}> : () -> i32
    %19 = "arith.constant"() <{value = 587 : i32}> : () -> i32
    %20 = "arith.constant"() <{value = 293 : i32}> : () -> i32
    %21 = "arith.constant"() <{value = 613 : i32}> : () -> i32
    %22 = "arith.constant"() <{value = 907 : i32}> : () -> i32
    %23 = "arith.constant"() <{value = 43 : i32}> : () -> i32
    %24 = "arith.constant"() <{value = 421 : i32}> : () -> i32
    %25 = "arith.constant"() <{value = 977 : i32}> : () -> i32
    %26 = "arith.constant"() <{value = 1301 : i32}> : () -> i32
    %27 = "arith.constant"() <{value = 887 : i32}> : () -> i32
    %28 = "arith.constant"() <{value = 929 : i32}> : () -> i32
    %29 = "arith.constant"() <{value = 100 : i32}> : () -> i32
    %30 = "arith.constant"() <{value = 512 : i32}> : () -> i32
    %31 = "arith.constant"() <{value = 127 : i32}> : () -> i32
    %32 = "arith.constant"() <{value = 211 : i32}> : () -> i32
    %33 = "arith.constant"() <{value = 1163 : i32}> : () -> i32
    %34 = "arith.constant"() <{value = 223 : i32}> : () -> i32
    %35 = "arith.constant"() <{value = 599 : i32}> : () -> i32
    %36 = "arith.constant"() <{value = 1291 : i32}> : () -> i32
    %37 = "arith.constant"() <{value = 1021 : i32}> : () -> i32
    %38 = "arith.constant"() <{value = 277 : i32}> : () -> i32
    %39 = "arith.constant"() <{value = 433 : i32}> : () -> i32
    %40 = "arith.constant"() <{value = 853 : i32}> : () -> i32
    %41 = "arith.constant"() <{value = 137 : i32}> : () -> i32
    %42 = "arith.constant"() <{value = 503 : i32}> : () -> i32
    %43 = "arith.constant"() <{value = 821 : i32}> : () -> i32
    %44 = "arith.constant"() <{value = 1249 : i32}> : () -> i32
    %45 = "arith.constant"() <{value = 541 : i32}> : () -> i32
    %46 = "arith.constant"() <{value = 397 : i32}> : () -> i32
    %47 = "arith.constant"() <{value = 1009 : i32}> : () -> i32
    %48 = "arith.constant"() <{value = 251 : i32}> : () -> i32
    %49 = "arith.constant"() <{value = 1151 : i32}> : () -> i32
    %50 = "arith.constant"() <{value = 331 : i32}> : () -> i32
    %51 = "arith.constant"() <{value = 751 : i32}> : () -> i32
    %52 = "arith.constant"() <{value = 1213 : i32}> : () -> i32
    %53 = "arith.extsi"(%arg0) : (i16) -> i32
    %54 = "arith.divsi"(%53, %52) : (i32, i32) -> i32
    %55 = "arith.trunci"(%54) : (i32) -> i16
    %56 = "arith.extsi"(%arg1) : (i16) -> i32
    %57 = "arith.andi"(%56, %51) : (i32, i32) -> i32
    %58 = "arith.trunci"(%57) : (i32) -> i16
    %59 = "arith.andi"(%arg2, %arg0) : (i16, i16) -> i16
    %60 = "arith.extsi"(%arg2) : (i16) -> i32
    %61 = "arith.muli"(%60, %50) : (i32, i32) -> i32
    %62 = "arith.trunci"(%61) : (i32) -> i16
    %63 = "arith.subi"(%56, %60) : (i32, i32) -> i32
    %64 = "arith.trunci"(%63) : (i32) -> i16
    %65 = "arith.muli"(%60, %49) : (i32, i32) -> i32
    %66 = "arith.trunci"(%65) : (i32) -> i16
    %67 = "arith.addi"(%53, %48) : (i32, i32) -> i32
    %68 = "arith.trunci"(%67) : (i32) -> i16
    %69 = "arith.addi"(%56, %47) : (i32, i32) -> i32
    %70 = "arith.trunci"(%69) : (i32) -> i16
    %71 = "arith.extsi"(%62) : (i16) -> i32
    %72 = "arith.xori"(%71, %46) : (i32, i32) -> i32
    %73 = "arith.trunci"(%72) : (i32) -> i16
    %74 = "arith.extsi"(%55) : (i16) -> i32
    %75 = "arith.muli"(%74, %53) : (i32, i32) -> i32
    %76 = "arith.trunci"(%75) : (i32) -> i16
    %77 = "arith.divsi"(%74, %45) : (i32, i32) -> i32
    %78 = "arith.trunci"(%77) : (i32) -> i16
    %79 = "arith.ori"(%arg0, %58) : (i16, i16) -> i16
    %80 = "arith.andi"(%55, %arg2) : (i16, i16) -> i16
    %81 = "arith.extsi"(%64) : (i16) -> i32
    %82 = "arith.ori"(%81, %44) : (i32, i32) -> i32
    %83 = "arith.trunci"(%82) : (i32) -> i16
    %84 = "arith.ori"(%58, %arg2) : (i16, i16) -> i16
    %85 = "arith.extsi"(%73) : (i16) -> i32
    %86 = "arith.addi"(%81, %85) : (i32, i32) -> i32
    %87 = "arith.trunci"(%86) : (i32) -> i16
    %88 = "arith.extsi"(%59) : (i16) -> i32
    %89 = "arith.xori"(%88, %43) : (i32, i32) -> i32
    %90 = "arith.trunci"(%89) : (i32) -> i16
    %91 = "arith.andi"(%79, %59) : (i16, i16) -> i16
    %92 = "arith.ori"(%62, %64) : (i16, i16) -> i16
    %93 = "arith.ori"(%85, %42) : (i32, i32) -> i32
    %94 = "arith.trunci"(%93) : (i32) -> i16
    %95 = "arith.xori"(%70, %78) : (i16, i16) -> i16
    %96 = "arith.extsi"(%79) : (i16) -> i32
    %97 = "arith.addi"(%96, %41) : (i32, i32) -> i32
    %98 = "arith.trunci"(%97) : (i32) -> i16
    %99 = "arith.extsi"(%76) : (i16) -> i32
    %100 = "arith.andi"(%99, %48) : (i32, i32) -> i32
    %101 = "arith.trunci"(%100) : (i32) -> i16
    %102 = "arith.extsi"(%66) : (i16) -> i32
    %103 = "arith.extsi"(%68) : (i16) -> i32
    %104 = "arith.subi"(%102, %103) : (i32, i32) -> i32
    %105 = "arith.trunci"(%104) : (i32) -> i16
    %106 = "arith.ori"(%103, %40) : (i32, i32) -> i32
    %107 = "arith.trunci"(%106) : (i32) -> i16
    %108 = "arith.andi"(%105, %78) : (i16, i16) -> i16
    %109 = "arith.extsi"(%95) : (i16) -> i32
    %110 = "arith.andi"(%109, %39) : (i32, i32) -> i32
    %111 = "arith.trunci"(%110) : (i32) -> i16
    %112 = "arith.muli"(%109, %38) : (i32, i32) -> i32
    %113 = "arith.trunci"(%112) : (i32) -> i16
    %114 = "arith.xori"(%85, %37) : (i32, i32) -> i32
    %115 = "arith.trunci"(%114) : (i32) -> i16
    %116 = "arith.extsi"(%91) : (i16) -> i32
    %117 = "arith.andi"(%116, %36) : (i32, i32) -> i32
    %118 = "arith.trunci"(%117) : (i32) -> i16
    %119 = "arith.ori"(%94, %70) : (i16, i16) -> i16
    %120 = "arith.extsi"(%70) : (i16) -> i32
    %121 = "arith.andi"(%120, %52) : (i32, i32) -> i32
    %122 = "arith.trunci"(%121) : (i32) -> i16
    %123 = "arith.extsi"(%84) : (i16) -> i32
    %124 = "arith.subi"(%123, %109) : (i32, i32) -> i32
    %125 = "arith.trunci"(%124) : (i32) -> i16
    %126 = "arith.extsi"(%80) : (i16) -> i32
    %127 = "arith.extsi"(%87) : (i16) -> i32
    %128 = "arith.muli"(%126, %127) : (i32, i32) -> i32
    %129 = "arith.trunci"(%128) : (i32) -> i16
    %130 = "arith.extsi"(%83) : (i16) -> i32
    %131 = "arith.addi"(%130, %0) : (i32, i32) -> i32
    %132 = "arith.trunci"(%131) : (i32) -> i16
    %133 = "arith.extsi"(%92) : (i16) -> i32
    %134 = "arith.ori"(%133, %35) : (i32, i32) -> i32
    %135 = "arith.trunci"(%134) : (i32) -> i16
    %136 = "arith.ori"(%108, %125) : (i16, i16) -> i16
    %137 = "arith.ori"(%115, %125) : (i16, i16) -> i16
    %138 = "arith.extsi"(%115) : (i16) -> i32
    %139 = "arith.extsi"(%98) : (i16) -> i32
    %140 = "arith.muli"(%138, %139) : (i32, i32) -> i32
    %141 = "arith.trunci"(%140) : (i32) -> i16
    %142 = "arith.ori"(%98, %108) : (i16, i16) -> i16
    %143 = "arith.extsi"(%108) : (i16) -> i32
    %144 = "arith.ori"(%143, %45) : (i32, i32) -> i32
    %145 = "arith.trunci"(%144) : (i32) -> i16
    %146 = "arith.extsi"(%129) : (i16) -> i32
    %147 = "arith.andi"(%146, %34) : (i32, i32) -> i32
    %148 = "arith.trunci"(%147) : (i32) -> i16
    %149 = "arith.xori"(%139, %33) : (i32, i32) -> i32
    %150 = "arith.trunci"(%149) : (i32) -> i16
    %151 = "arith.ori"(%90, %111) : (i16, i16) -> i16
    %152 = "arith.ori"(%101, %107) : (i16, i16) -> i16
    %153 = "arith.extsi"(%107) : (i16) -> i32
    %154 = "arith.ori"(%153, %32) : (i32, i32) -> i32
    %155 = "arith.trunci"(%154) : (i32) -> i16
    %156 = "arith.extsi"(%136) : (i16) -> i32
    %157 = "arith.addi"(%156, %31) : (i32, i32) -> i32
    %158 = "arith.trunci"(%157) : (i32) -> i16
    %159 = "arith.divsi"(%138, %35) : (i32, i32) -> i32
    %160 = "arith.trunci"(%159) : (i32) -> i16
    %161 = "arith.addi"(%156, %1) : (i32, i32) -> i32
    %162 = "arith.trunci"(%161) : (i32) -> i16
    %163 = "arith.extsi"(%150) : (i16) -> i32
    %164 = "arith.extsi"(%151) : (i16) -> i32
    %165 = "arith.subi"(%163, %164) : (i32, i32) -> i32
    %166 = "arith.trunci"(%165) : (i32) -> i16
    %167 = "arith.extsi"(%132) : (i16) -> i32
    %168 = "arith.muli"(%167, %30) : (i32, i32) -> i32
    %169 = "arith.trunci"(%168) : (i32) -> i16
    %170 = "arith.extsi"(%118) : (i16) -> i32
    %171 = "arith.divsi"(%143, %170) : (i32, i32) -> i32
    %172 = "arith.trunci"(%171) : (i32) -> i16
    %173 = "arith.andi"(%122, %111) : (i16, i16) -> i16
    %174 = "arith.extsi"(%155) : (i16) -> i32
    %175 = "arith.addi"(%174, %163) : (i32, i32) -> i32
    %176 = "arith.trunci"(%175) : (i32) -> i16
    %177 = "arith.ori"(%113, %135) : (i16, i16) -> i16
    %178 = "arith.extsi"(%119) : (i16) -> i32
    %179 = "arith.addi"(%178, %29) : (i32, i32) -> i32
    %180 = "arith.trunci"(%179) : (i32) -> i16
    %181 = "arith.extsi"(%160) : (i16) -> i32
    %182 = "arith.extsi"(%180) : (i16) -> i32
    %183 = "arith.addi"(%181, %182) : (i32, i32) -> i32
    %184 = "arith.trunci"(%183) : (i32) -> i16
    %185 = "arith.extsi"(%137) : (i16) -> i32
    %186 = "arith.muli"(%185, %28) : (i32, i32) -> i32
    %187 = "arith.trunci"(%186) : (i32) -> i16
    %188 = "arith.extsi"(%135) : (i16) -> i32
    %189 = "arith.addi"(%188, %2) : (i32, i32) -> i32
    %190 = "arith.trunci"(%189) : (i32) -> i16
    %191 = "arith.ori"(%180, %136) : (i16, i16) -> i16
    %192 = "arith.extsi"(%162) : (i16) -> i32
    %193 = "arith.addi"(%192, %34) : (i32, i32) -> i32
    %194 = "arith.trunci"(%193) : (i32) -> i16
    %195 = "arith.extsi"(%158) : (i16) -> i32
    %196 = "arith.extsi"(%172) : (i16) -> i32
    %197 = "arith.muli"(%195, %196) : (i32, i32) -> i32
    %198 = "arith.trunci"(%197) : (i32) -> i16
    %199 = "arith.divsi"(%192, %27) : (i32, i32) -> i32
    %200 = "arith.trunci"(%199) : (i32) -> i16
    %201 = "arith.xori"(%176, %137) : (i16, i16) -> i16
    %202 = "arith.extsi"(%141) : (i16) -> i32
    %203 = "arith.ori"(%202, %26) : (i32, i32) -> i32
    %204 = "arith.trunci"(%203) : (i32) -> i16
    %205 = "arith.ori"(%142, %148) : (i16, i16) -> i16
    %206 = "arith.extsi"(%145) : (i16) -> i32
    %207 = "arith.extsi"(%152) : (i16) -> i32
    %208 = "arith.muli"(%206, %207) : (i32, i32) -> i32
    %209 = "arith.trunci"(%208) : (i32) -> i16
    %210 = "arith.extsi"(%148) : (i16) -> i32
    %211 = "arith.divsi"(%210, %207) : (i32, i32) -> i32
    %212 = "arith.trunci"(%211) : (i32) -> i16
    %213 = "arith.andi"(%207, %25) : (i32, i32) -> i32
    %214 = "arith.trunci"(%213) : (i32) -> i16
    %215 = "arith.extsi"(%201) : (i16) -> i32
    %216 = "arith.addi"(%195, %215) : (i32, i32) -> i32
    %217 = "arith.trunci"(%216) : (i32) -> i16
    %218 = "arith.extsi"(%212) : (i16) -> i32
    %219 = "arith.subi"(%218, %182) : (i32, i32) -> i32
    %220 = "arith.trunci"(%219) : (i32) -> i16
    %221 = "arith.addi"(%192, %3) : (i32, i32) -> i32
    %222 = "arith.trunci"(%221) : (i32) -> i16
    %223 = "arith.xori"(%180, %187) : (i16, i16) -> i16
    %224 = "arith.extsi"(%177) : (i16) -> i32
    %225 = "arith.divsi"(%224, %24) : (i32, i32) -> i32
    %226 = "arith.trunci"(%225) : (i32) -> i16
    %227 = "arith.extsi"(%214) : (i16) -> i32
    %228 = "arith.muli"(%192, %227) : (i32, i32) -> i32
    %229 = "arith.trunci"(%228) : (i32) -> i16
    %230 = "arith.extsi"(%169) : (i16) -> i32
    %231 = "arith.andi"(%230, %49) : (i32, i32) -> i32
    %232 = "arith.trunci"(%231) : (i32) -> i16
    %233 = "arith.extsi"(%187) : (i16) -> i32
    %234 = "arith.divsi"(%233, %215) : (i32, i32) -> i32
    %235 = "arith.trunci"(%234) : (i32) -> i16
    %236 = "arith.xori"(%166, %184) : (i16, i16) -> i16
    %237 = "arith.extsi"(%173) : (i16) -> i32
    %238 = "arith.addi"(%237, %4) : (i32, i32) -> i32
    %239 = "arith.trunci"(%238) : (i32) -> i16
    %240 = "arith.extsi"(%190) : (i16) -> i32
    %241 = "arith.addi"(%240, %5) : (i32, i32) -> i32
    %242 = "arith.trunci"(%241) : (i32) -> i16
    %243 = "arith.ori"(%191, %201) : (i16, i16) -> i16
    %244 = "arith.extsi"(%194) : (i16) -> i32
    %245 = "arith.andi"(%244, %30) : (i32, i32) -> i32
    %246 = "arith.trunci"(%245) : (i32) -> i16
    %247 = "arith.extsi"(%229) : (i16) -> i32
    %248 = "arith.divsi"(%247, %31) : (i32, i32) -> i32
    %249 = "arith.trunci"(%248) : (i32) -> i16
    %250 = "arith.extsi"(%235) : (i16) -> i32
    %251 = "arith.addi"(%250, %23) : (i32, i32) -> i32
    %252 = "arith.trunci"(%251) : (i32) -> i16
    %253 = "arith.extsi"(%242) : (i16) -> i32
    %254 = "arith.divsi"(%253, %22) : (i32, i32) -> i32
    %255 = "arith.trunci"(%254) : (i32) -> i16
    %256 = "arith.subi"(%215, %218) : (i32, i32) -> i32
    %257 = "arith.trunci"(%256) : (i32) -> i16
    %258 = "arith.extsi"(%205) : (i16) -> i32
    %259 = "arith.andi"(%258, %21) : (i32, i32) -> i32
    %260 = "arith.trunci"(%259) : (i32) -> i16
    %261 = "arith.extsi"(%204) : (i16) -> i32
    %262 = "arith.addi"(%261, %227) : (i32, i32) -> i32
    %263 = "arith.trunci"(%262) : (i32) -> i16
    %264 = "arith.ori"(%198, %217) : (i16, i16) -> i16
    %265 = "arith.extsi"(%200) : (i16) -> i32
    %266 = "arith.extsi"(%220) : (i16) -> i32
    %267 = "arith.divsi"(%265, %266) : (i32, i32) -> i32
    %268 = "arith.trunci"(%267) : (i32) -> i16
    %269 = "arith.extsi"(%209) : (i16) -> i32
    %270 = "arith.addi"(%269, %20) : (i32, i32) -> i32
    %271 = "arith.trunci"(%270) : (i32) -> i16
    %272 = "arith.extsi"(%268) : (i16) -> i32
    %273 = "arith.extsi"(%236) : (i16) -> i32
    %274 = "arith.muli"(%272, %273) : (i32, i32) -> i32
    %275 = "arith.trunci"(%274) : (i32) -> i16
    %276 = "arith.xori"(%236, %246) : (i16, i16) -> i16
    %277 = "arith.extsi"(%264) : (i16) -> i32
    %278 = "arith.muli"(%277, %19) : (i32, i32) -> i32
    %279 = "arith.trunci"(%278) : (i32) -> i16
    %280 = "arith.addi"(%250, %28) : (i32, i32) -> i32
    %281 = "arith.trunci"(%280) : (i32) -> i16
    %282 = "arith.extsi"(%246) : (i16) -> i32
    %283 = "arith.xori"(%282, %18) : (i32, i32) -> i32
    %284 = "arith.trunci"(%283) : (i32) -> i16
    %285 = "arith.extsi"(%249) : (i16) -> i32
    %286 = "arith.muli"(%285, %28) : (i32, i32) -> i32
    %287 = "arith.trunci"(%286) : (i32) -> i16
    %288 = "arith.extsi"(%232) : (i16) -> i32
    %289 = "arith.extsi"(%252) : (i16) -> i32
    %290 = "arith.divsi"(%288, %289) : (i32, i32) -> i32
    %291 = "arith.trunci"(%290) : (i32) -> i16
    %292 = "arith.extsi"(%223) : (i16) -> i32
    %293 = "arith.extsi"(%217) : (i16) -> i32
    %294 = "arith.addi"(%292, %293) : (i32, i32) -> i32
    %295 = "arith.trunci"(%294) : (i32) -> i16
    %296 = "arith.ori"(%222, %239) : (i16, i16) -> i16
    %297 = "arith.extsi"(%226) : (i16) -> i32
    %298 = "arith.extsi"(%239) : (i16) -> i32
    %299 = "arith.addi"(%297, %298) : (i32, i32) -> i32
    %300 = "arith.trunci"(%299) : (i32) -> i16
    %301 = "arith.addi"(%298, %6) : (i32, i32) -> i32
    %302 = "arith.trunci"(%301) : (i32) -> i16
    %303 = "arith.extsi"(%260) : (i16) -> i32
    %304 = "arith.extsi"(%263) : (i16) -> i32
    %305 = "arith.addi"(%303, %304) : (i32, i32) -> i32
    %306 = "arith.trunci"(%305) : (i32) -> i16
    %307 = "arith.extsi"(%291) : (i16) -> i32
    %308 = "arith.extsi"(%255) : (i16) -> i32
    %309 = "arith.addi"(%307, %308) : (i32, i32) -> i32
    %310 = "arith.trunci"(%309) : (i32) -> i16
    %311 = "arith.muli"(%304, %22) : (i32, i32) -> i32
    %312 = "arith.trunci"(%311) : (i32) -> i16
    %313 = "arith.addi"(%289, %7) : (i32, i32) -> i32
    %314 = "arith.trunci"(%313) : (i32) -> i16
    %315 = "arith.addi"(%289, %17) : (i32, i32) -> i32
    %316 = "arith.trunci"(%315) : (i32) -> i16
    %317 = "arith.andi"(%277, %36) : (i32, i32) -> i32
    %318 = "arith.trunci"(%317) : (i32) -> i16
    %319 = "arith.extsi"(%279) : (i16) -> i32
    %320 = "arith.extsi"(%295) : (i16) -> i32
    %321 = "arith.subi"(%319, %320) : (i32, i32) -> i32
    %322 = "arith.trunci"(%321) : (i32) -> i16
    %323 = "arith.extsi"(%284) : (i16) -> i32
    %324 = "arith.addi"(%308, %323) : (i32, i32) -> i32
    %325 = "arith.trunci"(%324) : (i32) -> i16
    %326 = "arith.extsi"(%243) : (i16) -> i32
    %327 = "arith.extsi"(%275) : (i16) -> i32
    %328 = "arith.addi"(%326, %327) : (i32, i32) -> i32
    %329 = "arith.trunci"(%328) : (i32) -> i16
    %330 = "arith.extsi"(%257) : (i16) -> i32
    %331 = "arith.extsi"(%271) : (i16) -> i32
    %332 = "arith.addi"(%330, %331) : (i32, i32) -> i32
    %333 = "arith.trunci"(%332) : (i32) -> i16
    %334 = "arith.muli"(%331, %16) : (i32, i32) -> i32
    %335 = "arith.trunci"(%334) : (i32) -> i16
    %336 = "arith.extsi"(%318) : (i16) -> i32
    %337 = "arith.xori"(%336, %15) : (i32, i32) -> i32
    %338 = "arith.trunci"(%337) : (i32) -> i16
    %339 = "arith.extsi"(%287) : (i16) -> i32
    %340 = "arith.xori"(%339, %14) : (i32, i32) -> i32
    %341 = "arith.trunci"(%340) : (i32) -> i16
    %342 = "arith.extsi"(%306) : (i16) -> i32
    %343 = "arith.ori"(%342, %46) : (i32, i32) -> i32
    %344 = "arith.trunci"(%343) : (i32) -> i16
    %345 = "arith.extsi"(%302) : (i16) -> i32
    %346 = "arith.addi"(%345, %307) : (i32, i32) -> i32
    %347 = "arith.trunci"(%346) : (i32) -> i16
    %348 = "arith.ori"(%327, %46) : (i32, i32) -> i32
    %349 = "arith.trunci"(%348) : (i32) -> i16
    %350 = "arith.extsi"(%296) : (i16) -> i32
    %351 = "arith.extsi"(%329) : (i16) -> i32
    %352 = "arith.divsi"(%350, %351) : (i32, i32) -> i32
    %353 = "arith.trunci"(%352) : (i32) -> i16
    %354 = "arith.muli"(%350, %13) : (i32, i32) -> i32
    %355 = "arith.trunci"(%354) : (i32) -> i16
    %356 = "arith.ori"(%351, %12) : (i32, i32) -> i32
    %357 = "arith.trunci"(%356) : (i32) -> i16
    %358 = "arith.xori"(%276, %310) : (i16, i16) -> i16
    %359 = "arith.xori"(%281, %312) : (i16, i16) -> i16
    %360 = "arith.extsi"(%300) : (i16) -> i32
    %361 = "arith.divsi"(%360, %11) : (i32, i32) -> i32
    %362 = "arith.trunci"(%361) : (i32) -> i16
    %363 = "arith.extsi"(%312) : (i16) -> i32
    %364 = "arith.addi"(%363, %10) : (i32, i32) -> i32
    %365 = "arith.trunci"(%364) : (i32) -> i16
    %366 = "arith.extsi"(%335) : (i16) -> i32
    %367 = "arith.ori"(%366, %9) : (i32, i32) -> i32
    %368 = "arith.trunci"(%367) : (i32) -> i16
    %369 = "arith.extsi"(%325) : (i16) -> i32
    %370 = "arith.extsi"(%338) : (i16) -> i32
    %371 = "arith.addi"(%369, %370) : (i32, i32) -> i32
    %372 = "arith.trunci"(%371) : (i32) -> i16
    %373 = "arith.extsi"(%358) : (i16) -> i32
    %374 = "arith.divsi"(%373, %21) : (i32, i32) -> i32
    %375 = "arith.trunci"(%374) : (i32) -> i16
    %376 = "arith.extsi"(%322) : (i16) -> i32
    %377 = "arith.extsi"(%347) : (i16) -> i32
    %378 = "arith.divsi"(%376, %377) : (i32, i32) -> i32
    %379 = "arith.trunci"(%378) : (i32) -> i16
    %380 = "arith.xori"(%316, %329) : (i16, i16) -> i16
    %381 = "arith.extsi"(%353) : (i16) -> i32
    %382 = "arith.muli"(%376, %381) : (i32, i32) -> i32
    %383 = "arith.trunci"(%382) : (i32) -> i16
    %384 = "arith.extsi"(%310) : (i16) -> i32
    %385 = "arith.ori"(%384, %24) : (i32, i32) -> i32
    %386 = "arith.trunci"(%385) : (i32) -> i16
    %387 = "arith.extsi"(%314) : (i16) -> i32
    %388 = "arith.extsi"(%341) : (i16) -> i32
    %389 = "arith.muli"(%387, %388) : (i32, i32) -> i32
    %390 = "arith.trunci"(%389) : (i32) -> i16
    %391 = "arith.extsi"(%333) : (i16) -> i32
    %392 = "arith.xori"(%391, %45) : (i32, i32) -> i32
    %393 = "arith.trunci"(%392) : (i32) -> i16
    %394 = "arith.xori"(%355, %365) : (i16, i16) -> i16
    %395 = "arith.extsi"(%357) : (i16) -> i32
    %396 = "arith.extsi"(%383) : (i16) -> i32
    %397 = "arith.subi"(%395, %396) : (i32, i32) -> i32
    %398 = "arith.trunci"(%397) : (i32) -> i16
    %399 = "arith.andi"(%380, %383) : (i16, i16) -> i16
    %400 = "arith.extsi"(%362) : (i16) -> i32
    %401 = "arith.divsi"(%388, %400) : (i32, i32) -> i32
    %402 = "arith.trunci"(%401) : (i32) -> i16
    %403 = "arith.extsi"(%355) : (i16) -> i32
    %404 = "arith.extsi"(%349) : (i16) -> i32
    %405 = "arith.subi"(%403, %404) : (i32, i32) -> i32
    %406 = "arith.trunci"(%405) : (i32) -> i16
    %407 = "arith.extsi"(%380) : (i16) -> i32
    %408 = "arith.muli"(%407, %388) : (i32, i32) -> i32
    %409 = "arith.trunci"(%408) : (i32) -> i16
    %410 = "arith.andi"(%400, %22) : (i32, i32) -> i32
    %411 = "arith.trunci"(%410) : (i32) -> i16
    %412 = "arith.andi"(%403, %25) : (i32, i32) -> i32
    %413 = "arith.trunci"(%412) : (i32) -> i16
    %414 = "arith.extsi"(%344) : (i16) -> i32
    %415 = "arith.ori"(%414, %19) : (i32, i32) -> i32
    %416 = "arith.trunci"(%415) : (i32) -> i16
    %417 = "arith.extsi"(%359) : (i16) -> i32
    %418 = "arith.extsi"(%368) : (i16) -> i32
    %419 = "arith.subi"(%417, %418) : (i32, i32) -> i32
    %420 = "arith.trunci"(%419) : (i32) -> i16
    %421 = "arith.extsi"(%372) : (i16) -> i32
    %422 = "arith.addi"(%421, %8) : (i32, i32) -> i32
    %423 = "arith.trunci"(%422) : (i32) -> i16
    %424 = "arith.ori"(%375, %379) : (i16, i16) -> i16
    %425 = "arith.extsi"(%386) : (i16) -> i32
    %426 = "arith.extsi"(%390) : (i16) -> i32
    %427 = "arith.addi"(%425, %426) : (i32, i32) -> i32
    %428 = "arith.trunci"(%427) : (i32) -> i16
    %429 = "arith.andi"(%393, %394) : (i16, i16) -> i16
    %430 = "arith.ori"(%398, %399) : (i16, i16) -> i16
    %431 = "arith.ori"(%402, %406) : (i16, i16) -> i16
    %432 = "arith.extsi"(%409) : (i16) -> i32
    %433 = "arith.extsi"(%411) : (i16) -> i32
    %434 = "arith.subi"(%432, %433) : (i32, i32) -> i32
    %435 = "arith.trunci"(%434) : (i32) -> i16
    %436 = "arith.xori"(%413, %416) : (i16, i16) -> i16
    %437 = "arith.extsi"(%420) : (i16) -> i32
    %438 = "arith.extsi"(%423) : (i16) -> i32
    %439 = "arith.subi"(%437, %438) : (i32, i32) -> i32
    %440 = "arith.trunci"(%439) : (i32) -> i16
    "affine.store"(%424, %arg3) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%428, %arg4) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%429, %arg5) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%430, %arg6) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%431, %arg7) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%435, %arg8) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%436, %arg9) {map = #map} : (i16, memref<?xi16>) -> ()
    "affine.store"(%440, %arg10) {map = #map} : (i16, memref<?xi16>) -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
