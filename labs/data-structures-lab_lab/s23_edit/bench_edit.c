/* bench_edit.c: the edit distance measured (Session 23): three alignments; the word error rate of a speech
 * recogniser on data/asr.txt; a spelling corrector that looks for the nearest words of data/vocab.txt; and the full
 * table against two rows, in time and in memory. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "bench.h"
#include "edit.h"
#include "rng.h"

#define MAXW 64                         /* words in a sentence */
#define NV 5000                         /* words in the vocabulary */

static int D[(2 * MAXW + 1) * (2 * MAXW + 1)];

/* splits s at the spaces, in place, into at most max words; returns how many */
static int split(char *s, char **w, int max) {
    int n = 0;
    for (char *t = strtok(s, " \n"); t && n < max; t = strtok(NULL, " \n"))
        w[n++] = t;
    return n;
}

/* the words of a sentence as a string with one byte per word: each distinct word of the pair gets its own code */
static char *dict[2 * MAXW];
static int ndict;
static void encode(char **w, int n, char *out) {
    for (int i = 0; i < n; i++) {
        int k = 0;
        while (k < ndict && strcmp(dict[k], w[i]) != 0)
            k++;
        if (k == ndict)
            dict[ndict++] = w[i];
        out[i] = (char)(k + 1);
    }
    out[n] = '\0';
}

/* the width of the alignment of two sentences, with each column as wide as its longer word and a space after it */
static int width(char **a, char **b, const char *ops) {
    int sum = 0, i = 0, j = 0;
    for (const char *p = ops; *p; p++) {
        int x = *p == 'I' ? 0 : (int)strlen(a[i++]), y = *p == 'D' ? 0 : (int)strlen(b[j++]);
        sum += (x > y ? x : y) + 1;
    }
    return sum;
}

/* the alignment of two sentences in three lines, each column as wide as its longer word; a missing word is shown
 * as dashes and the operation of a column under it */
static void show_words(char **a, char **b, const char *ops) {
    char line[3][512];
    int len[3] = {0, 0, 0}, i = 0, j = 0;
    for (const char *p = ops; *p; p++) {
        const char *x = *p == 'I' ? NULL : a[i++], *y = *p == 'D' ? NULL : b[j++];
        int w = (int)strlen(x ? x : y), wy = y ? (int)strlen(y) : 0;
        if (wy > w)
            w = wy;
        for (int r = 0; r < 3; r++) {
            const char *s = r == 0 ? x : r == 1 ? y : NULL;
            char *q = line[r] + len[r];
            if (r == 2)
                len[r] += sprintf(q, "%-*c ", w, *p);
            else if (s)
                len[r] += sprintf(q, "%-*s ", w, s);
            else
                len[r] += sprintf(q, "%.*s ", w, "--------------------------------");
        }
    }
    for (int r = 0; r < 3; r++) {
        while (len[r] > 0 && line[r][len[r] - 1] == ' ')
            len[r]--;
        printf("  %.*s\n", len[r], line[r]);
    }
}

typedef struct {
    const char *a, *b;
    int *D;
} Job;

static void run_table(void *p) {
    Job *j = p;
    edit_table(j->a, j->b, j->D);
}

static void run_rows(void *p) {
    Job *j = p;
    edit_two_rows(j->a, j->b);
}

static void random_dna(char *s, int len) {
    for (int i = 0; i < len; i++) {
        int r = (int)rng_below(4);
        s[i] = "acgt"[r];
    }
    s[len] = '\0';
}

