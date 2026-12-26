// review.cu: Session 24, a review of Units 3 to 5 (practice for Lab Test 2).
// Task A: turn a dense matrix into the compressed sparse row (CSR) form with a scan and warp ballots.
// Task B: multiply the CSR matrix by a vector, with one warp per row.
#include "lab.h"
#include "scan.cuh"

// A1. counts[r] = the number of nonzero entries in row r; one warp per row
__global__ void count_nonzeros(const float *a, int rows, int cols, int *counts) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (warp >= rows) return;
    int c = 0;
    /* TODO 24.1: The lanes step through the row 32 columns at a time; each round, __ballot_sync and __popc count the nonzeros */
    if (lane == 0) counts[warp] = c;
}

// A3. the column numbers and values of the nonzeros of row r go to positions row_ptr[r], row_ptr[r] + 1, ..., in order
__global__ void fill_csr(const float *a, int rows, int cols, const int *row_ptr, int *col_idx, float *vals) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (warp >= rows) return;
    int next = row_ptr[warp];                           // where the next nonzero of this row goes
    for (int j0 = 0; j0 < cols; j0 += 32) {
        int j = j0 + lane;
        float v = j < cols ? a[(long)warp * cols + j] : 0.0f;
        /* TODO 24.3: Ballot the nonzeros of these 32 columns; a lane with a nonzero writes it at next + (nonzeros in the lanes below it); then next grows by all of them */
    }
}

// B. y = A x with A in CSR form; one warp per row: the lanes take every 32nd nonzero, then add with shuffles
__global__ void spmv_csr(const int *row_ptr, const int *col_idx, const float *vals, const float *x, float *y, int rows) {
    int warp = (blockIdx.x * blockDim.x + threadIdx.x) / 32, lane = threadIdx.x % 32;
    if (warp >= rows) return;
    /* TODO 24.4: s = the sum of vals[k] * x[col_idx[k]] over this lane's k in the row; add over the warp; lane 0 writes y */
}

int main() {
    int rows = (int)lab_size(20000, 700), cols = (int)lab_size(2000, 300);
    long n = (long)rows * cols;
    std::vector<float> a(n, 0.0f), x(cols);
    LabRng rng(24);
    for (long i = 0; i < n; i++)
        if (rng.below(100) < 5) a[i] = rng.uniform(-1, 1);       // about 5% of the entries are nonzero
    for (int j = 0; j < cols; j++) a[(long)(rows / 2) * cols + j] = 0.0f;   // one empty row
    lab_fill(x.data(), cols, -1, 1, 25);
    // the CSR form on the CPU
    std::vector<int> want_ptr(rows + 1, 0), want_col;
    std::vector<float> want_val;
    for (int r = 0; r < rows; r++) {
        for (int j = 0; j < cols; j++)
            if (a[(long)r * cols + j] != 0.0f) { want_col.push_back(j); want_val.push_back(a[(long)r * cols + j]); }
        want_ptr[r + 1] = (int)want_col.size();
    }
    int nnz = want_ptr[rows];
    std::printf("%d x %d matrix with %d nonzeros\n", rows, cols, nnz);

    float *d_a, *d_vals, *d_x, *d_y;
    int *d_counts, *d_ptr, *d_col;
    CUDA_CHECK(cudaMalloc(&d_a, n * 4));
    CUDA_CHECK(cudaMalloc(&d_counts, (rows + 1) * 4));
    CUDA_CHECK(cudaMalloc(&d_ptr, (rows + 1) * 4));
    CUDA_CHECK(cudaMemcpy(d_a, a.data(), n * 4, cudaMemcpyHostToDevice));
    int blocks = cdiv((long)rows * 32, 256);
    count_nonzeros<<<blocks, 256>>>(d_a, rows, cols, d_counts);
    CUDA_CHECK(cudaMemset(d_counts + rows, 0, 4));             // one more count, 0, so that the scan gives row_ptr[rows]
    /* TODO 24.2: row_ptr is the exclusive scan of the rows + 1 counts: scan_exclusive(d_counts, d_ptr, rows + 1) */
    CUDA_CHECK_LAUNCH();
    std::vector<int> ptr(rows + 1);
    CUDA_CHECK(cudaMemcpy(ptr.data(), d_ptr, (rows + 1) * 4, cudaMemcpyDeviceToHost));
    lab_check("A1, A2: row_ptr from the counts and the scan", ptr == want_ptr);
    int got_nnz = std::max(0, std::min(ptr[rows], (int)n));
    CUDA_CHECK(cudaMalloc(&d_col, std::max(got_nnz, 1) * 4));
    CUDA_CHECK(cudaMalloc(&d_vals, std::max(got_nnz, 1) * 4));
    if (ptr == want_ptr) {
        fill_csr<<<blocks, 256>>>(d_a, rows, cols, d_ptr, d_col, d_vals);
        CUDA_CHECK_LAUNCH();
        std::vector<int> col(nnz);
        std::vector<float> val(nnz);
        CUDA_CHECK(cudaMemcpy(col.data(), d_col, nnz * 4, cudaMemcpyDeviceToHost));
        CUDA_CHECK(cudaMemcpy(val.data(), d_vals, nnz * 4, cudaMemcpyDeviceToHost));
        lab_check("A3: column numbers and values, in order", col == want_col && val == want_val);
    } else {
        lab_check("A3: skipped until row_ptr is right", false);
    }

    // B: y = A x
    CUDA_CHECK(cudaMalloc(&d_x, cols * 4));
    CUDA_CHECK(cudaMalloc(&d_y, rows * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), cols * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_y, 0, rows * 4));
    if (ptr == want_ptr) {
        spmv_csr<<<blocks, 256>>>(d_ptr, d_col, d_vals, d_x, d_y, rows);
        CUDA_CHECK_LAUNCH();
    }
    std::vector<float> y(rows), want_y(rows);
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, rows * 4, cudaMemcpyDeviceToHost));
    for (int r = 0; r < rows; r++) {
        double s = 0;
        for (int k = want_ptr[r]; k < want_ptr[r + 1]; k++) s += (double)want_val[k] * x[want_col[k]];
        want_y[r] = (float)s;
    }
    lab_check("B: y = A x, one warp per row", lab_compare(y.data(), want_y.data(), rows, 1e-5f, 1e-5f) == 0);
    if (ptr == want_ptr)
        lab_report("sparse matrix times vector", lab_time_ms([&] { spmv_csr<<<blocks, 256>>>(d_ptr, d_col, d_vals, d_x, d_y, rows); }),
                   12.0 * nnz + 4.0 * rows);
    for (void *q : {(void *)d_a, (void *)d_counts, (void *)d_ptr, (void *)d_col, (void *)d_vals, (void *)d_x, (void *)d_y})
        CUDA_CHECK(cudaFree(q));
    return lab_finish();
}
