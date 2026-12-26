/* http.h: Lab 4, an HTTP/1.1 server. */
#ifndef HTTP_H
#define HTTP_H
#include <stddef.h>
#include <sys/types.h>

enum { MAXHDRS = 32, MAXHEAD = 8192 };

struct http_req {
    char *method, *target, *version;      /* point into the buffer that was parsed */
    int nhdr;
    char *name[MAXHDRS], *value[MAXHDRS]; /* the headers, as sent (values without the spaces around them) */
};

/* 4.1 Parses the request head at the start of buf[0..n): returns the bytes it used (up to and including the blank
 * line), 0 if the head is not complete yet, -1 if it is malformed (400), -2 if it is too large (431). It writes
 * NUL bytes into buf to end the strings. */
ssize_t http_parse(char *buf, size_t n, struct http_req *r);
/* 4.2 */
const char *http_header(const struct http_req *r, const char *name);     /* the value, or NULL; names have no case */
int http_keep_alive(const struct http_req *r);                           /* 1 if the connection stays open */
/* 4.3 a file of the folder root: 200, 304 (If-None-Match), 403 (..), 404; returns the status sent, -1 on error */
int serve_file(int fd, const char *root, const struct http_req *r);
/* 4.4 the requests of one connection, until it closes or asks to close */
void handle_conn(int fd, const char *root);
/* 4.5 a stream of tokens as Server-Sent Events, with chunked encoding; 0 or -1 */
int send_sse_tokens(int fd, const char *text, int delay_ms);

/* given (http_util.c) */
int send_simple(int fd, int status, const char *ctype, const char *body, int keep);    /* a whole response */
const char *status_text(int status);
const char *mime_type(const char *path);
int product_json(const char *code, char *out, size_t cap);        /* 200 with the JSON, or 404 */
#endif
