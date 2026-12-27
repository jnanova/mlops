/* shmpub.c: one process publishes model weights in a named shared-memory object; others, unrelated, read them.
 *     ./shmpub         creates the object and writes the weights
 *     ./shmpub read    maps it and prints them        ./shmpub remove    removes the name */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

struct weights {
    int version;
    float w[4];
};

int main(int argc, char **argv) {
    const char *name = "/course_weights";       /* appears as /dev/shm/course_weights */
    if (argc > 1 && strcmp(argv[1], "remove") == 0)
        return shm_unlink(name) < 0;    /* the name goes; the memory goes when the last mapping does */
    if (argc > 1 && strcmp(argv[1], "read") == 0) {
        int fd = shm_open(name, O_RDONLY, 0);
        if (fd < 0) {
            perror("shm_open");
            return 1;
        }
        const struct weights *s = mmap(NULL, sizeof *s, PROT_READ, MAP_SHARED, fd, 0);
        close(fd);                      /* the mapping stays after the descriptor is closed */
        printf("reader: version %d, w = %.2f %.2f %.2f %.2f\n", s->version, s->w[0], s->w[1], s->w[2], s->w[3]);
        return 0;
    }
    int fd = shm_open(name, O_CREAT | O_RDWR, 0600);
    if (fd < 0 || ftruncate(fd, sizeof(struct weights)) < 0) {  /* a new object has size 0: give it one */
        perror("shm_open");
        return 1;
    }
    struct weights *s = mmap(NULL, sizeof *s, PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    *s = (struct weights){.version = 7, .w = {9.0f, 3.9f, 4.1f, 0.5f}};
    printf("publisher: wrote version %d into %s\n", s->version, name);
    return 0;
}
