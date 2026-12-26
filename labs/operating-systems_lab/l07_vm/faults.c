/* faults.c: page faults when fresh memory is touched (given; it calls faults_for_touch, step 7.3).
 *     ./faults OUT.csv     touches 1 MiB to 128 MiB with a stride of one page, and writes faults and times */
#include "vm.h"
#include "labutil.h"
#include <stdio.h>

int main(int argc, char **argv) {
    FILE *f = argc > 1 ? fopen(argv[1], "w") : stdout;
    if (f == NULL)
        die("faults: %s", argv[1]);
    fprintf(f, "mib,pages,faults,seconds\n");
    printf("%8s %8s %8s %10s %12s\n", "MiB", "pages", "faults", "seconds", "us a fault");
    for (size_t mib = 1; mib <= 128; mib *= 2) {
        size_t bytes = mib << 20;
        double t0 = now_sec();
        long faults = faults_for_touch(bytes, 4096);
        double t = now_sec() - t0;
        printf("%8zu %8zu %8ld %10.4f %12.3f\n", mib, bytes / 4096, faults, t, 1e6 * t / (double)faults);
        fprintf(f, "%zu,%zu,%ld,%.6f\n", mib, bytes / 4096, faults, t);
    }
    if (f != stdout)
        fclose(f);
    return 0;
}
