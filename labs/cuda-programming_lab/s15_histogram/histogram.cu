// histogram.cu: Session 15. A histogram of the 256 byte values in a block of data, three ways.
// Many threads add to the same few bins, so the question is how much they wait for each other.
#include "lab.h"

constexpr int BINS = 256;

// 1. every byte adds 1 to its bin in global memory
__global__ void hist_global(const unsigned char *data, long n, unsigned *hist) {
    /* TODO 15.1: Grid-stride over the bytes; atomicAdd(&hist[data[i]], 1u) for each */
}

// 2. privatisation: each block counts into its own copy of the bins in shared memory, then adds its copy
// to the global bins once (256 atomics per block, not one per byte)
__global__ void hist_shared(const unsigned char *data, long n, unsigned *hist) {
    __shared__ unsigned local[BINS];
    /* TODO 15.2: Zero the 256 local bins; barrier; count with shared atomics (grid-stride); barrier; add the local bins to hist */
}

// 3. as 2, but each thread reads four bytes at once as one 32-bit word (n4 words), which needs a quarter of
// the load instructions; the n % 4 bytes left at the end are counted by block 0
__global__ void hist_words(const unsigned *words, long n4, const unsigned char *data, long n, unsigned *hist) {
    __shared__ unsigned local[BINS];
    for (int b = threadIdx.x; b < BINS; b += blockDim.x) local[b] = 0;
    __syncthreads();
    /* TODO 15.3: Grid-stride over the words; count the four bytes w & 0xff, (w >> 8) & 0xff, (w >> 16) & 0xff and w >> 24 */
    if (blockIdx.x == 0)
        for (long i = 4 * n4 + threadIdx.x; i < n; i += blockDim.x) atomicAdd(&local[data[i]], 1u);
    __syncthreads();
    for (int b = threadIdx.x; b < BINS; b += blockDim.x)
        if (local[b] > 0) atomicAdd(&hist[b], local[b]);
}

int main() {
    long n = lab_size(1L << 28, 1000003);            // not a multiple of 4 under cudasim, to test the tail
    std::vector<unsigned char> text(n), skew(n);
    LabRng rng(15);
    const char *letters = "etaoinshrdlucmfwypvbgkjqxz";
    for (long i = 0; i < n; i++) {
        int r = rng.below(100);                      // text-like: spaces, frequent letters first
        text[i] = r < 18 ? ' ' : r < 20 ? '\n' : letters[std::min(25, (int)(std::fabs(rng.normal()) * 6))];
        skew[i] = rng.below(100) < 90 ? 0 : (unsigned char)rng.below(256);   // 90% of the bytes are 0
    }
    unsigned char *d_data;
    unsigned *d_hist;
    int sms;
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    int blocks = 8 * sms, threads = 256;
    CUDA_CHECK(cudaMalloc(&d_data, n));
    CUDA_CHECK(cudaMalloc(&d_hist, BINS * 4));
    const char *names[] = {"global atomics", "privatised in shared memory", "shared, 4 bytes per load"};
    const std::vector<unsigned char> *sets[] = {&text, &skew};
    const char *set_names[] = {"text-like", "skewed (90% zeros)"};
    for (int d = 0; d < 2; d++) {
        const std::vector<unsigned char> &x = *sets[d];
        std::vector<unsigned> want(BINS, 0), got(BINS);
        for (unsigned char c : x) want[c]++;
        CUDA_CHECK(cudaMemcpy(d_data, x.data(), n, cudaMemcpyHostToDevice));
        std::printf("%s data, %ld bytes\n", set_names[d], n);
        for (int k = 0; k < 3; k++) {
            auto launch = [&] {
                CUDA_CHECK(cudaMemsetAsync(d_hist, 0, BINS * 4));
                if (k == 0) hist_global<<<blocks, threads>>>(d_data, n, d_hist);
                if (k == 1) hist_shared<<<blocks, threads>>>(d_data, n, d_hist);
                if (k == 2) hist_words<<<blocks, threads>>>((const unsigned *)d_data, n / 4, d_data, n, d_hist);
            };
            launch();
            CUDA_CHECK_LAUNCH();
            CUDA_CHECK(cudaMemcpy(got.data(), d_hist, BINS * 4, cudaMemcpyDeviceToHost));
            char what[80];
            std::snprintf(what, sizeof what, "%s: every bin right", names[k]);
            lab_check(what, got == want);
            lab_report(names[k], lab_time_ms(launch), (double)n);
        }
    }
    CUDA_CHECK(cudaFree(d_data));
    CUDA_CHECK(cudaFree(d_hist));
    return lab_finish();
}
