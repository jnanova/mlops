/* http_util.c: helpers of the HTTP server (given). */
#include "http.h"
#include "labutil.h"
#include "product.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

const char *status_text(int s) {
    switch (s) {
    case 200: return "OK";
    case 304: return "Not Modified";
    case 400: return "Bad Request";
    case 403: return "Forbidden";
    case 404: return "Not Found";
    case 405: return "Method Not Allowed";
    case 431: return "Request Header Fields Too Large";
    case 505: return "HTTP Version Not Supported";
    default: return "Error";
    }
}

int send_simple(int fd, int status, const char *ctype, const char *body, int keep) {
    char head[512];
    size_t blen = strlen(body);
    int n = snprintf(head, sizeof head,
                     "HTTP/1.1 %d %s\r\nContent-Type: %s\r\nContent-Length: %zu\r\nConnection: %s\r\n\r\n", status,
                     status_text(status), ctype, blen, keep ? "keep-alive" : "close");
    if (io_write_all(fd, head, (size_t)n) < 0 || io_write_all(fd, body, blen) < 0)
        return -1;
    return status;
}

const char *mime_type(const char *path) {
    const char *dot = strrchr(path, '.');
    static const char *map[][2] = {{".html", "text/html; charset=utf-8"}, {".css", "text/css"},
                                   {".js", "text/javascript"}, {".json", "application/json"},
                                   {".png", "image/png"}, {".svg", "image/svg+xml"}, {".txt", "text/plain; charset=utf-8"}};
    for (size_t i = 0; dot && i < sizeof map / sizeof map[0]; i++)
        if (strcmp(dot, map[i][0]) == 0)
            return map[i][1];
    return "application/octet-stream";
}

static struct product *P;
static size_t N;
static char *NAMES;

static void json_string(char **o, size_t *left, const char *s) {     /* "s", with the escapes of JSON */
    char *p = *o;
    size_t l = *left;
#define PUT(c) do { if (l > 1) { *p++ = (c); l--; } } while (0)
    PUT('"');
    for (; *s; s++) {
        unsigned char c = (unsigned char)*s;
        if (c == '"' || c == '\\') {
            PUT('\\');
            PUT((char)c);
        } else if (c < 0x20) {
            char u[8];
            snprintf(u, sizeof u, "\\u%04x", c);
            for (char *q = u; *q; q++)
                PUT(*q);
        } else {
            PUT((char)c);
        }
    }
    PUT('"');
#undef PUT
    *p = '\0';
    *o = p, *left = l;
}

int product_json(const char *code, char *out, size_t cap) {
    if (P == NULL) {
        size_t nlen;
        P = prod_load("../data/products.bin", &N);
        NAMES = names_load("../data/products.names", &nlen);
        if (!P || !NAMES)
            die("product_json: cannot read ../data");
    }
    const struct product *q = prod_find(P, N, code);
    if (q == NULL) {
        snprintf(out, cap, "{\"error\": \"no product with this barcode\"}\n");
        return 404;
    }
    char name[200], *o = out;
    prod_name(q, NAMES, name, sizeof name);
    size_t left = cap;
    int k = snprintf(o, left, "{\"code\": ");
    o += k, left -= (size_t)k;
    json_string(&o, &left, q->code);
    k = snprintf(o, left, ", \"name\": ");
    o += k, left -= (size_t)k;
    json_string(&o, &left, name);
    if (isnan(q->nutr[N_ENERGY]))
        k = snprintf(o, left, ", \"energy_kcal\": null, \"nutriscore\": \"%c\"}\n", q->nutriscore);
    else
        k = snprintf(o, left, ", \"energy_kcal\": %g, \"nutriscore\": \"%c\"}\n", q->nutr[N_ENERGY], q->nutriscore);
    return 200;
}
