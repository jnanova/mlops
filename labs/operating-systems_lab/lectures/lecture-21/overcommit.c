/* overcommit.c: malloc of sizes up to more than the computer has, without touching the memory */
#include <stdio.h>
#include <stdlib.h>
#include <sys/sysinfo.h>

int main(void) {
    struct sysinfo si;
    sysinfo(&si);
    printf("this computer: %lu GiB of memory, %lu GiB of swap\n", si.totalram * si.mem_unit >> 30,
           si.totalswap * si.mem_unit >> 30);
    size_t gib[] = {1, 8, 12, 64, 1024};
    for (int i = 0; i < 5; i++) {
        void *p = malloc(gib[i] << 30);
        printf("malloc(%4zu GiB): %s\n", gib[i], p ? "granted (nothing touched yet)" : "refused (NULL)");
        free(p);
    }
    return 0;
}
