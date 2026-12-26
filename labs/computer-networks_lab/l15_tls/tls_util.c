/* tls_util.c: the given parts of Lab 15: the server's choice of application protocol, and a server that answers
 * one request for a product on each connection. */
#include "tls.h"
#include "product.h"
#include <errno.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <openssl/err.h>
#include <stdio.h>
#include <string.h>
#include <sys/socket.h>
#include <sys/time.h>
#include <unistd.h>

int alpn_select(SSL *ssl, const unsigned char **out, unsigned char *outlen, const unsigned char *in,
                unsigned int inlen, void *arg) {
    static const unsigned char mine[] = "\x08http/1.1";   /* the protocols this server speaks: just one */
    unsigned char *o;
    (void)ssl, (void)arg;
    if (SSL_select_next_proto(&o, outlen, mine, sizeof mine - 1, in, inlen) != OPENSSL_NPN_NEGOTIATED)
        return SSL_TLSEXT_ERR_NOACK;                   /* nothing in common: go on without ALPN */
    *out = o;
    return SSL_TLSEXT_ERR_OK;
}

static struct product *prods;
static size_t nprods;
static char *names;

/* the reply to one request line */
static int answer(SSL *ssl, char *req, char *out, size_t cap) {
    req[strcspn(req, "\r\n")] = '\0';
    char name[200], cn[128] = "";
    const struct product *p = prods ? prod_find(prods, nprods, req) : NULL;
    int n = p ? snprintf(out, cap, "%.20s|%s|%.0f kcal|%c", req,
                         prod_name(p, names, name, sizeof name)[0] ? name : "(no name)", p->nutr[N_ENERGY],
                         p->nutriscore)
              : snprintf(out, cap, "%.20s|not found", req);
    X509 *x = SSL_get1_peer_certificate(ssl);          /* the client's, if it showed one (mutual TLS) */
    if (x) {
        X509_NAME_get_text_by_NID(X509_get_subject_name(x), NID_commonName, cn, sizeof cn);
        n += snprintf(out + n, cap - (size_t)n, "|client=%s", cn);
        X509_free(x);
    }
    return n;
}

int tls_serve(SSL_CTX *ctx, int lfd, long count, int verbose) {
    size_t nl;
    if (!prods && (prods = prod_load("../data/products.bin", &nprods)) != NULL)
        names = names_load("../data/products.names", &nl);
    for (long i = 0; count < 0 || i < count; i++) {
        int fd = accept(lfd, NULL, NULL);
        if (fd < 0) {
            if (errno == EINTR)
                continue;
            return -1;
        }
        struct timeval tv = {5, 0};                    /* a client that says nothing is not waited for */
        setsockopt(fd, SOL_SOCKET, SO_RCVTIMEO, &tv, sizeof tv);
        int one = 1;
        setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);
        SSL *ssl = SSL_new(ctx);
        SSL_set_fd(ssl, fd);
        if (SSL_accept(ssl) != 1) {
            if (verbose) {
                char e[256];
                ERR_error_string_n(ERR_peek_last_error(), e, sizeof e);
                fprintf(stderr, "tlsd: a handshake failed: %s\n", e);
            }
        } else {
            char req[128], rep[512];
            int n = SSL_read(ssl, req, sizeof req - 1);
            if (n > 0) {
                req[n] = '\0';
                int m = answer(ssl, req, rep, sizeof rep);
                SSL_write(ssl, rep, m);
                if (verbose)
                    fprintf(stderr, "tlsd: %s%s: %s\n", SSL_get_version(ssl),
                            SSL_session_reused(ssl) ? " (resumed)" : "", rep);
            }
            SSL_shutdown(ssl);                         /* close_notify: the end of the reply */
        }
        ERR_clear_error();
        SSL_free(ssl);
        close(fd);
    }
    return 0;
}
