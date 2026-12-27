/* stream.c: three writes into a pipe, one read: a pipe keeps the bytes, not the messages */
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

int main(void) {
    int p[2];
    if (pipe(p) < 0) {
        perror("pipe");
        return 1;
    }
    if (fork() == 0) {
        const char *msgs[] = {"loss=0.91", "loss=0.47", "loss=0.33"};
        for (int i = 0; i < 3; i++)     /* three messages, three writes */
            if (write(p[1], msgs[i], strlen(msgs[i])) < 0)
                _exit(1);
        _exit(0);
    }
    close(p[1]);
    wait(NULL);                         /* the writer has finished: all three are in the pipe */
    char buf[100];
    ssize_t n = read(p[0], buf, sizeof buf);
    printf("one read returned %zd bytes: \"%.*s\"\n", n, (int)n, buf);
    return 0;
}