int main(void) {
    setvbuf(stdout, NULL, _IOLBF, 0);
    char ops[2 * 2 * MAXW + 1];
    if (edit_table("kitten", "sitting", D) != 3 || edit_align(D, "kitten", "sitting", ops) != 7 ||
        strcmp(ops, "S===S=I") != 0 || edit_two_rows("kitten", "sitting") != 3) {
        printf("kitten and sitting are not 3 edits apart by S===S=I: write steps 23.3 to 23.5 first\n");
        return 1;
    }
    const char *pairs[3][2] = {{"kitten", "sitting"}, {"intention", "execution"}, {"sunday", "saturday"}};
    printf("three best alignments, read back from the table (S substitute, D delete, I insert)\n");
    for (int p = 0; p < 3; p++) {
        int d = edit_table(pairs[p][0], pairs[p][1], D);
        edit_align(D, pairs[p][0], pairs[p][1], ops);
        printf("%s to %s: %d edits\n", pairs[p][0], pairs[p][1], d);
        edit_show(pairs[p][0], pairs[p][1], ops);
    }

    /* the word error rate */
    FILE *f = fopen("../data/asr.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/asr.txt\n");
        return 1;
    }
    char buf[2048], ca[MAXW + 1], cb[2 * MAXW + 1], *wa[MAXW], *wb[2 * MAXW];
    int nsent = 0, N = 0, S = 0, Dl = 0, I = 0, clean = 0, shown_d = 0, shown_i = 0, worst = 0, worst_n = 1;
    printf("\nwhat a speech recogniser heard, against the reference, in ../data/asr.txt: the first\n"
           "sentences that fit on a line with a word deleted and with a word inserted\n");
    while (fgets(buf, sizeof buf, f)) {
        char *bar = strchr(buf, '|');
        if (bar == NULL)
            continue;
        *bar = '\0';
        int na = split(buf, wa, MAXW), nb = split(bar + 1, wb, 2 * MAXW);
        ndict = 0;
        encode(wa, na, ca);
        encode(wb, nb, cb);
        int d = edit_table(ca, cb, D);
        edit_align(D, ca, cb, ops);
        int s = 0, dl = 0, in = 0;
        for (const char *p = ops; *p; p++) {
            s += *p == 'S';
            dl += *p == 'D';
            in += *p == 'I';
        }
        nsent++;
        N += na;
        S += s;
        Dl += dl;
        I += in;
        clean += d == 0;
        if (d * worst_n > worst * na) {
            worst = d;
            worst_n = na;
        }
        if (((dl > 0 && !shown_d) || (in > 0 && !shown_i)) && width(wa, wb, ops) <= 80) {
            printf("sentence %d: %d words, %d error%s\n", nsent, na, d, d == 1 ? "" : "s");
            show_words(wa, wb, ops);
            shown_d |= dl > 0;
            shown_i |= in > 0;
        }
    }
    fclose(f);
    printf("%d sentences, %d words in the references: %d substituted, %d deleted, %d inserted\n",
           nsent, N, S, Dl, I);
    printf("word error rate (S + D + I) / N = %d / %d = %.1f%%; %d sentences without an error;\n"
           "the worst sentence: %d errors in %d words (%.0f%%)\n", S + Dl + I, N, 100.0 * (S + Dl + I) / N, clean,
           worst, worst_n, 100.0 * worst / worst_n);

    /* spelling: words of the vocabulary with one or two random edits, and the nearest words of the vocabulary */
    static char vocab[NV][24];
    f = fopen("../data/vocab.txt", "r");
    if (f == NULL) {
        printf("cannot open ../data/vocab.txt\n");
        return 1;
    }
    int nv = 0;
    while (nv < NV && fscanf(f, "%23s", vocab[nv]) == 1)
        nv++;
    fclose(f);
    printf("\nspelling: 30 words of ../data/vocab.txt with one random edit and 30 with two, each\n"
           "compared with all %d words; a word whose length differs from the typed one by more\n"
           "than the least distance so far is skipped, as it cannot be nearer\n", nv);
    int alone[3] = {0}, tied[3] = {0}, other[3] = {0};
    long long computed = 0;
    rng_seed(93);
    double t0 = now();
    for (int q = 0; q < 60; q++) {
        int edits = q < 30 ? 1 : 2, orig = (int)rng_below((uint64_t)nv);
        char typed[32];
        strcpy(typed, vocab[orig]);
        for (int e = 0; e < edits; e++) {
            int len = (int)strlen(typed), op = (int)rng_below(3);
            if (op == 1 && len <= 1)
                op = 2;
            if (op == 0) {                              /* substitute a letter by another */
                int pos = (int)rng_below((uint64_t)len), l = (int)rng_below(26);
                if (typed[pos] == 'a' + l)
                    l = (l + 1) % 26;
                typed[pos] = (char)('a' + l);
            } else if (op == 1) {                       /* delete a letter */
                int pos = (int)rng_below((uint64_t)len);
                memmove(typed + pos, typed + pos + 1, (size_t)(len - pos));
            } else {                                    /* insert a letter */
                int pos = (int)rng_below((uint64_t)len + 1), l = (int)rng_below(26);
                memmove(typed + pos + 1, typed + pos, (size_t)(len - pos + 1));
                typed[pos] = (char)('a' + l);
            }
        }
        int best = 1 << 30, near[NV], nn = 0, lt = (int)strlen(typed);
        for (int v = 0; v < nv; v++) {
            if (abs((int)strlen(vocab[v]) - lt) > best)
                continue;
            int d = edit_two_rows(typed, vocab[v]);
            computed++;
            if (d < best) {
                best = d;
                nn = 0;
            }
            if (d == best)
                near[nn++] = v;
        }
        int found = 0;
        for (int k = 0; k < nn; k++)
            found |= near[k] == orig;
        if (found && nn == 1)
            alone[edits]++;
        else if (found)
            tied[edits]++;
        else
            other[edits]++;
        if (q == 0 || q == 1 || q == 30 || q == 31) {
            printf("  %s typed for %s: nearest", typed, vocab[orig]);
            for (int k = 0; k < nn && k < 4; k++)
                printf("%s %s", k ? "," : "", vocab[near[k]]);
            printf("%s (distance %d)\n", nn > 4 ? " and more" : "", best);
        }
    }
    double t = now() - t0;
    for (int e = 1; e <= 2; e++)
        printf("%-10s the word itself nearest, alone %2d, with others %2d; another word nearer %2d\n",
               e == 1 ? "one edit:" : "two edits:", alone[e], tied[e], other[e]);
    printf("%lld distances computed of %d; %.2f ms a word typed, %.0f ns a distance\n", computed, 60 * nv,
           1e3 * t / 60, 1e9 * t / (double)computed);

    /* the full table against two rows */
    printf("\nthe edit distance of two random strings of DNA of n letters each; median of 3 runs\n");
    printf("%8s %8s %12s %12s %12s %12s\n", "n", "distance", "table ms", "two rows ms", "table MB", "two rows kB");
    static char x[16001], y[16001];
    rng_seed(94);
    for (int n = 250; n <= 16000; n *= 2) {
        random_dna(x, n);
        random_dna(y, n);
        Job job = {x, y, NULL};
        double tr = best_of(3, run_rows, &job);
        int d = edit_two_rows(x, y);
        char tt[16] = "-";
        if (n <= 4000) {
            job.D = cmalloc((size_t)(n + 1) * (size_t)(n + 1) * sizeof(int));
            if (job.D == NULL) {
                printf("out of memory\n");
                return 1;
            }
            snprintf(tt, sizeof tt, "%.2f", 1e3 * best_of(3, run_table, &job));
            if (edit_table(x, y, job.D) != d)
                printf("the table and two rows disagree\n");
            cfree(job.D);
        }
        printf("%8d %8d %12s %12.2f %12.1f %12.1f\n", n, d, tt, 1e3 * tr, 4.0 * (n + 1) * (n + 1) / 1e6,
               8.0 * (n + 1) / 1e3);
    }
    printf("(table ms: - where the table, of 4(n+1)^2 bytes, is not built)\n\n");
    return 0;
}
