// conv.cu: Session 27. The convolution layer of a CNN, four ways: a direct kernel, im2col followed by one matrix
// product with cuBLAS for each image, and cuDNN. Tensors are NCHW (image, channel, row, column), as in PyTorch:
//     x: N x C x H x W,   w: K x C x R x S (K filters),   y: N x K x P x Q,   stride 1, padding pad
//     y[n][k][p][q] = sum over c, r, s of x[n][c][p + r - pad][q + s - pad] w[k][c][r][s]   (0 outside x)
// (a CNN's "convolution" does not flip the filter: it is a cross-correlation)
#include "cublas_check.h"
#ifndef NO_CUDNN
#include <cudnn.h>
#define CUDNN_CHECK(call)                                                                                       \
    do {                                                                                                        \
        cudnnStatus_t s_ = (call);                                                                              \
        if (s_ != CUDNN_STATUS_SUCCESS) {                                                                       \
            std::fprintf(stderr, "%s:%d: cuDNN error %d: %s\n", __FILE__, __LINE__, (int)s_, cudnnGetErrorString(s_)); \
            std::exit(2);                                                                                       \
        }                                                                                                       \
    } while (0)
#endif

struct Shape { int N, C, H, W, K, R, S, pad, P, Q; };

// 1. one thread per output value
__global__ void conv_direct(const float *x, const float *w, float *y, Shape s) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i >= (long)s.N * s.K * s.P * s.Q) return;
    int q = i % s.Q, p = (i / s.Q) % s.P, k = (i / ((long)s.Q * s.P)) % s.K, n = i / ((long)s.Q * s.P * s.K);
    /* TODO 27.1: The sum over c, r and s of x (0 outside the image) times w, for output (n, k, p, q) */
}

// 2. im2col for one image: a (C R S) x (P Q) matrix whose column (p, q) holds the C R S inputs that output (p, q) needs
__global__ void im2col(const float *x, float *col, Shape s) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;   // one thread per entry of col
    long pq = (long)s.P * s.Q;
    if (i >= (long)s.C * s.R * s.S * pq) return;
    int q = i % s.Q, p = (i / s.Q) % s.P;
    long row = i / pq;                                       // row = (c R + r) S + t
    int t = row % s.S, r = (row / s.S) % s.R, c = row / ((long)s.S * s.R);
    /* TODO 27.2: col[row][p Q + q] = x[c][p + r - pad][q + t - pad], or 0 outside the image (col is row-major) */
}

// then y[n] (K x P Q) = w (K x C R S) col (C R S x P Q), one product per image
void conv_im2col(cublasHandle_t h, const float *x, const float *w, float *y, float *col, Shape s) {
    const float one = 1, zero = 0;
    long crs = (long)s.C * s.R * s.S, pq = (long)s.P * s.Q;
    for (int n = 0; n < s.N; n++) {
        im2col<<<cdiv(crs * pq, 256), 256>>>(x + (long)n * s.C * s.H * s.W, col, s);
        /* TODO 27.3: The product for image n with cublasSgemm (row-major trick: the column-major y^T = col^T w^T) */
    }
}

int main() {
    Shape s;
    s.N = (int)lab_size(32, 2);
    s.C = (int)lab_size(64, 3);
    s.H = s.W = (int)lab_size(56, 12);
    s.K = (int)lab_size(128, 8);
    s.R = s.S = 3;
    s.pad = 1;
    s.P = s.H + 2 * s.pad - s.R + 1;
    s.Q = s.W + 2 * s.pad - s.S + 1;
    long nx = (long)s.N * s.C * s.H * s.W, nw = (long)s.K * s.C * s.R * s.S, ny = (long)s.N * s.K * s.P * s.Q;
    long ncol = (long)s.C * s.R * s.S * s.P * s.Q;
    std::printf("x %d x %d x %d x %d, w %d x %d x %d x %d, y %d x %d x %d x %d\n", s.N, s.C, s.H, s.W, s.K, s.C, s.R, s.S,
                s.N, s.K, s.P, s.Q);
    std::vector<float> x(nx), w(nw), y(ny), want(ny);
    lab_fill(x.data(), nx, -1, 1, 41);
    lab_fill(w.data(), nw, -0.1f, 0.1f, 42);
    // the CPU answer, on a sample of the outputs, in double
    auto exact = [&](long i) {
        int q = i % s.Q, p = (i / s.Q) % s.P, k = (i / ((long)s.Q * s.P)) % s.K, n = i / ((long)s.Q * s.P * s.K);
        double acc = 0;
        for (int c = 0; c < s.C; c++)
            for (int r = 0; r < s.R; r++)
                for (int t = 0; t < s.S; t++) {
                    int h = p + r - s.pad, wc = q + t - s.pad;
                    if (h >= 0 && h < s.H && wc >= 0 && wc < s.W)
                        acc += (double)x[(((long)n * s.C + c) * s.H + h) * s.W + wc] * w[(((long)k * s.C + c) * s.R + r) * s.S + t];
                }
        return acc;
    };
    auto check = [&](const char *what) {
        bool ok = true;
        for (long i = 0; i < ny; i += std::max(1L, ny / 20000)) ok = ok && std::fabs(y[i] - exact(i)) < 1e-4;
        lab_check(what, ok);
    };
    float *d_x, *d_w, *d_y, *d_col;
    CUDA_CHECK(cudaMalloc(&d_x, nx * 4));
    CUDA_CHECK(cudaMalloc(&d_w, nw * 4));
    CUDA_CHECK(cudaMalloc(&d_y, ny * 4));
    CUDA_CHECK(cudaMalloc(&d_col, ncol * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), nx * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_w, w.data(), nw * 4, cudaMemcpyHostToDevice));
    double flops = 2.0 * ny * s.C * s.R * s.S;

    CUDA_CHECK(cudaMemset(d_y, 0, ny * 4));
    conv_direct<<<cdiv(ny, 256), 256>>>(d_x, d_w, d_y, s);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, ny * 4, cudaMemcpyDeviceToHost));
    check("direct convolution");
    lab_report("direct", lab_time_ms([&] { conv_direct<<<cdiv(ny, 256), 256>>>(d_x, d_w, d_y, s); }), 0, flops);

    cublasHandle_t h;
    CUBLAS_CHECK(cublasCreate(&h));
    CUDA_CHECK(cudaMemset(d_y, 0, ny * 4));
    conv_im2col(h, d_x, d_w, d_y, d_col, s);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, ny * 4, cudaMemcpyDeviceToHost));
    check("im2col and cuBLAS");
    lab_report("im2col + cuBLAS", lab_time_ms([&] { conv_im2col(h, d_x, d_w, d_y, d_col, s); }), 0, flops);
    std::printf("  im2col makes a matrix %.1f times the size of the image\n", (double)ncol / ((long)s.C * s.H * s.W));
    CUBLAS_CHECK(cublasDestroy(h));

