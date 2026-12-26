// cudasim: the part of cuDNN that the lab programs use, for the emulator: a forward convolution of float tensors in
// NCHW layout (cross-correlation, as in deep learning), with padding, stride and dilation. The names, types and
// arguments are those of cuDNN 9 (whose legacy convolution API this is); the emulator computes the convolution
// directly, whatever algorithm is asked for, and needs no workspace.
#pragma once
#include "cudasim.h"
typedef enum { CUDNN_STATUS_SUCCESS = 0, CUDNN_STATUS_NOT_INITIALIZED = 1001, CUDNN_STATUS_BAD_PARAM = 2000,
               CUDNN_STATUS_NOT_SUPPORTED = 3000 } cudnnStatus_t;
typedef enum { CUDNN_DATA_FLOAT = 0, CUDNN_DATA_DOUBLE = 1, CUDNN_DATA_HALF = 2 } cudnnDataType_t;
typedef enum { CUDNN_TENSOR_NCHW = 0, CUDNN_TENSOR_NHWC = 1 } cudnnTensorFormat_t;
typedef enum { CUDNN_CONVOLUTION = 0, CUDNN_CROSS_CORRELATION = 1 } cudnnConvolutionMode_t;
typedef enum { CUDNN_DEFAULT_MATH = 0, CUDNN_TENSOR_OP_MATH = 1, CUDNN_TENSOR_OP_MATH_ALLOW_CONVERSION = 2,
               CUDNN_FMA_MATH = 3 } cudnnMathType_t;
typedef enum { CUDNN_CONVOLUTION_FWD_ALGO_IMPLICIT_GEMM = 0, CUDNN_CONVOLUTION_FWD_ALGO_IMPLICIT_PRECOMP_GEMM = 1,
               CUDNN_CONVOLUTION_FWD_ALGO_GEMM = 2, CUDNN_CONVOLUTION_FWD_ALGO_DIRECT = 3,
               CUDNN_CONVOLUTION_FWD_ALGO_FFT = 4, CUDNN_CONVOLUTION_FWD_ALGO_FFT_TILING = 5,
               CUDNN_CONVOLUTION_FWD_ALGO_WINOGRAD = 6, CUDNN_CONVOLUTION_FWD_ALGO_WINOGRAD_NONFUSED = 7
             } cudnnConvolutionFwdAlgo_t;
