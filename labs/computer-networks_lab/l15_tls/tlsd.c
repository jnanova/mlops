/* tlsd.c: a TLS 1.3 server of the products (given).
 *
 *     ./tlsd [-p PORT] [-c CERT] [-k KEY] [-C CLIENT_CA] [-v]
 *
 * It answers one request on each connection: a barcode and a newline, and the reply "CODE|NAME|ENERGY kcal|GRADE".
 * The defaults: port 8443, out/certs/food.crt and out/certs/food.key. -C CLIENT_CA asks every client for a
 * certificate signed by that CA (mutual TLS), and adds "|client=CN" to the reply; -v reports each connection. */
#include "tls.h"
#include "netutil.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    const char *cert = "out/certs/food.crt", *key = "out/certs/food.key", *ca = NULL;
    int port = 8443, verbose = 0, o;
    while ((o = getopt(argc, argv, "p:c:k:C:v")) != -1)
        switch (o) {
        case 'p': port = atoi(optarg); break;
        case 'c': cert = optarg; break;
        case 'k': key = optarg; break;
        case 'C': ca = optarg; break;
        case 'v': verbose = 1; break;
        default:
            fprintf(stderr, "usage: tlsd [-p PORT] [-c CERT] [-k KEY] [-C CLIENT_CA] [-v]\n");
            return 2;
        }
    signal(SIGPIPE, SIG_IGN);                          /* a client may go before our close_notify reaches it */
    SSL_CTX *ctx = tls_server_ctx(cert, key, ca);
    if (!ctx) {
        fprintf(stderr, "tlsd: cannot use %s and %s%s%s\n", cert, key, ca ? " with " : "", ca ? ca : "");
        return 1;
    }
    int lfd = net_listen(port, 64);
    if (lfd < 0) {
        perror("tlsd: listen");
        return 1;
    }
    if (verbose)
        fprintf(stderr, "tlsd: port %d, %s%s\n", port, cert, ca ? ", clients need a certificate" : "");
    tls_serve(ctx, lfd, -1, verbose);
    SSL_CTX_free(ctx);
    return 0;
}
