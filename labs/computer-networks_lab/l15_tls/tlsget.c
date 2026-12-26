/* tlsget.c: asks a TLS server for a product, and says what each handshake agreed and cost (given).
 *
 *     ./tlsget [-C CA] [-c CERT -k KEY] [-n NAME] [-r REPEAT] HOST PORT CODE
 *
 * The defaults: CA out/certs/ca.crt, NAME food.test. -r makes REPEAT requests, each on a new connection that
 * resumes the session of the one before it, and prints how long each took, from connect to the end of the reply. */
#include "tls.h"
#include "labutil.h"
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <unistd.h>

int main(int argc, char **argv) {
    const char *ca = "out/certs/ca.crt", *cert = NULL, *key = NULL, *name = "food.test";
    int repeat = 1, o;
    while ((o = getopt(argc, argv, "C:c:k:n:r:")) != -1)
        switch (o) {
        case 'C': ca = optarg; break;
        case 'c': cert = optarg; break;
        case 'k': key = optarg; break;
        case 'n': name = optarg; break;
        case 'r': repeat = atoi(optarg); break;
        default: return 2;
        }
    if (argc - optind != 3) {
        fprintf(stderr, "usage: tlsget [-C CA] [-c CERT -k KEY] [-n NAME] [-r REPEAT] HOST PORT CODE\n");
        return 2;
    }
    signal(SIGPIPE, SIG_IGN);
    struct tlsclient c = {.host = argv[optind], .port = argv[optind + 1], .name = name};
    if ((c.ctx = tls_client_ctx(ca, cert, key)) == NULL) {
        fprintf(stderr, "tlsget: cannot use %s%s%s\n", ca, cert ? " and " : "", cert ? cert : "");
        return 1;
    }
    char req[64], rep[512];
    snprintf(req, sizeof req, "%s\n", argv[optind + 2]);
    int bad = 0;
    for (int i = 0; i < repeat; i++) {
        double t0 = now_sec();
        long n = tls_fetch(&c, req, rep, sizeof rep);
        double ms = (now_sec() - t0) * 1e3;
        if (n < 0) {
            printf("connection %d to %s:%s as %s: FAILED: %s\n", i + 1, c.host, c.port, name, c.err);
            bad = 1;
            break;
        }
        struct tlsinfo *t = &c.info;
        printf("connection %d: %s, %s, key exchange %s, ALPN %s, %s session\n", i + 1, t->version, t->cipher,
               t->group, t->alpn[0] ? t->alpn : "(none)", t->reused ? "a resumed" : "a new");
        printf("  handshake %ld bytes in, %ld out; certificate of %s from %s, %ld days left\n", t->bytes_in,
               t->bytes_out, t->peer, t->issuer, t->days_left);
        printf("  reply after %.1f ms: %s\n", ms, rep);
    }
    SSL_SESSION_free(c.sess);
    SSL_CTX_free(c.ctx);
    return bad;
}
