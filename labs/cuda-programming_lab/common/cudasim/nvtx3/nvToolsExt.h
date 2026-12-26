// cudasim: NVTX for the emulator. The ranges and marks name parts of a program on the timeline of Nsight Systems;
// the emulator has no timeline, so they do nothing.
#pragma once
inline int nvtxRangePushA(const char *) { return 0; }
inline int nvtxRangePop() { return 0; }
inline void nvtxMarkA(const char *) {}
