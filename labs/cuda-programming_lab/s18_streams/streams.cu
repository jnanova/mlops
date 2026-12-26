// streams.cu: Session 18. Overlapping copies and kernels with streams: the data goes in chunks, and while one
// chunk is copied in, another is computed and a third is copied out.
#include "lab.h"

// some work per element: `iters` fused multiply-adds, enough to take about as long as copying the element
__global__ void work(const float *in, float *out, int n, int iters) {
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) {
        float v = in[i];
        for (int k = 0; k < iters; k++) v = fmaf(v, 0.999f, 0.001f);
        out[i] = v;
    }
}

// one stream: copy all in, compute all, copy all out
void serial(const float *h_in, float *h_out, float *d_in, float *d_out, int n, int iters) {
    CUDA_CHECK(cudaMemcpyAsync(d_in, h_in, (size_t)n * 4, cudaMemcpyHostToDevice, 0));
    work<<<cdiv(n, 256), 256>>>(d_in, d_out, n, iters);
    CUDA_CHECK(cudaMemcpyAsync(h_out, d_out, (size_t)n * 4, cudaMemcpyDeviceToHost, 0));
}

// `chunks` pieces, given to the streams in turn: in each stream, copy in, compute, copy out
void pipelined(const float *h_in, float *h_out, float *d_in, float *d_out, int n, int iters, cudaStream_t *streams,
               int nstreams, int chunks) {
    int chunk = cdiv(n, chunks);
    /* TODO 18.2: For each chunk c: its offset and length; stream s = streams[c % nstreams]; copy in, launch, copy out, all on s */
}

// the best time a pipeline of `chunks` chunks can reach, from the times of the three phases done whole: the
// longest phase is always busy, and the other two show only for the first and the last chunk
double pipeline_best(double t_in, double t_k, double t_out, int chunks) {
    double best = 0;
    /* TODO 18.3: The longest phase, plus one chunk's share (1/chunks) of the other two */
    return best;
}

int main() {
    int n = (int)lab_size(1 << 25, 1 << 16), iters = (int)lab_size(1000, 20);
    const int NS = 4, CHUNKS = 16;
    float *h_in = nullptr, *h_out = nullptr, *d_in, *d_out;
    /* TODO 18.1: Allocate h_in and h_out (n floats each) in pinned memory: copies from pageable memory do not overlap */
    if (!h_in || !h_out) {
        lab_check("pinned host buffers allocated", false);
        return lab_finish();
    }
    lab_fill(h_in, n, 0, 2, 18);
    CUDA_CHECK(cudaMalloc(&d_in, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_out, (size_t)n * 4));
    cudaStream_t streams[NS];
    for (auto &s : streams) CUDA_CHECK(cudaStreamCreate(&s));

    auto check = [&](const char *what) {
        bool ok = true;
        for (int i = 0; i < n; i += std::max(1, n / 8192)) {
            float v = h_in[i];
            for (int k = 0; k < iters; k++) v = std::fmaf(v, 0.999f, 0.001f);
            ok = ok && h_out[i] == v;
        }
        lab_check(what, ok);
    };
    std::memset(h_out, 0, (size_t)n * 4);
    serial(h_in, h_out, d_in, d_out, n, iters);
    CUDA_CHECK_LAUNCH();
    check("one stream: every sampled answer right");
    std::memset(h_out, 0, (size_t)n * 4);
    pipelined(h_in, h_out, d_in, d_out, n, iters, streams, NS, CHUNKS);
    CUDA_CHECK_LAUNCH();
    check("4 streams, 16 chunks: every sampled answer right");

    // the three phases alone, then the whole in one stream and in the pipeline
    float t_in = lab_time_ms([&] { CUDA_CHECK(cudaMemcpyAsync(d_in, h_in, (size_t)n * 4, cudaMemcpyHostToDevice)); });
    float t_k = lab_time_ms([&] { work<<<cdiv(n, 256), 256>>>(d_in, d_out, n, iters); });
    float t_out = lab_time_ms([&] { CUDA_CHECK(cudaMemcpyAsync(h_out, d_out, (size_t)n * 4, cudaMemcpyDeviceToHost)); });
    float t_serial = lab_time_ms([&] { serial(h_in, h_out, d_in, d_out, n, iters); });
    float t_pipe = lab_time_ms([&] { pipelined(h_in, h_out, d_in, d_out, n, iters, streams, NS, CHUNKS); });
    double best = pipeline_best(t_in, t_k, t_out, CHUNKS);
    lab_report("copy in", t_in, 4.0 * n);
    lab_report("kernel", t_k);
    lab_report("copy out", t_out, 4.0 * n);
    lab_report("one stream (in + kernel + out)", t_serial);
    lab_report("4 streams, 16 chunks", t_pipe);
    if (!LAB_SIM) std::printf("  the best a pipeline of 16 chunks can do: %.3f ms; speed-up %.2fx (best %.2fx)\n",
                              best, t_serial / t_pipe, t_serial / best);
    lab_check("pipeline_best(3, 5, 2, 16) = 5 + (3 + 2) / 16", std::fabs(pipeline_best(3, 5, 2, 16) - 5.3125) < 1e-9);
    lab_check("pipeline_best(4, 1, 4, 8) = 4 + (1 + 4) / 8", std::fabs(pipeline_best(4, 1, 4, 8) - 4.625) < 1e-9);
    for (auto &s : streams) CUDA_CHECK(cudaStreamDestroy(s));
    CUDA_CHECK(cudaFreeHost(h_in));
    CUDA_CHECK(cudaFreeHost(h_out));
    CUDA_CHECK(cudaFree(d_in));
    CUDA_CHECK(cudaFree(d_out));
    return lab_finish();
}
