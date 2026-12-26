/* serve.c: the server of Lab 1 (given). For each connection it reads one line with a number N and sends N bytes,
 * then closes the connection. It serves one connection after another until it is killed.
 *     ./serve [PORT]          (default 5001)
 */
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int port = argc > 1 ? atoi(argv[1]) : 5001;
    int ls = net_listen(port, 16);
    if (ls < 0)
        die("serve: listen on port %d", port);
    static char block[65536];
    memset(block, 'x', sizeof block);
    for (;;) {
        int c = accept(ls, NULL, NULL);
        if (c < 0)
            continue;
        char line[32] = {0};
        size_t got = 0;
        while (got < sizeof line - 1 && read(c, line + got, 1) == 1 && line[got] != '\n')
            got++;
        long long n = atoll(line);
        while (n > 0) {
            size_t k = n < (long long)sizeof block ? (size_t)n : sizeof block;
            if (io_write_all(c, block, k) < 0)
                break;
            n -= (long long)k;
        }
        close(c);
    }
}