#ifndef NO_CUDNN
    // 3. cuDNN: describe the tensors, the filter and the convolution, choose an algorithm, run it
    cudnnHandle_t dnn;
    cudnnTensorDescriptor_t xd, yd;
    cudnnFilterDescriptor_t wd;
    cudnnConvolutionDescriptor_t cd;
    CUDNN_CHECK(cudnnCreate(&dnn));
    CUDNN_CHECK(cudnnCreateTensorDescriptor(&xd));
    CUDNN_CHECK(cudnnCreateTensorDescriptor(&yd));
    CUDNN_CHECK(cudnnCreateFilterDescriptor(&wd));
    CUDNN_CHECK(cudnnCreateConvolutionDescriptor(&cd));
    /* TODO 27.4: Set the descriptors of x and w (NCHW, float), and of the convolution (pad, stride 1, dilation 1, cross-correlation, float) */
    // float arithmetic only: on Ampere and newer GPUs cuDNN would otherwise be free to use TF32 tensor cores for
    // float data, with about three significant digits (Session 23), and the check below would fail
    CUDNN_CHECK(cudnnSetConvolutionMathType(cd, CUDNN_FMA_MATH));
    int on, oc, oh, ow;
    CUDNN_CHECK(cudnnGetConvolution2dForwardOutputDim(cd, xd, wd, &on, &oc, &oh, &ow));
    lab_check("cuDNN's output shape is N x K x P x Q", on == s.N && oc == s.K && oh == s.P && ow == s.Q);
    CUDNN_CHECK(cudnnSetTensor4dDescriptor(yd, CUDNN_TENSOR_NCHW, CUDNN_DATA_FLOAT, s.N, s.K, s.P, s.Q));
    auto algo = CUDNN_CONVOLUTION_FWD_ALGO_IMPLICIT_PRECOMP_GEMM;
    size_t ws_bytes = 0;
    void *ws = nullptr;
    CUDNN_CHECK(cudnnGetConvolutionForwardWorkspaceSize(dnn, xd, wd, cd, yd, algo, &ws_bytes));
    if (ws_bytes) CUDA_CHECK(cudaMalloc(&ws, ws_bytes));
    const float one = 1, zero = 0;
    auto run = [&] { CUDNN_CHECK(cudnnConvolutionForward(dnn, &one, xd, d_x, wd, d_w, cd, algo, ws, ws_bytes, &zero, yd, d_y)); };
    CUDA_CHECK(cudaMemset(d_y, 0, ny * 4));
    run();
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, ny * 4, cudaMemcpyDeviceToHost));
    check("cuDNN");
    lab_report("cuDNN", lab_time_ms(run), 0, flops);
    if (ws) CUDA_CHECK(cudaFree(ws));
    CUDNN_CHECK(cudnnDestroyConvolutionDescriptor(cd));
    CUDNN_CHECK(cudnnDestroyFilterDescriptor(wd));
    CUDNN_CHECK(cudnnDestroyTensorDescriptor(xd));
    CUDNN_CHECK(cudnnDestroyTensorDescriptor(yd));
    CUDNN_CHECK(cudnnDestroy(dnn));
#endif
    for (float *p : {d_x, d_w, d_y, d_col}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
