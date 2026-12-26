/* products.c: loading products.bin and products.names (see product.h). */
#include "product.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

const char *const NUTR_NAMES[N_NUTR] = {"energy_kcal", "fat", "saturated_fat", "carbohydrates", "sugars", "fibre",
                                         "protein", "salt"};

static void *load_file(const char *path, size_t *len, size_t extra) {
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return NULL;
    struct stat st;
    if (fstat(fd, &st) < 0) {
        close(fd);
        return NULL;
    }
    char *buf = malloc((size_t)st.st_size + extra);
    if (buf == NULL || io_read_full(fd, buf, (size_t)st.st_size) != st.st_size) {
        int e = errno;
        free(buf);
        close(fd);
        errno = e ? e : EIO;
        return NULL;
    }
    close(fd);
    *len = (size_t)st.st_size;
    return buf;
}

struct product *prod_load(const char *path, size_t *n) {
    size_t len;
    struct product *p = load_file(path, &len, 0);
    if (p == NULL)
        return NULL;
    if (len % sizeof(struct product) != 0) {
        free(p);
        errno = EINVAL;
        return NULL;
    }
    *n = len / sizeof(struct product);
    return p;
}

char *names_load(const char *path, size_t *len) {
    char *s = load_file(path, len, 1);
    if (s != NULL)
        s[*len] = '\0';
    return s;
}

const char *prod_name(const struct product *p, const char *names, char *buf, size_t size) {
    size_t n = p->name_len < size - 1 ? p->name_len : size - 1;
    memcpy(buf, names + p->name_off, n);
    buf[n] = '\0';
    return buf;
}

const struct product *prod_find(const struct product *p, size_t n, const char *code) {
    size_t lo = 0, hi = n;                          /* the records are sorted by barcode, as text */
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        int c = strncmp(p[mid].code, code, sizeof p[mid].code);
        if (c == 0)
            return &p[mid];
        if (c < 0)
            lo = mid + 1;
        else
            hi = mid;
    }
    return NULL;
}
