// conv2d.cu: Session 9. Blurring a picture: a 2D convolution with its mask in constant memory, then with tiles.
//   ./conv2d        writes blur.pgm
#include "lab.h"

constexpr int R = 3, MW = 2 * R + 1;          // a 7 x 7 mask
constexpr int B = 16;                         // blocks of 16 x 16 threads, one output pixel each
__constant__ float c_mask[MW * MW];           // read by every thread of every block: constant memory

__device__ __host__ inline int clampi(int v, int lo, int hi) { return v < lo ? lo : (v > hi ? hi : v); }

__global__ void conv_naive(const float *in, float *out, int w, int h) {
    /* TODO 9.2: One thread per output pixel: add up the 7 x 7 neighbourhood times the mask; clamp at the edges */
}

__global__ void conv_tiled(const float *in, float *out, int w, int h) {
    __shared__ float tile[B + 2 * R][B + 2 * R];       // the block's 16 x 16 pixels and a halo of 3 on every side
    int x0 = blockIdx.x * B - R, y0 = blockIdx.y * B - R;  // the top-left pixel of the tile
    /* TODO 9.3: Load the 22 x 22 tile with the 256 threads (each loads up to 2 pixels), then wait for all of them */
    int x = blockIdx.x * B + threadIdx.x, y = blockIdx.y * B + threadIdx.y;
    if (x >= w || y >= h) return;
    float s = 0;
    for (int dy = 0; dy < MW; dy++)
        for (int dx = 0; dx < MW; dx++) s += c_mask[dy * MW + dx] * tile[threadIdx.y + dy][threadIdx.x + dx];
    out[y * w + x] = s;
}

int main() {
    int w = (int)lab_size(3840, 320), h = (int)lab_size(2160, 200);
    int n = w * h;
    std::vector<unsigned char> rgb = lab_test_picture(w, h);
    std::vector<float> in(n), out(n), want(n);
    for (int i = 0; i < n; i++) in[i] = (77 * rgb[3 * i] + 150 * rgb[3 * i + 1] + 29 * rgb[3 * i + 2]) / 256.0f;
    // a Gaussian mask with sigma = 1.5, scaled so that its weights add up to 1
    float mask[MW * MW], total = 0;
    for (int dy = -R; dy <= R; dy++)
        for (int dx = -R; dx <= R; dx++) total += mask[(dy + R) * MW + dx + R] = std::exp(-(dx * dx + dy * dy) / (2 * 1.5f * 1.5f));
    for (float &m : mask) m /= total;
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            float s = 0;
            for (int dy = -R; dy <= R; dy++)
                for (int dx = -R; dx <= R; dx++)
                    s += mask[(dy + R) * MW + dx + R] * in[clampi(y + dy, 0, h - 1) * w + clampi(x + dx, 0, w - 1)];
            want[y * w + x] = s;
        }
    float *d_in, *d_out;
    CUDA_CHECK(cudaMalloc(&d_in, n * 4));
    CUDA_CHECK(cudaMalloc(&d_out, n * 4));
    CUDA_CHECK(cudaMemcpy(d_in, in.data(), n * 4, cudaMemcpyHostToDevice));
    /* TODO 9.1: Copy the mask from the host into the constant memory c_mask */
    dim3 block(B, B), grid(cdiv(w, B), cdiv(h, B));
    std::printf("conv2d: %d x %d pixels, mask %d x %d\n", w, h, MW, MW);
    for (int k = 0; k < 2; k++) {
        CUDA_CHECK(cudaMemset(d_out, 0, n * 4));
        auto launch = [&] {
            if (k == 0) conv_naive<<<grid, block>>>(d_in, d_out, w, h);
            else conv_tiled<<<grid, block>>>(d_in, d_out, w, h);
        };
        launch();
        CUDA_CHECK_LAUNCH();
        CUDA_CHECK(cudaMemcpy(out.data(), d_out, n * 4, cudaMemcpyDeviceToHost));
        lab_check(k == 0 ? "naive convolution equal to the CPU's" : "tiled convolution equal to the CPU's",
                  lab_compare(out.data(), want.data(), n, 1e-5f, 1e-3f) == 0);
        lab_report(k == 0 ? "naive (global memory)" : "tiled (shared memory)", lab_time_ms(launch), 8.0 * n,
                   2.0 * MW * MW * n);
    }
    std::vector<unsigned char> img(n);
    for (int i = 0; i < n; i++) img[i] = (unsigned char)clampi((int)(out[i] + 0.5f), 0, 255);
    lab_write_pgm("blur.pgm", img.data(), w, h);
    CUDA_CHECK(cudaFree(d_in));
    CUDA_CHECK(cudaFree(d_out));
    return lab_finish();
}
