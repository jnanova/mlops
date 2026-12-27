/* zombie2.c: the child has ended; until the parent waits, the kernel keeps its record */
#include <stdio.h>
#include <string.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

static void show_state(pid_t pid, const char *when) {
    char path[64], line[128];
    snprintf(path, sizeof path, "/proc/%d/status", (int)pid);
    FILE *f = fopen(path, "r");
    if (f == NULL) {
        printf("%s: no /proc entry for the child any more\n", when);
        return;
    }
    while (fgets(line, sizeof line, f))
        if (strncmp(line, "State:", 6) == 0)
            printf("%s: %s", when, line);
    fclose(f);
}

int main(void) {
    pid_t pid = fork();
    if (pid == 0)
        _exit(0);                       /* the child ends at once */
    nanosleep(&(struct timespec){0, 200000000}, NULL);   /* 0.2 s: the child has surely ended by now */
    show_state(pid, "before wait");
    waitpid(pid, NULL, 0);
    show_state(pid, "after wait ");
    return 0;
}
