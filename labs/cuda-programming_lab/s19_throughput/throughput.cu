// throughput.cu: Session 19. Getting more arithmetic out of each instruction and each clock:
// Horner's rule with fused multiply-adds, independent work in one thread (ILP), and the fast maths intrinsics.
#include "lab.h"

constexpr int D = 12;                                // degree of the polynomial
__constant__ float c_coef[D + 1];                     // c_coef[k] = 1/k!: the Taylor polynomial of exp(x)

// the slow way: sum of c[k] * x^k with powf
__global__ void poly_pow(const float *x, float *y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    float s = 0;
    for (int k = 0; k <= D; k++) s += c_coef[k] * powf(x[i], (float)k);
    y[i] = s;
}

// Horner: c0 + x (c1 + x (c2 + ... + x c_D)), one fused multiply-add per degree
__global__ void poly_horner(const float *x, float *y, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i >= n) return;
    /* TODO 19.1: r = c_coef[D]; then for k = D-1 down to 0: r = fmaf(r, x, c_coef[k]); y[i] = r */
}

// a chain of `steps` dependent FMAs per element: each FMA waits for the previous one (about 4 clocks)
__global__ void chain1(const float *x, float *y, int n, int steps) {
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) {
        float v = x[i];
        for (int k = 0; k < steps; k++) v = fmaf(v, 0.999f, 0.001f);
        y[i] = v;
    }
}

// the same work with four elements per thread, interleaved: four independent chains, so that the FMA of one
// chain can start while the others are still in the pipeline (n is a multiple of 4)
__global__ void chain4(const float *x, float *y, int n, int steps) {
    int quarter = n / 4;
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < quarter; i += blockDim.x * gridDim.x) {
        /* TODO 19.2: Load x[i], x[i + quarter], x[i + 2 quarter], x[i + 3 quarter]; step all four in one loop; store all four */
    }
}

// expf (accurate) and __expf (fast, less accurate) of the same numbers
__global__ void exp_both(const float *x, float *accurate, float *fast, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    /* TODO 19.3: accurate[i] = expf(x[i]); fast[i] = __expf(x[i]) */
}

int main() {
    int n = (int)lab_size(1 << 24, 1 << 14);
    float h_coef[D + 1];
    double f = 1;
    for (int k = 0; k <= D; k++) { h_coef[k] = (float)(1 / f); f *= k + 1; }
    CUDA_CHECK(cudaMemcpyToSymbol(c_coef, h_coef, sizeof h_coef));
    std::vector<float> x(n), y(n), z(n);
    float *d_x, *d_y, *d_z;
    CUDA_CHECK(cudaMalloc(&d_x, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_y, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&d_z, (size_t)n * 4));

    // 1. the polynomial, two ways, for x in [-1, 1]
    lab_fill(x.data(), n, -1, 1, 19);
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    for (int k = 0; k < 2; k++) {
        auto launch = [&] {
            if (k == 0) poly_pow<<<cdiv(n, 256), 256>>>(d_x, d_y, n);
            else poly_horner<<<cdiv(n, 256), 256>>>(d_x, d_y, n);
        };
        launch();
        CUDA_CHECK_LAUNCH();
        CUDA_CHECK(cudaMemcpy(y.data(), d_y, (size_t)n * 4, cudaMemcpyDeviceToHost));
        double worst = 0;
        for (int i = 0; i < n; i++) {
            double p = 0;
            for (int j = D; j >= 0; j--) p = p * x[i] + (double)h_coef[j];      // the same polynomial, in double
            worst = std::max(worst, std::fabs(y[i] - p) / std::fabs(p));
        }
        char what[80];
        std::snprintf(what, sizeof what, "%s: largest relative error %.1e", k ? "Horner with fmaf" : "powf and a sum", worst);
        lab_check(what, worst < 1e-5);
        lab_report(k ? "Horner" : "powf", lab_time_ms(launch), 8.0 * n, (k ? 2.0 * D : 0) * n);
    }

    // 2. instruction-level parallelism: few threads, so that only independent work can hide the FMA latency
    int sms, steps = (int)lab_size(2000, 50);
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    int blocks = sms, threads = 128;                    // 4 warps per SM: one per scheduler
    lab_fill(x.data(), n, 0, 2, 20);
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    chain1<<<blocks, threads>>>(d_x, d_y, n, steps);
    chain4<<<blocks, threads>>>(d_x, d_z, n, steps);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, (size_t)n * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(z.data(), d_z, (size_t)n * 4, cudaMemcpyDeviceToHost));
    lab_check("four chains per thread give the same bits as one", y == z);
    float t1 = lab_time_ms([&] { chain1<<<blocks, threads>>>(d_x, d_y, n, steps); });
    float t4 = lab_time_ms([&] { chain4<<<blocks, threads>>>(d_x, d_z, n, steps); });
    lab_report("one chain per thread", t1, 0, 2.0 * steps * n);
    lab_report("four chains per thread", t4, 0, 2.0 * steps * n);

    // 3. expf and __expf for x in [-10, 10]
    lab_fill(x.data(), n, -10, 10, 21);
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    exp_both<<<cdiv(n, 256), 256>>>(d_x, d_y, d_z, n);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, (size_t)n * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(z.data(), d_z, (size_t)n * 4, cudaMemcpyDeviceToHost));
    double e_acc = 0, e_fast = 0;
    for (int i = 0; i < n; i++) {
        double e = std::exp((double)x[i]);
        e_acc = std::max(e_acc, std::fabs(y[i] - e) / e);
        e_fast = std::max(e_fast, std::fabs(z[i] - e) / e);
    }
    std::printf("largest relative error for x in [-10, 10]: expf %.1e, __expf %.1e\n", e_acc, e_fast);
    lab_check("expf is within 2 units in the last place (2.5e-7)", e_acc < 2.5e-7);
    lab_check("__expf is within 1e-5", e_fast < 1e-5 && e_fast > 0);
    CUDA_CHECK(cudaFree(d_x));
    CUDA_CHECK(cudaFree(d_y));
    CUDA_CHECK(cudaFree(d_z));
    return lab_finish();
}
