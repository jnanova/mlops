// cudasim.h: a small CPU emulator of the CUDA programming model, for checking the programs of the laboratory on a
// computer without an NVIDIA GPU. It is NOT a GPU: it runs every thread of a block as a thread of the CPU, one
// block after another, so it reproduces what a correct kernel computes (and many of the bugs of a wrong one: a
// missing __syncthreads, a race on shared memory, an index out of range caught by the sanitizer), but it says
// nothing about speed. Times measured under cudasim are times of the CPU, and the labs print them only as a check
// that the program runs.
//
// Use: python3 cusim.py prog.cu > prog_sim.cpp ; g++ -std=c++20 -O1 -pthread -I cudasim prog_sim.cpp -o prog_sim
// (the Makefile of the lab files does both: make sim P=lab03/vecadd). cusim.py rewrites the launches
// kernel<<<grid, block, shared, stream>>>(args) into cudasim::launch(...) and `extern __shared__` arrays into a
// pointer to the dynamic shared memory of the block; everything else is defined here.
//
// What is emulated: dim3, threadIdx, blockIdx, blockDim, gridDim, warpSize; __syncthreads, __syncwarp; static and
// dynamic shared memory; the warp shuffles (__shfl_sync, _up_, _down_, _xor_), __ballot_sync, __any_sync,
// __all_sync, __activemask; atomics on int, unsigned, unsigned long long, float and double; __constant__ memory and
// cudaMemcpyToSymbol; cudaMalloc, cudaMallocHost, cudaMallocManaged, cudaMemcpy(Async), cudaMemset, events and
// streams (all work is done at once, in order), CUDA graphs made by stream capture, cudaGetDeviceProperties and
// cudaDeviceGetAttribute (the numbers of an A100 GPU, so that the exercises on them can be done), the occupancy
// calculator, the error functions, and a launch with more than 1,024 threads per block fails as on a GPU. Not
// emulated: textures, cooperative groups, dynamic parallelism, timings (cudaEventElapsedTime gives the time of the
// CPU). Small shims for cuBLAS (cublas_v2.h), cuDNN (cudnn.h), WMMA (mma.h) and NVTX (nvtx3/nvToolsExt.h) are in
// this folder; each does only what the lab programs use.
#pragma once
#ifndef CUDASIM
#define CUDASIM 1
#endif
#include <algorithm>
#include <atomic>
#include <barrier>
#include <chrono>
#include <cmath>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <functional>
#include <mutex>
#include <thread>
#include <vector>
#include <ucontext.h>

#define __global__
#define __device__
#define __host__
#define __forceinline__ inline
#define __noinline__
#define __constant__
#define __managed__
#define __launch_bounds__(...)
#define __restrict__ __restrict
#define __shared__ static thread_local

struct dim3 {
    unsigned x, y, z;
    constexpr dim3(unsigned x_ = 1, unsigned y_ = 1, unsigned z_ = 1) : x(x_), y(y_), z(z_) {}
};
typedef dim3 uint3;
struct float2 { float x, y; };
struct float4 { float x, y, z, w; };
struct int2 { int x, y; };
struct int4 { int x, y, z, w; };
inline float2 make_float2(float x, float y) { return {x, y}; }
inline float4 make_float4(float x, float y, float z, float w) { return {x, y, z, w}; }
inline int2 make_int2(int x, int y) { return {x, y}; }
inline int4 make_int4(int x, int y, int z, int w) { return {x, y, z, w}; }

inline thread_local dim3 threadIdx, blockIdx;
inline dim3 blockDim, gridDim;
constexpr int warpSize = 32;

// ------------------------------------------------------------------------------------------- errors
enum cudaError_t { cudaSuccess = 0, cudaErrorInvalidValue = 1, cudaErrorMemoryAllocation = 2,
                   cudaErrorInvalidConfiguration = 9, cudaErrorInvalidDevice = 101, cudaErrorLaunchFailure = 719 };
typedef cudaError_t cudaError;
inline const char *cudaGetErrorString(cudaError_t e) {
    switch (e) {
    case cudaSuccess: return "no error";
    case cudaErrorInvalidValue: return "invalid argument";
    case cudaErrorMemoryAllocation: return "out of memory";
    case cudaErrorInvalidConfiguration: return "invalid configuration argument";
    case cudaErrorInvalidDevice: return "invalid device ordinal";
    default: return "unspecified launch failure";
    }
}
inline const char *cudaGetErrorName(cudaError_t e) {
    switch (e) {
    case cudaSuccess: return "cudaSuccess";
    case cudaErrorInvalidValue: return "cudaErrorInvalidValue";
    case cudaErrorMemoryAllocation: return "cudaErrorMemoryAllocation";
    case cudaErrorInvalidConfiguration: return "cudaErrorInvalidConfiguration";
    case cudaErrorInvalidDevice: return "cudaErrorInvalidDevice";
    default: return "cudaErrorLaunchFailure";
    }
}

