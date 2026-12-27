/* cloexec.c: two descriptors, one marked close-on-exec; the new program sees which are open */
#include <fcntl.h>
#include <stdio.h>
#include <unistd.h>

int main(void) {
    int a = open("../data/products.csv", O_RDONLY);             /* inherited by exec */
    int b = open("../data/products.bin", O_RDONLY | O_CLOEXEC); /* closed by exec */
    printf("before exec: descriptors %d and %d are open\n", a, b);
    fflush(stdout);
    execlp("sh", "sh", "-c",
           "for fd in 3 4; do if [ -e /proc/$$/fd/$fd ]; then echo \"after exec: $fd is open: $(readlink /proc/$$/fd/$fd)\";"
           " else echo \"after exec: $fd is closed\"; fi; done", (char *)NULL);
    perror("exec");
    return 1;
}
