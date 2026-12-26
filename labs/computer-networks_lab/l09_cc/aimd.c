/* aimd.c: two flows sharing a link of capacity 100 (given), built on steps 9.1 and 9.2. Starting from windows of 5
 * and 45, each rule runs ROUNDS rounds (default 300); the windows go to out/aimd_RULE.csv, and the table shows how
 * fair the shares are (Jain's index) and how full the link is.
 *     ./aimd [ROUNDS]
 */
#include "cc.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>

int main(int argc, char **argv) {
    int rounds = argc > 1 ? atoi(argv[1]) : 300;
    static const struct { const char *name; struct rule r; } rules[] = {
        {"AIMD", {1, 1, 0.5, 0}},                      /* +1 a round; halve on a loss: what TCP Reno does */
        {"AIAD", {1, 1, 1, 8}},                        /* +1 a round; 8 less on a loss */
        {"MIMD", {0, 1.05, 0.5, 0}},                   /* 5% more a round; halve on a loss */
    };
    mkdir("out", 0755);
    printf("rule   Jain's index after 0, 25, 50, 100, %d rounds    link used, last 100 rounds   windows at the end\n",
           rounds);
    for (int k = 0; k < 3; k++) {
        double w[2] = {5, 45}, used = 0;
        char path[64];
        snprintf(path, sizeof path, "out/aimd_%s.csv", rules[k].name);
        FILE *f = fopen(path, "w");
        if (!f)
            die("aimd: cannot write %s", path);
        fprintf(f, "round,w1,w2,loss\n");
        printf("%-6s", rules[k].name);
        for (int i = 0; i <= rounds; i++) {
            if (i == 0 || i == 25 || i == 50 || i == 100 || i == rounds)
                printf(" %5.3f", jain(w, 2));
            int loss = i < rounds ? cc_round(w, 2, 100, &rules[k].r) : 0;
            fprintf(f, "%d,%.3f,%.3f,%d\n", i + 1, w[0], w[1], loss);
            if (i >= rounds - 100 && i < rounds)
                used += (w[0] + w[1] > 100 ? 100 : w[0] + w[1]) / 100;
        }
        fclose(f);
        printf("%35.0f%%   %8.1f %6.1f\n", used, w[0], w[1]);
    }
    return 0;
}
