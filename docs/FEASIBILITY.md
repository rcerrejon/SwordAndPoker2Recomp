# Execution options

| Route | Materials and feasibility | Complexity, limits and upkeep | Licensing | Android / WebAssembly outlook |
|---|---|---|---|---|
| A. Native | Original authorized sources, build settings, middleware and assets absent | High even with sources. Replace obsolete Apple APIs and maintain platform ports | Requires source and dependency permissions | NDK and Emscripten possible after replacing native APIs |
| B. Static | Clear executable plus function map, ABI model, platform shims and verification oracle | Very high. Indirect calls, Thumb boundaries, ObjC and 32-bit pointers remain. Repeat analysis per version | UMK3 code GPL-2.0-or-later if reused, separate game rights | C may retarget both, but needs guest address space, callbacks and graphics adapters |
| C. Extend HLE | Clear IPA, supported 32-bit ARM. Actual CPU startup observed | Moderate for a localized GLES fix, potentially high for missing frameworks. Maintain patches across upstream updates | MPL-2.0 source files, GPL-3.0-or-later executable and dependency notices | AArch64 Android supported upstream. Browser needs an alternative to native JIT and host APIs |
| D. Portable front end + external HLE | Same IPA and locally built runtime. Chosen, using C where needed | Lowest initial cost. Isolates process lifecycle, diagnostics and data. Still subject to every backend limitation | MIT host separate from runtime. Distribution obligations still apply | Android requires another launch boundary. Browser cannot spawn this child or reuse x64 JIT |

Decision based on the observed ARM startup and isolated graphics assertion. Revisit static translation only with a credible function map, independent oracle and evidence that extending HLE is less practical.
