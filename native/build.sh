#!/bin/sh
set -eu

if [ "$(uname -s)" != Linux ] || [ "$(uname -m)" != x86_64 ]; then
    printf '%s\n' 'Build libremap_range.so on an x86_64 Linux host with GCC 13 or newer.' >&2
    exit 1
fi

native_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
temporary_library=$(mktemp "$native_dir/.libremap_range.XXXXXXXX")
trap 'rm -f "$temporary_library"' EXIT HUP INT TERM
gcc -std=gnu11 -O3 -Wall -Wextra -Werror -fPIC -fvisibility=hidden -march=x86-64 \
    -fno-fast-math -fexcess-precision=16 -ffp-contract=off -shared -static-libgcc \
    -Wl,--no-undefined,--build-id=none,-z,relro,-z,now -s \
    -o "$temporary_library" "$native_dir/remap_range.c"
chmod 755 "$temporary_library"
mv -f "$temporary_library" "$native_dir/libremap_range.so"
