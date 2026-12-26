/* tls.h: Lab 15, TLS 1.3 with OpenSSL. A server and a client that insist on TLS 1.3 and check certificates, the
 * names they are for, and (if asked) the client's certificate too; what a handshake agreed; and a client that
 * resumes its last session. */
#ifndef TLS_H
#define TLS_H
#include <openssl/ssl.h>
#include <stddef.h>

/* 15.1: a server context with the certificate chain in cert and its private key in key; if client_ca is not NULL,
 * every client must show a certificate signed by it (mutual TLS). NULL if a file is missing or the key does not
 * belong to the certificate. */
SSL_CTX *tls_server_ctx(const char *cert, const char *key, const char *client_ca);
/* 15.2: a client context that trusts the CA certificates in ca (NULL: the system's), checks the server's, offers
 * the ALPN protocols "h2" and "http/1.1", and, if cert is not NULL, has a certificate of its own. NULL on error. */
SSL_CTX *tls_client_ctx(const char *ca, const char *cert, const char *key);
/* 15.3: a TCP connection to host:port, then a TLS handshake for the server name name (sent as SNI, and checked
 * against the certificate), resuming the session sess if it is not NULL. The connection, or NULL with the reason
 * in err (for example "certificate has expired"). */
SSL *tls_connect(SSL_CTX *ctx, const char *host, const char *port, const char *name, SSL_SESSION *sess,
                 char *err, size_t errlen);

struct tlsinfo {
    char version[16];           /* "TLSv1.3" */
    char cipher[64];            /* the cipher suite, for example "TLS_AES_256_GCM_SHA384" */
    char group[64];             /* the key exchange, for example "x25519", or "X25519MLKEM768" in OpenSSL 3.5 */
    char alpn[32];              /* the application protocol the server chose, or "" */
    char peer[128];             /* the common name (CN) in the peer's certificate, or "" if it showed none */
    char issuer[128];           /* the CN of its issuer */
    long days_left;             /* days until the peer's certificate expires */
    int reused;                 /* 1 if the session was resumed (no certificate was sent this time) */
    long bytes_in, bytes_out;   /* the bytes of the handshake, as TCP carried them: read and written */
};
void tls_info(SSL *ssl, struct tlsinfo *t);           /* 15.4: what the handshake agreed */

struct tlsclient {
    SSL_CTX *ctx;
    const char *host, *port, *name;
    SSL_SESSION *sess;          /* the session to resume next time (NULL at first; tls_fetch keeps it) */
    struct tlsinfo info;        /* of the last connection */
    char err[256];              /* why the last one failed */
};
/* 15.5: one request and its reply over a new connection: connects (resuming c->sess if there is one), sends req,
 * reads the reply into resp (at most cap - 1 bytes, then a NUL) until the server closes, keeps the new session in
 * c->sess, and closes. The length of the reply, or -1 with the reason in c->err. */
long tls_fetch(struct tlsclient *c, const char *req, char *resp, size_t cap);

/* given, in tls_util.c */
/* serves count connections on lfd, one at a time (for ever if count < 0): the handshake, one request "CODE\n",
 * the reply "CODE|NAME|ENERGY kcal|GRADE" (with "|client=CN" if the client showed a certificate), and close */
int tls_serve(SSL_CTX *ctx, int lfd, long count, int verbose);
int alpn_select(SSL *ssl, const unsigned char **out, unsigned char *outlen, const unsigned char *in,
                unsigned int inlen, void *arg);       /* chooses "http/1.1" if the client offers it */
#endif
