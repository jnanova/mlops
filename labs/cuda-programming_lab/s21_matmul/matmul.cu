// matmul.cu: Session 21. C = A B for row-major float matrices (A is M x K, B is K x N), first with one thread per
// entry of C reading global memory, then with tiles of A and B in shared memory. Any M, N and K work.
#include "lab.h"
#include "gemm_check.h"

constexpr int T = 16;                                 // tiles of T x T, blocks of T x T threads

__global__ void matmul_naive(const float *A, const float *B, float *C, int M, int N, int K) {
    /* TODO 21.1: Thread (row, col) of the grid computes C[row][col], the dot product of row `row` of A and column `col` of B */
}

__global__ void matmul_tiled(const float *A, const float *B, float *C, int M, int N, int K) {
    __shared__ float As[T][T], Bs[T][T];
    int tx = threadIdx.x, ty = threadIdx.y;
    int row = blockIdx.y * T + ty, col = blockIdx.x * T + tx;
    float acc = 0;
    for (int k0 = 0; k0 < K; k0 += T) {
        /* TODO 21.2: Load one element of each tile: As[ty][tx] = A[row][k0 + tx] and Bs[ty][tx] = B[k0 + ty][col], 0 outside the matrices */
        /* TODO 21.3: Wait for the whole tile; add the T products of the tile to acc; wait again before the next tile overwrites it */
    }
    if (row < M && col < N) C[(long)row * N + col] = acc;
}

int main() {
    // two shapes: one with sides that are not multiples of 16, and a large square one
    int shapes[2][3] = {{100, 75, 130}, {(int)lab_size(2048, 128), (int)lab_size(2048, 128), (int)lab_size(2048, 128)}};
    for (auto &s : shapes) {
        int M = s[0], N = s[1], K = s[2];
        std::vector<float> A((long)M * K), B((long)K * N), C((long)M * N);
        lab_fill(A.data(), A.size(), -1, 1, 21);
        lab_fill(B.data(), B.size(), -1, 1, 22);
        float *dA, *dB, *dC;
        CUDA_CHECK(cudaMalloc(&dA, A.size() * 4));
        CUDA_CHECK(cudaMalloc(&dB, B.size() * 4));
        CUDA_CHECK(cudaMalloc(&dC, C.size() * 4));
        CUDA_CHECK(cudaMemcpy(dA, A.data(), A.size() * 4, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(dB, B.data(), B.size() * 4, cudaMemcpyHostToDevice));
        dim3 block(T, T), grid(cdiv(N, T), cdiv(M, T));
        std::printf("M = %d, N = %d, K = %d\n", M, N, K);
        for (int v = 0; v < 2; v++) {
            auto launch = [&] {
                if (v == 0) matmul_naive<<<grid, block>>>(dA, dB, dC, M, N, K);
                else matmul_tiled<<<grid, block>>>(dA, dB, dC, M, N, K);
            };
            CUDA_CHECK(cudaMemset(dC, 0, C.size() * 4));
            launch();
            CUDA_CHECK_LAUNCH();
            CUDA_CHECK(cudaMemcpy(C.data(), dC, C.size() * 4, cudaMemcpyDeviceToHost));
            double err = gemm_error(A, B, C, M, N, K);
            char what[80];
            std::snprintf(what, sizeof what, "%s: largest error %.1e", v ? "tiled" : "naive", err);
            lab_check(what, err < 1e-5);
            lab_report(v ? "tiled, shared memory" : "naive, global memory", lab_time_ms(launch), 0, 2.0 * M * N * K);
        }
        CUDA_CHECK(cudaFree(dA));
        CUDA_CHECK(cudaFree(dB));
        CUDA_CHECK(cudaFree(dC));
    }
    return lab_finish();
}
