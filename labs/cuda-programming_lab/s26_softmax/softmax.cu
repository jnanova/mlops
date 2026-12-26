// softmax.cu: Session 26. The row-wise kernels of a neural network's output and normalisation layers:
// softmax (one block per row, then one warp per row with the online method), softmax with the cross-entropy loss
// and its gradient in one kernel, and layer normalisation.
#include "lab.h"

__device__ float warp_max(float v) {
    for (int d = 16; d > 0; d /= 2) v = fmaxf(v, __shfl_xor_sync(0xffffffffu, v, d));
    return v;
}
__device__ float warp_sum(float v) {
    for (int d = 16; d > 0; d /= 2) v += __shfl_xor_sync(0xffffffffu, v, d);
    return v;                                          // with xor, every lane ends with the total
}
// the maximum and the sum over a block (of at most 1024 threads); every thread gets the answer
__device__ float block_max(float v) {
    __shared__ float w[32];
    v = warp_max(v);
    if (threadIdx.x % 32 == 0) w[threadIdx.x / 32] = v;
    __syncthreads();
    v = threadIdx.x % 32 < blockDim.x / 32 ? w[threadIdx.x % 32] : -INFINITY;     // every warp reads the warp results
    v = warp_max(v);
    __syncthreads();                                   // w may be used again by the next call
    return v;
}
__device__ float block_sum(float v) {
    __shared__ float w[32];
    v = warp_sum(v);
    if (threadIdx.x % 32 == 0) w[threadIdx.x / 32] = v;
    __syncthreads();
    v = threadIdx.x % 32 < blockDim.x / 32 ? w[threadIdx.x % 32] : 0.0f;
    v = warp_sum(v);
    __syncthreads();
    return v;
}

// 1. one block per row: y = exp(x - max) / sum of exp(x - max), in three passes over the row
__global__ void softmax_block(const float *x, float *y, int cols) {
    const float *xr = x + (long)blockIdx.x * cols;
    float *yr = y + (long)blockIdx.x * cols;
    /* TODO 26.1: Pass 1: the row's maximum (block_max); pass 2: the sum of exp(x - max) (block_sum); pass 3: write y */
}

// the online softmax: a running maximum m and a running sum s of exp(x - m). When a larger value comes, the sum
// so far is rescaled by exp(old m - new m). Two (m, s) pairs merge the same way.
__device__ void online_merge(float &m, float &s, float m2, float s2) {
    float mn = fmaxf(m, m2);
    if (mn == -INFINITY) return;                       // both empty
    s = s * expf(m - mn) + s2 * expf(m2 - mn);
    m = mn;
}
// the (m, s) of a row, with one warp: every lane gets the answer
__device__ void row_stats_warp(const float *xr, int cols, float &m, float &s) {
    int lane = threadIdx.x % 32;
    m = -INFINITY;
    s = 0;
    /* TODO 26.2: Each lane goes once through its elements (j = lane, lane + 32, ...) with online_merge(m, s, x, 1); then merge the lanes with shuffles */
}

// 2. one warp per row: the statistics in one pass, then the output
__global__ void softmax_warp(const float *x, float *y, int rows, int cols) {
    int row = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (row >= rows) return;
    const float *xr = x + (long)row * cols;
    float m, s;
    row_stats_warp(xr, cols, m, s);
    for (int j = lane; j < cols; j += 32) y[(long)row * cols + j] = expf(xr[j] - m) / s;
}

// 3. softmax and cross-entropy together, for a batch of `rows` with the right classes in labels:
// loss = the mean over the rows of (log s + m - x[label]); grad = (softmax - one-hot of the label) / rows
__global__ void softmax_xent(const float *x, const int *labels, float *grad, float *loss, int rows, int cols) {
    int row = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (row >= rows) return;
    const float *xr = x + (long)row * cols;
    float m, s;
    row_stats_warp(xr, cols, m, s);
    int label = labels[row];
    /* TODO 26.3: Write the gradient of each element of the row; lane 0 adds this row's loss / rows to *loss */
}

// 4. layer normalisation of each row: (x - mean) / sqrt(variance + eps), then times gamma plus beta; one warp per row
__global__ void layer_norm(const float *x, const float *gamma, const float *beta, float *y, int rows, int cols, float eps) {
    int row = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (row >= rows) return;
    const float *xr = x + (long)row * cols;
    /* TODO 26.4: The mean (warp_sum), then the variance as the mean of (x - mean)^2 (warp_sum again), then write y */
}

