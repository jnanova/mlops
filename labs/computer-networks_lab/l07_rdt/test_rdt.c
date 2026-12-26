/* test_rdt.c: the tests of Lab 7 (make test). Steps 7.1 to 7.4 are tested on their own; for 7.5 the test runs the
 * channel and a receiver in child processes, on free ports of 127.0.0.1, and sends 300 kB of data through a channel
 * that loses, duplicates and reorders. */
#include "rdt.h"
#include "labtest.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/wait.h>
#include <unistd.h>

static int free_port(void) {
    int fd = socket(AF_INET, SOCK_DGRAM, 0);
    struct sockaddr_in a = {.sin_family = AF_INET, .sin_addr.s_addr = htonl(INADDR_LOOPBACK)};
    socklen_t al = sizeof a;
    bind(fd, (struct sockaddr *)&a, sizeof a);
    getsockname(fd, (struct sockaddr *)&a, &al);
    close(fd);
    return ntohs(a.sin_port);
}

static struct pkt data_pkt(uint32_t seq, const char *s) {
    struct pkt p = {.type = T_DATA, .seq = seq, .len = (uint16_t)strlen(s)};
    memcpy(p.data, s, p.len);
    return p;
}

/* One transfer of n bytes through a channel with the given faults, window win: 1 if the receiver got every byte */
static int transfer(size_t n, int win, double loss, double dup, double reorder, struct snd *s) {
    uint8_t *data = malloc(n);
    for (size_t i = 0; i < n; i++)
        data[i] = (uint8_t)(i * 7 + i / 1000);
    int cport = free_port(), rport = free_port();
    char rp[16];
    snprintf(rp, sizeof rp, "%d", rport);
    pid_t rcvp = fork();
    if (rcvp == 0) {                                   /* the receiver: saves what it got to out/received */
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        struct sockaddr_storage a;
        socklen_t al;
        int fd = net_udp(NULL, rp, &a, &al);
        uint8_t *out = malloc(n + 1);
        struct rcv r;
        rcv_init(&r, out, n + 1);
        int ok = fd >= 0 && rdt_recv(fd, &r, 0.3) == 0 && io_save_atomic("out/received", out, r.len) == 0;
        _exit(ok ? 0 : 1);
    }
    struct chan_cfg c = {.port = cport, .dest_host = "127.0.0.1", .dest_port = rp, .loss = loss, .dup = dup,
                         .reorder = reorder, .delay_ms = 1, .queue = 100, .seed = 42, .quiet = 1};
    pid_t chp = fork();
    if (chp == 0) {
        prctl(PR_SET_PDEATHSIG, SIGKILL);              /* gone with the test, if a part stops it early */
        chan_run(&c);
        _exit(0);
    }
    ms_sleep(100);
    char cp[16];
    snprintf(cp, sizeof cp, "%d", cport);
    struct sockaddr_storage to;
    socklen_t tl;
    int fd = net_udp("127.0.0.1", cp, &to, &tl);
    snd_init(s, data, n, win);
    int sent = rdt_send(fd, (struct sockaddr *)&to, tl, s) == 0;
    close(fd);
    int st;
    waitpid(rcvp, &st, 0);
    kill(chp, SIGTERM);
    waitpid(chp, NULL, 0);
    int same = 0;
    FILE *f = fopen("out/received", "rb");
    if (f) {
        uint8_t *got = malloc(n + 1);
        same = fread(got, 1, n + 1, f) == n && memcmp(got, data, n) == 0;
        fclose(f);
        free(got);
    }
    free(data);
    return sent && WIFEXITED(st) && WEXITSTATUS(st) == 0 && same;
}

