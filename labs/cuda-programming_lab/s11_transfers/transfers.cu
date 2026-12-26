// transfers.cu: Session 11. Moving data between the host and the GPU: pageable and pinned memory, unified memory,
// and when it pays to send work to the GPU at all.
#include <chrono>
#include "lab.h"

__global__ void saxpy(int n, float a, const float *x, float *y) {
    for (int i = blockIdx.x * blockDim.x + threadIdx.x; i < n; i += blockDim.x * gridDim.x) y[i] = a * x[i] + y[i];
}

int main() {
    size_t maxb = (size_t)lab_size(256 << 20, 4 << 20);
    float *d_buf;
    CUDA_CHECK(cudaMalloc(&d_buf, maxb));

    // 1. host-to-device copies from pageable memory (new / malloc) and from pinned memory (cudaMallocHost)
    char *pageable = new char[maxb];
    char *pinned = nullptr;
    std::memset(pageable, 1, maxb);
    /* TODO 11.1: Allocate maxb bytes of pinned host memory in `pinned` and fill them with 1s */
    std::printf("%12s %16s %16s\n", "bytes", "pageable GB/s", "pinned GB/s");
    for (size_t b = 4096; b <= maxb; b *= 4) {
        float t1 = lab_time_ms([&] { CUDA_CHECK(cudaMemcpy(d_buf, pageable, b, cudaMemcpyHostToDevice)); });
        float t2 = pinned ? lab_time_ms([&] { CUDA_CHECK(cudaMemcpy(d_buf, pinned, b, cudaMemcpyHostToDevice)); }) : 0;
        if (LAB_SIM) std::printf("%12zu %16s %16s\n", b, "-", "-");
        else std::printf("%12zu %16.2f %16.2f\n", b, b / (t1 * 1e-3) / 1e9, t2 > 0 ? b / (t2 * 1e-3) / 1e9 : 0.0);
    }
    lab_check("pinned buffer allocated", pinned != nullptr);
    delete[] pageable;
    /* TODO 11.2: Free the pinned memory (with the function that matches cudaMallocHost) */

    // 2. unified memory: one pointer for the CPU and the GPU
    int n = (int)lab_size(1 << 24, 1 << 16);
    float *x, *y;
    CUDA_CHECK(cudaMallocManaged(&x, (size_t)n * 4));
    CUDA_CHECK(cudaMallocManaged(&y, (size_t)n * 4));
    for (int i = 0; i < n; i++) { x[i] = 1.0f; y[i] = (float)i; }       // written by the CPU
    int dev = 0;
    CUDA_CHECK(cudaGetDevice(&dev));
    GpuTimer t;
    t.start();
    /* TODO 11.3: Prefetch x and y to the GPU, run saxpy (a = 2), and prefetch y back to the CPU before reading it */
    CUDA_CHECK(cudaDeviceSynchronize());
    float ms_um = t.stop();
    bool ok = true;
    for (int i = 0; i < n; i++) ok = ok && y[i] == 2.0f + i;
    lab_check("saxpy on unified memory", ok);
    lab_report("unified memory, with prefetching", ms_um, 12.0 * n);
    CUDA_CHECK(cudaFree(x));
    CUDA_CHECK(cudaFree(y));

    // 3. does it pay? saxpy on the CPU against copy + kernel + copy on the GPU
    std::vector<float> hx(n, 1.0f), hy(n, 0.5f);
    float *dx, *dy;
    CUDA_CHECK(cudaMalloc(&dx, (size_t)n * 4));
    CUDA_CHECK(cudaMalloc(&dy, (size_t)n * 4));
    auto c0 = std::chrono::steady_clock::now();
    for (int i = 0; i < n; i++) hy[i] = 2.0f * hx[i] + hy[i];
    double cpu_ms = std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - c0).count();
    float in_ms = lab_time_ms([&] {
        CUDA_CHECK(cudaMemcpy(dx, hx.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
        CUDA_CHECK(cudaMemcpy(dy, hy.data(), (size_t)n * 4, cudaMemcpyHostToDevice));
    });
    float k_ms = lab_time_ms([&] { saxpy<<<cdiv(n, 256), 256>>>(n, 2.0f, dx, dy); });
    float out_ms = lab_time_ms([&] { CUDA_CHECK(cudaMemcpy(hy.data(), dy, (size_t)n * 4, cudaMemcpyDeviceToHost)); });
    double gpu_total = 0;
    /* TODO 11.4: The time of the whole job on the GPU: the copies in, the kernel and the copy out */
    lab_report("saxpy on the CPU (one core)", (float)cpu_ms, 12.0 * n);
    lab_report("copies to the GPU", in_ms, 8.0 * n);
    lab_report("saxpy kernel", k_ms, 12.0 * n);
    lab_report("copy back", out_ms, 4.0 * n);
    lab_report("GPU, all included", (float)gpu_total, 12.0 * n);
    if (!LAB_SIM) std::printf("the GPU with copies is %.1f times as fast as one CPU core\n", cpu_ms / gpu_total);
    if (LAB_SIM) std::printf("  the total of the three parts: not checked under cudasim, where every time is 0\n");
    else lab_check("the total includes all three parts",
                   gpu_total > 0 && std::fabs(gpu_total - (in_ms + k_ms + out_ms)) < 1e-3);
    CUDA_CHECK(cudaFree(dx));
    CUDA_CHECK(cudaFree(dy));
    CUDA_CHECK(cudaFree(d_buf));
    return lab_finish();
}
