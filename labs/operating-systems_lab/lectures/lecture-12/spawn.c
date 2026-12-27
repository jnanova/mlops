/* spawn.c: the same jobs with system and with posix_spawnp */
#include <spawn.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/wait.h>

extern char **environ;

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);   /* line by line, so that our lines and the children's keep their order */
    int st = system("exit 3");
    printf("system(\"exit 3\") returned %d: exited with %d\n", st, WEXITSTATUS(st));
    st = system("grep -c Maggi ../data/products.csv");
    printf("system(grep) returned %d\n", st);

    pid_t pid;
    char *argv[] = {"wc", "-c", "../data/products.bin", NULL};
    int e = posix_spawnp(&pid, "wc", NULL, NULL, argv, environ);   /* returns an error number, not -1 */
    if (e != 0) {
        fprintf(stderr, "posix_spawnp failed: error %d\n", e);
        return 1;
    }
    waitpid(pid, &st, 0);
    printf("posix_spawnp(wc): exited with %d\n", WEXITSTATUS(st));
    return 0;
}