namespace cudasim {
inline cudaError_t last_error = cudaSuccess;
inline std::mutex atomic_mutex;

// Every thread of a block is a fiber (a ucontext with its own stack) of one CPU thread, and a block runs to its end
// before the CPU thread takes the next one; the CPU threads of a launch (one per core) take blocks in turn. A fiber
// runs until it reaches __syncthreads, a warp operation or the end of the kernel, and gives the CPU to the next one.
// The barrier of the block is passed when every fiber that has not finished waits at it; the barrier of a warp when
// every lane of the warp that has not finished waits at it. Anything else is a deadlock, reported as an error (on a
// GPU it would hang, or be undefined).
enum { RUN = 0, AT_BLOCK = 1, AT_WARP = 2, DONE = 3 };
struct Fiber {
    ucontext_t ctx;
    dim3 tid;
    int state;
};
struct Sched {
    std::vector<Fiber> f;
    std::vector<char> stacks;
    std::vector<uint64_t> slot;               // exchange slots of the lanes, 32 per warp
    ucontext_t main;
    int cur = -1;
    std::function<void()> body;
    std::vector<unsigned char> dyn;
};
inline thread_local Sched *S = nullptr;
constexpr size_t STACK = 96 * 1024;

inline void *dyn_smem() { return S->dyn.data(); }
inline int flat_tid() { return S->cur; }
inline int lane_id() { return S->cur % 32; }

inline void yield_as(int st) {
    Fiber &me = S->f[S->cur];
    me.state = st;
    swapcontext(&me.ctx, &S->main);
}
inline void trampoline() {
    S->body();
    yield_as(DONE);
}

struct cfg {
    dim3 grid, block;
    size_t shared;
    void *stream;
    cfg(dim3 g, dim3 b, size_t s = 0, void *st = nullptr) : grid(g), block(b), shared(s), stream(st) {}
};

inline bool run_block(Sched &s, int nt) {
    for (int t = 0; t < nt; t++) {
        Fiber &f = s.f[t];
        getcontext(&f.ctx);
        f.ctx.uc_stack.ss_sp = s.stacks.data() + (size_t)t * STACK;
        f.ctx.uc_stack.ss_size = STACK;
        f.ctx.uc_link = nullptr;
        makecontext(&f.ctx, (void (*)())trampoline, 0);
        f.state = RUN;
    }
    int nw = (nt + 31) / 32;
    for (;;) {
        bool any = false;
        for (int t = 0; t < nt; t++) {
            if (s.f[t].state != RUN) continue;
            any = true;
            s.cur = t;
            threadIdx = s.f[t].tid;
            swapcontext(&s.main, &s.f[t].ctx);
        }
        if (any) continue;
        // nobody can run: release a warp barrier, else the block barrier, else the block is finished or stuck
        bool released = false;
        for (int w = 0; w < nw; w++) {
            int lo = 32 * w, hi = std::min(nt, lo + 32), waiting = 0, live = 0;
            for (int t = lo; t < hi; t++) {
                if (s.f[t].state != DONE) live++;
                if (s.f[t].state == AT_WARP) waiting++;
            }
            if (waiting > 0 && waiting == live) {
                for (int t = lo; t < hi; t++) if (s.f[t].state == AT_WARP) s.f[t].state = RUN;
                released = true;
            }
        }
        if (released) continue;
        int live = 0, atb = 0;
        for (int t = 0; t < nt; t++) {
            if (s.f[t].state != DONE) live++;
            if (s.f[t].state == AT_BLOCK) atb++;
        }
        if (live == 0) return true;
        if (atb == live) {
            for (int t = 0; t < nt; t++) if (s.f[t].state == AT_BLOCK) s.f[t].state = RUN;
            continue;
        }
        return false;                          // some threads wait at __syncthreads, others at a warp operation
    }
}

// stream capture (CUDA graphs): while a stream is being captured, its launches are recorded, not run
struct Capture { bool on = false; std::vector<std::function<void()>> work; };
inline Capture *capturing(void *stream);
template <typename F, typename... A>
void launch_now(F kernel, cfg c, A... args);
template <typename F, typename... A>
void launch(F kernel, cfg c, A... args) {
    if (Capture *cap = capturing(c.stream)) {
        cap->work.push_back([=]() { launch_now(kernel, c, args...); });
        return;
    }
    launch_now(kernel, c, args...);
}
template <typename F, typename... A>
void launch_now(F kernel, cfg c, A... args) {
    long nt = (long)c.block.x * c.block.y * c.block.z;
    if (nt < 1 || nt > 1024 || c.block.x > 1024 || c.block.y > 1024 || c.block.z > 64 || c.grid.x < 1 ||
        c.grid.y < 1 || c.grid.z < 1 || c.grid.y > 65535 || c.grid.z > 65535 || c.shared > 227 * 1024) {
        last_error = cudaErrorInvalidConfiguration;
        return;
    }
    gridDim = c.grid;
    blockDim = c.block;
    long nblocks = (long)c.grid.x * c.grid.y * c.grid.z;
    int ncpu = (int)std::max(1u, std::min(8u, std::thread::hardware_concurrency()));
    if (const char *e = std::getenv("CUDASIM_THREADS")) ncpu = std::max(1, std::atoi(e));
    if (nblocks < ncpu) ncpu = (int)nblocks;
    std::atomic<long> next{0};
    std::atomic<bool> stuck{false};
    auto worker = [&]() {
        Sched s;
        s.f.resize(nt);
        s.stacks.resize((size_t)nt * STACK);
        s.slot.assign(((nt + 31) / 32) * 32, 0);
        s.dyn.assign(c.shared + 16, 0);
        for (long t = 0; t < nt; t++)
            s.f[t].tid = dim3(t % c.block.x, (t / c.block.x) % c.block.y, t / ((long)c.block.x * c.block.y));
        s.body = [&]() { kernel(args...); };
        S = &s;
        for (long b; (b = next++) < nblocks && !stuck;) {
            blockIdx = dim3(b % c.grid.x, (b / c.grid.x) % c.grid.y, b / ((long)c.grid.x * c.grid.y));
            if (!run_block(s, (int)nt)) {
                std::fprintf(stderr, "cudasim: block (%u, %u, %u) is stuck: some of its threads wait at "
                             "__syncthreads and others at a warp operation (a divergent barrier)\n",
                             blockIdx.x, blockIdx.y, blockIdx.z);
                stuck = true;
            }
        }
        S = nullptr;
    };
    if (ncpu == 1) {
        worker();
    } else {
        std::vector<std::thread> pool;
        for (int k = 0; k < ncpu; k++) pool.emplace_back(worker);
        for (auto &th : pool) th.join();
    }
    if (stuck) last_error = cudaErrorLaunchFailure;
}
}  // namespace cudasim

