// lab.h: the small library shared by the programs of the CUDA Programming lab files.
//   CUDA_CHECK(call)        stop the program with the file, the line and the message of a CUDA call that failed
//   lab_size(gpu, sim)      a problem size: the first on a GPU, the second (smaller) under cudasim, the emulator
//   lab_check(what, ok)     print one line of a check, with PASS or FAIL; lab_finish() ends main
//   lab_compare(...)        compare two float arrays, with a relative and an absolute tolerance
//   GpuTimer, lab_time_ms   time GPU work with CUDA events; the median of several runs
//   lab_report(...)         print a time with its bandwidth (GB/s) and arithmetic rate (GFLOP/s)
//   LabRng                  random numbers that are the same on every computer (SplitMix64)
//   lab_write_pgm/ppm       write a grey or colour image, to look at the result of an image kernel
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <cuda_runtime.h>

// stdout line by line even into a pipe or a file, so that what a run prints keeps its order with the errors on stderr
inline const int lab_line_buffered_ = std::setvbuf(stdout, nullptr, _IOLBF, 0);
// load the code of every kernel when the program starts, not at its first launch (the default since CUDA 12.2 is lazy
// loading), so that the first launch that a program times is not slowed down by loading its code
inline const int lab_eager_loading_ = setenv("CUDA_MODULE_LOADING", "EAGER", 0);

#ifdef CUDASIM
#define LAB_SIM 1
#else
#define LAB_SIM 0
#endif

#define CUDA_CHECK(call)                                                                                    \
    do {                                                                                                    \
        cudaError_t err_ = (call);                                                                          \
        if (err_ != cudaSuccess) {                                                                          \
            std::fprintf(stderr, "%s:%d: CUDA error %s: %s\n", __FILE__, __LINE__, cudaGetErrorName(err_),  \
                         cudaGetErrorString(err_));                                                         \
            std::exit(2);                                                                                   \
        }                                                                                                   \
    } while (0)

// after a launch: the error of the launch itself, then the error of running the kernel
#define CUDA_CHECK_LAUNCH()                                                                                 \
    do {                                                                                                    \
        CUDA_CHECK(cudaGetLastError());                                                                     \
        CUDA_CHECK(cudaDeviceSynchronize());                                                                \
    } while (0)

#ifndef LAB_FULL            // make sim SIMEXTRA=-DLAB_FULL=1 runs the emulator on the GPU sizes (slowly): for testing the programs
#define LAB_FULL 0
#endif
#ifndef LAB_SMALL           // make memcheck and make racecheck build with -DLAB_SMALL=1: the small inputs on the GPU too
#define LAB_SMALL 0
#endif
inline long lab_size(long gpu, long sim) { return (LAB_SIM || LAB_SMALL) && !LAB_FULL ? sim : gpu; }
inline int cdiv(long a, long b) { return (int)((a + b - 1) / b); }       // the number of blocks of b that cover a

// ---------------------------------------------------------------------------------------------------- checks
inline int lab_failures = 0;
inline bool lab_check(const char *what, bool ok) {
    std::printf("  %-58s %s\n", what, ok ? "PASS" : "FAIL");
    if (!ok) lab_failures++;
    return ok;
}
// the number of i with |got[i] - want[i]| > atol + rtol * |want[i]|; the first three are printed
inline long lab_compare(const float *got, const float *want, long n, float rtol, float atol) {
    long bad = 0;
    for (long i = 0; i < n; i++) {
        float d = std::fabs(got[i] - want[i]);
        if (!(d <= atol + rtol * std::fabs(want[i]))) {            // also catches NaN
            if (bad < 3) std::printf("    at %ld: got %.7g, want %.7g\n", i, got[i], want[i]);
            bad++;
        }
    }
    return bad;
}
inline double lab_max_rel_error(const float *got, const float *want, long n, double floor = 1e-6) {
    double m = 0;
    for (long i = 0; i < n; i++) m = std::max(m, std::fabs((double)got[i] - want[i]) / std::max(floor, std::fabs((double)want[i])));
    return m;
}
inline int lab_finish() {
    if (lab_failures) std::printf("%d check%s FAILED\n", lab_failures, lab_failures == 1 ? "" : "s");
    else std::printf("all checks passed\n");
    return lab_failures ? 1 : 0;
}

