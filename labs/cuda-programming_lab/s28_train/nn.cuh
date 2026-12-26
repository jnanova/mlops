// nn.cuh: the layer kernels of Sessions 25 and 26, ready to use. Row-major matrices; a batch of `batch` rows.
//   linear_forward(h, X, W, b, Y, batch, in, out, relu)    Y = X W^T + b, then ReLU if relu
//   linear_backward(h, X, W, dZ, dW, db, dX, ...)          dW = dZ^T X, db = column sums of dZ, dX = dZ W (if dX)
//   relu_grad(dY, Y, dZ, n)                                 dZ = dY where Y > 0, else 0
//   softmax_xent(z, labels, grad, loss, rows, cols)         mean cross-entropy (added to *loss) and its gradient
#pragma once
#include "cublas_check.h"

__global__ void bias_act(float *y, const float *b, int batch, int out, bool relu) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < (long)batch * out) {
        float v = y[i] + b[i % out];
        y[i] = relu ? fmaxf(v, 0.0f) : v;
    }
}
__global__ void relu_grad(const float *dY, const float *Y, float *dZ, long n) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < n) dZ[i] = Y[i] > 0.0f ? dY[i] : 0.0f;
}
__global__ void column_sums(const float *dZ, float *db, int batch, int out) {
    int j = blockIdx.x * blockDim.x + threadIdx.x;
    if (j < out) {
        float s = 0;
        for (int r = 0; r < batch; r++) s += dZ[(long)r * out + j];
        db[j] = s;
    }
}
inline void linear_forward(cublasHandle_t h, const float *X, const float *W, const float *b, float *Y, int batch, int in,
                           int out, bool relu) {
    const float one = 1, zero = 0;
    CUBLAS_CHECK(cublasSgemm(h, CUBLAS_OP_T, CUBLAS_OP_N, out, batch, in, &one, W, in, X, in, &zero, Y, out));
    bias_act<<<cdiv((long)batch * out, 256), 256>>>(Y, b, batch, out, relu);
}
inline void linear_backward(cublasHandle_t h, const float *X, const float *W, const float *dZ, float *dW, float *db,
                            float *dX, int batch, int in, int out) {
    const float one = 1, zero = 0;
    CUBLAS_CHECK(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_T, in, out, batch, &one, X, in, dZ, out, &zero, dW, in));
    column_sums<<<cdiv(out, 128), 128>>>(dZ, db, batch, out);
    if (dX) CUBLAS_CHECK(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, in, batch, out, &one, W, in, dZ, out, &zero, dX, in));
}

__device__ inline void nn_online_merge(float &m, float &s, float m2, float s2) {
    float mn = fmaxf(m, m2);
    if (mn == -INFINITY) return;
    s = s * expf(m - mn) + s2 * expf(m2 - mn);
    m = mn;
}
// one warp per row (launch with rows * 32 threads)
__global__ void softmax_xent(const float *z, const int *labels, float *grad, float *loss, int rows, int cols) {
    int row = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (row >= rows) return;
    const float *zr = z + (long)row * cols;
    float m = -INFINITY, s = 0;
    for (int j = lane; j < cols; j += 32) nn_online_merge(m, s, zr[j], 1.0f);
    for (int d = 16; d > 0; d /= 2) nn_online_merge(m, s, __shfl_xor_sync(0xffffffffu, m, d), __shfl_xor_sync(0xffffffffu, s, d));
    int label = labels[row];
    for (int j = lane; j < cols; j += 32) grad[(long)row * cols + j] = (expf(zr[j] - m) / s - (j == label ? 1.0f : 0.0f)) / rows;
    if (lane == 0) atomicAdd(loss, (logf(s) + m - zr[label]) / rows);
}
