// regtile.cu: Session 22. A faster matrix product: each block computes a 64 x 64 tile of C, and each of its 256
// threads computes a 4 x 4 piece of that tile in registers, so that every value read from shared memory is used
// four times. Then the same product with cuBLAS.
#include <cublas_v2.h>
#include "lab.h"
#include "gemm_check.h"

#define CUBLAS_CHECK(call)                                                                                      \
    do {                                                                                                        \
        cublasStatus_t s_ = (call);                                                                             \
        if (s_ != CUBLAS_STATUS_SUCCESS) {                                                                      \
            std::fprintf(stderr, "%s:%d: cuBLAS error %d: %s\n", __FILE__, __LINE__, (int)s_, cublasGetStatusString(s_)); \
            std::exit(2);                                                                                       \
        }                                                                                                       \
    } while (0)

constexpr int BM = 64, BN = 64, BK = 8, TM = 4, TN = 4;      // 64 x 64 tile of C, 8 columns of A per step, 4 x 4 per thread

// the tiled kernel of Session 21, for comparison
__global__ void matmul_tiled(const float *A, const float *B, float *C, int M, int N, int K) {
    __shared__ float As[16][16], Bs[16][16];
    int tx = threadIdx.x % 16, ty = threadIdx.x / 16;
    int row = blockIdx.y * 16 + ty, col = blockIdx.x * 16 + tx;
    float acc = 0;
    for (int k0 = 0; k0 < K; k0 += 16) {
        As[ty][tx] = row < M && k0 + tx < K ? A[(long)row * K + k0 + tx] : 0.0f;
        Bs[ty][tx] = k0 + ty < K && col < N ? B[(long)(k0 + ty) * N + col] : 0.0f;
        __syncthreads();
        for (int k = 0; k < 16; k++) acc += As[ty][k] * Bs[k][tx];
        __syncthreads();
    }
    if (row < M && col < N) C[(long)row * N + col] = acc;
}

// 256 threads per block: thread t computes rows 4 (t / 16) to 4 (t / 16) + 3 and columns 4 (t % 16) to 4 (t % 16) + 3
// of the block's tile
__global__ void __launch_bounds__(256) matmul_regtile(const float *A, const float *B, float *C, int M, int N, int K) {
    __shared__ float As[BK][BM];                      // the tile of A, stored by column: As[k][i] = A[row0 + i][k0 + k]
    __shared__ float Bs[BK][BN];                      // the tile of B: Bs[k][j] = B[k0 + k][col0 + j]
    int row0 = blockIdx.y * BM, col0 = blockIdx.x * BN;
    int tx = threadIdx.x % 16, ty = threadIdx.x / 16;
    float acc[TM][TN] = {};
    for (int k0 = 0; k0 < K; k0 += BK) {
        /* TODO 22.1: Load both tiles (512 values each) with the 256 threads, two values each; 0 outside the matrices; barrier */
        /* TODO 22.2: For each k of the tile: four values of A and four of B into registers, then the 16 products into acc; barrier */
    }
    /* TODO 22.3: Store the 4 x 4 results of this thread, the ones inside C */
}

// cuBLAS works with column-major matrices. A row-major matrix read as column-major is its transpose, so the
// row-major C = A B is the column-major C^T = B^T A^T: ask cuBLAS for (B)(A) with the sizes swapped.
void matmul_cublas(cublasHandle_t h, const float *A, const float *B, float *C, int M, int N, int K) {
    const float one = 1, zero = 0;
    /* TODO 22.4: One call of cublasSgemm, no transposes: the column-major (N x M) = (N x K)(K x M), leading dimensions N, K and N */
}

int main() {
    cublasHandle_t h;
    CUBLAS_CHECK(cublasCreate(&h));
    int shapes[2][3] = {{100, 75, 130}, {(int)lab_size(4096, 128), (int)lab_size(4096, 128), (int)lab_size(4096, 128)}};
    for (auto &s : shapes) {
        int M = s[0], N = s[1], K = s[2];
        std::vector<float> A((long)M * K), B((long)K * N), C((long)M * N);
        lab_fill(A.data(), A.size(), -1, 1, 23);
        lab_fill(B.data(), B.size(), -1, 1, 24);
        float *dA, *dB, *dC;
        CUDA_CHECK(cudaMalloc(&dA, A.size() * 4));
        CUDA_CHECK(cudaMalloc(&dB, B.size() * 4));
        CUDA_CHECK(cudaMalloc(&dC, C.size() * 4));
        CUDA_CHECK(cudaMemcpy(dA, A.data(), A.size() * 4, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(dB, B.data(), B.size() * 4, cudaMemcpyHostToDevice));
        std::printf("M = %d, N = %d, K = %d\n", M, N, K);
        const char *names[] = {"tiled 16 x 16 (Session 21)", "64 x 64 tiles, 4 x 4 per thread", "cuBLAS"};
        for (int v = 0; v < 3; v++) {
            auto launch = [&] {
                if (v == 0) matmul_tiled<<<dim3(cdiv(N, 16), cdiv(M, 16)), 256>>>(dA, dB, dC, M, N, K);
                if (v == 1) matmul_regtile<<<dim3(cdiv(N, BN), cdiv(M, BM)), 256>>>(dA, dB, dC, M, N, K);
                if (v == 2) matmul_cublas(h, dA, dB, dC, M, N, K);
            };
            CUDA_CHECK(cudaMemset(dC, 0, C.size() * 4));
            launch();
            CUDA_CHECK_LAUNCH();
            CUDA_CHECK(cudaMemcpy(C.data(), dC, C.size() * 4, cudaMemcpyDeviceToHost));
            double err = gemm_error(A, B, C, M, N, K);
            char what[80];
            std::snprintf(what, sizeof what, "%s: largest error %.1e", names[v], err);
            lab_check(what, err < 1e-5);
            lab_report(names[v], lab_time_ms(launch), 0, 2.0 * M * N * K);
        }
        CUDA_CHECK(cudaFree(dA));
        CUDA_CHECK(cudaFree(dB));
        CUDA_CHECK(cudaFree(dC));
    }
    CUBLAS_CHECK(cublasDestroy(h));
    return lab_finish();
}