// ---------------------------------------------------------------------------------------------------- timing
struct GpuTimer {
    cudaEvent_t a, b;
    GpuTimer() { CUDA_CHECK(cudaEventCreate(&a)); CUDA_CHECK(cudaEventCreate(&b)); }
    ~GpuTimer() { cudaEventDestroy(a); cudaEventDestroy(b); }
    void start(cudaStream_t s = 0) { CUDA_CHECK(cudaEventRecord(a, s)); }
    float stop(cudaStream_t s = 0) {                        // milliseconds since start()
        CUDA_CHECK(cudaEventRecord(b, s));
        CUDA_CHECK(cudaEventSynchronize(b));
        float ms = 0;
        CUDA_CHECK(cudaEventElapsedTime(&ms, a, b));
        return ms;
    }
};
// run f once to warm up, then reps times, each timed with events; the median time in milliseconds.
// Under cudasim, f runs once (so that its errors still show) and the time is 0: there is no GPU to time.
template <typename F> float lab_time_ms(F f, int reps = 5) {
    f();
    CUDA_CHECK(cudaDeviceSynchronize());
    if (LAB_SIM) return 0;
    std::vector<float> t;
    GpuTimer tm;
    for (int r = 0; r < reps; r++) {
        tm.start();
        f();
        t.push_back(tm.stop());
    }
    CUDA_CHECK(cudaGetLastError());
    std::sort(t.begin(), t.end());
    return t[t.size() / 2];
}
// one line of a measurement: the time, and the bandwidth and the arithmetic rate when bytes or flops are given.
// Under cudasim there is no GPU to time, and the line says so.
inline void lab_report(const char *what, float ms, double bytes = 0, double flops = 0) {
    if (LAB_SIM) { std::printf("  %-34s (not timed under cudasim)\n", what); return; }
    std::printf("  %-34s %9.3f ms", what, ms);
    if (bytes > 0) std::printf("  %8.1f GB/s", bytes / (ms * 1e-3) / 1e9);
    if (flops > 0) std::printf("  %9.1f GFLOP/s", flops / (ms * 1e-3) / 1e9);
    std::printf("\n");
}

// ---------------------------------------------------------------------------------------------------- data
struct LabRng {                                             // SplitMix64: the same numbers on every computer
    uint64_t s;
    explicit LabRng(uint64_t seed) : s(seed) {}
    uint64_t next() {
        uint64_t z = (s += 0x9e3779b97f4a7c15ull);
        z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ull;
        z = (z ^ (z >> 27)) * 0x94d049bb133111ebull;
        return z ^ (z >> 31);
    }
    float uniform() { return (float)((next() >> 40) * (1.0 / 16777216.0)); }   // in [0, 1), 24 bits
    float uniform(float lo, float hi) { return lo + (hi - lo) * uniform(); }
    int below(int n) { return (int)(next() % (uint64_t)n); }
    float normal() {                                        // Box-Muller
        float u = uniform(), v = uniform();
        return std::sqrt(-2.0f * std::log(1.0f - u)) * std::cos(6.28318530718f * v);
    }
};
inline void lab_fill(float *a, long n, float lo, float hi, uint64_t seed) {
    LabRng r(seed);
    for (long i = 0; i < n; i++) a[i] = r.uniform(lo, hi);
}

// ---------------------------------------------------------------------------------------------------- images
inline bool lab_write_pgm(const char *path, const unsigned char *g, int w, int h) {
    FILE *f = std::fopen(path, "wb");
    if (!f) return false;
    std::fprintf(f, "P5\n%d %d\n255\n", w, h);
    std::fwrite(g, 1, (size_t)w * h, f);
    return std::fclose(f) == 0;
}
inline bool lab_write_ppm(const char *path, const unsigned char *rgb, int w, int h) {
    FILE *f = std::fopen(path, "wb");
    if (!f) return false;
    std::fprintf(f, "P6\n%d %d\n255\n", w, h);
    std::fwrite(rgb, 1, (size_t)w * h * 3, f);
    return std::fclose(f) == 0;
}
// a colour test picture of w x h pixels (3 bytes each, RGB): smooth gradients, rings and a few sharp edges
inline std::vector<unsigned char> lab_test_picture(int w, int h) {
    std::vector<unsigned char> p((size_t)w * h * 3);
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            float u = (float)x / w, v = (float)y / h;
            float r = std::sqrt((u - 0.5f) * (u - 0.5f) + (v - 0.5f) * (v - 0.5f));
            unsigned char *q = &p[((size_t)y * w + x) * 3];
            q[0] = (unsigned char)(255 * u);
            q[1] = (unsigned char)(127.5f + 127.5f * std::cos(40 * r));
            q[2] = (unsigned char)((((x / 32) + (y / 32)) % 2) ? 200 : 40);
        }
    return p;
}
