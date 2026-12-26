PROGS := conv
LIBS := -lcublas -lcudnn
include ../common/lab.mk
# without cuDNN on this computer: make NO_CUDNN=1 (the cuDNN part is then left out)
ifdef NO_CUDNN
  LIBS := -lcublas
  NVFLAGS += -DNO_CUDNN
  SIMFLAGS += -DNO_CUDNN
endif
