// occupancy.cu: Session 10. How many blocks fit on an SM at once, what limits them, and does it matter?
#include "lab.h"

// a memory-bound kernel: y = x * 2 + 1, with optional dynamic shared memory that it does not use (to limit occupancy)
__global__ void scale(const float *x, float *y, int n) {
    extern __shared__ float pad[];
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) y[i] = x[i] * 2.0f + 1.0f;
    if (n < 0) pad[0] = 0;                         // never true: keeps the shared array in the kernel
}

// a kernel that needs many registers: 32 accumulators per thread
__global__ void heavy(const float *x, float *y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    float a[32];
    for (int k = 0; k < 32; k++) a[k] = x[(i + k) % n];
    for (int r = 0; r < 8; r++)
        for (int k = 0; k < 32; k++) a[k] = a[k] * a[(k + r) % 32] + 1.0f;
    float s = 0;
    for (int k = 0; k < 32; k++) s += a[k];
    y[i] = s;
}

// the same kernel, with a promise to the compiler: blocks of at most 256 threads, and at least 8 of them per SM
__global__ void __launch_bounds__(256, 8) heavy_bounded(const float *x, float *y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    float a[32];
    for (int k = 0; k < 32; k++) a[k] = x[(i + k) % n];
    for (int r = 0; r < 8; r++)
        for (int k = 0; k < 32; k++) a[k] = a[k] * a[(k + r) % 32] + 1.0f;
    float s = 0;
    for (int k = 0; k < 32; k++) s += a[k];
    y[i] = s;
}

struct Limits { int threads_sm, blocks_sm, regs_sm, smem_sm, reserved, smem_unit; };

// blocks per SM for a kernel with `regs` registers per thread and `smem` bytes of shared memory per block
int blocks_by_hand(const Limits &L, int threads, int regs, int smem) {
    int warps = cdiv(threads, 32);
    int by_threads = 0, by_blocks = L.blocks_sm, by_regs = 0, by_smem = 0;
    /* TODO 10.1: The limit set by the threads (warps) of an SM */
    /* TODO 10.2: The limit set by the registers: each warp gets regs x 32 registers rounded up to 256, in each of 4 quarters of the SM */
    /* TODO 10.3: The limit set by shared memory: smem plus the reserved bytes, rounded up to the unit of allocation */
    return std::min({by_threads, by_blocks, by_regs, by_smem});
}

int main() {
    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    Limits L;
    CUDA_CHECK(cudaDeviceGetAttribute(&L.threads_sm, cudaDevAttrMaxThreadsPerMultiProcessor, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&L.blocks_sm, cudaDevAttrMaxBlocksPerMultiprocessor, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&L.regs_sm, cudaDevAttrMaxRegistersPerMultiprocessor, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&L.smem_sm, cudaDevAttrMaxSharedMemoryPerMultiprocessor, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&L.reserved, cudaDevAttrReservedSharedMemoryPerBlock, 0));
    L.smem_unit = p.major >= 8 ? 128 : 256;
    std::printf("%s: per SM %d threads, %d blocks, %d registers, %d KiB shared memory (%d bytes reserved per block)\n",
                p.name, L.threads_sm, L.blocks_sm, L.regs_sm, L.smem_sm / 1024, L.reserved);

    cudaFuncAttributes fa[3];
    CUDA_CHECK(cudaFuncGetAttributes(&fa[0], scale));
    CUDA_CHECK(cudaFuncGetAttributes(&fa[1], heavy));
    CUDA_CHECK(cudaFuncGetAttributes(&fa[2], heavy_bounded));
    std::printf("registers per thread: scale %d, heavy %d, heavy_bounded %d\n", fa[0].numRegs, fa[1].numRegs, fa[2].numRegs);

    // 1. the hand calculation against the CUDA occupancy calculator, without shared memory
    std::printf("%8s %8s %10s %10s %10s\n", "kernel", "threads", "by hand", "CUDA", "occupancy");
    bool ok = true;
    for (int k = 0; k < 3; k++)
        for (int t : {64, 128, 256, 512, 1024}) {
            if (k == 2 && t > 256) continue;                                  // heavy_bounded allows 256 at most
            int api = 0, hand = blocks_by_hand(L, t, fa[k].numRegs, 0);
            if (k == 0) CUDA_CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&api, scale, t, 0));
            if (k == 1) CUDA_CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&api, heavy, t, 0));
            if (k == 2) CUDA_CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&api, heavy_bounded, t, 0));
            ok = ok && hand == api;
            std::printf("%8s %8d %10d %10d %9.0f%%\n", k == 0 ? "scale" : k == 1 ? "heavy" : "bounded", t, hand, api,
                        100.0 * api * t / L.threads_sm);
        }
    lab_check("blocks per SM by hand = the occupancy calculator", ok);

    // 2. shared memory as the limit: blocks of 256 threads of scale with more and more shared memory
    int n = (int)lab_size(1 << 25, 1 << 14);
    float *d_x, *d_y;
    CUDA_CHECK(cudaMalloc(&d_x, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_y, (size_t)n * 4));
    CUDA_CHECK(cudaMemset(d_x, 0, (size_t)n * 4));
    int optin = 0;                                    // the most shared memory one block may ask for
    CUDA_CHECK(cudaDeviceGetAttribute(&optin, cudaDevAttrMaxSharedMemoryPerBlockOptin, 0));
    CUDA_CHECK(cudaFuncSetAttribute(scale, cudaFuncAttributeMaxDynamicSharedMemorySize, std::min(96 * 1024, optin)));
    std::printf("%12s %8s %8s %10s\n", "smem/block", "by hand", "CUDA", "occupancy");
    bool ok2 = true;
    for (int kb : {0, 8, 16, 24, 32, 48, 96}) {
        if (kb * 1024 > optin) continue;
        int smem = kb * 1024, api = 0, hand = blocks_by_hand(L, 256, fa[0].numRegs, smem);
        CUDA_CHECK(cudaOccupancyMaxActiveBlocksPerMultiprocessor(&api, scale, 256, smem));
        if (LAB_SIM) ok2 = ok2 && hand == api;               // on a GPU the driver may choose a smaller carveout
        std::printf("%8d KiB %8d %8d %9.0f%%\n", kb, hand, api, 100.0 * api * 256 / L.threads_sm);
        float ms = lab_time_ms([&] { scale<<<cdiv(n, 256), 256, smem>>>(d_x, d_y, n); });
        char what[64];
        std::snprintf(what, sizeof what, "scale with %d KiB of shared memory", kb);
        lab_report(what, ms, 8.0 * n);
    }
    if (LAB_SIM) lab_check("shared memory limit by hand = the occupancy calculator", ok2);
    CUDA_CHECK(cudaFree(d_x));
    CUDA_CHECK(cudaFree(d_y));
    return lab_finish();
}
