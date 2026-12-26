# Computer Networks: the lab pack

Fifteen labs in C (C11 with POSIX) on Linux, with the socket interface. Each lab is a folder with the programs to
complete, their tests and a Makefile. The servers of the labs serve one real table, the **products table**: 10,600
packaged foods sold in India, from Open Food Facts, with their nutrients and their Nutri-Score grade, as the 64-byte
binary records of the systems-programming course.

## What you need

A Linux computer on which you may use `sudo` (a virtual machine is enough; WSL 2 runs most labs, but not all of
its kernels allow network namespaces), with `gcc`, `make`, `python3` and matplotlib, the OpenSSL headers, and the
network tools. On Debian or Ubuntu:

    sudo apt install build-essential gdb valgrind python3-matplotlib libssl-dev openssl \
                     iproute2 iputils-ping tcpdump nftables ethtool traceroute curl netcat-openbsd \
                     dnsutils iperf3

Unpack the pack in your home folder, then check the table:

    tar xzf computer-networks_lab.tar.gz
    cd computer-networks_lab/l01_measure && make data

`make data` ends with `CHECKED  data: products_r1.csv.gz, products.bin, products.names`.

## How a lab works

Each part that you write is a **step**, numbered by lab: step 4.3 is the third step of Lab 4. In the files you
receive, a step is a comment that says what to do, then a stub:

    /* TODO 4.3: Serving a file, with its type and its ETag */
    int serve_file(int fd, const char *root, const struct http_req *r) {
        (void)fd, (void)root, (void)r;
        TODO("4.3");
    }

`TODO("4.3")` stops the program with status 3 and the message `TODO 4.3 in http.c: this step is not written
yet`. So every program compiles from the start, and `make test` names the first step still to write. Write the
steps in order: delete the `TODO` line and the `(void)` line, and write the code in their place. Run `make test`
after each step.

| Command | What it does |
|:--|:--|
| `make` | builds the lab's programs and its tests (warnings are errors: `-Wall -Wextra -Werror`) |
| `make test` | runs the tests, on the loopback interface; each failed check prints its file, its line and its step |
| `make asan` | the tests again with AddressSanitizer and UndefinedBehaviorSanitizer |
| `make tsan` | the tests with ThreadSanitizer (in Labs 3, 4 and 6, which use threads) |
| `make valgrind` | the tests under Valgrind's memcheck |
| `make check` | `make test`, then `make asan` (and `make tsan` where the lab uses threads) |
| `make run` | the lab's experiment: it prints its results, and draws its charts in `out/` where it has any |
| `make clean` | removes what make has built |

`make V=1` prints the full compiler commands.

**The experiments and `sudo`.** The tests never need `sudo`. Most experiments do: they build hosts on your
computer as Linux *network namespaces* (`h1`, `h2`, a router `r1`, a switch), joined by virtual Ethernet links,
and `common/linkem` gives a link the rate, delay, queue and loss of a real one. `make run` asks for your password
when it needs it, and removes the namespaces at the end; `sudo ../common/net2.sh down` removes those of an
experiment that was stopped half-way.

## The labs

| Lab | Folder | What you build |
|:-:|:--|:--|
| 1 | `l01_measure` | a link measured with `ping` and a download predicted from the bandwidth-delay product; a frame taken apart layer by layer; the Internet checksum |
| 2 | `l02_udp` | a sensor reading as a datagram in network byte order; loss, duplicates and reordering counted; a lookup client with time-outs and back-off |
| 3 | `l03_tcp` | a product-lookup server over TCP with length-prefixed messages, in three designs: one at a time, a thread per client, and `epoll` |
| 4 | `l04_http` | an HTTP/1.1 server: requests parsed, files with their types and ETags, caching, keep-alive, and tokens streamed as they are made |
| 5 | `l05_dns` | DNS messages built and parsed, with name compression; a resolver that works from the root down, with a cache |
| 6 | `l06_calls` | remote calls with time-outs, retries with back-off and jitter, and hedged requests against tail latency |
| 7 | `l07_rdt` | a sliding-window protocol over UDP: sequence numbers, cumulative ACKs, a retransmission timer and fast retransmit |
| 8 | `l08_tcp` | TCP observed and tuned: a capture read, buffers and Nagle's algorithm, and CUBIC, Reno and BBR compared over one link |
| 9 | `l09_cc` | congestion control: AIMD between two flows, and a queue managed by CoDel against a plain tail-drop queue |
| 10 | `l10_addr` | prefixes and subnets of IPv4 and IPv6; longest-prefix match in a binary trie; a router and NAT made of namespaces |
| 11 | `l11_routing` | link-state and distance-vector routing on a map of 16 Indian cities; counting to infinity, and poisoned reverse |
| 12 | `l12_packets` | packets taken apart from a capture file, field by field, and counted as flows; then a live capture |
| 13 | `l13_link` | Ethernet frames and their CRC; ARP; a learning switch with VLANs, run between four hosts |
| 14 | `l14_collective` | the all-reduce of data-parallel training, by a ring and by a parameter server, timed on a fabric of four hosts |
| 15 | `l15_tls` | TLS 1.3 with OpenSSL: a server and a client, certificates of a private authority, mutual TLS, and a firewall |

## The other folders

`common/` holds the code that every lab shares: `labutil.h` (`TODO`, `die`, a clock, and reading or writing all
of a buffer), `netutil.h` (listening, connecting and opening a UDP socket by name; length-prefixed messages;
percentiles), `labtest.h` (the checks the tests use), `product.h` (the 64-byte record of a product, and functions
that load the table), the link emulator `linkem.c` (make builds it as `linkem`), `net2.sh` (two hosts joined by an emulated link),
`labplot.py` (the look of the charts) and `lab.mk` (the make rules of every lab).

`data/` holds the products table as `products_r1.csv.gz` and as the binary records `products.bin` and
`products.names`, with their licence (`LICENSE.txt`), where they come from (`PROVENANCE.txt`) and the checksums
of every file (`SHA256SUMS`).

The data comes from Open Food Facts (https://world.openfoodfacts.org) under the Open Database License: when you
share anything made from it, say where it comes from and keep the licence with it.
