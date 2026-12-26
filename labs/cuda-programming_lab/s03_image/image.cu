// image.cu: Session 3. Two-dimensional grids: turn a colour picture into a grey one, and make its negative.
//   ./image        writes grey.pgm and negative.pgm, to look at with any image viewer
#include "lab.h"

// one thread for each pixel (x, y); rgb holds 3 bytes per pixel, row after row
__global__ void rgb_to_grey(const unsigned char *rgb, unsigned char *grey, int w, int h) {
    /* TODO 3.1: Find the pixel (x, y) of this thread; if it is inside the picture, write its grey value */
}

// a grid-stride loop: any grid covers any n; each thread takes every (blockDim.x * gridDim.x)-th element
__global__ void negative(const unsigned char *in, unsigned char *out, int n) {
    /* TODO 3.2: Write out[i] = 255 - in[i] for every i that belongs to this thread, with a grid-stride loop */
}

int main() {
    int w = (int)lab_size(3840, 640), h = (int)lab_size(2160, 360);        // 4K (UHD), or a small picture
    int n = w * h;
    std::vector<unsigned char> rgb = lab_test_picture(w, h), grey(n), neg(n), want(n);
    for (int i = 0; i < n; i++) want[i] = (unsigned char)((77 * rgb[3 * i] + 150 * rgb[3 * i + 1] + 29 * rgb[3 * i + 2] + 128) >> 8);
    std::printf("image: %d x %d pixels\n", w, h);

    unsigned char *d_rgb, *d_grey, *d_neg;
    CUDA_CHECK(cudaMalloc(&d_rgb, 3 * n));
    CUDA_CHECK(cudaMalloc(&d_grey, n));
    CUDA_CHECK(cudaMalloc(&d_neg, n));
    CUDA_CHECK(cudaMemcpy(d_rgb, rgb.data(), 3 * n, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(d_grey, 0, n));

    dim3 block(16, 16), grid(1, 1);
    /* TODO 3.3: Choose the grid of 16 x 16 blocks that covers all w x h pixels, and launch rgb_to_grey */
    std::printf("grid: %u x %u blocks of %u x %u threads\n", grid.x, grid.y, block.x, block.y);
    CUDA_CHECK(cudaMemcpy(grey.data(), d_grey, n, cudaMemcpyDeviceToHost));
    long bad = 0;
    for (int i = 0; i < n; i++) bad += grey[i] != want[i];
    lab_check("grey picture equal to the CPU's", bad == 0);

    int sms;
    CUDA_CHECK(cudaDeviceGetAttribute(&sms, cudaDevAttrMultiProcessorCount, 0));
    negative<<<4 * sms, 256>>>(d_grey, d_neg, n);              // far fewer threads than pixels
    CUDA_CHECK_LAUNCH();
    CUDA_CHECK(cudaMemcpy(neg.data(), d_neg, n, cudaMemcpyDeviceToHost));
    bad = 0;
    for (int i = 0; i < n; i++) bad += neg[i] != 255 - want[i];
    lab_check("negative with a grid-stride loop (4 blocks per SM)", bad == 0);

    // the shape of the block: the same 256 threads, arranged in different ways
    int shapes[][2] = {{256, 1}, {64, 4}, {32, 8}, {16, 16}, {8, 32}, {1, 256}};
    for (auto &s : shapes) {
        dim3 b(s[0], s[1]);
        dim3 g = dim3(cdiv(w, b.x), cdiv(h, b.y));
        float ms = lab_time_ms([&] { rgb_to_grey<<<g, b>>>(d_rgb, d_grey, w, h); });
        char what[64];
        std::snprintf(what, sizeof what, "rgb_to_grey, blocks of %3d x %3d", s[0], s[1]);
        lab_report(what, ms, 4.0 * n);
    }
    lab_write_pgm("grey.pgm", grey.data(), w, h);
    lab_write_pgm("negative.pgm", neg.data(), w, h);
    CUDA_CHECK(cudaFree(d_rgb));
    CUDA_CHECK(cudaFree(d_grey));
    CUDA_CHECK(cudaFree(d_neg));
    return lab_finish();
}
