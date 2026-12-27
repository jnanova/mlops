/* atexit.c: atexit functions and stdio buffers, at exit, at _exit and at a signal */
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

static void bye(void) { printf("  atexit function: removing the temporary files\n"); }

int main(int argc, char **argv) {
    atexit(bye);
    printf("  working (this line waits in the stdio buffer)\n");
    const char *how = argc > 1 ? argv[1] : "exit";
    if (strcmp(how, "_exit") == 0)
        _exit(0);
    if (strcmp(how, "kill") == 0)
        raise(SIGTERM);
    exit(0);
}
