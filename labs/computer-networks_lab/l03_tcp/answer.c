/* answer.c: the answers of the lookup server (given): "CODE|NAME|ENERGY kcal|GRADE" or "CODE|not found". */
#include "product.h"
#include "tcp.h"
#include <math.h>
#include <stdio.h>
#include <string.h>

static struct product *P;
static size_t N;
static char *NAMES;

int answer_init(const char *dir) {
    char path[512];
    size_t nlen;
    snprintf(path, sizeof path, "%s/products.bin", dir);
    P = prod_load(path, &N);
    snprintf(path, sizeof path, "%s/products.names", dir);
    NAMES = names_load(path, &nlen);
    return P && NAMES ? 0 : -1;
}

size_t answer(const char *req, size_t n, char *out, size_t cap) {
    char code[24];
    if (n >= sizeof code)
        n = sizeof code - 1;
    memcpy(code, req, n);
    code[n] = '\0';
    const struct product *q = prod_find(P, N, code);
    int k;
    if (q) {
        char name[200];
        prod_name(q, NAMES, name, sizeof name);
        k = snprintf(out, cap, "%s|%s|%.0f kcal|%c", code, name[0] ? name : "(no name)",
                     isnan(q->nutr[N_ENERGY]) ? 0.0 : q->nutr[N_ENERGY], q->nutriscore);
    } else {
        k = snprintf(out, cap, "%s|not found", code);
    }
    return k < (int)cap ? (size_t)k : cap - 1;
}
