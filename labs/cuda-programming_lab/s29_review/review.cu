// review.cu: Session 29, a review of the whole course (practice for the Summative Test).
// Task A: the predicted class of each row of a batch of scores, and how often each class is predicted.
// Task B: scale each row of a matrix to length 1.
#include "lab.h"

constexpr int CLASSES = 32;

// A1. pred[r] = the column of the largest score in row r (the smallest such column on a tie); one warp per row
__global__ void row_argmax(const float *z, int rows, int cols, int *pred) {
    int r = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (r >= rows) return;
    float best = -INFINITY;
    int at = 0;
    /* TODO 29.1: Each lane finds the best of its columns; then a butterfly (xor shuffles) keeps the better (value, column) pair */
    if (lane == 0) pred[r] = at;
}

// A2. counts[c] = the number of rows predicted as class c: a private histogram per block in shared memory
__global__ void class_counts(const int *pred, int rows, int *counts) {
    __shared__ int local[CLASSES];
    /* TODO 29.2: Zero the local bins; barrier; count this block's share (grid-stride) with shared atomics; barrier; add to counts */
}

// B1. norm[r] = the length (L2 norm) of row r; one warp per row
__global__ void row_norms(const float *x, int rows, int cols, float *norm) {
    int r = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (r >= rows) return;
    /* TODO 29.3: Each lane adds the squares of its columns; add over the warp; lane 0 writes the square root */
}

// B2. x[r][j] = x[r][j] / norm[r], in place; a row of zeros stays as it is
__global__ void scale_rows(float *x, int rows, int cols, const float *norm) {
    /* TODO 29.4: One thread per element (grid-stride); divide unless the norm is 0 */
}

int main() {
    int rows = (int)lab_size(100000, 2000), cols = CLASSES;
    long n = (long)rows * cols;
    std::vector<float> z(n);
    LabRng rng(29);
    for (long i = 0; i < n; i++) z[i] = (float)rng.below(50);            // whole numbers: many ties
    for (int j = 0; j < cols; j++) z[(long)7 * cols + j] = 0.0f;          // a row of zeros
    std::vector<int> want_pred(rows), want_counts(CLASSES, 0);
    for (int r = 0; r < rows; r++) {
        int at = 0;
        for (int j = 1; j < cols; j++)
            if (z[(long)r * cols + j] > z[(long)r * cols + at]) at = j;
        want_pred[r] = at;
        want_counts[at]++;
    }
    float *d_z, *d_norm;
    int *d_pred, *d_counts;
    CUDA_CHECK(cudaMalloc(&d_z, n * 4));
    CUDA_CHECK(cudaMalloc(&d_norm, rows * 4));
    CUDA_CHECK(cudaMalloc(&d_pred, rows * 4));
    CUDA_CHECK(cudaMalloc(&d_counts, CLASSES * 4));
    CUDA_CHECK(cudaMemcpy(d_z, z.data(), n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_pred, 0, rows * 4));
    CUDA_CHECK(cudaMemset(d_counts, 0, CLASSES * 4));
    int warp_blocks = cdiv((long)rows * 32, 256);
    row_argmax<<<warp_blocks, 256>>>(d_z, rows, cols, d_pred);
    class_counts<<<64, 256>>>(d_pred, rows, d_counts);
    CUDA_CHECK_LAUNCH();
    std::vector<int> pred(rows), counts(CLASSES);
    CUDA_CHECK(cudaMemcpy(pred.data(), d_pred, rows * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(counts.data(), d_counts, CLASSES * 4, cudaMemcpyDeviceToHost));
    lab_check("A1: the predicted class of every row (first on a tie)", pred == want_pred);
    lab_check("A2: how often each class is predicted", counts == want_counts);

    std::vector<float> x(n), want_x(n);
    lab_fill(x.data(), n, -2, 2, 30);
    for (int j = 0; j < cols; j++) x[(long)3 * cols + j] = 0.0f;
    for (int r = 0; r < rows; r++) {
        double s = 0;
        for (int j = 0; j < cols; j++) s += (double)x[(long)r * cols + j] * x[(long)r * cols + j];
        for (int j = 0; j < cols; j++) want_x[(long)r * cols + j] = s > 0 ? (float)(x[(long)r * cols + j] / std::sqrt(s)) : 0.0f;
    }
    CUDA_CHECK(cudaMemcpy(d_z, x.data(), n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_norm, 0, rows * 4));
    row_norms<<<warp_blocks, 256>>>(d_z, rows, cols, d_norm);
    scale_rows<<<cdiv(n, 256), 256>>>(d_z, rows, cols, d_norm);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(x.data(), d_z, n * 4, cudaMemcpyDeviceToHost));
    lab_check("B: every row has length 1 (and the zero row stays 0)", lab_compare(x.data(), want_x.data(), n, 1e-5f, 1e-6f) == 0);
    for (void *p : {(void *)d_z, (void *)d_norm, (void *)d_pred, (void *)d_counts}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
