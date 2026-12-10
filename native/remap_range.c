/* Derived from spacepxl's MIT ComfyUI-Image-Filters RemapRange node.
 * Input and output buffers are caller-owned and must not overlap.
 */
#include <stddef.h>
#include <stdint.h>

enum remap_type {
    REMAP_FLOAT16 = 1,
    REMAP_FLOAT32 = 2,
    REMAP_FLOAT64 = 3,
};

enum remap_result {
    REMAP_OK = 0,
    REMAP_BAD_TYPE = 1,
    REMAP_BAD_LENGTH = 2,
    REMAP_BAD_POINTER = 3,
};

#define DEFINE_KERNEL(name, type)                                                   \
    static void name(const type *source, type *output, size_t count,                 \
                     double blackpoint, double multiplier) {                       \
        const type offset = (type)blackpoint;                                        \
        const type scale = (type)multiplier;                                         \
        for (size_t i = 0; i < count; ++i) {                                         \
            /* NumPy materializes each stage in the storage dtype. */               \
            const type shifted = (type)(source[i] - offset);                         \
            const type value = (type)(shifted * scale);                              \
            output[i] = value < 0 ? 0 : value > 1 ? 1 : value;                       \
        }                                                                           \
    }

DEFINE_KERNEL(remap_half, _Float16)
DEFINE_KERNEL(remap_float, float)
DEFINE_KERNEL(remap_double, double)

static int valid_pointers(const void *source, const void *output, size_t nbytes,
                          size_t alignment) {
    const uintptr_t src = (uintptr_t)source;
    const uintptr_t dst = (uintptr_t)output;

    return src != 0 && dst != 0 &&
        src % alignment == 0 && dst % alignment == 0 &&
        src <= UINTPTR_MAX - nbytes && dst <= UINTPTR_MAX - nbytes &&
        (src < dst ? dst - src >= nbytes : src - dst >= nbytes);
}

__attribute__((visibility("default")))
int remap_range(const void *source, size_t source_bytes, void *output, size_t output_bytes,
                size_t count, int dtype, double blackpoint, double multiplier) {
    size_t item_size;
    size_t alignment;
    switch (dtype) {
        case REMAP_FLOAT16:
            item_size = sizeof(_Float16);
            alignment = _Alignof(_Float16);
            break;
        case REMAP_FLOAT32:
            item_size = sizeof(float);
            alignment = _Alignof(float);
            break;
        case REMAP_FLOAT64:
            item_size = sizeof(double);
            alignment = _Alignof(double);
            break;
        default:
            return REMAP_BAD_TYPE;
    }

    if (count > (size_t)PTRDIFF_MAX / item_size)
        return REMAP_BAD_LENGTH;

    const size_t nbytes = count * item_size;
    if (source_bytes != nbytes || output_bytes != nbytes)
        return REMAP_BAD_LENGTH;
    if (count == 0)
        return REMAP_OK;
    if (!valid_pointers(source, output, nbytes, alignment))
        return REMAP_BAD_POINTER;

    switch (dtype) {
        case REMAP_FLOAT16:
            remap_half(source, output, count, blackpoint, multiplier);
            break;
        case REMAP_FLOAT32:
            remap_float(source, output, count, blackpoint, multiplier);
            break;
        case REMAP_FLOAT64:
            remap_double(source, output, count, blackpoint, multiplier);
            break;
    }

    return REMAP_OK;
}