int main(void) {
    signal(SIGPIPE, SIG_IGN);
    mkdir("out", 0755);
    uint8_t b[MAXPKT];
    struct pkt p = data_pkt(7, "hello"), q;

    SECTION("7.1 pkt_encode and pkt_decode");
    static const uint8_t want[] = {1, 0, 0xbb, 0x21, 0, 0, 0, 7, 0, 5, 'h', 'e', 'l', 'l', 'o'};
    CHECK_INT(pkt_encode(&p, b, sizeof b), 15);
    CHECK(memcmp(b, want, 15) == 0);
    CHECK_INT(pkt_decode(b, 15, &q), 0);
    CHECK(q.type == T_DATA && q.seq == 7 && q.len == 5 && memcmp(q.data, "hello", 5) == 0);
    struct pkt ack = {.type = T_ACK, .seq = 300};
    CHECK_INT(pkt_encode(&ack, b, sizeof b), 10);
    CHECK(b[2] == 0xfc && b[3] == 0xd3);               /* the checksum of an ACK of 300 */
    pkt_encode(&p, b, sizeof b);
    b[12] ^= 0x04;                                     /* one bit flipped on the way */
    CHECK_INT(pkt_decode(b, 15, &q), -1);
    b[12] ^= 0x04;
    CHECK_INT(pkt_decode(b, 14, &q), -1);              /* a byte short */
    CHECK_INT(pkt_decode(b, 9, &q), -1);               /* shorter than a header */
    CHECK_INT(pkt_encode(&p, b, 14), -1);              /* no room */
    p.len = MAXDATA + 1;
    CHECK_INT(pkt_encode(&p, b, sizeof b), -1);
    p.len = MAXDATA;
    memset(p.data, 0xab, MAXDATA);
    CHECK_INT(pkt_encode(&p, b, sizeof b), MAXPKT);
    CHECK(pkt_decode(b, MAXPKT, &q) == 0 && q.len == MAXDATA && q.data[MAXDATA - 1] == 0xab);

    SECTION("7.2 rcv_packet");
    uint8_t out[64];
    struct rcv r;
    rcv_init(&r, out, sizeof out);
    struct pkt d0 = data_pkt(0, "ab"), d1 = data_pkt(1, "cd"), d2 = data_pkt(2, "ef"), d3 = data_pkt(3, "gh");
    struct pkt fin = {.type = T_FIN, .seq = 4}, far = data_pkt(4 + MAXWIN, "zz");
    CHECK_INT(rcv_packet(&r, &d0), 1);
    CHECK_INT(rcv_packet(&r, &d2), 1);                 /* 1 is missing: the ACK says so again */
    CHECK_INT(r.kept, 1);
    CHECK_INT(rcv_packet(&r, &d3), 1);
    CHECK_INT(rcv_packet(&r, &d1), 4);                 /* 1 came: 1, 2 and 3 are delivered at once */
    CHECK_INT(r.len, 8);
    CHECK(memcmp(out, "abcdefgh", 8) == 0);
    CHECK_INT(rcv_packet(&r, &d1), 4);                 /* again: a duplicate, changes nothing */
    CHECK_INT(r.dups, 1);
    CHECK_INT(rcv_packet(&r, &far), 4);                /* beyond the window: not kept */
    CHECK_INT(r.beyond, 1);
    CHECK_INT(r.fin, 0);
    CHECK_INT(rcv_packet(&r, &fin), 5);
    CHECK(r.fin == 1 && r.len == 8);
    CHECK_INT(rcv_packet(&r, &fin), 5);                /* the FIN again: its ACK was lost */
    rcv_free(&r);
    rcv_init(&r, out, sizeof out);
    struct pkt f2 = {.type = T_FIN, .seq = 2};
    CHECK_INT(rcv_packet(&r, &f2), 0);                 /* the FIN before the data: kept, not yet delivered */
    CHECK_INT(r.fin, 0);
    CHECK_INT(rcv_packet(&r, &d1), 0);
    CHECK_INT(rcv_packet(&r, &d0), 3);
    CHECK(r.fin == 1 && r.len == 4 && memcmp(out, "abcd", 4) == 0);
    rcv_free(&r);

    SECTION("7.3 rto_init, rto_sample and rto_backoff");
    struct rto t;
    rto_init(&t);
    CHECK_NEAR(t.rto, 1.0, 1e-12);
    rto_sample(&t, 0.100);
    CHECK_NEAR(t.srtt, 0.100, 1e-12);
    CHECK_NEAR(t.rttvar, 0.050, 1e-12);
    CHECK_NEAR(t.rto, 0.300, 1e-12);
    rto_sample(&t, 0.200);                             /* rttvar with the old srtt: 0.75*0.05 + 0.25*0.1 */
    CHECK_NEAR(t.rttvar, 0.0625, 1e-12);
    CHECK_NEAR(t.srtt, 0.1125, 1e-12);
    CHECK_NEAR(t.rto, 0.3625, 1e-12);
    for (int i = 0; i < 100; i++)
        rto_sample(&t, 0.001);
    CHECK_NEAR(t.rto, RTO_MIN, 1e-12);                 /* never below the floor */
    rto_backoff(&t);
    CHECK_NEAR(t.rto, 2 * RTO_MIN, 1e-12);
    for (int i = 0; i < 20; i++)
        rto_backoff(&t);
    CHECK_NEAR(t.rto, RTO_MAX, 1e-12);
    rto_sample(&t, 0.001);
    CHECK_NEAR(t.rto, RTO_MIN, 1e-9);                  /* a new sample ends the back-off */

    SECTION("7.4 snd_ack");
    static uint8_t fdata[10 * MAXDATA];
    struct snd s;
    snd_init(&s, fdata, sizeof fdata, 4);
    for (uint32_t k = 0; k < 4; k++)
        snd_packet(&s, k, 10.0, b, sizeof b);          /* packets 0 to 3 sent at time 10 */
    s.next = 4, s.timer = 11.0;
    CHECK_INT(snd_ack(&s, 1, 10.1), 0);
    CHECK_INT(s.base, 1);
    CHECK_NEAR(s.rto.srtt, 0.1, 1e-9);                 /* a sample: packet 0 took 0.1 s */
    CHECK_NEAR(s.timer, 10.1 + 0.3, 1e-9);             /* restarted, for packet 1 */
    CHECK_INT(snd_ack(&s, 1, 10.2), 0);
    CHECK_INT(snd_ack(&s, 1, 10.2), 0);
    CHECK_INT(snd_ack(&s, 1, 10.2), 1);                /* the third duplicate: retransmit packet 1 now */
    CHECK_INT(s.recover, 4);                           /* a recovery, until 0 to 3 have all arrived */
    CHECK_INT(snd_ack(&s, 1, 10.2), 0);                /* only once */
    snd_packet(&s, 1, 10.2, b, sizeof b);              /* sent again */
    CHECK_INT(s.retrans, 1);
    CHECK_INT(snd_ack(&s, 2, 10.3), 1);                /* a partial ACK: 1 arrived, 2 is missing too */
    CHECK_INT(s.base, 2);
    CHECK_INT(s.rto.samples, 1);                       /* Karn: packet 1 was sent twice, so no sample */
    CHECK_INT(s.dupacks, 0);
    snd_packet(&s, 2, 10.3, b, sizeof b);
    CHECK_INT(snd_ack(&s, 9, 10.3), 0);                /* acknowledges what was never sent: ignored */
    CHECK_INT(s.base, 2);
    CHECK_INT(snd_ack(&s, 4, 10.35), 0);               /* all of 0 to 3: the recovery is over */
    CHECK(s.base == 4 && s.timer == 0 && s.recover == 0);   /* nothing out: no timer */
    CHECK_INT(s.rto.samples, 2);                       /* packet 3 was sent once: a sample */
    s.next = 6;
    CHECK_INT(snd_ack(&s, 5, 10.4), 0);                /* new data, no recovery: nothing to retransmit */

    SECTION("7.5 rdt_send");
    CHECK(transfer(300000, 16, 0, 0, 0, &s));          /* a clean channel */
    CHECK(s.retrans == 0 && s.sent == 294);            /* 293 packets of data and the FIN */
    CHECK(transfer(300000, 16, 5, 2, 2, &s));          /* 5% lost, 2% duplicated, 2% reordered, both ways */
    CHECK(s.retrans > 0 && s.fastrex > 0);
    CHECK(transfer(60000, 1, 10, 0, 0, &s));           /* stop-and-wait, 10% lost: only time-outs can help */
    CHECK(s.timeouts > 0 && s.fastrex == 0);
    CHECK(transfer(1, 4, 0, 0, 0, &s));                /* one byte */
    CHECK(transfer(MAXDATA, 4, 0, 0, 0, &s) && s.npkt == 1);   /* exactly one packet */
    return report("test_rdt");
}