int main() {
    int rows = (int)lab_size(4096, 64), cols = (int)lab_size(1000, 200);
    long n = (long)rows * cols;
    std::vector<float> x(n), y(n), gamma(cols), beta(cols);
    std::vector<int> labels(rows);
    LabRng rng(26);
    for (long i = 0; i < n; i++) x[i] = 4 * rng.normal();
    for (int r = 0; r < 4; r++) x[(long)r * cols] = 100.0f + r;    // large logits: exp(x) alone overflows (above 88.7)
    for (int &l : labels) l = rng.below(cols);
    lab_fill(gamma.data(), cols, 0.5f, 1.5f, 27);
    lab_fill(beta.data(), cols, -0.5f, 0.5f, 28);
    // the answers on the CPU, in double
    std::vector<float> want_sm(n), want_grad(n), want_ln(n);
    double want_loss = 0;
    for (int r = 0; r < rows; r++) {
        const float *xr = &x[(long)r * cols];
        double m = *std::max_element(xr, xr + cols), s = 0, mean = 0, var = 0;
        for (int j = 0; j < cols; j++) s += std::exp(xr[j] - m);
        for (int j = 0; j < cols; j++) {
            double p = std::exp(xr[j] - m) / s;
            want_sm[(long)r * cols + j] = (float)p;
            want_grad[(long)r * cols + j] = (float)((p - (j == labels[r])) / rows);
        }
        want_loss += (std::log(s) + m - xr[labels[r]]) / rows;
        for (int j = 0; j < cols; j++) mean += xr[j];
        mean /= cols;
        for (int j = 0; j < cols; j++) var += (xr[j] - mean) * (xr[j] - mean);
        var /= cols;
        for (int j = 0; j < cols; j++)
            want_ln[(long)r * cols + j] = (float)((xr[j] - mean) / std::sqrt(var + 1e-5) * gamma[j] + beta[j]);
    }
    float *d_x, *d_y, *d_g, *d_b, *d_loss;
    int *d_lab;
    CUDA_CHECK(cudaMalloc(&d_x, n * 4));
    CUDA_CHECK(cudaMalloc(&d_y, n * 4));
    CUDA_CHECK(cudaMalloc(&d_g, cols * 4));
    CUDA_CHECK(cudaMalloc(&d_b, cols * 4));
    CUDA_CHECK(cudaMalloc(&d_loss, 4));
    CUDA_CHECK(cudaMalloc(&d_lab, rows * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_g, gamma.data(), cols * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_b, beta.data(), cols * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_lab, labels.data(), rows * 4, cudaMemcpyHostToDevice));
    int warp_blocks = cdiv((long)rows * 32, 256);

    auto get = [&] { CUDA_CHECK_LAUNCH(); CUDA_CHECK(cudaMemcpy(y.data(), d_y, n * 4, cudaMemcpyDeviceToHost)); };
    CUDA_CHECK(cudaMemset(d_y, 0, n * 4));
    softmax_block<<<rows, 256>>>(d_x, d_y, cols);
    get();
    lab_check("softmax, a block per row", lab_compare(y.data(), want_sm.data(), n, 1e-5f, 1e-7f) == 0);
    lab_report("softmax, a block per row", lab_time_ms([&] { softmax_block<<<rows, 256>>>(d_x, d_y, cols); }), 8.0 * n);
    CUDA_CHECK(cudaMemset(d_y, 0, n * 4));
    softmax_warp<<<warp_blocks, 256>>>(d_x, d_y, rows, cols);
    get();
    lab_check("softmax, a warp per row, online", lab_compare(y.data(), want_sm.data(), n, 1e-5f, 1e-7f) == 0);
    lab_report("softmax, a warp per row", lab_time_ms([&] { softmax_warp<<<warp_blocks, 256>>>(d_x, d_y, rows, cols); }), 8.0 * n);
    CUDA_CHECK(cudaMemset(d_y, 0, n * 4));
    CUDA_CHECK(cudaMemset(d_loss, 0, 4));
    softmax_xent<<<warp_blocks, 256>>>(d_x, d_lab, d_y, d_loss, rows, cols);
    get();
    float loss;
    CUDA_CHECK(cudaMemcpy(&loss, d_loss, 4, cudaMemcpyDeviceToHost));
    std::printf("cross-entropy loss: %.6f (CPU %.6f)\n", loss, want_loss);
    lab_check("cross-entropy loss", std::fabs(loss - want_loss) < 1e-4 * std::fabs(want_loss));
    lab_check("gradient of the loss", lab_compare(y.data(), want_grad.data(), n, 1e-5f, 1e-9f) == 0);
    CUDA_CHECK(cudaMemset(d_y, 0, n * 4));
    layer_norm<<<warp_blocks, 256>>>(d_x, d_g, d_b, d_y, rows, cols, 1e-5f);
    get();
    lab_check("layer normalisation", lab_compare(y.data(), want_ln.data(), n, 1e-4f, 1e-5f) == 0);
    for (void *p : {(void *)d_x, (void *)d_y, (void *)d_g, (void *)d_b, (void *)d_loss, (void *)d_lab}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
