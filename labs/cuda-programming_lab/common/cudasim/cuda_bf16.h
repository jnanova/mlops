// cudasim: bfloat16 for the emulator (rounding to nearest even, as the GPU does).
#pragma once
#include "cudasim.h"
struct __nv_bfloat16 {
    unsigned short b;
};
inline __nv_bfloat16 __float2bfloat16(float f) {
    unsigned u; std::memcpy(&u, &f, 4);
    u += 0x7fffu + ((u >> 16) & 1u);
    return __nv_bfloat16{(unsigned short)(u >> 16)};
}
inline float __bfloat162float(__nv_bfloat16 h) { unsigned u = (unsigned)h.b << 16; float f; std::memcpy(&f, &u, 4); return f; }
