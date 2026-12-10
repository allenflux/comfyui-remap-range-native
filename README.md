# Remap Range (Native)

A Linux native build of the **Remap Range** node from [ComfyUI Image Filters](https://github.com/spacepxl/ComfyUI-Image-Filters).

Use `RemapRange` to map a chosen blackpoint and whitepoint to the full image range. The node applies the transform to the image batch and clips the result to `[0, 1]`. It preserves the original workflow ID and controls, and returns a CPU image tensor.

## Linux installation

The prebuilt package targets **Linux x86-64**. It was verified on Ubuntu 24.04 using `nvidia/cuda:13.0.2-base-ubuntu24.04`, Python 3.12, and CPU PyTorch 2.14.1. The native kernels run on the CPU. PyTorch and NumPy come from the ComfyUI environment.

Use a ComfyUI build that provides `comfy.memory_management.check_cpu_allocation`. The library is bundled in the ZIP and loads when a workflow runs the node. Installation works offline with the host dependencies already installed.

1. Download `comfyui-remap-range-native-0.1.0.zip` and its `.sha256` file from the [versioned ZIP directory](https://github.com/allenflux/comfyui-remap-range-native/tree/linux-amd64-v0.1.0/dist). From the download directory, run `sha256sum -c comfyui-remap-range-native-0.1.0.zip.sha256`.
2. From the ComfyUI root, extract the ZIP so that `__init__.py` is directly inside the node folder.

   ```sh
   mkdir -p custom_nodes/comfyui-remap-range-native
   unzip /path/to/comfyui-remap-range-native-0.1.0.zip -d custom_nodes/comfyui-remap-range-native
   ```

3. Restart ComfyUI. Use a single provider for the listed workflow IDs if the upstream pack is also installed.

## Build the shared library

From the repository root on Linux x86-64, run `sh native/build.sh` with GCC 13.3.0. The output is `native/libremap_range.so`.

See [PACKAGING.md](PACKAGING.md) for the upstream revision, toolchain and ABI details. The code is distributed under the [MIT license](LICENSE).