inline void __syncthreads() { cudasim::yield_as(cudasim::AT_BLOCK); }
inline int __syncthreads_count(int p) {
    static thread_local int cnt = 0;
    __syncthreads();
    if (cudasim::flat_tid() == 0) cnt = 0;
    __syncthreads();
    cnt += (p != 0);
    __syncthreads();
    int r = cnt;
    __syncthreads();
    return r;
}
inline int __syncthreads_or(int p) { return __syncthreads_count(p) != 0; }
inline void __syncwarp(unsigned = 0xffffffffu) { cudasim::yield_as(cudasim::AT_WARP); }
inline void __threadfence() { std::atomic_thread_fence(std::memory_order_seq_cst); }
inline void __threadfence_block() {}
inline unsigned __activemask() {
    int w = cudasim::flat_tid() / 32, nt = (int)cudasim::S->f.size();
    unsigned m = 0;
    for (int t = 32 * w; t < std::min(nt, 32 * w + 32); t++)
        if (cudasim::S->f[t].state != cudasim::DONE) m |= 1u << (t % 32);
    return m;
}

namespace cudasim {
template <typename T>
T exchange(T v, int src) {      // every live lane of the warp offers v; each gets the value of lane src
    static_assert(sizeof(T) <= 8, "a shuffle moves at most 8 bytes");
    int me = flat_tid(), base = me - me % 32;
    uint64_t u = 0;
    std::memcpy(&u, &v, sizeof(T));
    S->slot[me] = u;
    yield_as(AT_WARP);
    uint64_t r = S->slot[base + (src & 31)];
    yield_as(AT_WARP);
    T out;
    std::memcpy(&out, &r, sizeof(T));
    return out;
}
}  // namespace cudasim

