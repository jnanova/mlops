// roofline.cu: Session 17. Kernels of rising arithmetic intensity, placed on the roofline of this GPU.
// fma_chain<K> reads one float, does K fused multiply-adds on it and writes one float: 2K FLOPs for 8 bytes.
#include <nvtx3/nvToolsExt.h>
#include "lab.h"

constexpr float A = 0.999f, B = 0.001f;              // v -> 0.999 v + 0.001 stays near 1: no overflow

template <int K> __global__ void fma_chain(const float *x, float *y, int n, float a, float b) {
    /* TODO 17.1: Grid-stride over the elements: v = x[i]; then K times v = fmaf(v, a, b); then y[i] = v */
}

// given (Session 1): FP32 lanes per SM, and the peak rate and bandwidth of GPU 0
int fp32_lanes_per_sm(int major, int minor) {
    if (major == 7) return 64;
    if (major == 8) return minor == 0 ? 64 : 128;
    return major >= 9 ? 128 : 0;
}
void peaks(double &gflops, double &gbs) {
    cudaDeviceProp p;
    int sms, clock_khz, mem_khz, bus_bits;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&clock_khz, cudaDevAttrClockRate, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&mem_khz, cudaDevAttrMemoryClockRate, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&bus_bits, cudaDevAttrGlobalMemoryBusWidth, 0));
    gflops = (double)sms * fp32_lanes_per_sm(p.major, p.minor) * 2.0 * clock_khz * 1e3 / 1e9;
    gbs = 2.0 * mem_khz * 1e3 * (bus_bits / 8.0) / 1e9;
}

int n;
float *d_x, *d_y;
std::vector<float> x;

// run fma_chain<K>, check a sample of the results against the CPU, and return the median time in ms
template <int K> float run() {
    char name[32];
    std::snprintf(name, sizeof name, "K = %d", K);
    /* TODO 17.3: Start an NVTX range named `name` for this run, so that Nsight Systems shows it on its timeline */
    float ms = lab_time_ms([&] { fma_chain<K><<<cdiv(n, 256), 256>>>(d_x, d_y, n, A, B); });
    std::vector<float> y(n);
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, (size_t)n * 4, cudaMemcpyDeviceToHost));
    bool ok = true;
    for (int i = 0; i < n; i += std::max(1, n / 4096)) {            // about 4,096 elements
        float v = x[i];
        for (int k = 0; k < K; k++) v = std::fmaf(v, A, B);
        ok = ok && y[i] == v;                                         // fmaf rounds once, on both: the same bits
    }
    char what[64];
    std::snprintf(what, sizeof what, "fma_chain<%d> gives the same bits as the CPU", K);
    lab_check(what, ok);
    /* TODO 17.4: End the NVTX range */
    return ms;
}

int main() {
    n = (int)lab_size(1 << 24, 1 << 16);
    x.resize(n);
    lab_fill(x.data(), n, 0, 2, 17);
    CUDA_CHECK(cudaMalloc(&d_x, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_y, (size_t)n * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    double peak, bw;
    peaks(peak, bw);
    std::printf("roofline of this GPU: peak %.0f GFLOP/s, bandwidth %.0f GB/s, ridge at %.1f FLOP/byte\n\n", peak, bw,
                peak / bw);
    const int Ks[] = {1, 2, 4, 8, 16, 32, 64, 128, 256};
    float ms[9] = {run<1>(), run<2>(), run<4>(), run<8>(), run<16>(), run<32>(), run<64>(), run<128>(), run<256>()};
    std::printf("\n%6s %14s %18s %16s %8s\n", "K", "FLOP/byte", "roofline GFLOP/s", "measured", "of roof");
    double bound1 = 0, bound256 = 0;
    for (int j = 0; j < 9; j++) {
        int K = Ks[j];
        double intensity = 0, bound = 0, achieved = 0;
        /* TODO 17.2: For K: the intensity (2K FLOPs per 8 bytes), the roofline bound min(peak, intensity x bw), and the GFLOP/s measured */
        if (K == 1) bound1 = bound;
        if (K == 256) bound256 = bound;
        if (LAB_SIM) std::printf("%6d %14.2f %18.0f %16s %8s\n", K, intensity, bound, "-", "-");
        else std::printf("%6d %14.2f %18.0f %16.0f %7.0f%%\n", K, intensity, bound, achieved, 100 * achieved / bound);
    }
    lab_check("K = 1 is memory-bound: its roof is 0.25 x bandwidth", std::fabs(bound1 - 0.25 * bw) < 1e-6 * bw);
    lab_check("K = 256 is compute-bound: its roof is the peak", std::fabs(bound256 - peak) < 1e-6 * peak);
    CUDA_CHECK(cudaFree(d_x));
    CUDA_CHECK(cudaFree(d_y));
    return lab_finish();
}
