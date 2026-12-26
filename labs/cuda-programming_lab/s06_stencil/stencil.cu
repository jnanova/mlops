// stencil.cu: Session 6. A moving average (a 1D stencil of radius R) with and without shared memory.
//   out[i] = (in[i-R] + ... + in[i+R]) / (2R + 1), with the indexes clamped to 0 .. n-1 at the two ends
#include "lab.h"

constexpr int R = 4;                       // the radius: 2R + 1 = 9 inputs for every output
constexpr int BLOCK = 256;                 // threads per block, and outputs per block

__device__ __host__ inline int clamp_index(int i, int n) { return i < 0 ? 0 : (i >= n ? n - 1 : i); }

__global__ void stencil_naive(const float *in, float *out, int n) {
    /* TODO 6.1: Every thread reads its 2R + 1 inputs from global memory and writes their average */
}

__global__ void stencil_shared(const float *in, float *out, int n) {
    __shared__ float tile[BLOCK + 2 * R];            // the block's inputs and R more on each side (the halo)
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    int t = threadIdx.x + R;                         // where in[i] goes in the tile
    /* TODO 6.2: Load in[i] into tile[t]; the first R threads also load the R inputs on the left and on the right */
    /* TODO 6.3: Wait until the whole tile is loaded, then compute the average from shared memory */
}

// the same kernel WITHOUT the barrier: given, to see what a missing __syncthreads does
__global__ void stencil_nosync(const float *in, float *out, int n) {
    __shared__ float tile[BLOCK + 2 * R];
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    int t = threadIdx.x + R;
    tile[t] = in[clamp_index(i, n)];
    if (threadIdx.x < R) {
        tile[t - R] = in[clamp_index(i - R, n)];
        tile[t + BLOCK] = in[clamp_index(i + BLOCK, n)];
    }
    if (i < n) {
        float s = 0;
        for (int j = -R; j <= R; j++) s += tile[t + j];
        out[i] = s / (2 * R + 1);
    }
}

int main() {
    int n = (int)lab_size(1 << 24, 100003);
    std::vector<float> in(n), out(n), want(n);
    lab_fill(in.data(), n, 0, 1, 6);
    for (int i = 0; i < n; i++) {
        float s = 0;
        for (int j = -R; j <= R; j++) s += in[clamp_index(i + j, n)];
        want[i] = s / (2 * R + 1);
    }
    float *d_in, *d_out;
    CUDA_CHECK(cudaMalloc(&d_in, n * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&d_out, n * sizeof(float)));
    CUDA_CHECK(cudaMemcpy(d_in, in.data(), n * sizeof(float), cudaMemcpyHostToDevice));
    int blocks = cdiv(n, BLOCK);
    std::printf("stencil: n = %d, radius %d, %d blocks of %d threads\n", n, R, blocks, BLOCK);

    auto run = [&](void (*k)(const float *, float *, int), const char *name, bool must_pass) {
        CUDA_CHECK(cudaMemset(d_out, 0, n * sizeof(float)));
        k<<<blocks, BLOCK>>>(d_in, d_out, n);
        CUDA_CHECK_LAUNCH();
        CUDA_CHECK(cudaMemcpy(out.data(), d_out, n * sizeof(float), cudaMemcpyDeviceToHost));
        long bad = lab_compare(out.data(), want.data(), n, 1e-5f, 1e-6f);
        char what[80];
        if (must_pass) {
            std::snprintf(what, sizeof what, "%s equal to the CPU's", name);
            lab_check(what, bad == 0);
        } else {
            std::printf("  %s: %ld of %d outputs wrong (a race: expected)\n", name, bad, n);
        }
        float ms = lab_time_ms([&] { k<<<blocks, BLOCK>>>(d_in, d_out, n); });
        lab_report(name, ms, 8.0 * n);
    };
    run(stencil_naive, "naive (global memory)", true);
    run(stencil_shared, "shared memory", true);
    run(stencil_nosync, "shared memory, no barrier", false);
    CUDA_CHECK(cudaFree(d_in));
    CUDA_CHECK(cudaFree(d_out));
    return lab_finish();
}
