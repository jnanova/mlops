// saxpy.cu: Session 4. y = a x + y on the GPU, errors of launches, and how the speed grows with the length.
#include "lab.h"

__global__ void saxpy(int n, float a, const float *x, float *y) {
    /* TODO 4.1: Compute y[i] = a * x[i] + y[i] for every i of this thread, with a grid-stride loop */
}

int main() {
    int nmax = (int)lab_size(1 << 26, 1 << 16);
    float *d_x, *d_y;
    CUDA_CHECK(cudaMalloc(&d_x, (size_t)nmax * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&d_y, (size_t)nmax * sizeof(float)));
    std::vector<float> x(nmax), y(nmax), got(nmax);
    lab_fill(x.data(), nmax, -1, 1, 3);
    lab_fill(y.data(), nmax, -1, 1, 4);
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), (size_t)nmax * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(d_y, y.data(), (size_t)nmax * 4, cudaMemcpyHostToDevice));

    // 1. A launch that cannot run: a block may have at most 1,024 threads
    saxpy<<<1, 2048>>>(nmax, 2.0f, d_x, d_y);
    cudaError_t e = cudaSuccess;
    /* TODO 4.2: Ask the runtime for the error of the launch above (it does not stop the program by itself) */
    std::printf("launch with 2048 threads per block: %s (%s)\n", cudaGetErrorName(e), cudaGetErrorString(e));
    lab_check("the bad launch is reported as an invalid configuration", e == cudaErrorInvalidConfiguration);

    // 2. A correct launch, checked against the CPU
    saxpy<<<cdiv(nmax, 256), 256>>>(nmax, 2.0f, d_x, d_y);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(got.data(), d_y, (size_t)nmax * 4, cudaMemcpyDeviceToHost));
    std::vector<float> want(nmax);
    for (int i = 0; i < nmax; i++) want[i] = 2.0f * x[i] + y[i];
    lab_check("y = 2 x + y equal to the CPU's (to 1 part in 10^6)",
              lab_compare(got.data(), want.data(), nmax, 1e-6f, 1e-7f) == 0);

    // 3. The speed as the vector grows: 12 bytes move for every 2 FLOPs
    std::printf("%12s %10s %10s\n", "n", "time (ms)", "GB/s");
    for (int n = 1 << 10; n <= nmax; n *= 4) {
        float ms = lab_time_ms([&] { saxpy<<<cdiv(n, 256), 256>>>(n, 2.0f, d_x, d_y); }, 9);
        double gbs = 0;
        /* TODO 4.3: The effective bandwidth in GB/s: the bytes that saxpy must move (x read, y read and written) per second */
        if (LAB_SIM) std::printf("%12d %10s %10s\n", n, "-", "-");
        else std::printf("%12d %10.4f %10.1f\n", n, ms, gbs);
    }
    CUDA_CHECK(cudaFree(d_x));
    CUDA_CHECK(cudaFree(d_y));
    return lab_finish();
}
