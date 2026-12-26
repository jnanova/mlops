// hello.cu: Session 1. A first kernel: every thread says which thread of which block it is.
//   ./hello [blocks threads]      the size of the grid (default 2 blocks of 4 threads)
#include "lab.h"

__global__ void hello(int *ids) {
    int g = 0;
    /* TODO 1.4: Compute the global index g of this thread from its block and its index in the block */
    std::printf("block %u, thread %u: global index %d\n", blockIdx.x, threadIdx.x, g);
    ids[g] = g;                          // so that the host can check that every thread ran exactly once
}

int main(int argc, char **argv) {
    int blocks = argc > 2 ? std::atoi(argv[1]) : 2, threads = argc > 2 ? std::atoi(argv[2]) : 4;
    int n = blocks * threads;
    int *d_ids;
    CUDA_CHECK(cudaMalloc(&d_ids, n * sizeof(int)));
    CUDA_CHECK(cudaMemset(d_ids, 0xff, n * sizeof(int)));      // every int becomes -1
    /* TODO 1.5: Launch the kernel on a grid of `blocks` blocks of `threads` threads, and wait for it to finish */
    std::vector<int> ids(n);
    CUDA_CHECK(cudaMemcpy(ids.data(), d_ids, n * sizeof(int), cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaFree(d_ids));
    bool ok = true;
    for (int i = 0; i < n; i++) ok = ok && ids[i] == i;
    lab_check("every global index from 0 to blocks x threads - 1 ran", ok);
    return lab_finish();
}
