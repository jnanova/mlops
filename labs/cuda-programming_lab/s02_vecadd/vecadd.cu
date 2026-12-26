// vecadd.cu: Session 2. Add two vectors on the GPU: c[i] = a[i] + b[i] for i = 0, ..., n - 1.
//   ./vecadd [n]      n is the length (default 2^24 on a GPU, 100,000 under cudasim)
#include "lab.h"

// one thread for each element: thread i of the whole grid computes c[i]
__global__ void vec_add(const float *a, const float *b, float *c, int n) {
    /* TODO 2.1: Compute the global index of the thread and add one element, if it is inside the vector */
}

int main(int argc, char **argv) {
    int n = argc > 1 ? std::atoi(argv[1]) : (int)lab_size(1 << 24, 100000);
    size_t bytes = (size_t)n * sizeof(float);
    std::printf("vecadd: n = %d (%.1f MB per vector)\n", n, bytes / 1e6);

    // the vectors on the host (the CPU's memory), with the answer computed by the CPU
    std::vector<float> a(n), b(n), c(n), want(n);
    lab_fill(a.data(), n, -1.0f, 1.0f, 1);
    lab_fill(b.data(), n, -1.0f, 1.0f, 2);
    for (int i = 0; i < n; i++) want[i] = a[i] + b[i];

    float *d_a = nullptr, *d_b = nullptr, *d_c = nullptr;   // pointers to the device (the GPU's memory)
    GpuTimer t;
    /* TODO 2.2: Allocate the three vectors on the device; start the timer (t.start()); copy a and b to the device */
    t.start();
    float ms_in = t.stop();

    int threads = 256;
    /* TODO 2.3: Choose the number of blocks so that the grid covers all n elements, and launch the kernel */
    int blocks = 0;
    t.start();
    float ms_kernel = t.stop();
    std::printf("grid: %d blocks of %d threads = %ld threads for %d elements\n", blocks, threads,
                (long)blocks * threads, n);

    t.start();
    /* TODO 2.4: Copy c back to the host and free the device memory */
    float ms_out = t.stop();

    lab_check("c = a + b for every element", lab_compare(c.data(), want.data(), n, 0, 0) == 0);
    lab_report("copy a and b to the device", ms_in, 2.0 * bytes);
    lab_report("kernel", ms_kernel, 3.0 * bytes, (double)n);
    lab_report("copy c to the host", ms_out, (double)bytes);
    return lab_finish();
}
