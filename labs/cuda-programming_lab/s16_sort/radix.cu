// radix.cu: Session 16. Sort 32-bit keys, with a value for each key, by a least-significant-digit radix sort
// with one bit per pass: 32 passes of flag, scan and scatter. Each pass is stable, so the whole sort is stable.
#include "lab.h"
#include "scan.cuh"

// zeros[i] = 1 if bit `bit` of keys[i] is 0
__global__ void flag_zeros(const unsigned *keys, int *zeros, int n, int bit) {
    /* TODO 16.1: One thread per key: zeros[i] = ((keys[i] >> bit) & 1) == 0 */
}

// pos is the exclusive scan of zeros. The keys with a 0 bit keep their order and go first, to pos[i];
// the keys with a 1 bit keep their order and follow, to total_zeros + (i - pos[i]).
__global__ void scatter_by_bit(const unsigned *keys, const unsigned *vals, const int *zeros, const int *pos,
                               unsigned *keys_out, unsigned *vals_out, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    int total_zeros = pos[n - 1] + zeros[n - 1];
    /* TODO 16.2: Work out the destination of element i, then move its key and its value there */
}

// sorts (keys, vals) in place, using (keys2, vals2), zeros and pos as working space
void radix_sort(unsigned *keys, unsigned *vals, unsigned *keys2, unsigned *vals2, int *zeros, int *pos, int n) {
    int blocks = cdiv(n, 256);
    /* TODO 16.3: 32 passes, bit 0 first: flag, scan, scatter into the second buffers, then swap the buffers */
    // after an even number of passes, the sorted data is back in the caller's keys and vals
}

int main() {
    int n = (int)lab_size(1 << 22, 1 << 14);
    std::vector<unsigned> keys(n), vals(n);
    LabRng rng(16);
    for (int i = 0; i < n; i++) {
        keys[i] = (unsigned)rng.below(n / 4) * 2654435761u;   // spread over 32 bits, about 4 copies of each key
        vals[i] = i;                                          // where the key started
    }
    std::vector<std::pair<unsigned, unsigned>> want(n);
    for (int i = 0; i < n; i++) want[i] = {keys[i], vals[i]};
    std::stable_sort(want.begin(), want.end(), [](auto a, auto b) { return a.first < b.first; });

    unsigned *d_k, *d_v, *d_k2, *d_v2;
    int *d_zeros, *d_pos;
    for (void **p : {(void **)&d_k, (void **)&d_v, (void **)&d_k2, (void **)&d_v2, (void **)&d_zeros, (void **)&d_pos})
        CUDA_CHECK(cudaMalloc(p, (size_t)n * 4));
    CUDA_CHECK(cudaMemcpy(d_k, keys.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_v, vals.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    radix_sort(d_k, d_v, d_k2, d_v2, d_zeros, d_pos, n);
    CUDA_CHECK_LAUNCH();
    std::vector<unsigned> k(n), v(n);
    CUDA_CHECK(cudaMemcpy(k.data(), d_k, (size_t)n * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(v.data(), d_v, (size_t)n * 4, cudaMemcpyDeviceToHost));
    bool keys_ok = true, stable = true;
    for (int i = 0; i < n; i++) {
        keys_ok = keys_ok && k[i] == want[i].first;
        stable = stable && v[i] == want[i].second;
    }
    std::printf("sorted %d keys (about 4 copies of each) in 32 passes\n", n);
    lab_check("keys in the same order as std::sort", keys_ok);
    lab_check("equal keys keep their order (the sort is stable)", stable);

    // timing: sort a fresh copy each time
    auto sort_once = [&] {
        CUDA_CHECK(cudaMemcpyAsync(d_k, keys.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpyAsync(d_v, vals.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
        radix_sort(d_k, d_v, d_k2, d_v2, d_zeros, d_pos, n);
    };
    float ms = lab_time_ms(sort_once);
    lab_report("copy in + 32-pass radix sort", ms, 0, 0);
    if (!LAB_SIM) std::printf("  that is %.0f million keys per second\n", n / (ms * 1e3));
    for (void *p : {(void *)d_k, (void *)d_v, (void *)d_k2, (void *)d_v2, (void *)d_zeros, (void *)d_pos}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
