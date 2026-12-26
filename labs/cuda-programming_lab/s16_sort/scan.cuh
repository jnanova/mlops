// scan.cuh: the exclusive scan of Session 14, ready to use: scan_exclusive(d_in, d_out, n) for n up to 2048 * 2048.
// It needs no extra memory from the caller (it keeps 16 KiB of its own).
#pragma once

__global__ void scan_block_(const int *in, int *out, int n, int *sums) {
    extern __shared__ int s[];
    int t = threadIdx.x, m = 2 * blockDim.x, base = blockIdx.x * m;
    s[2 * t] = base + 2 * t < n ? in[base + 2 * t] : 0;
    s[2 * t + 1] = base + 2 * t + 1 < n ? in[base + 2 * t + 1] : 0;
    int offset = 1;
    for (int d = m / 2; d > 0; d /= 2) {
        __syncthreads();
        if (t < d) s[offset * (2 * t + 2) - 1] += s[offset * (2 * t + 1) - 1];
        offset *= 2;
    }
    if (t == 0) {
        if (sums) sums[blockIdx.x] = s[m - 1];
        s[m - 1] = 0;
    }
    for (int d = 1; d < m; d *= 2) {
        offset /= 2;
        __syncthreads();
        if (t < d) {
            int a = offset * (2 * t + 1) - 1, b = offset * (2 * t + 2) - 1;
            int left = s[a];
            s[a] = s[b];
            s[b] += left;
        }
    }
    __syncthreads();
    if (base + 2 * t < n) out[base + 2 * t] = s[2 * t];
    if (base + 2 * t + 1 < n) out[base + 2 * t + 1] = s[2 * t + 1];
}

__global__ void scan_add_(int *out, int n, const int *offsets) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) out[i] += offsets[i / (2 * blockDim.x)];
}

inline void scan_exclusive(const int *d_in, int *d_out, int n, cudaStream_t stream = 0) {
    static int *sums = nullptr;                    // 2 x 2048 ints, allocated on the first call
    if (!sums) CUDA_CHECK(cudaMalloc(&sums, 2 * 2048 * sizeof(int)));
    const int T = 1024, M = 2 * T;
    int blocks = cdiv(n, M);
    scan_block_<<<blocks, T, M * sizeof(int), stream>>>(d_in, d_out, n, sums);
    if (blocks > 1) {
        scan_block_<<<1, T, M * sizeof(int), stream>>>(sums, sums + 2048, blocks, nullptr);
        scan_add_<<<cdiv(n, T), T, 0, stream>>>(d_out, n, sums + 2048);
    }
}
