// train.cu: Session 28. Training a small neural network on the GPU, every step written by hand:
// 2 inputs -> 64 ReLU units -> 64 ReLU units -> 3 classes, on points of three interleaved spirals,
// with full-batch gradient descent. The layers come from nn.cuh (Sessions 25 and 26).
#include "nn.cuh"

// w = w - lr g, for one tensor of n parameters
__global__ void sgd(float *w, const float *g, long n, float lr) {
    /* TODO 28.1: One thread per parameter */
}

// *correct += the number of rows whose largest score is at the right class
__global__ void count_correct(const float *z, const int *labels, int rows, int cols, int *correct) {
    /* TODO 28.3: One thread per row: the class with the largest score (the first, on a tie); add 1 if it is the label */
}

// points of three spirals, with some noise: n per class
void spiral(int n, uint64_t seed, std::vector<float> &x, std::vector<int> &y) {
    LabRng rng(seed);
    x.clear();
    y.clear();
    for (int c = 0; c < 3; c++)
        for (int i = 0; i < n; i++) {
            float r = (float)i / (n - 1), t = 4.0f * c + 4.0f * i / (n - 1) + 0.2f * rng.normal();
            x.push_back(r * std::sin(t));
            x.push_back(r * std::cos(t));
            y.push_back(c);
        }
}

constexpr int L = 3, SIZES[L + 1] = {2, 64, 64, 3};

struct Net {
    float *W[L], *b[L], *dW[L], *db[L];         // parameters and their gradients
    float *H[L + 1], *dH[L + 1];                // H[0] = the inputs; H[l + 1] = the output of layer l; dH: gradients
    int *labels, *correct;
    float *loss;
    int batch;
};

float *gpu_floats(long n) {
    float *p;
    CUDA_CHECK(cudaMalloc(&p, n * 4));
    CUDA_CHECK(cudaMemset(p, 0, n * 4));
    return p;
}

void forward(cublasHandle_t h, Net &net) {
    for (int l = 0; l < L; l++)
        linear_forward(h, net.H[l], net.W[l], net.b[l], net.H[l + 1], net.batch, SIZES[l], SIZES[l + 1], l < L - 1);
}

// one step of gradient descent on the whole batch; the loss of the batch is added to *net.loss
void train_step(cublasHandle_t h, Net &net, float lr) {
    int B = net.batch;
    forward(h, net);
    softmax_xent<<<cdiv((long)B * 32, 256), 256>>>(net.H[L], net.labels, net.dH[L], net.loss, B, SIZES[L]);
    /* TODO 28.2: Backward from dH[L] (the gradient of the scores) through the layers l = L-1 to 0; then one sgd per W and b */
}

// the accuracy of the network on the points x with classes y
double accuracy(cublasHandle_t h, Net &net, const std::vector<float> &x, const std::vector<int> &y) {
    CUDA_CHECK(cudaMemcpy(net.H[0], x.data(), x.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(net.labels, y.data(), y.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemset(net.correct, 0, 4));
    forward(h, net);
    count_correct<<<cdiv(net.batch, 256), 256>>>(net.H[L], net.labels, net.batch, SIZES[L], net.correct);
    CUDA_CHECK_LAUNCH();
    int correct;
    CUDA_CHECK(cudaMemcpy(&correct, net.correct, 4, cudaMemcpyDeviceToHost));
    return (double)correct / net.batch;
}

int main() {
    int per_class = (int)lab_size(1000, 100), epochs = (int)lab_size(2000, 400);
    const float lr = 0.5f;
    std::vector<float> x, xt;
    std::vector<int> y, yt;
    spiral(per_class, 28, x, y);                 // training points
    spiral(per_class, 29, xt, yt);               // new points, for testing
    Net net;
    net.batch = 3 * per_class;
    LabRng rng(30);
    for (int l = 0; l < L; l++) {
        long nw = (long)SIZES[l] * SIZES[l + 1];
        std::vector<float> w(nw);
        float a = std::sqrt(6.0f / SIZES[l]);    // He initialisation, for ReLU layers
        for (float &v : w) v = rng.uniform(-a, a);
        net.W[l] = gpu_floats(nw);
        net.dW[l] = gpu_floats(nw);
        net.b[l] = gpu_floats(SIZES[l + 1]);     // biases start at 0
        net.db[l] = gpu_floats(SIZES[l + 1]);
        CUDA_CHECK(cudaMemcpy(net.W[l], w.data(), nw * 4, cudaMemcpyHostToDevice));
    }
    for (int l = 0; l <= L; l++) {
        net.H[l] = gpu_floats((long)net.batch * SIZES[l]);
        net.dH[l] = gpu_floats((long)net.batch * SIZES[l]);
    }
    CUDA_CHECK(cudaMalloc(&net.labels, net.batch * 4));
    CUDA_CHECK(cudaMalloc(&net.correct, 4));
    net.loss = gpu_floats(1);
    cublasHandle_t h;
    CUBLAS_CHECK(cublasCreate(&h));

    std::printf("training on %d points of 3 spirals, %d epochs, learning rate %.1f\n", net.batch, epochs, lr);
    double acc0 = accuracy(h, net, x, y);
    std::printf("%8s %10s\n", "epoch", "loss");
    CUDA_CHECK(cudaMemcpy(net.H[0], x.data(), x.size() * 4, cudaMemcpyHostToDevice));
    CUDA_CHECK(cudaMemcpy(net.labels, y.data(), y.size() * 4, cudaMemcpyHostToDevice));
    float first = 0, last = 0;
    GpuTimer t;
    t.start();
    for (int e = 1; e <= epochs; e++) {
        CUDA_CHECK(cudaMemsetAsync(net.loss, 0, 4));
        train_step(h, net, lr);
        if (e == 1 || e % (epochs / 8) == 0) {   // reading the loss waits for the GPU: only now and then
            CUDA_CHECK(cudaMemcpy(&last, net.loss, 4, cudaMemcpyDeviceToHost));
            if (e == 1) first = last;
            std::printf("%8d %10.4f\n", e, last);
        }
    }
    float ms = t.stop();
    CUDA_CHECK_LAUNCH();
    double acc = accuracy(h, net, x, y), acc_test = accuracy(h, net, xt, yt);
    std::printf("accuracy: %.1f%% before training, %.1f%% after, %.1f%% on new points\n", 100 * acc0, 100 * acc,
                100 * acc_test);
    lab_check("the loss fell to a tenth or less", std::isfinite(last) && last < first / 10);
    lab_check("training accuracy above 95%", acc > 0.95);
    lab_check("accuracy on new points above 90%", acc_test > 0.90);
    lab_report("training", ms);
    CUBLAS_CHECK(cublasDestroy(h));
    return lab_finish();
}
