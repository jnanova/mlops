// devinfo.cu: Session 1. Which GPU is in this computer, and how fast can it compute and move data at best?
#include "lab.h"

// FP32 lanes (CUDA cores) per streaming multiprocessor, by compute capability: a table of the CUDA
// Programming Guide, since no CUDA call returns it
int fp32_lanes_per_sm(int major, int minor) {
    if (major == 7) return 64;                        // Volta (7.0) and Turing (7.5): V100, T4, RTX 20xx
    if (major == 8) return minor == 0 ? 64 : 128;     // A100 (8.0); RTX 30xx (8.6), RTX 40xx and L4 (8.9)
    if (major >= 9) return 128;                       // Hopper (9.0) and Blackwell (10.x, 12.x)
    return 0;                                         // older GPUs: not in the table
}

int main() {
    int count = 0;
    CUDA_CHECK(cudaGetDeviceCount(&count));
    cudaDeviceProp p;
    CUDA_CHECK(cudaGetDeviceProperties(&p, 0));
    int sms, clock_khz, mem_khz, bus_bits;
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&clock_khz, cudaDevAttrClockRate, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&mem_khz, cudaDevAttrMemoryClockRate, 0));
    CUDA_CHECK(cudaDeviceGetAttribute(&bus_bits, cudaDevAttrGlobalMemoryBusWidth, 0));
    int lanes = fp32_lanes_per_sm(p.major, p.minor);

    std::printf("GPUs in this computer: %d\n", count);
    std::printf("GPU 0: %s, compute capability %d.%d\n", p.name, p.major, p.minor);
    std::printf("  streaming multiprocessors (SMs)   %d, with %d FP32 lanes each\n", sms, lanes);
    std::printf("  clock                             %.0f MHz\n", clock_khz / 1e3);
    std::printf("  device memory                     %.1f GiB, bus %d bits, memory clock %.0f MHz\n",
                p.totalGlobalMem / 1073741824.0, bus_bits, mem_khz / 1e3);
    std::printf("  shared memory per SM, per block   %zu KiB, %zu KiB\n", p.sharedMemPerMultiprocessor / 1024,
                p.sharedMemPerBlock / 1024);
    std::printf("  registers per SM                  %d\n", p.regsPerMultiprocessor);
    std::printf("  threads per SM, per block         %d, %d\n", p.maxThreadsPerMultiProcessor, p.maxThreadsPerBlock);
    std::printf("  L2 cache                          %d MB\n", p.l2CacheSize >> 20);

    double peak_gflops = 0, peak_gbs = 0, balance = 0;
    /* TODO 1.1: The peak FP32 rate in GFLOP/s: every lane of every SM does one fused multiply-add (2 FLOPs) per clock */
    /* TODO 1.2: The peak memory bandwidth in GB/s: two transfers per memory clock, each of bus_bits / 8 bytes */
    /* TODO 1.3: The machine balance: how many FLOPs the GPU can do in the time it moves one byte */
    std::printf("peak FP32 rate     %8.0f GFLOP/s\n", peak_gflops);
    std::printf("peak bandwidth     %8.0f GB/s\n", peak_gbs);
    std::printf("machine balance    %8.1f FLOP/byte\n", balance);
    if (LAB_SIM) {           // the emulator answers with the numbers of an A100: check against its data sheet
        lab_check("peak FP32 rate of an A100: 19,492 GFLOP/s", std::fabs(peak_gflops - 19491.84) < 1);
        lab_check("peak bandwidth of an A100 (40 GB): 1,555 GB/s", std::fabs(peak_gbs - 1555.2) < 1);
        lab_check("machine balance of an A100: 12.5 FLOP/byte", std::fabs(balance - 12.53) < 0.01);
    } else {
        lab_check("peak rate and bandwidth are positive", peak_gflops > 0 && peak_gbs > 0);
        lab_check("balance = rate / bandwidth", std::fabs(balance * peak_gbs - peak_gflops) < 1e-6 * peak_gflops);
    }
    return lab_finish();
}
