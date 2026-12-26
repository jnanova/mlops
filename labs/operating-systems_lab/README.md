# Operating Systems: the lab pack

Fifteen labs in C (C11 with POSIX) on Linux. Each lab is a folder with the programs to complete, their tests and a
Makefile. Every lab works on one real file, the **products table**: 10,600 packaged foods sold in India, from
Open Food Facts, with their nutrients and their Nutri-Score grade. Lab 3 turns it into binary records, which the
later labs map into memory, search with threads and pass between processes.

## What you need

A Linux computer (or Windows with WSL 2) with `gcc`, `make`, `gdb`, `valgrind`, `strace`, `python3` and
matplotlib. On Debian or Ubuntu:

    sudo apt install build-essential gdb valgrind strace python3-matplotlib

Unpack the pack in your home folder, then unpack and check the table:

    tar xzf operating-systems_lab.tar.gz
    cd operating-systems_lab/l01_tools && make data

`make data` ends with `CHECKED  data: products.csv, products.bin, products.names`.

## How a lab works

Each part that you write is a **step**, numbered by lab: step 4.3 is the third step of Lab 4. In the files you
receive, a step is a comment that says what to do, then a stub:

    int reap_one(struct job *jobs, int n, double t0) {
        /* TODO 4.3: Wait for any child (again on EINTR); find its job by the PID; record the end time and the status */
        (void)jobs; (void)n; (void)t0;
        TODO("4.3");
    }

`TODO("4.3")` stops the program with status 3 and the message `TODO 4.3 in procs.c: this step is not written
yet`. So every program compiles from the start, and `make test` names the first step still to write. Write the
steps in order: delete the `TODO` line and the `(void)` line, and write the code in their place. Run `make test`
after each step.

| Command | What it does |
|:--|:--|
| `make` | builds the lab's programs and its tests (warnings are errors: `-Wall -Wextra -Werror`) |
| `make test` | runs the tests; each failed check prints its file, its line and the step it belongs to |
| `make asan` | the tests again with AddressSanitizer and UndefinedBehaviorSanitizer |
| `make tsan` | the tests with ThreadSanitizer (in Labs 10 to 12, which use threads) |
| `make valgrind` | the tests under Valgrind's memcheck |
| `make check` | `make test`, then `make asan` (and `make tsan` where the lab uses threads) |
| `make run` | the lab's experiment: it prints its results and draws its charts in `out/` |
| `make clean` | removes what make has built |

`make V=1` prints the full compiler commands.

## The labs

| Lab | Folder | What you build |
|:-:|:--|:--|
| 1 | `l01_tools` | a program in three files built with make; a crash found with gdb, a leak with Valgrind |
| 2 | `l02_files` | a copy program with `read` and `write`; the last lines of a file; the cost of a system call |
| 3 | `l03_records` | the table as 64-byte binary records; a record read by its number; a directory walk; atomic saves |
| 4 | `l04_procs` | running programs with `fork`, `exec` and `wait`; a launcher that runs at most k jobs at a time |
| 5 | `l05_shell` | a small shell with built-in commands, redirection and background jobs |
| 6 | `l06_signals` | a training loop that saves a checkpoint on a signal and resumes; a time-out; queued signals |
| 7 | `l07_vm` | the regions of the address space; page faults; copy-on-write; the table read through `mmap` |
| 8 | `l08_alloc` | a heap allocator with boundary tags, first fit and best fit, tried on traces |
| 9 | `l09_locality` | caches and loop orders; shared libraries with `dlopen`; `malloc` counted with `LD_PRELOAD` |
| 10 | `l10_threads` | a nearest-neighbour search on threads; a data race and three ways to fix it |
| 11 | `l11_bbuf` | a bounded buffer with condition variables, and with semaphores; parser threads |
| 12 | `l12_pool` | a thread pool; a deadlock and its cure; false sharing |
| 13 | `l13_pipes` | pipelines with `pipe`, `dup2` and `exec`; a parallel count with processes; messages on a pipe |
| 14 | `l14_shm` | a ring of batches in shared memory, filled by worker processes for a training loop |
| 15 | `l15_super` | a supervisor that starts, watches, restarts and stops worker processes |

## The other folders

`common/` holds the code that every lab shares: `labutil.h` (`TODO`, a clock, `die`, and the reading, writing and
saving helpers that you write in Labs 2 and 3), `labtest.h` (the checks the tests use), `csv.h` (splitting a
quoted CSV line), `product.h` (the 64-byte record of a product, and functions that load the binary table),
`labplot.py` (the look of the charts) and `lab.mk` (the make rules of Labs 2 to 15).

`data/` holds the products table as `products_r1.csv.gz`, with its licence (`LICENSE.txt`), where it comes from
(`PROVENANCE.txt`) and the checksums of every file (`SHA256SUMS`). It also holds `products.bin` and
`products.names`, the binary records that you make in Lab 3, so that the later labs do not depend on your Lab 3.

The data comes from Open Food Facts (https://world.openfoodfacts.org) under the Open Database License: when you
share anything made from it, say where it comes from and keep the licence with it.
