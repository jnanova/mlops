// cublas_check.h: CUBLAS_CHECK(call) stops the program with the file, the line and the message when a cuBLAS call fails.
#pragma once
#include <cublas_v2.h>
#include "lab.h"

#define CUBLAS_CHECK(call)                                                                                      \
    do {                                                                                                        \
        cublasStatus_t s_ = (call);                                                                             \
        if (s_ != CUBLAS_STATUS_SUCCESS) {                                                                      \
            std::fprintf(stderr, "%s:%d: cuBLAS error %d: %s\n", __FILE__, __LINE__, (int)s_,                   \
                         cublasGetStatusString(s_));                                                            \
            std::exit(2);                                                                                       \
        }                                                                                                       \
    } while (0)
