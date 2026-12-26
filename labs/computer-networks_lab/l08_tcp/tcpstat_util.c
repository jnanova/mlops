/* tcpstat_util.c: Lab 8, given. Writing and reading the samples as CSV, and printing a summary. */
#include "tcpstat.h"
#include <stdio.h>
#include <string.h>

void sample_header(FILE *f) {
    fprintf(f, "t_s,cwnd,ssthresh,mss,rtt_ms,rttvar_ms,min_rtt_ms,bytes_acked,retrans,unacked,delivery_mbit,"
               "state,ca_state\n");
}

void sample_write(FILE *f, const struct sample *s) {
    fprintf(f, "%.4f,%u,%u,%u,%.3f,%.3f,%.3f,%llu,%u,%u,%.3f,%u,%u\n", s->t, s->cwnd, s->ssthresh, s->mss, s->rtt_ms,
            s->rttvar_ms, s->min_rtt_ms, (unsigned long long)s->bytes_acked, s->retrans, s->unacked,
            s->delivery_mbit, s->state, s->ca_state);
}

int sample_read_csv(const char *path, struct sample *s, int max) {
    FILE *f = fopen(path, "r");
    char line[512];
    int n = 0;
    if (!f || !fgets(line, sizeof line, f)) {
        if (f)
            fclose(f);
        return -1;
    }
    while (n < max && fgets(line, sizeof line, f)) {
        unsigned long long acked;
        unsigned st, ca;
        struct sample *p = &s[n];
        if (sscanf(line, "%lf,%u,%u,%u,%lf,%lf,%lf,%llu,%u,%u,%lf,%u,%u", &p->t, &p->cwnd, &p->ssthresh, &p->mss,
                   &p->rtt_ms, &p->rttvar_ms, &p->min_rtt_ms, &acked, &p->retrans, &p->unacked, &p->delivery_mbit,
                   &st, &ca) == 13) {
            p->bytes_acked = acked, p->state = (uint8_t)st, p->ca_state = (uint8_t)ca;
            n++;
        }
    }
    fclose(f);
    return n;
}

void summary_print(const char *label, const struct summary *m) {
    printf("%-6s %.2f s, %.2f Mbit/s, %u segments retransmitted; ", label, m->secs, m->goodput_mbit, m->retrans);
    if (m->ss_end >= 0)
        printf("slow start ended at %.2f s\n", m->ss_end);
    else
        printf("still in slow start\n");
    printf("       RTT least %.0f, mean %.0f, most %.0f ms; cwnd at most %u segments\n", m->rtt_min_ms, m->rtt_mean_ms,
           m->rtt_max_ms, m->cwnd_max);
}
