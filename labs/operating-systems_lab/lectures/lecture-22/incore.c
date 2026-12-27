/* incore.c: the resident pages of products.csv, after eviction, after reading half, and in another process */
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

static void resident(const char *when, const char *path) {
    int fd = open(path, O_RDONLY);
    struct stat st;
    fstat(fd, &st);
    size_t pages = ((size_t)st.st_size + 4095) / 4096, in = 0;
    void *p = mmap(NULL, (size_t)st.st_size, PROT_READ, MAP_SHARED, fd, 0);
    unsigned char *vec = malloc(pages);
    mincore(p, (size_t)st.st_size, vec);           /* one byte per page; bit 0: resident */
    for (size_t i = 0; i < pages; i++)
        in += vec[i] & 1;
    printf("%-36s %4zu of %zu pages in memory\n", when, in, pages);
    free(vec);
    munmap(p, (size_t)st.st_size);
    close(fd);
}

int main(void) {
    const char *path = "../data/products.csv";
    int fd = open(path, O_RDONLY);
    posix_fadvise(fd, 0, 0, POSIX_FADV_DONTNEED);  /* evict the file's clean pages */
    resident("after eviction:", path);
    char buf[65536];
    for (long got = 0; got < 4674433 / 2;)        /* read the first half */
        got += read(fd, buf, sizeof buf);
    resident("after reading the first half:", path);
    fflush(stdout);
    if (fork() == 0) {
        resident("seen from another process:", path);
        fflush(stdout);                            /* _exit does not flush */
        _exit(0);
    }
    wait(NULL);
    close(fd);
    return 0;
}
