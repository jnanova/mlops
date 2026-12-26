/* tailsrv.c: the server of Lab 6 (given): product lookups whose replies are mostly fast and sometimes very slow.
 *     ./tailsrv PORT [-s SLOW%] [-t STALL%] [-d DROP%] [-r SEED]
 * By default 4% of the requests are slow (50 to 150 ms), 0.5% stall (about a second) and 0.5% lose the connection;
 * the rest take a millisecond or two.
 */
#include "calls.h"
#include "labutil.h"
#include "netutil.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    struct tail_cfg c = {.slow_pct = 4, .stall_pct = 0.5, .drop_pct = 0.5, .slow_ms = 100, .stall_ms = 1000,
                         .seed = 1};
    int opt;
    while ((opt = getopt(argc, argv, "s:t:d:r:")) != -1) {
        if (opt == 's')
            c.slow_pct = atof(optarg);
        else if (opt == 't')
            c.stall_pct = atof(optarg);
        else if (opt == 'd')
            c.drop_pct = atof(optarg);
        else if (opt == 'r')
            c.seed = (unsigned)atoi(optarg);
        else
            optind = argc + 1;
    }
    if (optind != argc - 1) {
        fprintf(stderr, "usage: %s PORT [-s SLOW%%] [-t STALL%%] [-d DROP%%] [-r SEED]\n", argv[0]);
        return 2;
    }
    signal(SIGPIPE, SIG_IGN);
    int lfd = net_listen(atoi(argv[optind]), 128);
    if (lfd < 0)
        die("tailsrv: port %s", argv[optind]);
    tail_serve(lfd, &c);
}
