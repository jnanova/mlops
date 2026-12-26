// reduce.cu: Session 13. The sum of n numbers, four ways: one atomic per element, a tree in shared memory,
// shuffles within warps, and two passes that give the same bits on every run.
#include "lab.h"

constexpr int BLOCK = 256;

// 1. every thread adds its element to one total: correct, but every addition waits for the previous one
__global__ void sum_atomic(const float *x, int n, float *total) {
    /* TODO 13.1: Each thread adds x[i] to *total with atomicAdd */
}

// 2. each thread first adds its share of x (grid-stride); the block adds the 256 partial sums as a tree in
// shared memory; thread 0 adds the block's sum to *total
__global__ void sum_shared(const float *x, int n, float *total) {
    __shared__ float s[BLOCK];
    float v = 0;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) v += x[i];
    int t = threadIdx.x;
    s[t] = v;
    __syncthreads();
    /* TODO 13.2: The tree: in each round the first `stride` threads add s[t + stride] to s[t]; stride = 128, 64, ..., 1 */
    if (threadIdx.x == 0) atomicAdd(total, s[0]);
}

__device__ float warp_sum(float v) {
    for (int d = 16; d > 0; d /= 2) v += __shfl_down_sync(0xffffffffu, v, d);
    return v;
}

// the sum of v over a block: each warp adds with shuffles, then warp 0 adds the warps' sums; thread 0 has the total
__device__ float block_sum(float v) {
    __shared__ float warp_sums[32];
    int lane = threadIdx.x % 32, warp = threadIdx.x / 32;
    /* TODO 13.3: Add within each warp; lane 0 of each warp stores its sum; after a barrier, warp 0 adds the stored sums */
    return v;
}

// 3. the same as 2 with block_sum: no shared-memory tree and only one __syncthreads
__global__ void sum_shuffle(const float *x, int n, float *total) {
    float v = 0;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) v += x[i];
    v = block_sum(v);
    if (threadIdx.x == 0) atomicAdd(total, v);
}

// 4. two passes without atomics: each block writes its partial sum; then one block adds the partial sums.
// The order of every addition is fixed, so the result has the same bits on every run.
__global__ void partial_sums(const float *x, int n, float *partial) {
    float v = 0;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) v += x[i];
    v = block_sum(v);
    if (threadIdx.x == 0) partial[blockIdx.x] = v;
}
__global__ void final_sum(const float *partial, int m, float *total) {
    /* TODO 13.4: One block: each thread adds every blockDim.x-th partial sum, then the block adds them with block_sum */
}

int main() {
    int n = (int)lab_size(1 << 25, 1 << 16);
    std::vector<float> x(n);
    lab_fill(x.data(), n, -1, 1, 13);
    double want = 0, size = 0;                                    // the sum in double, and the sum of |x|
    for (float v : x) { want += v; size += std::fabs(v); }
    std::printf("sum of %d numbers in [-1, 1): %.6f (in double on the CPU)\n", n, want);
    float *d_x, *d_total, *d_partial;
    int sms;
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    int blocks = 4 * sms;                                         // enough blocks to fill the GPU, no more
    CUDA_CHECK(cudaMalloc(&d_x, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_total, 4));
    CUDA_CHECK(cudaMalloc(&d_partial, blocks * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)n * 4, cudaMemcpyHostToDevice));

    const char *names[] = {"one atomicAdd per element", "tree in shared memory", "warp shuffles", "two passes"};
    for (int k = 0; k < 4; k++) {
        auto launch = [&] {
            CUDA_CHECK(cudaMemsetAsync(d_total, 0, 4));
            if (k == 0) sum_atomic<<<cdiv(n, BLOCK), BLOCK>>>(d_x, n, d_total);
            if (k == 1) sum_shared<<<blocks, BLOCK>>>(d_x, n, d_total);
            if (k == 2) sum_shuffle<<<blocks, BLOCK>>>(d_x, n, d_total);
            if (k == 3) {
                partial_sums<<<blocks, BLOCK>>>(d_x, n, d_partial);
                final_sum<<<1, BLOCK>>>(d_partial, blocks, d_total);
            }
        };
        launch();
        CUDA_CHECK_LAUNCH();
        float got;
        CUDA_CHECK(cudaMemcpy(&got, d_total, 4, cudaMemcpyDeviceToHost));
        double err = std::fabs(got - want);
        char what[96];
        std::snprintf(what, sizeof what, "%-26s error %.2e of sum|x|", names[k], err / size);
        lab_check(what, err <= 1e-6 * size);
        lab_report(names[k], lab_time_ms(launch), 4.0 * n, (double)n);
    }
    CUDA_CHECK(cudaFree(d_x));
    CUDA_CHECK(cudaFree(d_total));
    CUDA_CHECK(cudaFree(d_partial));
    return lab_finish();
}
