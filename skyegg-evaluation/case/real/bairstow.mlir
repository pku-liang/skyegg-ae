#map = affine_map<() -> (0)>
#map1 = affine_map<()[s0] -> (s0 - 2)>
#map2 = affine_map<()[s0] -> (s0 - 1)>
#map3 = affine_map<(d0)[s0] -> (-d0 + s0 - 1)>
#map4 = affine_map<(d0)[s0] -> (-d0 + s0 - 2)>
#map5 = affine_map<(d0)[s0] -> (-d0 + s0 - 3)>
#map6 = affine_map<() -> (1)>
"builtin.module"() ({
  "func.func"() <{function_type = (memref<?xf32>, i32, memref<?xf32>, memref<?xf32>) -> (), sym_name = "bairstow"}> ({
  ^bb0(%arg0: memref<?xf32>, %arg1: i32, %arg2: memref<?xf32>, %arg3: memref<?xf32>):
    %0 = "arith.constant"() <{value = 0.000000e+00 : f32}> : () -> f32
    %1 = "arith.constant"() <{value = 9.99999996E-13 : f32}> : () -> f32
    %2 = "arith.constant"() <{value = 5.000000e-01 : f32}> : () -> f32
    %3 = "arith.constant"() <{value = 1.000000e+00 : f32}> : () -> f32
    %4 = "arith.index_cast"(%arg1) : (i32) -> index
    %5 = "affine.load"(%arg2) {map = #map} : (memref<?xf32>) -> f32
    %6 = "affine.load"(%arg3) {map = #map} : (memref<?xf32>) -> f32
    %7 = "arith.index_cast"(%arg1) {var_name = "b"} : (i32) -> index
    %8 = "memref.alloca"(%7) <{operandSegmentSizes = array<i32: 1, 0>}> : (index) -> memref<?xf32>
    %9 = "arith.index_cast"(%arg1) {var_name = "f"} : (i32) -> index
    %10 = "memref.alloca"(%9) <{operandSegmentSizes = array<i32: 1, 0>}> : (index) -> memref<?xf32>
    "affine.store"(%0, %8, %4) {map = #map1} : (f32, memref<?xf32>, index) -> ()
    "affine.store"(%0, %8, %4) {map = #map2} : (f32, memref<?xf32>, index) -> ()
    "affine.store"(%0, %10, %4) {map = #map1} : (f32, memref<?xf32>, index) -> ()
    "affine.store"(%0, %10, %4) {map = #map2} : (f32, memref<?xf32>, index) -> ()
    "affine.for"(%4) ({
    ^bb0(%arg4: index):
      %39 = "affine.load"(%arg0, %arg4, %4) {map = #map3} : (memref<?xf32>, index, index) -> f32
      %40 = "affine.load"(%8, %arg4, %4) {map = #map4} : (memref<?xf32>, index, index) -> f32
      %41 = "arith.mulf"(%5, %40) : (f32, f32) -> f32
      %42 = "arith.subf"(%39, %41) : (f32, f32) -> f32
      %43 = "affine.load"(%8, %arg4, %4) {map = #map3} : (memref<?xf32>, index, index) -> f32
      %44 = "arith.mulf"(%6, %43) : (f32, f32) -> f32
      %45 = "arith.subf"(%42, %44) : (f32, f32) -> f32
      "affine.store"(%45, %8, %arg4, %4) {map = #map5} : (f32, memref<?xf32>, index, index) -> ()
      %46 = "affine.load"(%8, %arg4, %4) {map = #map3} : (memref<?xf32>, index, index) -> f32
      %47 = "affine.load"(%10, %arg4, %4) {map = #map4} : (memref<?xf32>, index, index) -> f32
      %48 = "arith.mulf"(%5, %47) : (f32, f32) -> f32
      %49 = "arith.subf"(%46, %48) : (f32, f32) -> f32
      %50 = "affine.load"(%10, %arg4, %4) {map = #map3} : (memref<?xf32>, index, index) -> f32
      %51 = "arith.mulf"(%6, %50) : (f32, f32) -> f32
      %52 = "arith.subf"(%49, %51) : (f32, f32) -> f32
      "affine.store"(%52, %10, %arg4, %4) {map = #map5} : (f32, memref<?xf32>, index, index) -> ()
      "affine.yield"() : () -> ()
    }) {lower_bound = #map, step = 1 : index, upper_bound = #map1} : (index) -> ()
    %11 = "affine.load"(%arg0) {map = #map6} : (memref<?xf32>) -> f32
    %12 = "affine.load"(%8) {map = #map} : (memref<?xf32>) -> f32
    %13 = "arith.mulf"(%5, %12) : (f32, f32) -> f32
    %14 = "arith.subf"(%11, %13) : (f32, f32) -> f32
    %15 = "affine.load"(%8) {map = #map6} : (memref<?xf32>) -> f32
    %16 = "arith.mulf"(%6, %15) : (f32, f32) -> f32
    %17 = "arith.subf"(%14, %16) : (f32, f32) -> f32
    %18 = "affine.load"(%10) {map = #map} : (memref<?xf32>) -> f32
    %19 = "arith.mulf"(%5, %18) : (f32, f32) -> f32
    %20 = "arith.subf"(%15, %19) : (f32, f32) -> f32
    %21 = "affine.load"(%10) {map = #map6} : (memref<?xf32>) -> f32
    %22 = "arith.mulf"(%6, %21) : (f32, f32) -> f32
    %23 = "arith.subf"(%20, %22) : (f32, f32) -> f32
    %24 = "affine.load"(%arg0) {map = #map} : (memref<?xf32>) -> f32
    %25 = "arith.mulf"(%6, %12) : (f32, f32) -> f32
    %26 = "arith.subf"(%24, %25) : (f32, f32) -> f32
    %27 = "arith.mulf"(%6, %18) : (f32, f32) -> f32
    %28 = "arith.subf"(%12, %27) : (f32, f32) -> f32
    %29 = "arith.mulf"(%6, %23) : (f32, f32) -> f32
    %30 = "arith.mulf"(%29, %23) : (f32, f32) -> f32
    %31 = "arith.mulf"(%5, %23) : (f32, f32) -> f32
    %32 = "arith.subf"(%28, %31) : (f32, f32) -> f32
    %33 = "arith.mulf"(%28, %32) : (f32, f32) -> f32
    %34 = "arith.addf"(%30, %33) : (f32, f32) -> f32
    %35 = "arith.cmpf"(%34, %0) <{predicate = 2 : i64}> : (f32, f32) -> i1
    %36 = "scf.if"(%35) ({
      "scf.yield"(%34) : (f32) -> ()
    }, {
      %39 = "arith.negf"(%34) : (f32) -> f32
      "scf.yield"(%39) : (f32) -> ()
    }) : (i1) -> f32
    %37 = "arith.cmpf"(%36, %1) <{predicate = 4 : i64}> : (f32, f32) -> i1
    %38:2 = "scf.if"(%37) ({
      %39 = "arith.mulf"(%5, %2) : (f32, f32) -> f32
      %40 = "arith.mulf"(%6, %2) : (f32, f32) -> f32
      "scf.yield"(%40, %39) : (f32, f32) -> ()
    }, {
      %39 = "arith.divf"(%3, %34) : (f32, f32) -> f32
      %40 = "arith.negf"(%39) : (f32) -> f32
      %41 = "arith.negf"(%28) : (f32) -> f32
      %42 = "arith.mulf"(%41, %17) : (f32, f32) -> f32
      %43 = "arith.mulf"(%23, %26) : (f32, f32) -> f32
      %44 = "arith.addf"(%42, %43) : (f32, f32) -> f32
      %45 = "arith.mulf"(%40, %44) : (f32, f32) -> f32
      %46 = "arith.negf"(%23) : (f32) -> f32
      %47 = "arith.mulf"(%46, %6) : (f32, f32) -> f32
      %48 = "arith.mulf"(%47, %17) : (f32, f32) -> f32
      %49 = "arith.mulf"(%23, %5) : (f32, f32) -> f32
      %50 = "arith.subf"(%49, %28) : (f32, f32) -> f32
      %51 = "arith.mulf"(%50, %26) : (f32, f32) -> f32
      %52 = "arith.addf"(%48, %51) : (f32, f32) -> f32
      %53 = "arith.mulf"(%40, %52) : (f32, f32) -> f32
      %54 = "arith.addf"(%5, %45) : (f32, f32) -> f32
      %55 = "arith.addf"(%6, %53) : (f32, f32) -> f32
      "scf.yield"(%55, %54) : (f32, f32) -> ()
    }) : (i1) -> (f32, f32)
    "affine.store"(%38#1, %arg2) {map = #map} : (f32, memref<?xf32>) -> ()
    "affine.store"(%38#0, %arg3) {map = #map} : (f32, memref<?xf32>) -> ()
    "func.return"() : () -> ()
  }) : () -> ()
}) : () -> ()
