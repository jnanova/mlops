/* tcpstat.h: Lab 8, TCP observed and tuned: the kernel's own view of a connection (TCP_INFO), the congestion
 * control and the buffers of a socket, and Nagle's algorithm meeting delayed ACKs. */
#ifndef TCPSTAT_H
#define TCPSTAT_H
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

#define SSTHRESH_INFINITE 0x7fffffffu   /* what TCP_INFO reports as ssthresh before the first loss */
enum { REQ_HEAD = 4, REQ_BODY = 60, REPLY = 64 };

struct sample {                         /* one look at a connection, through TCP_INFO */
    double t;                           /* seconds since t0 */
    uint32_t cwnd, ssthresh, mss;       /* the congestion window and its threshold, in segments; the MSS, bytes */
    double rtt_ms, rttvar_ms, min_rtt_ms;   /* the kernel's smoothed RTT, its variation, the least RTT seen */
    uint64_t bytes_acked;               /* data bytes acknowledged by the peer since the connection began */
    uint32_t retrans;                   /* segments retransmitted, in all */
    uint32_t unacked;                   /* segments sent and not yet acknowledged */
    double delivery_mbit;               /* the kernel's latest estimate of the delivery rate */
    uint8_t state, ca_state;            /* 1 is ESTABLISHED; ca_state 0 Open, 1 Disorder, 2 CWR, 3 Recovery, 4 Loss */
};

struct summary {
    double secs, goodput_mbit;          /* from the first sample to the last; bytes acked over that time */
    double rtt_min_ms, rtt_mean_ms, rtt_max_ms;   /* the smoothed RTT: least, mean and most (of samples with one) */
    uint32_t cwnd_max;
    double ss_end;                      /* when slow start ended (ssthresh first set), or -1 if it never did */
    uint32_t retrans;
};

/* 8.1 A sample of the connection fd at this moment: 0, or -1 if fd is not a TCP socket */
int tcp_sample(int fd, double t0, struct sample *s);
/* 8.2 The congestion control cc (if not NULL) and the buffers (if > 0, in bytes): 0, or -1 (ENOENT: no such cc) */
int tcp_tune(int fd, const char *cc, int sndbuf, int rcvbuf);
/* 8.3 Sends bytes bytes on fd, writing a sample to log (CSV, with a header) every period_ms milliseconds; when all
 * is written, samples on until all is acknowledged. The number of samples written, or -1 on an error. */
long send_logged(int fd, size_t bytes, FILE *log, int period_ms);
/* 8.4 n calls, each a request written in two pieces (REQ_HEAD bytes, then REQ_BODY) and a reply of REPLY bytes
 * read back; with TCP_NODELAY set if nodelay. The time of each call in lat[i] (ms); returns the median. */
double rpc_two_writes(int fd, int nodelay, int n, double *lat);
/* 8.5 What n samples say, in sum */
void summarise(const struct sample *s, int n, struct summary *out);

/* given (tcpstat_util.c) */
void sample_header(FILE *f);
void sample_write(FILE *f, const struct sample *s);
int sample_read_csv(const char *path, struct sample *s, int max);   /* the samples of a log: how many, or -1 */
void summary_print(const char *label, const struct summary *m);
#endif
