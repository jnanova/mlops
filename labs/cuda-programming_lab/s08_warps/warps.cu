// warps.cu: Session 8. Warps: the cost of divergence, and the operations that a warp does together.
#include "lab.h"

// two different pieces of work: elements of class 0 take one path, elements of class 1 the other
__device__ float path0(float x) { for (int k = 0; k < 64; k++) x = x * 0.999f + 0.5f; return x; }
__device__ float path1(float x) { for (int k = 0; k < 64; k++) x = x * 0.998f - 0.25f; return x; }

// thread i takes element i: in every warp, half the lanes take path 0 and half path 1
__global__ void divergent(const float *in, float *out, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) out[i] = (i % 2 == 0) ? path0(in[i]) : path1(in[i]);
}

// the same results with the work rearranged: in each group of 64 elements, warp 0 takes the 32 even elements and
// warp 1 the 32 odd ones, so that every warp takes one path only (n must be a multiple of 64)
__global__ void uniform(const float *in, float *out, int n) {
    int t = blockIdx.x * blockDim.x + threadIdx.x;
    /* TODO 8.1: Find the element of thread t (group t / 64, warp (t / 32) % 2, lane t % 32) and compute it */
}

// the sum of v over the 32 lanes of a warp; lane 0 ends with the total
__device__ float warp_sum(float v) {
    /* TODO 8.2: Add the values of the lanes with __shfl_down_sync, halving the distance each time: 16, 8, 4, 2, 1 */
    return v;
}

__global__ void warp_sums(const float *in, float *sums, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    float v = i < n ? in[i] : 0.0f;
    v = warp_sum(v);
    if (threadIdx.x % 32 == 0) sums[i / 32] = v;
}

// how many elements are above the threshold: each warp counts with one vote, and lane 0 adds the count
__global__ void count_above(const float *in, int n, float threshold, int *count) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    bool above = i < n && in[i] > threshold;
    /* TODO 8.3: Vote with __ballot_sync; lane 0 counts the bits of the ballot with __popc and adds them to *count */
}

// the largest value of a warp and its index: after the butterfly every lane holds the answer
__device__ void warp_argmax(float &v, int &idx) {
    /* TODO 8.4: Exchange (v, idx) with lane ^ d for d = 16, 8, 4, 2, 1 and keep the larger (the smaller index on a tie) */
}

__global__ void argmax_per_warp(const float *in, int *where, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    float v = i < n ? in[i] : -INFINITY;
    int idx = i;
    warp_argmax(v, idx);
    if (threadIdx.x % 32 == 0) where[i / 32] = idx;
}

int main() {
    int n = (int)lab_size(1 << 24, 1 << 13);                 // a multiple of 64
    std::vector<float> in(n), a(n), b(n);
    lab_fill(in.data(), n, -1, 1, 8);
    float *d_in, *d_a, *d_b, *d_sums;
    int *d_count, *d_where;
    CUDA_CHECK(cudaMalloc(&d_in, n * 4));
    CUDA_CHECK(cudaMalloc(&d_a, n * 4));
    CUDA_CHECK(cudaMalloc(&d_b, n * 4));
    CUDA_CHECK(cudaMalloc(&d_sums, n / 32 * 4));
    CUDA_CHECK(cudaMalloc(&d_count, 4));
    CUDA_CHECK(cudaMalloc(&d_where, n / 32 * 4));
    CUDA_CHECK(cudaMemcpy(d_in, in.data(), n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_b, 0, n * 4));

    // 1. divergence
    divergent<<<n / 256, 256>>>(d_in, d_a, n);
    uniform<<<n / 256, 256>>>(d_in, d_b, n);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(a.data(), d_a, n * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(b.data(), d_b, n * 4, cudaMemcpyDeviceToHost));
    lab_check("divergent and uniform kernels give the same results", lab_compare(b.data(), a.data(), n, 0, 0) == 0);
    lab_report("divergent: both paths in every warp", lab_time_ms([&] { divergent<<<n / 256, 256>>>(d_in, d_a, n); }));
    lab_report("uniform: one path per warp", lab_time_ms([&] { uniform<<<n / 256, 256>>>(d_in, d_b, n); }));

    // 2. sums of warps
    warp_sums<<<n / 256, 256>>>(d_in, d_sums, n);
    CUDA_CHECK_LAUNCH();
    std::vector<float> sums(n / 32), want(n / 32, 0.0f);
    CUDA_CHECK(cudaMemcpy(sums.data(), d_sums, n / 32 * 4, cudaMemcpyDeviceToHost));
    for (int i = 0; i < n; i++) want[i / 32] += in[i];
    lab_check("sum of every warp with shuffles", lab_compare(sums.data(), want.data(), n / 32, 1e-5f, 1e-5f) == 0);

    // 3. votes
    CUDA_CHECK(cudaMemset(d_count, 0, 4));
    count_above<<<n / 256, 256>>>(d_in, n, 0.5f, d_count);
    CUDA_CHECK_LAUNCH();
    int count = 0, wantc = 0;
    CUDA_CHECK(cudaMemcpy(&count, d_count, 4, cudaMemcpyDeviceToHost));
    for (int i = 0; i < n; i++) wantc += in[i] > 0.5f;
    std::printf("elements above 0.5: %d (CPU: %d)\n", count, wantc);
    lab_check("count with __ballot_sync and __popc", count == wantc);

    // 4. argmax of every warp
    argmax_per_warp<<<n / 256, 256>>>(d_in, d_where, n);
    CUDA_CHECK_LAUNCH();
    std::vector<int> where(n / 32);
    CUDA_CHECK(cudaMemcpy(where.data(), d_where, n / 32 * 4, cudaMemcpyDeviceToHost));
    bool ok = true;
    for (int w = 0; w < n / 32; w++) {
        int best = 32 * w;
        for (int i = 32 * w; i < 32 * w + 32; i++) if (in[i] > in[best]) best = i;
        ok = ok && where[w] == best;
    }
    lab_check("argmax of every warp with __shfl_xor_sync", ok);
    for (float *p : {d_in, d_a, d_b, d_sums}) CUDA_CHECK(cudaFree(p));
    CUDA_CHECK(cudaFree(d_count));
    CUDA_CHECK(cudaFree(d_where));
    return lab_finish();
}
