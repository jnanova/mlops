// gemm_check.h: checking a product C = A B of row-major float matrices (A is M x K, B is K x N) against the CPU.
// The CPU works in double on a sample of the entries of C (all of them when C is small), and the error of each entry
// is measured against the size of its sum: |c - c_exact| / sum over k of |a_ik b_kj|.
#pragma once
#include "lab.h"

inline double gemm_error(const std::vector<float> &A, const std::vector<float> &B, const std::vector<float> &C, int M,
                         int N, int K, int samples = 4096) {
    double worst = 0;
    LabRng rng(99);
    long total = (long)M * N;
    for (long s = 0; s < std::min<long>(samples, total); s++) {
        long e = total <= samples ? s : (long)(rng.next() % (uint64_t)total);
        int i = (int)(e / N), j = (int)(e % N);
        double exact = 0, size = 0;
        for (int k = 0; k < K; k++) {
            double p = (double)A[(long)i * K + k] * B[(long)k * N + j];
            exact += p;
            size += std::fabs(p);
        }
        worst = std::max(worst, std::fabs(C[e] - exact) / std::max(size, 1e-30));
    }
    return worst;
}
