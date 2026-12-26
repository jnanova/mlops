// tensor.cu: Session 23. Matrix products on tensor cores: half-precision inputs with float sums, first with the
// WMMA interface (one warp computes a 16 x 16 tile of C), then with cuBLAS, which also offers TF32 for float inputs.
// Tensor cores need compute capability 7.0 or higher. M, N and K are multiples of 16 here.
#include <cublas_v2.h>
#include <cuda_fp16.h>
#include <mma.h>
#include "lab.h"
#include "gemm_check.h"
using namespace nvcuda;

#define CUBLAS_CHECK(call)                                                                                      \
    do {                                                                                                        \
        cublasStatus_t s_ = (call);                                                                             \
        if (s_ != CUBLAS_STATUS_SUCCESS) {                                                                      \
            std::fprintf(stderr, "%s:%d: cuBLAS error %d: %s\n", __FILE__, __LINE__, (int)s_, cublasGetStatusString(s_)); \
            std::exit(2);                                                                                       \
        }                                                                                                       \
    } while (0)

__global__ void to_half(const float *x, half *y, long n) {
    /* TODO 23.1: One thread per element: y[i] = __float2half(x[i]) */
}

// blocks of 4 x 4 warps (128 x 4 threads); warp (wy, wx) of the grid computes the tile of C at rows 16 wy, columns 16 wx
__global__ void matmul_wmma(const half *A, const half *B, float *C, int M, int N, int K) {
    int wx = (blockIdx.x * blockDim.x + threadIdx.x) / 32;
    int wy = blockIdx.y * blockDim.y + threadIdx.y;
    if (16 * wy >= M || 16 * wx >= N) return;           // the whole warp leaves together
    wmma::fragment<wmma::matrix_a, 16, 16, 16, half, wmma::row_major> a;
    wmma::fragment<wmma::matrix_b, 16, 16, 16, half, wmma::row_major> b;
    wmma::fragment<wmma::accumulator, 16, 16, 16, float> acc;
    /* TODO 23.2: Zero acc; for k = 0, 16, ...: load the 16 x 16 tiles of A (rows 16 wy) and B (columns 16 wx), mma; store acc */
}

int main() {
    int dev;
    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDevice(&dev));
    CUDA_CHECK(cudaGetDeviceProperties(&p, dev));
    if (p.major < 7) {
        std::printf("this GPU (compute capability %d.%d) has no tensor cores\n", p.major, p.minor);
        return 0;
    }
    int M = (int)lab_size(4096, 128), N = M, K = M;
    long na = (long)M * K, nb = (long)K * N, nc = (long)M * N;
    std::vector<float> A(na), B(nb), C(nc), Ar(na), Br(nb);
    lab_fill(A.data(), na, -1, 1, 25);
    lab_fill(B.data(), nb, -1, 1, 26);
    float *dA, *dB, *dC;
    half *hA, *hB;
    CUDA_CHECK(cudaMalloc(&dA, na * 4));
    CUDA_CHECK(cudaMalloc(&dB, nb * 4));
    CUDA_CHECK(cudaMalloc(&dC, nc * 4));
    CUDA_CHECK(cudaMalloc(&hA, na * 2));
    CUDA_CHECK(cudaMalloc(&hB, nb * 2));
    CUDA_CHECK(cudaMemcpy(dA, A.data(), na * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dB, B.data(), nb * 4, cudaMemcpyHostToDevice));
    to_half<<<cdiv(na, 256), 256>>>(dA, hA, na);
    to_half<<<cdiv(nb, 256), 256>>>(dB, hB, nb);
    CUDA_CHECK_LAUNCH();
    std::vector<half> tmp(std::max(na, nb));
    CUDA_CHECK(cudaMemcpy(tmp.data(), hA, na * 2, cudaMemcpyDeviceToHost));
    bool conv = true;
    for (long i = 0; i < na; i++) conv = conv && __half2float(tmp[i]) == (float)(half)A[i];
    lab_check("float to half, rounded to nearest", conv);
    std::printf("M = N = K = %d\n", M);
    std::printf("  %-36s %14s\n", "", "largest error");

    cublasHandle_t h;
    CUBLAS_CHECK(cublasCreate(&h));
    const float one = 1, zero = 0;
    const char *names[] = {"cuBLAS, FP32", "WMMA kernel, FP16 in, FP32 sums", "cuBLAS GemmEx, FP16 in, FP32 sums",
                           "cuBLAS, TF32 tensor cores"};
    double err[4];
    for (int v = 0; v < 4; v++) {
        auto launch = [&] {
            if (v == 0 || v == 3) {
                CUBLAS_CHECK(cublasSetMathMode(h, v == 3 ? CUBLAS_TF32_TENSOR_OP_MATH : CUBLAS_DEFAULT_MATH));
                CUBLAS_CHECK(cublasSgemm(h, CUBLAS_OP_N, CUBLAS_OP_N, N, M, K, &one, dB, N, dA, K, &zero, dC, N));
            }
            if (v == 1) matmul_wmma<<<dim3(cdiv(N, 64), cdiv(M, 64)), dim3(128, 4)>>>(hA, hB, dC, M, N, K);
            if (v == 2) {
                CUBLAS_CHECK(cublasSetMathMode(h, CUBLAS_DEFAULT_MATH));
                /* TODO 23.3: cublasGemmEx with half inputs hB and hA (CUDA_R_16F), float output dC (CUDA_R_32F), CUBLAS_COMPUTE_32F */
            }
        };
        CUDA_CHECK(cudaMemset(dC, 0, nc * 4));
        launch();
        CUDA_CHECK_LAUNCH();
        CUDA_CHECK(cudaMemcpy(C.data(), dC, nc * 4, cudaMemcpyDeviceToHost));
        err[v] = gemm_error(A, B, C, M, N, K);
        std::printf("  %-36s %14.1e\n", names[v], err[v]);
        lab_report(names[v], lab_time_ms(launch), 0, 2.0 * M * N * K);
    }
    lab_check("FP32: error below 1e-5", err[0] < 1e-5);
    lab_check("WMMA: the error of FP16 inputs (1e-5 to 3e-3)", err[1] > 1e-5 && err[1] < 3e-3);
    lab_check("GemmEx: the error of FP16 inputs (1e-5 to 3e-3)", err[2] > 1e-5 && err[2] < 3e-3);
    lab_check("TF32 (error below 3e-3)", err[3] < 3e-3);
    CUBLAS_CHECK(cublasDestroy(h));
    for (void *q : {(void *)dA, (void *)dB, (void *)dC, (void *)hA, (void *)hB}) CUDA_CHECK(cudaFree(q));
    return lab_finish();
}
