// fusion.cu: Session 20. Three small element-wise kernels against one fused kernel, and a CUDA graph that
// launches many small kernels with one call.
#include "lab.h"

// GELU, the activation of many transformer networks, in its tanh form
__device__ float gelu(float x) {
    /* TODO 20.1: 0.5 x (1 + tanh(sqrt(2/pi) (x + 0.044715 x^3))); sqrt(2/pi) = 0.7978845608f */
    return 0.0f;
}

// a matrix of rows x cols, row by row; y = scale * gelu(x + bias[col]) in three passes
__global__ void add_bias(const float *x, const float *bias, float *y, int rows, int cols) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < (long)rows * cols) y[i] = x[i] + bias[i % cols];
}
__global__ void apply_gelu(float *y, long n) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < n) y[i] = gelu(y[i]);
}
__global__ void scale_by(float *y, long n, float s) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < n) y[i] = y[i] * s;
}

// the same in one pass: each element is read once and written once
__global__ void bias_gelu_scale(const float *x, const float *bias, float *y, int rows, int cols, float s) {
    /* TODO 20.2: One thread per element: y[i] = gelu(x[i] + bias[i % cols]) * s */
}

void unfused(const float *x, const float *bias, float *y, int rows, int cols, float s, cudaStream_t st = 0) {
    long n = (long)rows * cols;
    add_bias<<<cdiv(n, 256), 256, 0, st>>>(x, bias, y, rows, cols);
    apply_gelu<<<cdiv(n, 256), 256, 0, st>>>(y, n);
    scale_by<<<cdiv(n, 256), 256, 0, st>>>(y, n, s);
}

int main() {
    int rows = (int)lab_size(8192, 256), cols = 1024;
    long n = (long)rows * cols;
    std::vector<float> x(n), bias(cols), y1(n), y2(n);
    lab_fill(x.data(), n, -4, 4, 20);
    lab_fill(bias.data(), cols, -1, 1, 21);
    float *d_x, *d_b, *d_y1, *d_y2;
    CUDA_CHECK(cudaMalloc(&d_x, n * 4));
    CUDA_CHECK(cudaMalloc(&d_b, cols * 4));
    CUDA_CHECK(cudaMalloc(&d_y1, n * 4));
    CUDA_CHECK(cudaMalloc(&d_y2, n * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), n * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_b, bias.data(), cols * 4, cudaMemcpyHostToDevice));

    // 1. three passes and one pass
    unfused(d_x, d_b, d_y1, rows, cols, 0.5f);
    bias_gelu_scale<<<cdiv(n, 256), 256>>>(d_x, d_b, d_y2, rows, cols, 0.5f);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y1.data(), d_y1, n * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(y2.data(), d_y2, n * 4, cudaMemcpyDeviceToHost));
    std::vector<float> want(n);
    for (long i = 0; i < n; i++) {
        double v = (double)x[i] + bias[i % cols];
        want[i] = (float)(0.5 * v * (1 + std::tanh(0.7978845608 * (v + 0.044715 * v * v * v))) * 0.5);
    }
    lab_check("three kernels: y = 0.5 gelu(x + bias)", lab_compare(y1.data(), want.data(), n, 1e-5f, 1e-6f) == 0);
    lab_check("one fused kernel gives the same", lab_compare(y2.data(), y1.data(), n, 1e-6f, 1e-7f) == 0);
    lab_report("three kernels (6 passes)", lab_time_ms([&] { unfused(d_x, d_b, d_y1, rows, cols, 0.5f); }),
               6.0 * 4 * n);
    lab_report("one fused kernel (2 passes)",
               lab_time_ms([&] { bias_gelu_scale<<<cdiv(n, 256), 256>>>(d_x, d_b, d_y2, rows, cols, 0.5f); }), 2.0 * 4 * n);

    // 2. a CUDA graph: 20 small layers of 3 kernels each (60 launches), first launched one by one, then as one graph
    const int LAYERS = 20, small_rows = 4;
    long m = (long)small_rows * cols;                   // 4,096 elements: each kernel is over in a few microseconds
    auto layers = [&](cudaStream_t st) {
        for (int l = 0; l < LAYERS; l++) unfused(l % 2 ? d_y1 : d_x, d_b, l % 2 ? d_x : d_y1, small_rows, cols, 0.9f, st);
    };
    cudaStream_t st;
    CUDA_CHECK(cudaStreamCreate(&st));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), m * 4, cudaMemcpyHostToDevice));
    layers(st);
    CUDA_CHECK(cudaStreamSynchronize(st));
    CUDA_CHECK(cudaMemcpy(y1.data(), d_x, m * 4, cudaMemcpyDeviceToHost));   // after 20 layers, the result is in d_x

    cudaGraph_t graph = nullptr;
    cudaGraphExec_t exec = nullptr;
    /* TODO 20.3: Capture layers(st) into `graph` (begin capture on st, call layers, end capture), then instantiate `exec` */
    if (!exec) {
        lab_check("graph captured and instantiated", false);
        return lab_finish();
    }
    size_t nodes = 0;
    CUDA_CHECK(cudaGraphGetNodes(graph, nullptr, &nodes));
    std::printf("the graph has %zu nodes\n", nodes);
    lab_check("the graph holds the 60 kernels", nodes == 3 * LAYERS);
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), m * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaGraphLaunch(exec, st));
    CUDA_CHECK(cudaStreamSynchronize(st));
    CUDA_CHECK(cudaMemcpy(y2.data(), d_x, m * 4, cudaMemcpyDeviceToHost));
    lab_check("the graph gives the same result as the 60 launches", std::equal(y1.begin(), y1.begin() + m, y2.begin()));
    float t_launch = lab_time_ms([&] { layers(st); });
    float t_graph = lab_time_ms([&] { CUDA_CHECK(cudaGraphLaunch(exec, st)); });
    lab_report("60 kernels, launched one by one", t_launch);
    lab_report("the same 60 kernels as one graph", t_graph);
    if (!LAB_SIM) std::printf("  per kernel: %.2f us launched, %.2f us in the graph\n", 1e3 * t_launch / 60,
                              1e3 * t_graph / 60);
    CUDA_CHECK(cudaGraphExecDestroy(exec));
    CUDA_CHECK(cudaGraphDestroy(graph));
    CUDA_CHECK(cudaStreamDestroy(st));
    for (float *p : {d_x, d_b, d_y1, d_y2}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
