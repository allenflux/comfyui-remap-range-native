# Remap Range (Native)

This private Registry package contains the `RemapRange` node from [spacepxl/ComfyUI-Image-Filters](https://github.com/spacepxl/ComfyUI-Image-Filters/tree/d507c033dabe7113a4c64e4dbc384f3c8679af8e). Its [public Registry listing](https://registry.comfy.org/nodes/ComfyUI-Image-Filters) is unclaimed and has no version ZIP. The input is the [upstream GitHub commit archive](https://codeload.github.com/spacepxl/ComfyUI-Image-Filters/zip/d507c033dabe7113a4c64e4dbc384f3c8679af8e) with SHA-256 `1d8394c16524318923987830d553df11b7448b0a3c80d645b791a9da049e4643`. The original MIT text and copyright are in `LICENSE`. Install this subset on its own to avoid duplicate `RemapRange` registration with the complete upstream package.

The node ID, category, image input, blackpoint and whitepoint controls, and CPU image output match the upstream node. Python computes the original level coefficients. The shared library applies subtraction, multiplication and clipping to the entire batch. It retains the per-step storage precision for Float16, Float32 and Float64. Integer and boolean tensors become Float64, as in the upstream NumPy expression. PyTorch and NumPy come from the ComfyUI image.

The registration loads the node schema without importing NumPy, PyTorch or the native library. Execution checks additional RAM before host transfers or buffer allocation. It also checks the source device before staging a noncontiguous accelerator tensor. The contiguous path allocates one output buffer. Layout or dtype conversion can require another buffer. The C function accepts aligned, disjoint host buffers with explicit byte lengths and type information. The caller owns both buffers, and the native kernel uses constant auxiliary storage.

## Build

Compiler GCC 13.3.0 on Ubuntu 24.04 x86-64 with glibc 2.39. Build this before packaging from the ZIP root.

```sh
gcc -std=gnu11 -O3 -Wall -Wextra -Werror -fPIC -fvisibility=hidden -march=x86-64 \
  -fno-fast-math -fexcess-precision=16 -ffp-contract=off -shared -static-libgcc \
  -Wl,--no-undefined,--build-id=none,-z,relro,-z,now -s \
  -o native/libremap_range.so native/remap_range.c
```

Two clean builds on the target host produced identical ELF64 x86-64 bytes. The sole exported function is `remap_range`. The library has no `DT_NEEDED` entries and no versioned glibc, CPython or CUDA symbol dependency. Its SHA-256 is `06ea53323fb66da98ae3a68eb32549eb9749ced76c050ae3ecd29352b7807766`.
