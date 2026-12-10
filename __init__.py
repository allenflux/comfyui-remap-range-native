"""Native subset of spacepxl's MIT ComfyUI-Image-Filters package."""

import ctypes
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _native_remap():
    path = Path(__file__).parent / "native" / "libremap_range.so"
    try:
        remap = ctypes.CDLL(str(path)).remap_range
    except (OSError, AttributeError) as error:
        raise RuntimeError(
            f"Image Remap could not load {path.name}. Use the Linux x86_64 package "
            f"built for Ubuntu 24.04: {error}"
        ) from error
    remap.argtypes = [
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_void_p,
        ctypes.c_size_t,
        ctypes.c_size_t,
        ctypes.c_int,
        ctypes.c_double,
        ctypes.c_double,
    ]
    remap.restype = ctypes.c_int
    return remap


class RemapRange:
    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": ("IMAGE",),
                "blackpoint": ("FLOAT", {"default": 0.0, "min": 0.0, "max": 1.0, "step": 0.01}),
                "whitepoint": ("FLOAT", {"default": 1.0, "min": 0.01, "max": 1.0, "step": 0.01}),
            }
        }

    RETURN_TYPES = ("IMAGE",)
    FUNCTION = "remap"
    CATEGORY = "Image-Filters/image"

    def remap(self, image, blackpoint, whitepoint):
        import numpy as np
        import torch

        from ._offline_memory import check_allocation, tensor_bytes

        blackpoint = min(blackpoint, whitepoint - 0.001)
        multiplier = 1 / (whitepoint - blackpoint)

        if image.device.type != "cpu":
            input_bytes = tensor_bytes(image)
            if not image.is_contiguous():
                check_allocation(input_bytes, image.device, "Image Remap stage device input")
            check_allocation(input_bytes, "cpu", "Image Remap transfer input to CPU")
            image = image.cpu()

        source_view = image.numpy()
        if source_view.dtype.kind in "bui":
            # NumPy promotes integer and boolean input with Python float scalars.
            native_dtype = np.dtype(np.float64)
        else:
            native_dtype = source_view.dtype

        dtype_codes = {
            np.dtype(np.float16): 1,
            np.dtype(np.float32): 2,
            np.dtype(np.float64): 3,
        }
        if native_dtype not in dtype_codes:
            raise TypeError(f"Image Remap requires real-valued pixels, got {source_view.dtype}")

        count = source_view.size
        nbytes = count * native_dtype.itemsize
        contiguous_copy = (
            source_view.dtype != native_dtype
            or not source_view.flags.c_contiguous
            or not source_view.flags.aligned
        )
        check_allocation(
            nbytes * (2 if contiguous_copy else 1), "cpu", "Image Remap allocate native buffers"
        )

        remap = _native_remap()
        source = np.require(source_view, dtype=native_dtype, requirements=("C", "A"))
        output = np.empty(source.shape, dtype=native_dtype)
        result = remap(
            source.ctypes.data,
            source.nbytes,
            output.ctypes.data,
            output.nbytes,
            count,
            dtype_codes[native_dtype],
            blackpoint,
            multiplier,
        )
        if result != 0:
            raise RuntimeError(f"Image Remap rejected its native input (status {result})")
        return (torch.from_numpy(output),)


NODE_CLASS_MAPPINGS = {"RemapRange": RemapRange}
NODE_DISPLAY_NAME_MAPPINGS = {"RemapRange": "Remap Range"}