template <typename T> T __shfl_sync(unsigned, T v, int src, int width = 32) {
    int l = cudasim::lane_id();
    return cudasim::exchange(v, (l / width) * width + (src % width));
}
template <typename T> T __shfl_up_sync(unsigned, T v, unsigned d, int width = 32) {
    int l = cudasim::lane_id(), base = (l / width) * width;
    return cudasim::exchange(v, (l - (int)d >= base) ? l - (int)d : l);
}
template <typename T> T __shfl_down_sync(unsigned, T v, unsigned d, int width = 32) {
    int l = cudasim::lane_id(), base = (l / width) * width;
    return cudasim::exchange(v, (l + (int)d < base + width) ? l + (int)d : l);
}
template <typename T> T __shfl_xor_sync(unsigned, T v, int m, int width = 32) {
    int l = cudasim::lane_id(), base = (l / width) * width, s = l ^ m;
    return cudasim::exchange(v, (s >= base && s < base + width) ? s : l);
}
inline unsigned __ballot_sync(unsigned mask, int p) {
    unsigned live = __activemask(), r = 0;
    for (int k = 0; k < 32; k++) {
        int v = cudasim::exchange(p ? 1 : 0, k);
        if ((live >> k) & 1) r |= (unsigned)(v != 0) << k;
    }
    return r & mask;
}
inline int __any_sync(unsigned mask, int p) { return __ballot_sync(mask, p) != 0; }
inline int __all_sync(unsigned mask, int p) { return __ballot_sync(mask, p) == (mask & __activemask()); }
inline int __popc(unsigned x) { return __builtin_popcount(x); }
inline int __popcll(unsigned long long x) { return __builtin_popcountll(x); }
inline int __ffs(int x) { return __builtin_ffs(x); }
inline int __clz(int x) { return x == 0 ? 32 : __builtin_clz((unsigned)x); }

// ------------------------------------------------------------------------------------------- atomics
#define CUDASIM_ATOMIC(T)                                                                                   \
    inline T atomicAdd(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = o + v; return o; } \
    inline T atomicExch(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = v; return o; }
CUDASIM_ATOMIC(int)
CUDASIM_ATOMIC(unsigned)
CUDASIM_ATOMIC(unsigned long long)
CUDASIM_ATOMIC(float)
CUDASIM_ATOMIC(double)
#define CUDASIM_ATOMIC_INT(T)                                                                               \
    inline T atomicSub(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = o - v; return o; } \
    inline T atomicMax(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = std::max(o, v); return o; } \
    inline T atomicMin(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = std::min(o, v); return o; } \
    inline T atomicCAS(T *a, T cmp, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; if (o == cmp) *a = v; return o; } \
    inline T atomicOr(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = o | v; return o; } \
    inline T atomicAnd(T *a, T v) { std::lock_guard<std::mutex> g(cudasim::atomic_mutex); T o = *a; *a = o & v; return o; }
CUDASIM_ATOMIC_INT(int)
CUDASIM_ATOMIC_INT(unsigned)
CUDASIM_ATOMIC_INT(unsigned long long)

// ------------------------------------------------------------------------------------------- device maths
// the GPU computes __expf(x) as 2^(x * log2 e) with its fast exp2 unit; the rounding of the product gives an error
// that grows with |x|. The emulator does the same, so that the accuracy of __expf can be studied without a GPU.
inline float __expf(float x) { return exp2f(x * 1.44269504088896341f); }
inline float __logf(float x) { return logf(x); }
inline float __sinf(float x) { return sinf(x); }
inline float __cosf(float x) { return cosf(x); }
inline float __powf(float x, float y) { return powf(x, y); }
inline float __fdividef(float x, float y) { return x / y; }
inline float rsqrtf(float x) { return 1.0f / sqrtf(x); }
inline float __saturatef(float x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }
inline float __fmaf_rn(float a, float b, float c) { return fmaf(a, b, c); }
inline float __int_as_float(int i) { float f; std::memcpy(&f, &i, 4); return f; }
inline int __float_as_int(float f) { int i; std::memcpy(&i, &f, 4); return i; }
template <typename T> inline T __ldg(const T *p) { return *p; }
inline long long clock64() {
    return std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count();
}

// ------------------------------------------------------------------------------------------- host API
enum cudaMemcpyKind { cudaMemcpyHostToHost = 0, cudaMemcpyHostToDevice = 1, cudaMemcpyDeviceToHost = 2,
                      cudaMemcpyDeviceToDevice = 3, cudaMemcpyDefault = 4 };
typedef struct cudasim_stream *cudaStream_t;
typedef struct cudasim_event { double t; } *cudaEvent_t;
#define cudaHostAllocDefault 0
#define cudaMemAttachGlobal 1