struct cudnnContext { cudaStream_t stream; };
struct cudnnTensorStruct { int n, c, h, w; };
struct cudnnFilterStruct { int k, c, h, w; };
struct cudnnConvolutionStruct { int ph, pw, u, v, dh, dw; cudnnConvolutionMode_t mode; };
typedef cudnnContext *cudnnHandle_t;
typedef cudnnTensorStruct *cudnnTensorDescriptor_t;
typedef cudnnFilterStruct *cudnnFilterDescriptor_t;
typedef cudnnConvolutionStruct *cudnnConvolutionDescriptor_t;
inline const char *cudnnGetErrorString(cudnnStatus_t s) {
    switch (s) {
    case CUDNN_STATUS_SUCCESS: return "CUDNN_STATUS_SUCCESS";
    case CUDNN_STATUS_NOT_INITIALIZED: return "CUDNN_STATUS_NOT_INITIALIZED";
    case CUDNN_STATUS_BAD_PARAM: return "CUDNN_STATUS_BAD_PARAM";
    default: return "CUDNN_STATUS_NOT_SUPPORTED";
    }
}
inline cudnnStatus_t cudnnCreate(cudnnHandle_t *h) { *h = new cudnnContext{nullptr}; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnDestroy(cudnnHandle_t h) { delete h; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnSetStream(cudnnHandle_t h, cudaStream_t s) { h->stream = s; return CUDNN_STATUS_SUCCESS; }
inline size_t cudnnGetVersion() { return 90501; }
inline cudnnStatus_t cudnnCreateTensorDescriptor(cudnnTensorDescriptor_t *d) { *d = new cudnnTensorStruct{}; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnDestroyTensorDescriptor(cudnnTensorDescriptor_t d) { delete d; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnSetTensor4dDescriptor(cudnnTensorDescriptor_t d, cudnnTensorFormat_t f, cudnnDataType_t t,
                                                int n, int c, int h, int w) {
    if (f != CUDNN_TENSOR_NCHW || t != CUDNN_DATA_FLOAT) return CUDNN_STATUS_NOT_SUPPORTED;
    if (n < 1 || c < 1 || h < 1 || w < 1) return CUDNN_STATUS_BAD_PARAM;
    *d = {n, c, h, w};
    return CUDNN_STATUS_SUCCESS;
}
inline cudnnStatus_t cudnnCreateFilterDescriptor(cudnnFilterDescriptor_t *d) { *d = new cudnnFilterStruct{}; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnDestroyFilterDescriptor(cudnnFilterDescriptor_t d) { delete d; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnSetFilter4dDescriptor(cudnnFilterDescriptor_t d, cudnnDataType_t t, cudnnTensorFormat_t f,
                                                int k, int c, int h, int w) {
    if (f != CUDNN_TENSOR_NCHW || t != CUDNN_DATA_FLOAT) return CUDNN_STATUS_NOT_SUPPORTED;
    if (k < 1 || c < 1 || h < 1 || w < 1) return CUDNN_STATUS_BAD_PARAM;
    *d = {k, c, h, w};
    return CUDNN_STATUS_SUCCESS;
}
inline cudnnStatus_t cudnnCreateConvolutionDescriptor(cudnnConvolutionDescriptor_t *d) { *d = new cudnnConvolutionStruct{}; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnDestroyConvolutionDescriptor(cudnnConvolutionDescriptor_t d) { delete d; return CUDNN_STATUS_SUCCESS; }
inline cudnnStatus_t cudnnSetConvolution2dDescriptor(cudnnConvolutionDescriptor_t d, int ph, int pw, int u, int v,
                                                     int dh, int dw, cudnnConvolutionMode_t m, cudnnDataType_t t) {
    if (ph < 0 || pw < 0 || u < 1 || v < 1 || dh < 1 || dw < 1) return CUDNN_STATUS_BAD_PARAM;
    if (t != CUDNN_DATA_FLOAT) return CUDNN_STATUS_NOT_SUPPORTED;
    *d = {ph, pw, u, v, dh, dw, m};
    return CUDNN_STATUS_SUCCESS;
}
// the emulator always computes in float (as CUDNN_FMA_MATH); the math type is only checked
inline cudnnStatus_t cudnnSetConvolutionMathType(cudnnConvolutionDescriptor_t, cudnnMathType_t m) {
    return m >= CUDNN_DEFAULT_MATH && m <= CUDNN_FMA_MATH ? CUDNN_STATUS_SUCCESS : CUDNN_STATUS_BAD_PARAM;
}
inline cudnnStatus_t cudnnGetConvolution2dForwardOutputDim(const cudnnConvolutionDescriptor_t cd,
                                                           const cudnnTensorDescriptor_t x,
                                                           const cudnnFilterDescriptor_t w, int *n, int *c, int *h, int *wd) {
    if (x->n < 1 || w->k < 1 || cd->u < 1 || cd->v < 1 || cd->dh < 1 || cd->dw < 1 || x->c != w->c)
        return CUDNN_STATUS_BAD_PARAM;                 // a descriptor that was never set, or shapes that do not match
    *n = x->n; *c = w->k;
    *h = 1 + (x->h + 2 * cd->ph - (((w->h - 1) * cd->dh) + 1)) / cd->u;
    *wd = 1 + (x->w + 2 * cd->pw - (((w->w - 1) * cd->dw) + 1)) / cd->v;
    return (*h > 0 && *wd > 0) ? CUDNN_STATUS_SUCCESS : CUDNN_STATUS_BAD_PARAM;
}
inline cudnnStatus_t cudnnGetConvolutionForwardWorkspaceSize(cudnnHandle_t, const cudnnTensorDescriptor_t,
                                                             const cudnnFilterDescriptor_t,
                                                             const cudnnConvolutionDescriptor_t,
                                                             const cudnnTensorDescriptor_t, cudnnConvolutionFwdAlgo_t,
                                                             size_t *bytes) {
    *bytes = 0;
    return CUDNN_STATUS_SUCCESS;
}
inline cudnnStatus_t cudnnConvolutionForward(cudnnHandle_t h, const void *alpha, const cudnnTensorDescriptor_t xd,
                                             const void *xp, const cudnnFilterDescriptor_t wd, const void *wp,
                                             const cudnnConvolutionDescriptor_t cd, cudnnConvolutionFwdAlgo_t, void *,
                                             size_t, const void *beta, const cudnnTensorDescriptor_t yd, void *yp) {
    if (!h) return CUDNN_STATUS_NOT_INITIALIZED;
    int n, c, oh, ow;
    if (cudnnGetConvolution2dForwardOutputDim(cd, xd, wd, &n, &c, &oh, &ow) != CUDNN_STATUS_SUCCESS ||
        yd->n != n || yd->c != c || yd->h != oh || yd->w != ow)
        return CUDNN_STATUS_BAD_PARAM;
    const float *x = (const float *)xp, *w = (const float *)wp;
    float *y = (float *)yp, al = *(const float *)alpha, be = *(const float *)beta;
    int C = xd->c, H = xd->h, W = xd->w, R = wd->h, S = wd->w;
    for (int b = 0; b < n; b++)
        for (int k = 0; k < c; k++)
            for (int p = 0; p < oh; p++)
                for (int q = 0; q < ow; q++) {
                    float s = 0;
                    for (int ch = 0; ch < C; ch++)
                        for (int r = 0; r < R; r++)
                            for (int t = 0; t < S; t++) {
                                int rr = cd->mode == CUDNN_CONVOLUTION ? R - 1 - r : r;
                                int tt = cd->mode == CUDNN_CONVOLUTION ? S - 1 - t : t;
                                int i = p * cd->u - cd->ph + r * cd->dh, j = q * cd->v - cd->pw + t * cd->dw;
                                if (i >= 0 && i < H && j >= 0 && j < W)
                                    s += x[((long)(b * C + ch) * H + i) * W + j] * w[((long)(k * C + ch) * R + rr) * S + tt];
                            }
                    float &o = y[((long)(b * c + k) * oh + p) * ow + q];
                    o = be == 0.0f ? al * s : al * s + be * o;
                }
    return CUDNN_STATUS_SUCCESS;
}
