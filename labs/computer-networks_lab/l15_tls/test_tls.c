/* test_tls.c: the tests of Lab 15 (make test). make first makes the keys and certificates (mkcerts.sh, in
 * out/certs); the servers run in child processes on the loopback interface. */
#include "tls.h"
#include "labtest.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

#define CERT(x) "out/certs/" x
static pid_t kids[8];
static int nkids;

/* a server with this context in a child process; its port, as text, into port */
static void serve(SSL_CTX *ctx, char *port) {
    int lfd = net_listen(0, 16);
    struct sockaddr_storage a;
    socklen_t al = sizeof a;
    getsockname(lfd, (struct sockaddr *)&a, &al);
    sprintf(port, "%d", ntohs(a.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&a)->sin6_port
                                                       : ((struct sockaddr_in *)&a)->sin_port));
    pid_t pid = fork();
    if (pid == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        tls_serve(ctx, lfd, -1, 0);
        _exit(0);
    }
    kids[nkids++] = pid;
    close(lfd);
}

/* the reason a connection to port, for the server name name, fails ("" if it does not) */
static const char *why(SSL_CTX *c, const char *port, const char *name) {
    static char err[256];
    err[0] = '\0';
    SSL *ssl = tls_connect(c, "127.0.0.1", port, name, NULL, err, sizeof err);
    if (ssl) {
        int fd = SSL_get_fd(ssl);
        SSL_free(ssl);
        close(fd);
        return "";
    }
    return err;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);

    SECTION("15.1 tls_server_ctx");
    SSL_CTX *food = tls_server_ctx(CERT("food.crt"), CERT("food.key"), NULL);
    CHECK(food != NULL);
    CHECK(food && SSL_CTX_get_min_proto_version(food) == TLS1_3_VERSION);
    CHECK(food && SSL_CTX_get_verify_mode(food) == SSL_VERIFY_NONE);   /* no certificate asked of clients */
    CHECK(tls_server_ctx(CERT("food.crt"), CERT("wrong.key"), NULL) == NULL);   /* another certificate's key */
    CHECK(tls_server_ctx(CERT("none.crt"), CERT("food.key"), NULL) == NULL);
    SSL_CTX *mtls = tls_server_ctx(CERT("food.crt"), CERT("food.key"), CERT("ca.crt"));
    CHECK(mtls && SSL_CTX_get_verify_mode(mtls) == (SSL_VERIFY_PEER | SSL_VERIFY_FAIL_IF_NO_PEER_CERT));
    CHECK(tls_server_ctx(CERT("food.crt"), CERT("food.key"), CERT("none.crt")) == NULL);
    if (!food || !mtls)
        return report("test_tls");

    SECTION("15.2 tls_client_ctx");
    SSL_CTX *cl = tls_client_ctx(CERT("ca.crt"), NULL, NULL);
    CHECK(cl && SSL_CTX_get_verify_mode(cl) == SSL_VERIFY_PEER && SSL_CTX_get_min_proto_version(cl) == TLS1_3_VERSION);
    CHECK(tls_client_ctx(CERT("none.crt"), NULL, NULL) == NULL);
    SSL_CTX *withcert = tls_client_ctx(CERT("ca.crt"), CERT("client.crt"), CERT("client.key"));
    CHECK(withcert != NULL);
    CHECK(tls_client_ctx(CERT("ca.crt"), CERT("client.crt"), CERT("food.key")) == NULL);
    SSL_CTX *other = tls_client_ctx(CERT("other-ca.crt"), NULL, NULL);
    CHECK(other != NULL);
    if (!cl || !withcert || !other)
        return report("test_tls");

    SECTION("15.3 tls_connect");
    char pf[16], pw[16], pe[16], ps[16], pm[16], p12[16];
    SSL_CTX *wrong = tls_server_ctx(CERT("wrong.crt"), CERT("wrong.key"), NULL);
    SSL_CTX *expired = tls_server_ctx(CERT("expired.crt"), CERT("expired.key"), NULL);
    SSL_CTX *self = tls_server_ctx(CERT("self.crt"), CERT("self.key"), NULL);
    SSL_CTX *old = SSL_CTX_new(TLS_server_method());   /* a server of TLS 1.2 and nothing newer */
    SSL_CTX_use_certificate_chain_file(old, CERT("food.crt"));
    SSL_CTX_use_PrivateKey_file(old, CERT("food.key"), SSL_FILETYPE_PEM);
    SSL_CTX_set_max_proto_version(old, TLS1_2_VERSION);
    serve(food, pf), serve(wrong, pw), serve(expired, pe), serve(self, ps), serve(mtls, pm), serve(old, p12);
    CHECK_STR(why(cl, pf, "food.test"), "");
    CHECK_STR(why(cl, pf, "localhost"), "");           /* another of its names */
    CHECK_STR(why(cl, pf, "www.food.test"), "hostname mismatch");
    CHECK_STR(why(cl, pw, "food.test"), "hostname mismatch");   /* signed by our CA, but for wrong.test */
    CHECK_STR(why(cl, pe, "food.test"), "certificate has expired");
    CHECK_STR(why(cl, ps, "food.test"), "self-signed certificate");
    CHECK_STR(why(other, pf, "food.test"), "unable to get local issuer certificate");   /* not our CA */
    CHECK(strstr(why(cl, p12, "food.test"), "protocol") != NULL);   /* TLS 1.2 at most: no version in common */
    int fd = net_listen(0, 1);                         /* a port where no one will accept: closed at once */
    struct sockaddr_storage a;
    socklen_t al = sizeof a;
    getsockname(fd, (struct sockaddr *)&a, &al);
    char closed[16];
    sprintf(closed, "%d", ntohs(((struct sockaddr_in *)&a)->sin_port));
    close(fd);
    CHECK(strncmp(why(cl, closed, "food.test"), "connect:", 8) == 0);

    SECTION("15.4 tls_info");
    char err[256];
    SSL *ssl = tls_connect(cl, "127.0.0.1", pf, "food.test", NULL, err, sizeof err);
    struct tlsinfo t;
    memset(&t, 0, sizeof t);
    if (ssl) {
        tls_info(ssl, &t);
        int f = SSL_get_fd(ssl);
        SSL_free(ssl);
        close(f);
    }
    CHECK_STR(t.version, "TLSv1.3");
    CHECK(strncmp(t.cipher, "TLS_AES_", 8) == 0 || strncmp(t.cipher, "TLS_CHACHA20_", 13) == 0);
    CHECK(strcasecmp(t.group, "x25519") == 0 || strstr(t.group, "MLKEM") != NULL);   /* 3.0, or 3.5 and later */
    CHECK_STR(t.alpn, "http/1.1");                     /* we offered h2 first; the server speaks only http/1.1 */
    CHECK_STR(t.peer, "food.test");
    CHECK_STR(t.issuer, "Network Lab CA");
    CHECK(t.days_left >= 360 && t.days_left <= 365);
    CHECK_INT(t.reused, 0);
    CHECK(t.bytes_in > 600 && t.bytes_out > 250);      /* the server sent its certificate; we sent a key share */

    SECTION("15.5 tls_fetch");
    struct tlsclient c = {.ctx = cl, .host = "127.0.0.1", .port = pf, .name = "food.test"};
    char rep[512];
    CHECK_INT(tls_fetch(&c, "8901058000290\n", rep, sizeof rep), 30);
    CHECK_STR(rep, "8901058000290|maggi|384 kcal|e");
    CHECK(c.info.reused == 0 && c.sess != NULL);
    long full = c.info.bytes_in;
    CHECK(tls_fetch(&c, "8901058000290\n", rep, sizeof rep) == 30 && c.info.reused == 1);   /* resumed */
    CHECK(c.info.bytes_in < full - 300);               /* no certificate this time */
    CHECK_STR(c.info.peer, "food.test");               /* the certificate is remembered with the session */
    CHECK(tls_fetch(&c, "12345\n", rep, sizeof rep) == 15 && strcmp(rep, "12345|not found") == 0);
    CHECK_INT(c.info.reused, 1);
    CHECK_INT(tls_fetch(&c, "8901058000290\n", rep, 10), 9);   /* a small buffer: the first 9 bytes, then NUL */
    CHECK_STR(rep, "890105800");
    struct tlsclient m = {.ctx = cl, .host = "127.0.0.1", .port = pm, .name = "food.test"};
    CHECK_INT(tls_fetch(&m, "8901058000290\n", rep, sizeof rep), -1);   /* mutual TLS, and we have no certificate */
    CHECK(strstr(m.err, "certificate required") != NULL);
    CHECK(m.sess == NULL);
    m.ctx = withcert;
    CHECK(tls_fetch(&m, "8901058000290\n", rep, sizeof rep) > 0);
    CHECK_STR(rep, "8901058000290|maggi|384 kcal|e|client=student-01");
    struct tlsclient e = {.ctx = cl, .host = "127.0.0.1", .port = pe, .name = "food.test"};
    CHECK(tls_fetch(&e, "8901058000290\n", rep, sizeof rep) == -1 && strcmp(e.err, "certificate has expired") == 0);

    for (int i = 0; i < nkids; i++)
        kill(kids[i], SIGKILL), waitpid(kids[i], NULL, 0);
    SSL_SESSION_free(c.sess), SSL_SESSION_free(m.sess), SSL_SESSION_free(e.sess);
    SSL_CTX *all[] = {food, mtls, cl, withcert, other, wrong, expired, self, old};
    for (size_t i = 0; i < sizeof all / sizeof all[0]; i++)
        SSL_CTX_free(all[i]);
    return report("test_tls");
}