inline cudaError_t cudaGetLastError() { cudaError_t e = cudasim::last_error; cudasim::last_error = cudaSuccess; return e; }
inline cudaError_t cudaPeekAtLastError() { return cudasim::last_error; }
inline cudaError_t cudaDeviceSynchronize() { return cudaSuccess; }
inline cudaError_t cudaDeviceReset() { return cudaSuccess; }
inline cudaError_t cudaSetDevice(int d) { return d == 0 ? cudaSuccess : cudaErrorInvalidDevice; }
inline cudaError_t cudaGetDevice(int *d) { *d = 0; return cudaSuccess; }
inline cudaError_t cudaGetDeviceCount(int *n) { *n = 1; return cudaSuccess; }
template <typename T> cudaError_t cudaMalloc(T **p, size_t n) {
    *p = (T *)std::calloc(n ? n : 1, 1);
    return *p ? cudaSuccess : cudaErrorMemoryAllocation;
}
template <typename T> cudaError_t cudaMallocManaged(T **p, size_t n, unsigned = 1) { return cudaMalloc(p, n); }
template <typename T> cudaError_t cudaMallocHost(T **p, size_t n) { return cudaMalloc(p, n); }
template <typename T> cudaError_t cudaHostAlloc(T **p, size_t n, unsigned) { return cudaMalloc(p, n); }
inline cudaError_t cudaFree(void *p) { std::free(p); return cudaSuccess; }
inline cudaError_t cudaFreeHost(void *p) { std::free(p); return cudaSuccess; }
inline cudaError_t cudaHostRegister(void *, size_t, unsigned) { return cudaSuccess; }
inline cudaError_t cudaHostUnregister(void *) { return cudaSuccess; }
inline cudaError_t cudaMemcpy(void *d, const void *s, size_t n, cudaMemcpyKind) { std::memmove(d, s, n); return cudaSuccess; }
inline cudaError_t cudaMemcpyAsync(void *d, const void *s, size_t n, cudaMemcpyKind k, cudaStream_t st = nullptr) {
    if (cudasim::Capture *c = cudasim::capturing((void *)st)) { c->work.push_back([=]() { std::memmove(d, s, n); }); return cudaSuccess; }
    return cudaMemcpy(d, s, n, k);
}
inline cudaError_t cudaMemset(void *d, int v, size_t n) { std::memset(d, v, n); return cudaSuccess; }
inline cudaError_t cudaMemsetAsync(void *d, int v, size_t n, cudaStream_t st = nullptr) {
    if (cudasim::Capture *c = cudasim::capturing((void *)st)) { c->work.push_back([=]() { std::memset(d, v, n); }); return cudaSuccess; }
    return cudaMemset(d, v, n);
}
template <typename T> cudaError_t cudaMemcpyToSymbol(T &sym, const void *s, size_t n, size_t off = 0, cudaMemcpyKind = cudaMemcpyHostToDevice) {
    std::memcpy((char *)&sym + off, s, n);
    return cudaSuccess;
}
template <typename T> cudaError_t cudaMemcpyFromSymbol(void *d, const T &sym, size_t n, size_t off = 0, cudaMemcpyKind = cudaMemcpyDeviceToHost) {
    std::memcpy(d, (const char *)&sym + off, n);
    return cudaSuccess;
}
inline cudaError_t cudaStreamCreate(cudaStream_t *s) { *s = (cudaStream_t) new char; return cudaSuccess; }
inline cudaError_t cudaStreamCreateWithFlags(cudaStream_t *s, unsigned) { return cudaStreamCreate(s); }
inline cudaError_t cudaStreamDestroy(cudaStream_t s) { delete (char *)s; return cudaSuccess; }
inline cudaError_t cudaStreamSynchronize(cudaStream_t) { return cudaSuccess; }
inline cudaError_t cudaStreamWaitEvent(cudaStream_t, cudaEvent_t, unsigned = 0) { return cudaSuccess; }
#define cudaStreamNonBlocking 1
inline double cudasim_now_ms() {
    return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count();
}
inline cudaError_t cudaEventCreate(cudaEvent_t *e) { *e = new cudasim_event{0}; return cudaSuccess; }
inline cudaError_t cudaEventRecord(cudaEvent_t e, cudaStream_t = nullptr) { e->t = cudasim_now_ms(); return cudaSuccess; }
inline cudaError_t cudaEventSynchronize(cudaEvent_t) { return cudaSuccess; }
inline cudaError_t cudaEventElapsedTime(float *ms, cudaEvent_t a, cudaEvent_t b) { *ms = (float)(b->t - a->t); return cudaSuccess; }
inline cudaError_t cudaEventDestroy(cudaEvent_t e) { delete e; return cudaSuccess; }

