// cudasim: the part of cuBLAS that the lab programs use, for the emulator. Matrices are in column-major order, as
// in cuBLAS: element (i, j) of an m x n matrix A with leading dimension lda is A[i + j * lda]. The products are made
// in float, one dot product after another; with the math mode CUBLAS_TF32_TENSOR_OP_MATH (or the compute type
// CUBLAS_COMPUTE_32F_FAST_TF32) the inputs are first rounded to TF32 (10 bits of mantissa), as tensor cores do.
#pragma once
#include "cudasim.h"
#include "cuda_fp16.h"
typedef enum { CUBLAS_STATUS_SUCCESS = 0, CUBLAS_STATUS_NOT_INITIALIZED = 1, CUBLAS_STATUS_ALLOC_FAILED = 3,
               CUBLAS_STATUS_INVALID_VALUE = 7, CUBLAS_STATUS_NOT_SUPPORTED = 15 } cublasStatus_t;
typedef enum { CUBLAS_OP_N = 0, CUBLAS_OP_T = 1, CUBLAS_OP_C = 2 } cublasOperation_t;
typedef enum { CUBLAS_DEFAULT_MATH = 0, CUBLAS_TENSOR_OP_MATH = 1, CUBLAS_PEDANTIC_MATH = 2,
               CUBLAS_TF32_TENSOR_OP_MATH = 3 } cublasMath_t;
typedef enum { CUDA_R_32F = 0, CUDA_R_16F = 2, CUDA_R_16BF = 14 } cudaDataType;
typedef cudaDataType cudaDataType_t;
typedef enum { CUBLAS_COMPUTE_16F = 64, CUBLAS_COMPUTE_32F = 68, CUBLAS_COMPUTE_32F_FAST_16F = 74,
               CUBLAS_COMPUTE_32F_FAST_16BF = 75, CUBLAS_COMPUTE_32F_FAST_TF32 = 77 } cublasComputeType_t;
typedef enum { CUBLAS_GEMM_DEFAULT = -1, CUBLAS_GEMM_DEFAULT_TENSOR_OP = 99 } cublasGemmAlgo_t;
struct cublasContext { cublasMath_t math; cudaStream_t stream; };
typedef cublasContext *cublasHandle_t;
inline cublasStatus_t cublasCreate(cublasHandle_t *h) { *h = new cublasContext{CUBLAS_DEFAULT_MATH, nullptr}; return CUBLAS_STATUS_SUCCESS; }
inline cublasStatus_t cublasDestroy(cublasHandle_t h) { delete h; return CUBLAS_STATUS_SUCCESS; }
inline cublasStatus_t cublasSetStream(cublasHandle_t h, cudaStream_t s) { h->stream = s; return CUBLAS_STATUS_SUCCESS; }
inline cublasStatus_t cublasSetMathMode(cublasHandle_t h, cublasMath_t m) { h->math = m; return CUBLAS_STATUS_SUCCESS; }
inline const char *cublasGetStatusString(cublasStatus_t s) {
    switch (s) {
    case CUBLAS_STATUS_SUCCESS: return "the operation completed successfully";
    case CUBLAS_STATUS_NOT_INITIALIZED: return "the library was not initialized";
    case CUBLAS_STATUS_INVALID_VALUE: return "an invalid numeric value was used as an argument";
    default: return "an unsupported value or parameter was passed to the function";
    }
}
namespace cudasim {
inline float tf32(float x) {                    // round to 10 bits of mantissa, to nearest (ties away), as the GPU
    unsigned u; std::memcpy(&u, &x, 4);
    if ((u & 0x7f800000u) != 0x7f800000u) { u += 0x1000u; u &= 0xffffe000u; }
    std::memcpy(&x, &u, 4);
    return x;
}
template <typename TA, typename TC>
cublasStatus_t gemm(cublasOperation_t ta, cublasOperation_t tb, int m, int n, int k, float alpha, const TA *A, int lda,
                    const TA *B, int ldb, float beta, TC *C, int ldc, bool round_tf32) {
    if (m < 0 || n < 0 || k < 0 || lda < std::max(1, ta == CUBLAS_OP_N ? m : k) ||
        ldb < std::max(1, tb == CUBLAS_OP_N ? k : n) || ldc < std::max(1, m))
        return CUBLAS_STATUS_INVALID_VALUE;
    auto a = [&](int i, int p) { float v = (float)(ta == CUBLAS_OP_N ? A[i + (long)p * lda] : A[p + (long)i * lda]); return round_tf32 ? tf32(v) : v; };
    auto b = [&](int p, int j) { float v = (float)(tb == CUBLAS_OP_N ? B[p + (long)j * ldb] : B[j + (long)p * ldb]); return round_tf32 ? tf32(v) : v; };
    for (int j = 0; j < n; j++)
        for (int i = 0; i < m; i++) {
            float s = 0;
            for (int p = 0; p < k; p++) s += a(i, p) * b(p, j);
            TC &c = C[i + (long)j * ldc];
            c = (TC)(beta == 0.0f ? alpha * s : alpha * s + beta * (float)c);
        }
    return CUBLAS_STATUS_SUCCESS;
}
}  // namespace cudasim
inline cublasStatus_t cublasSgemm(cublasHandle_t h, cublasOperation_t ta, cublasOperation_t tb, int m, int n, int k,
                                  const float *alpha, const float *A, int lda, const float *B, int ldb,
                                  const float *beta, float *C, int ldc) {
    if (!h) return CUBLAS_STATUS_NOT_INITIALIZED;
    return cudasim::gemm(ta, tb, m, n, k, *alpha, A, lda, B, ldb, *beta, C, ldc, h->math == CUBLAS_TF32_TENSOR_OP_MATH);
}
inline cublasStatus_t cublasGemmEx(cublasHandle_t h, cublasOperation_t ta, cublasOperation_t tb, int m, int n, int k,
                                   const void *alpha, const void *A, cudaDataType Atype, int lda, const void *B,
                                   cudaDataType Btype, int ldb, const void *beta, void *C, cudaDataType Ctype, int ldc,
                                   cublasComputeType_t ct, cublasGemmAlgo_t) {
    if (!h) return CUBLAS_STATUS_NOT_INITIALIZED;
    float al = *(const float *)alpha, be = *(const float *)beta;
    bool r = ct == CUBLAS_COMPUTE_32F_FAST_TF32 || (ct == CUBLAS_COMPUTE_32F && h->math == CUBLAS_TF32_TENSOR_OP_MATH);
    if (Atype == CUDA_R_32F && Btype == CUDA_R_32F && Ctype == CUDA_R_32F)
        return cudasim::gemm(ta, tb, m, n, k, al, (const float *)A, lda, (const float *)B, ldb, be, (float *)C, ldc, r);
    if (Atype == CUDA_R_16F && Btype == CUDA_R_16F && Ctype == CUDA_R_32F)
        return cudasim::gemm(ta, tb, m, n, k, al, (const __half *)A, lda, (const __half *)B, ldb, be, (float *)C, ldc, false);
    if (Atype == CUDA_R_16F && Btype == CUDA_R_16F && Ctype == CUDA_R_16F)
        return cudasim::gemm(ta, tb, m, n, k, al, (const __half *)A, lda, (const __half *)B, ldb, be, (__half *)C, ldc, false);
    return CUBLAS_STATUS_NOT_SUPPORTED;
}
