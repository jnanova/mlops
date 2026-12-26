// review.cu: Session 12. Practice for Lab test 1: two short tasks of the kind the test asks for.
//   Task A: the sums of the columns and of the rows of a matrix (rows x cols, row-major)
//   Task B: clamp an array to [lo, hi] in place, and count how many values were changed
#include "lab.h"

// Task A1: one thread per column; at each step the threads of a warp read neighbouring elements of one row
__global__ void column_sums(const float *m, float *sums, int rows, int cols) {
    /* TODO 12.1: Thread c adds up column c (rows elements, cols apart in memory) and writes sums[c] */
}

// Task A2: one warp per row; the 32 lanes read the row together, 32 neighbours at a time, then add with shuffles
__global__ void row_sums(const float *m, float *sums, int rows, int cols) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (warp >= rows) return;                                  // a whole warp leaves together
    /* TODO 12.2: Lane l adds elements l, l + 32, l + 64, ... of the row; then the warp adds the 32 partial sums */
}

// Task B: clamp in place with a grid-stride loop; count the changed values in shared memory, one atomic per block
__global__ void clamp_count(float *a, int n, float lo, float hi, int *changed) {
    __shared__ int block_count;
    if (threadIdx.x == 0) block_count = 0;
    __syncthreads();
    int mine = 0;
    /* TODO 12.3: Clamp every element of this thread to [lo, hi]; count in `mine` the elements that changed */
    /* TODO 12.4: Add `mine` to the block's count in shared memory; after a barrier, thread 0 adds it to *changed */
}

int main() {
    int rows = (int)lab_size(8192, 300), cols = (int)lab_size(4096, 200);
    long n = (long)rows * cols;
    std::vector<float> m(n), cs(cols), rs(rows), wc(cols, 0.0f), wr(rows, 0.0f);
    lab_fill(m.data(), n, -1, 1, 12);
    for (long i = 0; i < n; i++) { wc[i % cols] += m[i]; wr[i / cols] += m[i]; }
    float *d_m, *d_cs, *d_rs;
    CUDA_CHECK(cudaMalloc(&d_m, n * 4));
    CUDA_CHECK(cudaMalloc(&d_cs, cols * 4));
    CUDA_CHECK(cudaMalloc(&d_rs, rows * 4));
    CUDA_CHECK(cudaMemcpy(d_m, m.data(), n * 4, cudaMemcpyHostToDevice));
    std::printf("Task A: a %d x %d matrix\n", rows, cols);
    auto launch_cols = [&] { column_sums<<<cdiv(cols, 256), 256>>>(d_m, d_cs, rows, cols); };
    auto launch_rows = [&] { row_sums<<<cdiv(rows * 32L, 256), 256>>>(d_m, d_rs, rows, cols); };
    launch_cols();
    launch_rows();
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(cs.data(), d_cs, cols * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(rs.data(), d_rs, rows * 4, cudaMemcpyDeviceToHost));
    lab_check("column sums", lab_compare(cs.data(), wc.data(), cols, 1e-4f, 1e-3f) == 0);
    lab_check("row sums", lab_compare(rs.data(), wr.data(), rows, 1e-4f, 1e-3f) == 0);
    lab_report("column sums, a thread per column", lab_time_ms(launch_cols), 4.0 * n);
    lab_report("row sums, a warp per row", lab_time_ms(launch_rows), 4.0 * n);

    int changed = 0, *d_changed, want = 0;
    for (long i = 0; i < n; i++) want += m[i] < -0.5f || m[i] > 0.75f;
    CUDA_CHECK(cudaMalloc(&d_changed, 4));
    CUDA_CHECK(cudaMemset(d_changed, 0, 4));
    clamp_count<<<64, 256>>>(d_m, (int)n, -0.5f, 0.75f, d_changed);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(&changed, d_changed, 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(m.data(), d_m, n * 4, cudaMemcpyDeviceToHost));
    bool inside = true;
    for (long i = 0; i < n; i++) inside = inside && m[i] >= -0.5f && m[i] <= 0.75f;
    std::printf("Task B: %d values changed (CPU: %d)\n", changed, want);
    lab_check("every value inside [-0.5, 0.75] after clamping", inside);
    lab_check("the count of changed values", changed == want);
    CUDA_CHECK(cudaFree(d_m));
    CUDA_CHECK(cudaFree(d_cs));
    CUDA_CHECK(cudaFree(d_rs));
    CUDA_CHECK(cudaFree(d_changed));
    return lab_finish();
}
