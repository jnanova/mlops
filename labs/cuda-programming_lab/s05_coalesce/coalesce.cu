// coalesce.cu: Session 5. How the pattern of addresses of a warp decides the speed of global memory.
#include "lab.h"

// copy n elements, taking every stride-th element of in: out[i] = in[i * stride]
__global__ void copy_stride(const float *in, float *out, int n, int stride) {
    /* TODO 5.1: One thread per element of out: copy in[i * stride] to out[i], for i < n */
}

// copy n elements starting offset elements into in: out[i] = in[i + offset]
__global__ void copy_offset(const float *in, float *out, int n, int offset) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) out[i] = in[i + offset];
}

// particles, as an array of structures (AoS) and as a structure of arrays (SoA)
struct Particle { float x, y, z, vx, vy, vz, mass, charge; };          // 32 bytes
struct Particles { float *x, *y, *z, *vx, *vy, *vz, *mass, *charge; };

__global__ void move_aos(Particle *p, int n, float dt) {
    int i = blockIdx.x * blockDim.x + threadIdx.x;
    if (i < n) {
        p[i].x += p[i].vx * dt;
        p[i].y += p[i].vy * dt;
        p[i].z += p[i].vz * dt;
    }
}

__global__ void move_soa(Particles p, int n, float dt) {
    /* TODO 5.2: The same move for the structure of arrays: x[i] += vx[i] * dt, and the same for y and z */
}

int main() {
    int n = (int)lab_size(1 << 24, 1 << 14);
    const int max_stride = 32;
    float *d_in, *d_out;
    CUDA_CHECK(cudaMalloc(&d_in, (size_t)n * max_stride * sizeof(float)));
    CUDA_CHECK(cudaMalloc(&d_out, (size_t)n * sizeof(float)));
    std::vector<float> in((size_t)n * max_stride), out(n);
    for (size_t i = 0; i < in.size(); i++) in[i] = (float)(i % 1000003);
    CUDA_CHECK(cudaMemcpy(d_in, in.data(), in.size() * 4, cudaMemcpyHostToDevice));

    std::printf("copies of %d floats (%.1f MB read and written); only the floats copied are counted\n", n, 8.0 * n / 1e6);
    bool ok = true;
    for (int s : {1, 2, 4, 8, 16, 32}) {
        float ms = lab_time_ms([&] { copy_stride<<<cdiv(n, 256), 256>>>(d_in, d_out, n, s); });
        CUDA_CHECK(cudaMemcpy(out.data(), d_out, (size_t)n * 4, cudaMemcpyDeviceToHost));
        for (int i = 0; i < n; i += 97) ok = ok && out[i] == in[(size_t)i * s];
        char what[64];
        std::snprintf(what, sizeof what, "stride %2d", s);
        lab_report(what, ms, 8.0 * n);
    }
    lab_check("strided copies take the right elements", ok);
    ok = true;
    for (int off : {0, 1, 8, 16, 32}) {
        float ms = lab_time_ms([&] { copy_offset<<<cdiv(n, 256), 256>>>(d_in, d_out, n, off); });
        CUDA_CHECK(cudaMemcpy(out.data(), d_out, (size_t)n * 4, cudaMemcpyDeviceToHost));
        for (int i = 0; i < n; i += 97) ok = ok && out[i] == in[(size_t)i + off];
        char what[64];
        std::snprintf(what, sizeof what, "offset %2d", off);
        lab_report(what, ms, 8.0 * n);
    }
    lab_check("offset copies take the right elements", ok);
    CUDA_CHECK(cudaFree(d_in));
    CUDA_CHECK(cudaFree(d_out));

    // particles: the same positions and velocities in both layouts
    int np = (int)lab_size(1 << 22, 1 << 12);
    std::vector<Particle> h(np);
    LabRng r(5);
    for (auto &q : h) q = {r.uniform(), r.uniform(), r.uniform(), r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1), 1, 0};
    Particle *d_aos;
    CUDA_CHECK(cudaMalloc(&d_aos, np * sizeof(Particle)));
    CUDA_CHECK(cudaMemcpy(d_aos, h.data(), np * sizeof(Particle), cudaMemcpyHostToDevice));
    Particles soa;
    float **fields[] = {&soa.x, &soa.y, &soa.z, &soa.vx, &soa.vy, &soa.vz, &soa.mass, &soa.charge};
    for (int f = 0; f < 8; f++) {
        std::vector<float> col(np);
        for (int i = 0; i < np; i++) col[i] = (&h[i].x)[f];
        CUDA_CHECK(cudaMalloc(fields[f], np * sizeof(float)));
        CUDA_CHECK(cudaMemcpy(*fields[f], col.data(), np * sizeof(float), cudaMemcpyHostToDevice));
    }
    const float dt = 0.01f;
    move_aos<<<cdiv(np, 256), 256>>>(d_aos, np, dt);
    move_soa<<<cdiv(np, 256), 256>>>(soa, np, dt);
    CUDA_CHECK_LAUNCH();
    std::vector<Particle> a(np);
    std::vector<float> sx(np), sz(np);
    CUDA_CHECK(cudaMemcpy(a.data(), d_aos, np * sizeof(Particle), cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(sx.data(), soa.x, np * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(sz.data(), soa.z, np * 4, cudaMemcpyDeviceToHost));
    long bad = 0;
    for (int i = 0; i < np; i++) bad += a[i].x != sx[i] || a[i].z != sz[i] || a[i].x != h[i].x + h[i].vx * dt;
    lab_check("AoS and SoA give the same positions after one step", bad == 0);
    // the bytes that are needed: 6 floats read and 3 written per particle
    float ms_aos = lab_time_ms([&] { move_aos<<<cdiv(np, 256), 256>>>(d_aos, np, dt); });
    float ms_soa = lab_time_ms([&] { move_soa<<<cdiv(np, 256), 256>>>(soa, np, dt); });
    lab_report("move, array of structures", ms_aos, 36.0 * np);
    lab_report("move, structure of arrays", ms_soa, 36.0 * np);
    CUDA_CHECK(cudaFree(d_aos));
    for (int f = 0; f < 8; f++) CUDA_CHECK(cudaFree(*fields[f]));
    return lab_finish();
}
