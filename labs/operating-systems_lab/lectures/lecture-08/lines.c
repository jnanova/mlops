/* lines.c: 1000 short lines, with the buffering chosen by the argument */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    const char *mode = argc > 1 ? argv[1] : "full";
    if (strcmp(mode, "line") == 0)
        setvbuf(stdout, NULL, _IOLBF, 0);       /* line buffered: flush at every newline */
    else if (strcmp(mode, "none") == 0)
        setvbuf(stdout, NULL, _IONBF, 0);       /* unbuffered: every printf goes straight out */
    for (int i = 0; i < 1000; i++)
        printf("product %4d, grade %c\n", i, "abcde"[i % 5]);
    return 0;
}