struct cudaDeviceProp {
    char name[256];
    size_t totalGlobalMem, sharedMemPerBlock, sharedMemPerMultiprocessor, sharedMemPerBlockOptin, totalConstMem;
    int regsPerBlock, regsPerMultiprocessor, warpSize, maxThreadsPerBlock, maxThreadsDim[3], maxGridSize[3];
    int clockRate, memoryClockRate, memoryBusWidth, major, minor, multiProcessorCount, maxThreadsPerMultiProcessor;
    int maxBlocksPerMultiProcessor, l2CacheSize, concurrentKernels, asyncEngineCount, unifiedAddressing;
    int concurrentManagedAccess;
};
// The emulator answers with the numbers of an NVIDIA A100 (SXM4, 40 GB), so that the exercises that compute with
// them (peak bandwidth, occupancy) give the numbers of a real GPU. The name says that it is the emulator.
inline cudaError_t cudaGetDeviceProperties(cudaDeviceProp *p, int d) {
    if (d != 0) return cudaErrorInvalidDevice;
    std::memset(p, 0, sizeof *p);
    std::snprintf(p->name, sizeof p->name, "cudasim (CPU emulator, with the numbers of an A100)");
    p->totalGlobalMem = 40ull << 30; p->sharedMemPerBlock = 48 * 1024; p->sharedMemPerMultiprocessor = 164 * 1024;
    p->sharedMemPerBlockOptin = 163 * 1024; p->totalConstMem = 64 * 1024; p->regsPerBlock = 65536;
    p->regsPerMultiprocessor = 65536; p->warpSize = 32; p->maxThreadsPerBlock = 1024;
    p->maxThreadsDim[0] = 1024; p->maxThreadsDim[1] = 1024; p->maxThreadsDim[2] = 64;
    p->maxGridSize[0] = 2147483647; p->maxGridSize[1] = 65535; p->maxGridSize[2] = 65535;
    p->clockRate = 1410000; p->memoryClockRate = 1215000; p->memoryBusWidth = 5120;
    p->major = 8; p->minor = 0; p->multiProcessorCount = 108; p->maxThreadsPerMultiProcessor = 2048;
    p->maxBlocksPerMultiProcessor = 32; p->l2CacheSize = 40 * 1024 * 1024;
    p->concurrentKernels = 1; p->asyncEngineCount = 3; p->unifiedAddressing = 1; p->concurrentManagedAccess = 1;
    return cudaSuccess;
}
enum cudaDeviceAttr {
    cudaDevAttrMaxThreadsPerBlock = 1, cudaDevAttrMaxSharedMemoryPerBlock = 8, cudaDevAttrTotalConstantMemory = 9,
    cudaDevAttrWarpSize = 10, cudaDevAttrClockRate = 13, cudaDevAttrMultiProcessorCount = 16,
    cudaDevAttrMemoryClockRate = 36, cudaDevAttrGlobalMemoryBusWidth = 37, cudaDevAttrL2CacheSize = 38,
    cudaDevAttrMaxThreadsPerMultiProcessor = 39, cudaDevAttrAsyncEngineCount = 40,
    cudaDevAttrComputeCapabilityMajor = 75, cudaDevAttrComputeCapabilityMinor = 76,
    cudaDevAttrMaxSharedMemoryPerMultiprocessor = 81, cudaDevAttrMaxRegistersPerMultiprocessor = 82,
    cudaDevAttrConcurrentManagedAccess = 89, cudaDevAttrMaxSharedMemoryPerBlockOptin = 97,
    cudaDevAttrMaxBlocksPerMultiprocessor = 106, cudaDevAttrReservedSharedMemoryPerBlock = 111
};
inline cudaError_t cudaDeviceGetAttribute(int *v, cudaDeviceAttr a, int d) {
    if (d != 0) return cudaErrorInvalidDevice;
    cudaDeviceProp p;
    cudaGetDeviceProperties(&p, 0);
    switch (a) {
    case cudaDevAttrMaxThreadsPerBlock: *v = p.maxThreadsPerBlock; break;
    case cudaDevAttrMaxSharedMemoryPerBlock: *v = (int)p.sharedMemPerBlock; break;
    case cudaDevAttrTotalConstantMemory: *v = (int)p.totalConstMem; break;
    case cudaDevAttrWarpSize: *v = 32; break;
    case cudaDevAttrClockRate: *v = p.clockRate; break;
    case cudaDevAttrMultiProcessorCount: *v = p.multiProcessorCount; break;
    case cudaDevAttrMemoryClockRate: *v = p.memoryClockRate; break;
    case cudaDevAttrGlobalMemoryBusWidth: *v = p.memoryBusWidth; break;
    case cudaDevAttrL2CacheSize: *v = p.l2CacheSize; break;
    case cudaDevAttrMaxThreadsPerMultiProcessor: *v = p.maxThreadsPerMultiProcessor; break;
    case cudaDevAttrAsyncEngineCount: *v = p.asyncEngineCount; break;
    case cudaDevAttrComputeCapabilityMajor: *v = p.major; break;
    case cudaDevAttrComputeCapabilityMinor: *v = p.minor; break;
    case cudaDevAttrMaxSharedMemoryPerMultiprocessor: *v = (int)p.sharedMemPerMultiprocessor; break;
    case cudaDevAttrMaxRegistersPerMultiprocessor: *v = p.regsPerMultiprocessor; break;
    case cudaDevAttrConcurrentManagedAccess: *v = 1; break;
    case cudaDevAttrMaxSharedMemoryPerBlockOptin: *v = (int)p.sharedMemPerBlockOptin; break;
    case cudaDevAttrMaxBlocksPerMultiprocessor: *v = p.maxBlocksPerMultiProcessor; break;
    case cudaDevAttrReservedSharedMemoryPerBlock: *v = 1024; break;
    default: return cudaErrorInvalidValue;
    }
    return cudaSuccess;
}
inline cudaError_t cudaMemGetInfo(size_t *fr, size_t *total) { *fr = 39ull << 30; *total = 40ull << 30; return cudaSuccess; }
inline cudaError_t cudaDriverGetVersion(int *v) { *v = 12060; return cudaSuccess; }
inline cudaError_t cudaRuntimeGetVersion(int *v) { *v = 12060; return cudaSuccess; }

