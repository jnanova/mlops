/* hello.c: the same words written twice, by the library and by a system call */
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    printf("hello from printf\n");
    fflush(stdout);                     /* make printf hand its buffer to the kernel now */
    const char *msg = "hello from write\n";
    if (write(1, msg, strlen(msg)) < 0) /* descriptor 1 is the standard output */
        return 1;
    return 0;
}
