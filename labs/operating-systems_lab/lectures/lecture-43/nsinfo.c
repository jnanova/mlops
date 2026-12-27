/* nsinfo.c: what a process can see of its own isolation: its process id, its host name and its namespaces */
#include <stdio.h>
#include <unistd.h>

int main(void) {
    char host[64], link[64], path[64];
    gethostname(host, sizeof host);
    printf("pid %d, parent %d, host name \"%s\"\n", (int)getpid(), (int)getppid(), host);
    const char *ns[] = {"pid", "uts", "mnt", "net", "user"};
    for (int i = 0; i < 5; i++) {
        snprintf(path, sizeof path, "/proc/self/ns/%s", ns[i]);
        ssize_t n = readlink(path, link, sizeof link - 1);
        link[n > 0 ? n : 0] = '\0';
        printf("  %-4s namespace %s\n", ns[i], link);
    }
    return 0;
}
