/* http.c: Lab 4. Five steps: parsing a request, its headers, serving a file, the requests of a connection, and a
 * stream of tokens. */
#include "http.h"
#include "labutil.h"
#include "netutil.h"
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <unistd.h>

/* TODO 4.1: Parsing the head of a request */
ssize_t http_parse(char *buf, size_t n, struct http_req *r) {
    (void)buf, (void)n, (void)r;
    TODO("4.1");
}

/* TODO 4.2: Headers, and whether the connection stays open */
const char *http_header(const struct http_req *r, const char *name) {
    (void)r, (void)name;
    TODO("4.2");
}

int http_keep_alive(const struct http_req *r) {
    (void)r;
    TODO("4.2");
}

/* TODO 4.3: Serving a file, with its type and its ETag */
int serve_file(int fd, const char *root, const struct http_req *r) {
    (void)fd, (void)root, (void)r;
    TODO("4.3");
}

/* TODO 4.4: The requests of one connection */
void handle_conn(int fd, const char *root) {
    (void)fd, (void)root;
    TODO("4.4");
}

/* TODO 4.5: Streaming tokens: Server-Sent Events in chunks */
int send_sse_tokens(int fd, const char *text, int delay_ms) {
    (void)fd, (void)text, (void)delay_ms;
    TODO("4.5");
}
