/* resolve.c: the resolver of Lab 5 (given), built on dns_resolve (5.5). It resolves each name in turn, with one
 * cache for all of them, and prints each query it sends, then the answer.
 *     ./resolve [-r ROOT] [-p PORT] NAME[/TYPE] ...      (ROOT defaults to 127.0.0.11, PORT to 5300, TYPE to A)
 *     ./resolve www.food.test www.food.test food.test/MX big.food.test/TXT
 */
#include "dns.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(int argc, char **argv) {
    const char *root = "127.0.0.11";
    int port = 5300, opt;
    while ((opt = getopt(argc, argv, "r:p:")) != -1) {
        if (opt == 'r')
            root = optarg;
        else if (opt == 'p')
            port = atoi(optarg);
        else {
            fprintf(stderr, "usage: %s [-r ROOT] [-p PORT] NAME[/TYPE] ...\n", argv[0]);
            return 2;
        }
    }
    static struct dns_result res;
    int bad = 0;
    for (int i = optind; i < argc; i++) {
        char name[DNS_NAMELEN];
        snprintf(name, sizeof name, "%s", argv[i]);
        char *slash = strchr(name, '/');
        int type = DNS_A;
        if (slash) {
            *slash = '\0';
            type = dns_type_code(slash + 1);
            if (type < 0)
                die("resolve: unknown type %s", slash + 1);
        }
        printf("== %s %s\n", name, dns_type_name((uint16_t)type));
        double t0 = now_sec();
        if (dns_resolve(name, (uint16_t)type, root, port, &res, 1) < 0) {
            printf("   failed: no server gave an answer\n");
            bad = 1;
            continue;
        }
        double ms = (now_sec() - t0) * 1000;
        if (res.rcode != DNS_NOERROR)
            printf("   %s: there is no such name\n", dns_rcode_name(res.rcode));
        else if (res.nrr == 0)
            printf("   the name exists, but has no records of type %s\n", dns_type_name((uint16_t)type));
        for (int k = 0; k < res.nrr; k++) {
            printf("   ");
            dns_print_rr(&res.rr[k]);
        }
        printf("   %d quer%s, %.1f ms%s\n", res.queries, res.queries == 1 ? "y" : "ies", ms,
               res.queries == 0 ? " (all from the cache)" : "");
    }
    return bad;
}
