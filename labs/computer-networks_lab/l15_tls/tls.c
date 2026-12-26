/* tls.c: Lab 15. Five steps: a server context, a client context, connecting with the server's name checked, what
 * the handshake agreed, and a request over a connection that resumes the last session. */
#include "tls.h"
#include "labutil.h"
#include "netutil.h"
#include <errno.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <sys/socket.h>
#include <openssl/err.h>
#include <openssl/x509v3.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>

/* TODO 15.1: A server context */
SSL_CTX *tls_server_ctx(const char *cert, const char *key, const char *client_ca) {
    (void)cert, (void)key, (void)client_ca;
    TODO("15.1");
}

/* TODO 15.2: A client context */
SSL_CTX *tls_client_ctx(const char *ca, const char *cert, const char *key) {
    (void)ca, (void)cert, (void)key;
    TODO("15.2");
}

/* TODO 15.3: Connecting, to the right server */
SSL *tls_connect(SSL_CTX *ctx, const char *host, const char *port, const char *name, SSL_SESSION *sess,
                 char *err, size_t errlen) {
    (void)ctx, (void)host, (void)port, (void)name, (void)sess, (void)err, (void)errlen;
    TODO("15.3");
}

/* TODO 15.4: What the handshake agreed */
void tls_info(SSL *ssl, struct tlsinfo *t) {
    (void)ssl, (void)t;
    TODO("15.4");
}

/* TODO 15.5: A request, and the next session */
long tls_fetch(struct tlsclient *c, const char *req, char *resp, size_t cap) {
    (void)c, (void)req, (void)resp, (void)cap;
    TODO("15.5");
}
