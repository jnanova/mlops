/* test_http.c: the tests of Lab 4 (make test). The server runs in a child process on a free port. */
#include "http.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <signal.h>
#include <stdio.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/wait.h>
#include <unistd.h>

static char PORT[16];

/* sends req on a new connection (or on fd if fd >= 0) and reads until the server closes or max bytes */
static size_t exchange(int fd, const char *req, char *out, size_t max) {
    int own = fd < 0;
    if (own)
        fd = net_connect("127.0.0.1", PORT);
    if (fd < 0)
        return 0;
    io_write_all(fd, req, strlen(req));
    size_t got = 0;
    ssize_t r;
    while (got < max - 1 && (r = read(fd, out + got, max - 1 - got)) > 0)
        got += (size_t)r;
    out[got] = '\0';
    if (own)
        close(fd);
    return got;
}

static int count(const char *s, const char *sub) {
    int n = 0;
    for (const char *p = s; (p = strstr(p, sub)) != NULL; p += strlen(sub))
        n++;
    return n;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    SECTION("4.1 http_parse");
    struct http_req r;
    char b1[] = "GET /index.html?x=1 HTTP/1.1\r\nHost: a.example\r\nUser-Agent:  curl/8.5.0  \r\n\r\nNEXT";
    size_t n1 = strlen(b1);                            /* before http_parse writes NUL bytes into b1 */
    CHECK_INT(http_parse(b1, n1, &r), (ssize_t)n1 - 4);
    CHECK_STR(r.method, "GET");
    CHECK_STR(r.target, "/index.html?x=1");
    CHECK_STR(r.version, "HTTP/1.1");
    CHECK_INT(r.nhdr, 2);
    CHECK_STR(r.name[1], "User-Agent");
    CHECK_STR(r.value[1], "curl/8.5.0");               /* the spaces around a value are not part of it */
    char b2[] = "GET / HTTP/1.1\r\nHost: a";
    CHECK_INT(http_parse(b2, strlen(b2), &r), 0);      /* not complete yet */
    char b3[] = "GET /\r\n\r\n";
    CHECK_INT(http_parse(b3, strlen(b3), &r), -1);     /* no version */
    char b4[] = "GET / HTTP/1.1\r\nBad Header: x\r\n\r\n";
    CHECK_INT(http_parse(b4, strlen(b4), &r), -1);     /* a space before the colon */
    char b5[] = "GET index.html HTTP/1.1\r\n\r\n";
    CHECK_INT(http_parse(b5, strlen(b5), &r), -1);     /* the target must start with / */
    static char big[MAXHEAD + 100];
    memset(big, 'a', sizeof big);
    memcpy(big, "GET / HTTP/1.1\r\nX: ", 19);
    CHECK_INT(http_parse(big, sizeof big, &r), -2);    /* no end in sight, and too long */
    char b6[1200] = "GET / HTTP/1.1\r\n";
    for (int i = 0; i < 40; i++)
        strcat(b6, "X-A: 1\r\n");
    strcat(b6, "\r\n");
    CHECK_INT(http_parse(b6, strlen(b6), &r), -2);     /* more than 32 headers */

    SECTION("4.2 http_header and http_keep_alive");
    char b7[] = "GET / HTTP/1.1\r\nhost: x\r\nCONNECTION: Close\r\n\r\n";
    CHECK(http_parse(b7, strlen(b7), &r) > 0);
    CHECK_STR(http_header(&r, "Host"), "x");
    CHECK_STR(http_header(&r, "connection"), "Close");
    CHECK(http_header(&r, "Accept") == NULL);
    CHECK_INT(http_keep_alive(&r), 0);
    char b8[] = "GET / HTTP/1.1\r\nHost: x\r\n\r\n";
    http_parse(b8, strlen(b8), &r);
    CHECK_INT(http_keep_alive(&r), 1);
    char b9[] = "GET / HTTP/1.0\r\n\r\n";
    http_parse(b9, strlen(b9), &r);
    CHECK_INT(http_keep_alive(&r), 0);
    char b10[] = "GET / HTTP/1.0\r\nConnection: keep-alive\r\n\r\n";
    http_parse(b10, strlen(b10), &r);
    CHECK_INT(http_keep_alive(&r), 1);

    int lfd = net_listen(0, 16);
    struct sockaddr_storage a;
    socklen_t al = sizeof a;
    getsockname(lfd, (struct sockaddr *)&a, &al);
    snprintf(PORT, sizeof PORT, "%d", ntohs(a.ss_family == AF_INET6 ? ((struct sockaddr_in6 *)&a)->sin6_port
                                                                     : ((struct sockaddr_in *)&a)->sin_port));
    pid_t pid = fork();
    if (pid == 0) {                                    /* the server: one connection at a time is enough here */
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        for (;;) {
            int c = accept(lfd, NULL, NULL);
            if (c >= 0)
                handle_conn(c, "www");
        }
    }
    static char out[65536];

    SECTION("4.3 serve_file");
    exchange(-1, "GET / HTTP/1.1\r\nHost: t\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 200 OK\r\n", 17) == 0);
    CHECK(strstr(out, "Content-Type: text/html; charset=utf-8\r\n") != NULL);
    CHECK(strstr(out, "<h1>Product lookup</h1>") != NULL);
    char *et = strstr(out, "ETag: ");
    CHECK(et != NULL);
    char etag[64] = "";
    if (et)
        sscanf(et + 6, "%63[^\r]", etag);
    char req[256];
    snprintf(req, sizeof req, "GET /index.html HTTP/1.1\r\nIf-None-Match: %s\r\nConnection: close\r\n\r\n", etag);
    size_t n = exchange(-1, req, out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 304 Not Modified\r\n", 27) == 0);
    CHECK(n > 4 && strcmp(out + n - 4, "\r\n\r\n") == 0);   /* no body after a 304 */
    exchange(-1, "GET /dot.png HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strstr(out, "Content-Type: image/png\r\n") != NULL && strstr(out, "Content-Length: ") != NULL);
    exchange(-1, "GET /../Makefile HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 403", 12) == 0);
    exchange(-1, "GET /nothing.html HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 404", 12) == 0);
    n = exchange(-1, "HEAD /style.css HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 200", 12) == 0 && strcmp(out + n - 4, "\r\n\r\n") == 0);   /* HEAD: no body */

    SECTION("4.4 handle_conn");
    int c = net_connect("127.0.0.1", PORT);
    exchange(c, "GET /style.css HTTP/1.1\r\nHost: t\r\n\r\nGET /api/product/8901058000290 HTTP/1.1\r\nHost: t\r\n\r\n"
                "GET /api/product/42 HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    close(c);
    CHECK_INT(count(out, "HTTP/1.1 "), 3);             /* three pipelined requests, three answers, one connection */
    CHECK(strstr(out, "\"name\": \"maggi\"") != NULL && strstr(out, "\"energy_kcal\": 384") != NULL);
    CHECK(strstr(out, "HTTP/1.1 404 Not Found") != NULL);
    exchange(-1, "POST / HTTP/1.1\r\nConnection: close\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 405", 12) == 0);
    exchange(-1, "BROKEN\r\n\r\n", out, sizeof out);
    CHECK(strncmp(out, "HTTP/1.1 400", 12) == 0);
    exchange(-1, "GET / HTTP/1.0\r\n\r\n", out, sizeof out);   /* 1.0: closed after one answer */
    CHECK(strncmp(out, "HTTP/1.1 200", 12) == 0 && strstr(out, "Connection: close") != NULL);

    SECTION("4.5 send_sse_tokens");
    double t0 = now_sec();
    exchange(-1, "GET /api/stream HTTP/1.1\r\n\r\n", out, sizeof out);
    double t = now_sec() - t0;
    CHECK(strstr(out, "Transfer-Encoding: chunked\r\n") != NULL);
    CHECK(strstr(out, "Content-Type: text/event-stream\r\n") != NULL);
    CHECK(strstr(out, "\r\nf\r\ndata: Packets\n\n\r\n") != NULL);   /* 15 bytes: f in hex */
    CHECK_INT(count(out, "data: "), 14);               /* 13 tokens and [DONE] */
    CHECK(strstr(out, "data: [DONE]\n\n\r\n0\r\n\r\n") != NULL);
    CHECK(t > 0.45);                                   /* 13 pauses of 40 ms: the tokens came over time */
    kill(pid, SIGKILL);
    waitpid(pid, NULL, 0);
    return report("test_http");
}
