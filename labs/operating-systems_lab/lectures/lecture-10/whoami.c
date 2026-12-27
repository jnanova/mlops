/* whoami.c: what the kernel keeps for this process, read from /proc/self/status */
#include <stdio.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    printf("getpid() = %d, getppid() = %d\n", (int)getpid(), (int)getppid());
    FILE *f = fopen("/proc/self/status", "r");
    if (f == NULL) {
        perror("/proc/self/status");
        return 1;
    }
    const char *keep[] = {"Name:", "State:", "PPid:", "Uid:", "Threads:", "VmRSS:", "SigBlk:", "SigCgt:",
                          "voluntary_ctxt_switches:", "nonvoluntary_ctxt_switches:"};
    char line[256];
    while (fgets(line, sizeof line, f))
        for (size_t i = 0; i < sizeof keep / sizeof keep[0]; i++)
            if (strncmp(line, keep[i], strlen(keep[i])) == 0)
                fputs(line, stdout);
    fclose(f);
    return 0;
}
