/* maplines.c: the lines of the products table, and those that mention Parle, through mmap */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    int fd = open("../data/products.csv", O_RDONLY);
    struct stat st;
    if (fd < 0 || fstat(fd, &st) < 0) {
        perror("products.csv");
        return 1;
    }
    size_t n = (size_t)st.st_size;
    const char *p = mmap(NULL, n, PROT_READ, MAP_SHARED, fd, 0);
    close(fd);                          /* the mapping does not need the descriptor */
    if (p == MAP_FAILED) {
        perror("mmap");
        return 1;
    }
    long lines = 0, parle = 0;
    for (const char *q = p, *end = p + n; q < end;) {
        const char *nl = memchr(q, '\n', (size_t)(end - q));    /* the end of this line */
        if (nl == NULL)
            nl = end;
        lines++;
        if (memmem(q, (size_t)(nl - q), "Parle", 5))
            parle++;
        q = nl + 1;
    }
    printf("%zu bytes, %ld lines, %ld mention Parle\n", n, lines, parle);
    munmap((void *)p, n);
    return 0;
}
