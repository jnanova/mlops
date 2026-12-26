// scan.cu: Session 14. Prefix sums (scans) in a block and across blocks, and stream compaction with them.
#include "lab.h"

// 1. Hillis-Steele: an inclusive scan of one block of n <= 1024 elements, with two buffers in shared memory
__global__ void scan_hillis_steele(const int *in, int *out, int n) {
    __shared__ int buf[2][1024];
    int t = threadIdx.x, cur = 0;
    buf[0][t] = t < n ? in[t] : 0;
    __syncthreads();
    /* TODO 14.1: For d = 1, 2, 4, ...: element t becomes itself plus element t - d (if t >= d), into the other buffer */
    if (t < n) out[t] = buf[cur][t];
}

// 2. Blelloch: a work-efficient EXCLUSIVE scan of 2 * blockDim.x elements per block (blockDim.x a power of 2).
// Each block scans its own part of in; if sums != nullptr, it also writes the total of its part to sums[block].
__global__ void scan_blelloch(const int *in, int *out, int n, int *sums) {
    extern __shared__ int s[];
    int t = threadIdx.x, m = 2 * blockDim.x, base = blockIdx.x * m;
    s[2 * t] = base + 2 * t < n ? in[base + 2 * t] : 0;
    s[2 * t + 1] = base + 2 * t + 1 < n ? in[base + 2 * t + 1] : 0;
    int offset = 1;
    /* TODO 14.2: The up-sweep: build sums in a tree, in place, for d = m/2, m/4, ..., 1 active threads */
    if (t == 0) {
        if (sums) sums[blockIdx.x] = s[m - 1];
        s[m - 1] = 0;
    }
    /* TODO 14.3: The down-sweep: for d = 1, 2, ..., m/2: pass each sum to the right child, the left child's to the left */
    __syncthreads();
    if (base + 2 * t < n) out[base + 2 * t] = s[2 * t];
    if (base + 2 * t + 1 < n) out[base + 2 * t + 1] = s[2 * t + 1];
}

__global__ void add_offsets(int *out, int n, const int *offsets) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;              // blocks of 2 * blockDim.x elements, as above
    int b = i / (2 * blockDim.x);
    if (i < n) out[i] += offsets[b];
}

// 3. an exclusive scan of any n up to (2 * 1024)^2: scan the blocks, scan the blocks' totals, add them back
void scan_large(const int *d_in, int *d_out, int n, int *d_sums, int *d_offsets) {
    const int T = 1024, M = 2 * T;
    int blocks = cdiv(n, M);
    scan_blelloch<<<blocks, T, M * sizeof(int)>>>(d_in, d_out, n, d_sums);
    scan_blelloch<<<1, T, M * sizeof(int)>>>(d_sums, d_offsets, blocks, nullptr);
    add_offsets<<<cdiv(n, T), T>>>(d_out, n, d_offsets);
}

// 4. stream compaction: copy the positive elements of in to out, in their order
__global__ void flag_positive(const int *in, int *flags, int n) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) flags[i] = in[i] > 0;
}
__global__ void scatter_positive(const int *in, const int *flags, const int *pos, int *out, int n) {
    /* TODO 14.4: Every element with a flag goes to out[pos[i]], where pos is the exclusive scan of the flags */
}

int main() {
    // 1 and 2: one block
    int nb = 1000;
    std::vector<int> a(nb), r(nb);
    LabRng rng(14);
    for (int &v : a) v = rng.below(10);
    int *d_a, *d_r;
    CUDA_CHECK(cudaMalloc(&d_a, nb * 4));
    CUDA_CHECK(cudaMalloc(&d_r, nb * 4));
    CUDA_CHECK(cudaMemcpy(d_a, a.data(), nb * 4, cudaMemcpyHostToDevice));
    scan_hillis_steele<<<1, 1024>>>(d_a, d_r, nb);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(r.data(), d_r, nb * 4, cudaMemcpyDeviceToHost));
    bool ok = true;
    for (int i = 0, s = 0; i < nb; i++) { s += a[i]; ok = ok && r[i] == s; }
    lab_check("Hillis-Steele inclusive scan of 1,000 elements", ok);
    scan_blelloch<<<1, 512, 1024 * sizeof(int)>>>(d_a, d_r, nb, nullptr);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(r.data(), d_r, nb * 4, cudaMemcpyDeviceToHost));
    ok = true;
    for (int i = 0, s = 0; i < nb; i++) { ok = ok && r[i] == s; s += a[i]; }
    lab_check("Blelloch exclusive scan of 1,000 elements", ok);

    // 3: a large scan
    int n = (int)lab_size(1 << 22, 50000);
    std::vector<int> x(n), y(n);
    for (int &v : x) v = rng.below(21) - 10;                       // from -10 to 10
    int *d_x, *d_y, *d_sums, *d_off, *d_flags, *d_pos, *d_out;
    CUDA_CHECK(cudaMalloc(&d_x, n * 4));
    CUDA_CHECK(cudaMalloc(&d_y, n * 4));
    CUDA_CHECK(cudaMalloc(&d_flags, n * 4));
    CUDA_CHECK(cudaMalloc(&d_pos, n * 4));
    CUDA_CHECK(cudaMalloc(&d_out, n * 4));
    CUDA_CHECK(cudaMalloc(&d_sums, 2048 * 4));
    CUDA_CHECK(cudaMalloc(&d_off, 2048 * 4));
    CUDA_CHECK(cudaMemcpy(d_x, x.data(), n * 4, cudaMemcpyHostToDevice));
    scan_large(d_x, d_y, n, d_sums, d_off);
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(y.data(), d_y, n * 4, cudaMemcpyDeviceToHost));
    ok = true;
    long s = 0;
    for (int i = 0; i < n; i++) { ok = ok && y[i] == s; s += x[i]; }
    std::printf("scan of %d elements in %d blocks of 2,048\n", n, cdiv(n, 2048));
    lab_check("exclusive scan across blocks", ok);
    lab_report("scan across blocks", lab_time_ms([&] { scan_large(d_x, d_y, n, d_sums, d_off); }), 8.0 * n);

    // 4: compaction of the positive elements
    flag_positive<<<cdiv(n, 256), 256>>>(d_x, d_flags, n);
    scan_large(d_flags, d_pos, n, d_sums, d_off);
    scatter_positive<<<cdiv(n, 256), 256>>>(d_x, d_flags, d_pos, d_out, n);
    CUDA_CHECK_LAUNCH();
    int last_pos, last_flag;
    CUDA_CHECK(cudaMemcpy(&last_pos, d_pos + n - 1, 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(&last_flag, d_flags + n - 1, 4, cudaMemcpyDeviceToHost));
    int kept = last_pos + last_flag;                               // how many elements were kept
    std::vector<int> out(std::max(kept, 1)), want;
    for (int v : x) if (v > 0) want.push_back(v);
    if (kept > 0) CUDA_CHECK(cudaMemcpy(out.data(), d_out, kept * 4, cudaMemcpyDeviceToHost));
    std::printf("positive elements kept: %d of %d (CPU: %zu)\n", kept, n, want.size());
    lab_check("compaction keeps the positive elements in order",
              kept == (int)want.size() && std::equal(want.begin(), want.end(), out.begin()));
    for (int *p : {d_a, d_r, d_x, d_y, d_flags, d_pos, d_out, d_sums, d_off}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
