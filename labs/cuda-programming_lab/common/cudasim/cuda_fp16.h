// cudasim: half precision for the emulator, with the _Float16 type of GCC.
#pragma once
#include "cudasim.h"
typedef _Float16 __half;
struct __half2 { __half x, y; };
inline __half __float2half(float f) { return (__half)f; }
inline __half __float2half_rn(float f) { return (__half)f; }
inline float __half2float(__half h) { return (float)h; }
inline __half __hadd(__half a, __half b) { return a + b; }
inline __half __hmul(__half a, __half b) { return a * b; }
inline __half __hfma(__half a, __half b, __half c) { return (__half)((float)a * (float)b + (float)c); }
typedef __half half;
