#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<() -> (0)>
#map2 = affine_map<() -> (16)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<16xf32>, memref<16xf32>, memref<16xf32>) -> (), sym_name = "geglu"}> ({
  ^bb0(%arg0: memref<16xf32>, %arg1: memref<16xf32>, %arg2: memref<16xf32>):
    %0 = "arith.constant"() <{value = 5.000000e-01 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 2.000000e+00 : f32}> : () -> f32
    %3 = "arith.constant"() <{value = 4.471500e-02 : f32}> : () -> f32
    %4 = "arith.constant"() <{value = 0.797884583 : f32}> : () -> f32
    "affine.for"() ({
    ^bb0(%arg3: index):
      %5 = "affine.load"(%arg1, %arg3) {map = #map} : (memref<16xf32>, index) -> f32
      %6 = "arith.mulf"(%5, %0) : (f32, f32) -> f32
      %7 = "affine.load"(%arg0, %arg3) {map = #map} : (memref<16xf32>, index) -> f32
      %8 = "arith.mulf"(%6, %7) : (f32, f32) -> f32
      %9 = "arith.mulf"(%7, %3) : (f32, f32) -> f32
      %10 = "arith.mulf"(%9, %7) : (f32, f32) -> f32
      %11 = "arith.mulf"(%10, %7) : (f32, f32) -> f32
      %12 = "arith.addf"(%7, %11) : (f32, f32) -> f32
      %13 = "arith.mulf"(%12, %4) : (f32, f32) -> f32
      %14 = "arith.mulf"(%13, %2) : (f32, f32) -> f32
      %15 = "math.exp"(%14) : (f32) -> f32
      %16 = "arith.subf"(%15, %1) : (f32, f32) -> f32
      %17 = "arith.addf"(%15, %1) : (f32, f32) -> f32
      %18 = "arith.divf"(%16, %17) : (f32, f32) -> f32
      %19 = "arith.addf"(%18, %1) : (f32, f32) -> f32
      %20 = "arith.mulf"(%8, %19) : (f32, f32) -> f32
      "affine.store"(%20, %arg2, %arg3) {map = #map} : (f32, memref<16xf32>, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map1, step = 1 : index, upper_bound = #map2} : () -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
