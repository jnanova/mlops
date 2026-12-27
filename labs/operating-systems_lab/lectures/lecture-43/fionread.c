/* fionread.c: ioctl, the catch-all call: here, "how many bytes are waiting in this pipe?" */
#include <stdio.h>
#include <sys/ioctl.h>
#include <unistd.h>

int main(void) {
    int p[2], waiting;
    if (pipe(p) < 0)
        return 1;
    if (write(p[1], "twelve bytes", 12) != 12)
        return 1;
    ioctl(p[0], FIONREAD, &waiting);    /* a request number and an argument: the meaning depends on the device */
    printf("bytes waiting in the pipe: %d\n", waiting);
    return 0;
}
