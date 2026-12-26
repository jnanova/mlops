// dense.cu: Session 25. A dense (fully connected) layer with ReLU on the GPU, forward and backward, with cuBLAS for
// the matrix products. All matrices are row-major, as in PyTorch:
//     X: batch x in,   W: out x in,   b: out,   Z = X W^T + b,   Y = relu(Z): batch x out
// cuBLAS is column-major: a row-major matrix, read column-major, is its transpose. So the row-major product
// Z = X W^T is the column-major Z^T = W X^T, and so on for the backward products.
#include "cublas_check.h"

// Y = relu(Y + b[col]), in place, on the batch x out output of the product
__global__ void bias_relu(float *y, const float *b, int batch, int out) {
    /* TODO 25.2: One thread per element: add the bias of its column, then max(0, .) */
}

void forward(cublasHandle_t h, const float *X, const float *W, const float *b, float *Y, int batch, int in, int out) {
    const float one = 1, zero = 0;
    /* TODO 25.1: Y = X W^T with one cublasSgemm: the column-major Y^T (out x batch) = op(W) X^T, op = transpose */
    bias_relu<<<cdiv((long)batch * out, 256), 256>>>(Y, b, batch, out);
}

// dZ = dY where the unit was active (Y > 0), else 0
__global__ void relu_grad(const float *dY, const float *Y, float *dZ, long n) {
    long i = blockIdx.x * (long)blockDim.x + threadIdx.x;
    if (i < n) dZ[i] = Y[i] > 0.0f ? dY[i] : 0.0f;
}

// db[j] = the sum over the batch of dZ[r][j]: one thread per column (neighbouring threads read neighbouring columns)
__global__ void column_sums(const float *dZ, float *db, int batch, int out) {
    /* TODO 25.4: Thread j adds column j of dZ, row by row */
}

// given dY (the gradient of the loss with respect to Y): dW = dZ^T X, dX = dZ W, db = column sums of dZ
void backward(cublasHandle_t h, const float *X, const float *W, const float *Y, const float *dY, float *dZ, float *dW,
              float *dX, float *db, int batch, int in, int out) {
    const float one = 1, zero = 0;
    relu_grad<<<cdiv((long)batch * out, 256), 256>>>(dY, Y, dZ, (long)batch * out);
    /* TODO 25.3: dW (out x in) and dX (batch x in), one cublasSgemm each; think column-major: dW^T = X^T dZ, dX^T = W^T dZ^T */
    column_sums<<<cdiv(out, 128), 128>>>(dZ, db, batch, out);
}