// The emulator cannot know how many registers the compiler gives a kernel: it assumes 32 per thread (the number
// that nvcc reports for most of the small kernels of the lab), and no static shared memory.
struct cudaFuncAttributes { int numRegs; size_t sharedSizeBytes, localSizeBytes, constSizeBytes; int maxThreadsPerBlock;
                            int ptxVersion, binaryVersion; };
inline constexpr int CUDASIM_REGS = 32;
template <typename F> cudaError_t cudaFuncGetAttributes(cudaFuncAttributes *a, F) {
    std::memset(a, 0, sizeof *a);
    a->numRegs = CUDASIM_REGS; a->maxThreadsPerBlock = 1024; a->ptxVersion = 80; a->binaryVersion = 80;
    return cudaSuccess;
}
template <typename F> cudaError_t cudaFuncSetAttribute(F, int, int) { return cudaSuccess; }
#define cudaFuncAttributeMaxDynamicSharedMemorySize 8
// the occupancy calculation of an A100, with the rules of the CUDA occupancy calculator (cuda_occupancy.h):
// registers are given to warps in units of 256 within each of the 4 partitions of the SM; shared memory in units of
// 128 bytes, with 1 KiB per block reserved by the system; CUDASIM_REGS registers per thread
inline int cudasim_occupancy(int threads, size_t smem, int regs) {
    if (threads < 1 || threads > 1024 || smem + 1024 > 164 * 1024) return 0;
    int warps = (threads + 31) / 32;
    int by_threads = 64 / warps;                                   // 64 warps (2,048 threads) per SM
    int regs_warp = ((regs * 32 + 255) / 256) * 256;
    int by_regs = regs_warp ? ((65536 / 4) / regs_warp) * 4 / warps : 32;
    size_t alloc = ((smem + 1024 + 127) / 128) * 128;
    int by_smem = (int)((164 * 1024) / alloc);
    return std::max(0, std::min({32, by_threads, by_regs, by_smem}));
}
template <typename F> cudaError_t cudaOccupancyMaxActiveBlocksPerMultiprocessor(int *n, F, int threads, size_t smem) {
    *n = cudasim_occupancy(threads, smem, CUDASIM_REGS);
    return cudaSuccess;
}
template <typename F> cudaError_t cudaOccupancyMaxPotentialBlockSize(int *grid, int *block, F f, size_t smem = 0, int = 0) {
    int best = 0, bb = 32;
    for (int b = 32; b <= 1024; b += 32) {
        int n = 0;
        cudaOccupancyMaxActiveBlocksPerMultiprocessor(&n, f, b, smem);
        if (n * b > best) { best = n * b; bb = b; }
    }
    *block = bb; *grid = (best / bb) * 108;
    return cudaSuccess;
}

// unified memory hints: nothing to do on the CPU
// (CUDA 13 form: the place is a cudaMemLocation, and cudaMemPrefetchAsync takes a flags argument)
#define cudaCpuDeviceId (-1)
enum cudaMemLocationType { cudaMemLocationTypeInvalid = 0, cudaMemLocationTypeDevice = 1, cudaMemLocationTypeHost = 2 };
struct cudaMemLocation { cudaMemLocationType type; int id; };
enum cudaMemoryAdvise { cudaMemAdviseSetReadMostly = 1, cudaMemAdviseUnsetReadMostly = 2,
                        cudaMemAdviseSetPreferredLocation = 3, cudaMemAdviseSetAccessedBy = 5 };
