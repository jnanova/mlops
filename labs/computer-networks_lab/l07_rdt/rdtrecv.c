/* rdtrecv.c: the receiver of Lab 7 (given), built on rcv_packet (7.2): receives one file and saves it.
 *     ./rdtrecv PORT OUTFILE [LINGER_S]           (LINGER_S, how long to wait after the FIN, defaults to 0.5)
 */
#include "rdt.h"
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

enum { CAP = 64 << 20 };

int main(int argc, char **argv) {
    if (argc < 3 || argc > 4) {
        fprintf(stderr, "usage: %s PORT OUTFILE [LINGER_S]\n", argv[0]);
        return 2;
    }
    struct sockaddr_storage a;
    socklen_t al;
    int fd = net_udp(NULL, argv[1], &a, &al);
    if (fd < 0)
        die("rdtrecv: port %s", argv[1]);
    uint8_t *out = malloc(CAP);
    struct rcv r;
    rcv_init(&r, out, CAP);
    if (!out || rdt_recv(fd, &r, argc == 4 ? atof(argv[3]) : 0.5) < 0)
        die("rdtrecv: nothing more came");
    if (io_save_atomic(argv[2], out, r.len) < 0)
        die("rdtrecv: cannot write %s", argv[2]);
    rcv_report(&r);
    rcv_free(&r);
    free(out);
    return 0;
}
