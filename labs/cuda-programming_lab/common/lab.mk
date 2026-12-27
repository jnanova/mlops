# lab.mk: the make rules shared by the session folders of the CUDA Programming lab files. A session's Makefile sets
#     PROGS := the programs of the session: program p is the file p.cu
#     LIBS  := the libraries they are linked with, such as -lcublas or -lcudnn             (may be empty)
#     ARGS  := arguments for the programs in make run                                       (may be empty)
# and then includes this file. The targets:
#     make             build the programs for the GPU of this computer (nvcc -arch=native)
#     make run         build and run them; each prints its checks and ends with "all checks passed" or FAILED
#     make sim         build them for cudasim, the CPU emulator in common/cudasim, and run them on small inputs:
#                      for working without a GPU (correctness only: the emulator says nothing about speed)
#     make memcheck    run them under compute-sanitizer, which reports bad accesses to memory (on small inputs)
#     make racecheck   the same for races on shared memory; both build each program p as p_check, -DLAB_SMALL=1
#     make ptxas       compile only, with the report of the registers and shared memory of every kernel
#     make sass        the machine code (SASS) of the kernels, with cuobjdump
#     make clean       remove what make has built
# make ARCH=sm_75 builds for a T4 (sm_80 for an A100, sm_86 or sm_89 for RTX cards); make V=1 shows the commands.
NVCC    ?= nvcc
ARCH    ?= native
CXX     ?= g++
COMMON  := ../common
NVFLAGS := -std=c++17 -O2 -lineinfo -arch=$(ARCH) -I$(COMMON) -Xcompiler -Wall,-Wextra
SIMFLAGS := -std=c++20 -O1 -g -pthread -I$(COMMON)/cudasim -I$(COMMON) -Wall -Wno-unused-function $(SIMEXTRA)
ifneq ($(CUDNN_HOME),)
  NVFLAGS += -I$(CUDNN_HOME)/include -L$(CUDNN_HOME)/lib -Xlinker -rpath=$(CUDNN_HOME)/lib
endif
ifeq ($(V),1)
  Q :=
else
  Q := @
endif
HDRS    := $(wildcard *.h) $(wildcard *.cuh) $(COMMON)/lab.h
SIMS    := $(PROGS:%=%_sim)

.PHONY: all build run sim memcheck racecheck ptxas sass clean
all: build
build: $(PROGS)

%: %.cu $(HDRS)
	@$(if $(Q),echo "  NVCC     $@")
	$(Q)$(NVCC) $(NVFLAGS) -o $@ $< $(LIBS)

%_sim: %.cu $(HDRS) $(wildcard $(COMMON)/cudasim/*.h)
	@$(if $(Q),echo "  CUDASIM  $@")
	$(Q)python3 $(COMMON)/cudasim/cusim.py $< > $@.cpp
	$(Q)$(CXX) $(SIMFLAGS) -o $@ $@.cpp
	$(Q)rm -f $@.cpp

run: $(PROGS)
	@for p in $(PROGS); do echo "== ./$$p $(ARGS)"; ./$$p $(ARGS) || exit 1; done

sim: $(SIMS)
	@for p in $(PROGS); do echo "== ./$${p}_sim $(ARGS)"; ./$${p}_sim $(ARGS) || exit 1; done

# the programs for the sanitizers: the small inputs of make sim, since the sanitizers make a program much slower
CHECKS  := $(PROGS:%=%_check)
%_check: %.cu $(HDRS)
	@$(if $(Q),echo "  NVCC     $@ (small inputs)")
	$(Q)$(NVCC) $(NVFLAGS) -DLAB_SMALL=1 -o $@ $< $(LIBS)

memcheck: $(CHECKS)
	@for p in $(PROGS); do echo "== compute-sanitizer --tool memcheck ./$${p}_check $(ARGS)"; compute-sanitizer --tool memcheck --error-exitcode 1 ./$${p}_check $(ARGS) || exit 1; done

racecheck: $(CHECKS)
	@for p in $(PROGS); do echo "== compute-sanitizer --tool racecheck ./$${p}_check $(ARGS)"; compute-sanitizer --tool racecheck --error-exitcode 1 ./$${p}_check $(ARGS) || exit 1; done

ptxas:
	@for p in $(PROGS); do $(NVCC) $(NVFLAGS) -Xptxas -v -c -o /dev/null $$p.cu 2>&1 | grep -E "Compiling|Used|spill" ; done

sass: $(PROGS)
	@for p in $(PROGS); do cuobjdump -sass $$p | grep -v "^\s*/\*[0-9a-f]*\*/\s*$$"; done

clean:
	$(Q)rm -f $(PROGS) $(SIMS) $(CHECKS) *.o *.pgm *.ppm *.nsys-rep *.ncu-rep *.sqlite