inline cudaError_t cudaMemPrefetchAsync(const void *, size_t, cudaMemLocation, unsigned, cudaStream_t = nullptr) { return cudaSuccess; }
inline cudaError_t cudaMemAdvise(const void *, size_t, cudaMemoryAdvise, cudaMemLocation) { return cudaSuccess; }
inline cudaError_t cudaEventCreateWithFlags(cudaEvent_t *e, unsigned) { return cudaEventCreate(e); }
inline cudaError_t cudaEventQuery(cudaEvent_t) { return cudaSuccess; }
inline cudaError_t cudaStreamQuery(cudaStream_t) { return cudaSuccess; }
#define cudaEventDefault 0
#define cudaEventDisableTiming 2

// ------------------------------------------------------------------------------------------- CUDA graphs
// cudaStreamBeginCapture marks the stream; the launches into it are recorded (cudasim::launch) instead of run;
// cudaStreamEndCapture makes a graph of them; cudaGraphLaunch runs them in order. Copies and memsets in a
// capturing stream are recorded too.
enum cudaStreamCaptureMode { cudaStreamCaptureModeGlobal = 0, cudaStreamCaptureModeThreadLocal = 1,
                             cudaStreamCaptureModeRelaxed = 2 };
struct cudasim_graph { std::vector<std::function<void()>> work; };
typedef cudasim_graph *cudaGraph_t;
typedef cudasim_graph *cudaGraphExec_t;
typedef void *cudaGraphNode_t;
namespace cudasim {
inline std::vector<std::pair<void *, Capture *>> &captures() { static std::vector<std::pair<void *, Capture *>> c; return c; }
inline Capture *capturing(void *stream) {
    for (auto &pr : captures()) if (pr.first == stream && pr.second->on) return pr.second;
    return nullptr;
}
}  // namespace cudasim
inline cudaError_t cudaStreamBeginCapture(cudaStream_t s, cudaStreamCaptureMode) {
    if (s == nullptr) return cudaErrorInvalidValue;                    // the legacy default stream cannot be captured
    auto *c = new cudasim::Capture; c->on = true;
    cudasim::captures().push_back({(void *)s, c});
    return cudaSuccess;
}
inline cudaError_t cudaStreamEndCapture(cudaStream_t s, cudaGraph_t *g) {
    auto &cs = cudasim::captures();
    for (size_t i = 0; i < cs.size(); i++)
        if (cs[i].first == (void *)s) {
            *g = new cudasim_graph{std::move(cs[i].second->work)};
            delete cs[i].second;
            cs.erase(cs.begin() + (long)i);
            return cudaSuccess;
        }
    return cudaErrorInvalidValue;
}
inline cudaError_t cudaGraphInstantiate(cudaGraphExec_t *e, cudaGraph_t g, unsigned long long = 0) {
    *e = new cudasim_graph{g->work};
    return cudaSuccess;
}
inline cudaError_t cudaGraphInstantiate(cudaGraphExec_t *e, cudaGraph_t g, cudaGraphNode_t *, char *, size_t) {
    return cudaGraphInstantiate(e, g, 0ull);
}
inline cudaError_t cudaGraphLaunch(cudaGraphExec_t e, cudaStream_t = nullptr) {
    for (auto &w : e->work) w();
    return cudasim::last_error;
}
inline cudaError_t cudaGraphGetNodes(cudaGraph_t g, cudaGraphNode_t *, size_t *n) { *n = g->work.size(); return cudaSuccess; }
inline cudaError_t cudaGraphDestroy(cudaGraph_t g) { delete g; return cudaSuccess; }
inline cudaError_t cudaGraphExecDestroy(cudaGraphExec_t e) { delete e; return cudaSuccess; }

// small device helpers that CUDA defines for device code
inline int max(int a, int b) { return a > b ? a : b; }
inline int min(int a, int b) { return a < b ? a : b; }
inline unsigned max(unsigned a, unsigned b) { return a > b ? a : b; }
inline unsigned min(unsigned a, unsigned b) { return a < b ? a : b; }
inline float max(float a, float b) { return fmaxf(a, b); }
inline float min(float a, float b) { return fminf(a, b); }
inline int __float2int_rn(float x) { return (int)nearbyintf(x); }
inline float __frcp_rn(float x) { return 1.0f / x; }
inline float __fsqrt_rn(float x) { return sqrtf(x); }
inline float __fadd_rn(float a, float b) { return a + b; }
inline float __fmul_rn(float a, float b) { return a * b; }
inline float __tanf(float x) { return tanf(x); }
inline float exp10f_(float x) { return powf(10.0f, x); }
