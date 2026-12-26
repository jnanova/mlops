/* dnsq.c: one query to one server (given), like a small dig, built on steps 5.1 to 5.4.
 *     ./dnsq [-x] [-r] SERVER PORT NAME [TYPE]
 * -x prints the bytes of the query and of the reply; -r sets RD, asking the server to recurse (lab servers do not).
 */
#include "dns.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int hex = 0, rd = 0, opt;
    while ((opt = getopt(argc, argv, "xr")) != -1) {
        if (opt == 'x')
            hex = 1;
        else if (opt == 'r')
            rd = 1;
        else
            optind = argc + 1;
    }
    if (argc - optind < 3 || argc - optind > 4) {
        fprintf(stderr, "usage: %s [-x] [-r] SERVER PORT NAME [TYPE]\n", argv[0]);
        return 2;
    }
    const char *server = argv[optind], *name = argv[optind + 2];
    int port = atoi(argv[optind + 1]), type = argc - optind == 4 ? dns_type_code(argv[optind + 3]) : DNS_A;
    if (type < 0)
        die("dnsq: unknown type %s", argv[optind + 3]);
    uint8_t q[512], r[DNS_MAXMSG];
    ssize_t ql = dns_build_query(dns_random_id(), name, (uint16_t)type, rd, q, sizeof q);
    if (ql < 0)
        die("dnsq: %s is not a valid name", name);
    if (hex) {
        printf(";; the query, %zd bytes\n", ql);
        dns_hexdump(q, (size_t)ql);
    }
    int tcp;
    double t0 = now_sec();
    ssize_t n = dns_ask(server, port, q, (size_t)ql, r, sizeof r, &tcp);
    if (n < 0)
        die("dnsq: no reply from %s port %d", server, port);
    double ms = (now_sec() - t0) * 1000;
    if (hex) {
        printf(";; the reply, %zd bytes\n", n);
        dns_hexdump(r, (size_t)n);
    }
    static struct dns_msg m;
    if (dns_parse(r, (size_t)n, &m) < 0)
        die("dnsq: the reply is malformed");
    dns_print_msg(&m);
    printf(";; %zd bytes over %s in %.1f ms\n", n, tcp ? "TCP (the UDP reply was truncated)" : "UDP", ms);
    return 0;
}
