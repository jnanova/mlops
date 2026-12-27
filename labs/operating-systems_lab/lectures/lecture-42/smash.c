/* smash.c: a classic bug, a fixed-size buffer on the stack and an unchecked copy into it */
#include <stdio.h>
#include <string.h>

static void greet(const char *name) {
    char buf[16];
    strcpy(buf, name);                  /* no check of the length: a longer name runs past the end of buf */
    printf("hello, %s\n", buf);
    fflush(stdout);                     /* print it now: the return below may crash */
}

int main(int argc, char **argv) {
    greet(argc > 1 ? argv[1] : "asha");
    return 0;
}