int main() {
    int batch = (int)lab_size(512, 64), in = (int)lab_size(512, 48), out = (int)lab_size(256, 32);
    std::vector<float> X((long)batch * in), W((long)out * in), b(out), G((long)batch * out);
    float a = 1.0f / std::sqrt((float)in);                       // the usual scale of the first weights
    lab_fill(X.data(), X.size(), -1, 1, 31);
    lab_fill(W.data(), W.size(), -a, a, 32);
    lab_fill(b.data(), b.size(), -0.1f, 0.1f, 33);
    lab_fill(G.data(), G.size(), -1, 1, 34);                     // the loss is L = sum of G * Y, so dL/dY = G
    auto gpu_floats = [](size_t n) {
        float *p;
        CUDA_CHECK(cudaMalloc(&p, n * 4));
        return p;
    };
    float *dX_ = gpu_floats(X.size()), *dW_ = gpu_floats(W.size()), *db_ = gpu_floats(out), *dY_ = gpu_floats(G.size());
    float *dZ_ = gpu_floats(G.size()), *dGW = gpu_floats(W.size()), *dGX = gpu_floats(X.size()), *dGb = gpu_floats(out);
    float *dG = gpu_floats(G.size());
    CUDA_CHECK(cudaMemcpy(dX_, X.data(), X.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dW_, W.data(), W.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(db_, b.data(), b.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(dG, G.data(), G.size() * 4, cudaMemcpyHostToDevice));
    cublasHandle_t h;
    CUBLAS_CHECK(cublasCreate(&h));
    forward(h, dX_, dW_, db_, dY_, batch, in, out);
    backward(h, dX_, dW_, dY_, dG, dZ_, dGW, dGX, dGb, batch, in, out);
    CUDA_CHECK_LAUNCH();
    std::vector<float> Y(G.size()), gW(W.size()), gX(X.size()), gb(out);
    CUDA_CHECK(cudaMemcpy(Y.data(), dY_, Y.size() * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(gW.data(), dGW, gW.size() * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(gX.data(), dGX, gX.size() * 4, cudaMemcpyDeviceToHost));
    CUDA_CHECK(cudaMemcpy(gb.data(), dGb, gb.size() * 4, cudaMemcpyDeviceToHost));

    // the same on the CPU, in double
    auto cpu_forward = [&](const std::vector<double> &w, std::vector<double> &y) {
        for (int r = 0; r < batch; r++)
            for (int j = 0; j < out; j++) {
                double z = b[j];
                for (int k = 0; k < in; k++) z += (double)X[(long)r * in + k] * w[(long)j * in + k];
                y[(long)r * out + j] = std::max(z, 0.0);
            }
    };
    std::vector<double> Wd(W.begin(), W.end()), Yd(G.size());
    cpu_forward(Wd, Yd);
    std::vector<float> want_Y(Yd.begin(), Yd.end()), want_gW(W.size(), 0), want_gX(X.size(), 0), want_gb(out, 0);
    for (int r = 0; r < batch; r++)
        for (int j = 0; j < out; j++) {
            if (Yd[(long)r * out + j] <= 0) continue;
            double g = G[(long)r * out + j];
            want_gb[j] += (float)g;
            for (int k = 0; k < in; k++) {
                want_gW[(long)j * in + k] += (float)(g * X[(long)r * in + k]);
                want_gX[(long)r * in + k] += (float)(g * W[(long)j * in + k]);
            }
        }
    lab_check("forward: Y = relu(X W^T + b)", lab_compare(Y.data(), want_Y.data(), Y.size(), 1e-4f, 1e-5f) == 0);
    lab_check("backward: dW = dZ^T X", lab_compare(gW.data(), want_gW.data(), gW.size(), 1e-4f, 1e-4f) == 0);
    lab_check("backward: dX = dZ W", lab_compare(gX.data(), want_gX.data(), gX.size(), 1e-4f, 1e-4f) == 0);
    lab_check("backward: db = column sums of dZ", lab_compare(gb.data(), want_gb.data(), out, 1e-4f, 1e-4f) == 0);

    // a gradient check: change one weight a little, and see how much the loss changes, against dW
    double worst = 0;
    for (long e : {0L, (long)W.size() / 3, (long)W.size() - 1}) {
        const double eps = 1e-5;            // small, so that no unit crosses 0 (the kink of ReLU)
        double loss[2];
        for (int s = 0; s < 2; s++) {
            std::vector<double> w2 = Wd, y2(G.size());
            w2[e] += s ? eps : -eps;
            cpu_forward(w2, y2);
            loss[s] = 0;
            for (size_t i = 0; i < y2.size(); i++) loss[s] += G[i] * y2[i];
        }
        double numeric = (loss[1] - loss[0]) / (2 * eps);
        worst = std::max(worst, std::fabs(numeric - gW[e]) / std::max(1.0, std::fabs(numeric)));
    }
    char what[80];
    std::snprintf(what, sizeof what, "gradient check of 3 weights: error %.1e", worst);
    lab_check(what, worst < 1e-3);
    float ms_f = lab_time_ms([&] { forward(h, dX_, dW_, db_, dY_, batch, in, out); });
    float ms_b = lab_time_ms([&] { backward(h, dX_, dW_, dY_, dG, dZ_, dGW, dGX, dGb, batch, in, out); });
    lab_report("forward", ms_f, 0, 2.0 * batch * in * out);
    lab_report("backward", ms_b, 0, 4.0 * batch * in * out);
    CUBLAS_CHECK(cublasDestroy(h));
    for (float *p : {dX_, dW_, db_, dY_, dZ_, dGW, dGX, dGb, dG}) CUDA_CHECK(cudaFree(p));
    return lab_finish();
}
