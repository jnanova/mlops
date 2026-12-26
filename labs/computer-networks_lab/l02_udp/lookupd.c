/* lookupd.c: a product-lookup server over UDP (given). A request is a 4-byte id and a barcode as text; the reply is
 * the same id and "CODE|NAME|ENERGY kcal|GRADE", or "CODE|not found".
 *     ./lookupd PORT [DATA_DIR]       (DATA_DIR defaults to ../data)
 */
#include "labutil.h"
#include "netutil.h"
#include "product.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "usage: %s PORT [DATA_DIR]\n", argv[0]);
        return 2;
    }
    const char *dir = argc > 2 ? argv[2] : "../data";
    char path[512];
    size_t n, nlen;
    snprintf(path, sizeof path, "%s/products.bin", dir);
    struct product *p = prod_load(path, &n);
    snprintf(path, sizeof path, "%s/products.names", dir);
    char *names = names_load(path, &nlen);
    if (!p || !names)
        die("lookupd: cannot read the products in %s", dir);
    int fd = net_udp(NULL, argv[1], NULL, NULL);
    if (fd < 0)
        die("lookupd: port %s", argv[1]);
    for (;;) {
        char req[64], rep[512];
        struct sockaddr_storage from;
        socklen_t fl = sizeof from;
        ssize_t r = recvfrom(fd, req, sizeof req - 1, 0, (struct sockaddr *)&from, &fl);
        if (r < 4)
            continue;
        req[r] = '\0';
        const char *code = req + 4;
        const struct product *q = prod_find(p, n, code);
        memcpy(rep, req, 4);
        int k;
        if (q) {
            char name[200];
            prod_name(q, names, name, sizeof name);
            k = snprintf(rep + 4, sizeof rep - 4, "%s|%s|%.0f kcal|%c", code, name[0] ? name : "(no name)",
                         isnan(q->nutr[N_ENERGY]) ? 0.0 : q->nutr[N_ENERGY], q->nutriscore);
        } else {
            k = snprintf(rep + 4, sizeof rep - 4, "%s|not found", code);
        }
        sendto(fd, rep, (size_t)(4 + k), 0, (struct sockaddr *)&from, fl);
    }
}
