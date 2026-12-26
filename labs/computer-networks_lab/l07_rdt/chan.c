/* chan.c: the channel of Lab 7 (given): see channel.c.
 *     ./chan [-l LOSS%] [-D DUP%] [-R REORDER%] [-d DELAY_MS] [-r RATE_MBIT] [-q QUEUE] [-s SEED] PORT HOST DPORT
 * It listens on 127.0.0.1 port PORT and sends on to HOST port DPORT. On SIGINT or SIGTERM it prints what it did.
 */
#include "rdt.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    struct chan_cfg c = {.queue = 100, .seed = 1};
    int opt;
    while ((opt = getopt(argc, argv, "l:D:R:d:r:q:s:")) != -1) {
        switch (opt) {
        case 'l': c.loss = atof(optarg); break;
        case 'D': c.dup = atof(optarg); break;
        case 'R': c.reorder = atof(optarg); break;
        case 'd': c.delay_ms = atof(optarg); break;
        case 'r': c.rate_mbit = atof(optarg); break;
        case 'q': c.queue = atoi(optarg); break;
        case 's': c.seed = strtoull(optarg, NULL, 10); break;
        default: optind = argc + 1;
        }
    }
    if (optind != argc - 3) {
        fprintf(stderr, "usage: %s [-l LOSS%%] [-D DUP%%] [-R REORDER%%] [-d DELAY_MS] [-r RATE_MBIT] [-q QUEUE] "
                "[-s SEED] PORT HOST DPORT\n", argv[0]);
        return 2;
    }
    c.port = atoi(argv[optind]);
    c.dest_host = argv[optind + 1], c.dest_port = argv[optind + 2];
    chan_run(&c);
    return 0;
}
