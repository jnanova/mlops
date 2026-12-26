// transpose.cu: Session 7. Transposing a matrix: coalesced reads, scattered writes, and how shared memory fixes it.
// Every block handles one 32 x 32 tile with 32 x 8 threads; each thread moves 4 elements (TILE / ROWS).
#include "lab.h"

constexpr int TILE = 32, ROWS = 8;

// a copy with the same pattern of threads: the best that a transpose can hope for
__global__ void copy(const float *in, float *out, int n) {
    int x = blockIdx.x * TILE + threadIdx.x, y = blockIdx.y * TILE + threadIdx.y;
    for (int j = 0; j < TILE; j += ROWS) out[(y + j) * n + x] = in[(y + j) * n + x];
}

__global__ void transpose_naive(const float *in, float *out, int n) {
    int x = blockIdx.x * TILE + threadIdx.x, y = blockIdx.y * TILE + threadIdx.y;
    /* TODO 7.1: Write in[y + j][x] to out[x][y + j] for j = 0, 8, 16, 24: reads along rows, writes down columns */
}

__global__ void transpose_shared(const float *in, float *out, int n) {
    __shared__ float tile[TILE][TILE];
    /* TODO 7.2: Read a tile along its rows into shared memory; after a barrier, write it out along the rows of out */
}

__global__ void transpose_padded(const float *in, float *out, int n) {
    /* TODO 7.3: The same with one column of padding in the tile, so that a column of the tile spreads over all 32 banks */
}

// the shared-memory bank of element [r][c] of a float tile with `width` columns: banks are 4 bytes wide, 32 of them
int bank(int r, int c, int width) { return (r * width + c) % 32; }

int main() {
    int n = (int)lab_size(8192, 256);                       // n must be a multiple of 32
    size_t bytes = (size_t)n * n * sizeof(float);
    std::vector<float> in((size_t)n * n), out((size_t)n * n);
    for (size_t i = 0; i < in.size(); i++) in[i] = (float)i;
    float *d_in, *d_out;
    CUDA_CHECK(cudaMalloc(&d_in, bytes));
    CUDA_CHECK(cudaMalloc(&d_out, bytes));
    CUDA_CHECK(cudaMemcpy(d_in, in.data(), bytes, cudaMemcpyHostToDevice));
    dim3 grid(n / TILE, n / TILE), block(TILE, ROWS);
    std::printf("transpose of a %d x %d matrix (%.1f MB), %u x %u blocks of %d x %d threads\n", n, n, bytes / 1e6,
                grid.x, grid.y, TILE, ROWS);

    auto run = [&](void (*k)(const float *, float *, int), const char *name, bool is_copy) {
        CUDA_CHECK(cudaMemset(d_out, 0, bytes));
        k<<<grid, block>>>(d_in, d_out, n);
        CUDA_CHECK_LAUNCH();
        CUDA_CHECK(cudaMemcpy(out.data(), d_out, bytes, cudaMemcpyDeviceToHost));
        bool ok = true;
        for (int r = 0; r < n && ok; r++)
            for (int c = 0; c < n; c++)
                if (out[(size_t)r * n + c] != (is_copy ? in[(size_t)r * n + c] : in[(size_t)c * n + r])) { ok = false; break; }
        char what[80];
        std::snprintf(what, sizeof what, "%s: every element in its place", name);
        lab_check(what, ok);
        float ms = lab_time_ms([&] { k<<<grid, block>>>(d_in, d_out, n); });
        lab_report(name, ms, 2.0 * bytes);
    };
    run(copy, "copy (for comparison)", true);
    run(transpose_naive, "naive transpose", false);
    run(transpose_shared, "through shared memory", false);
    run(transpose_padded, "shared memory, padded", false);

    // which banks do the 32 threads of a warp touch when they read column 0 of the tile?
    for (int width : {TILE, TILE + 1}) {
        int used[32] = {0}, worst = 0;
        for (int lane = 0; lane < 32; lane++) worst = std::max(worst, ++used[bank(lane, 0, width)]);
        std::printf("tile of width %d: reading a column touches each bank at most %d time(s): %d-way conflict\n",
                    width, worst, worst);
    }
    CUDA_CHECK(cudaFree(d_in));
    CUDA_CHECK(cudaFree(d_out));
    return lab_finish();
}
