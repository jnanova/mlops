/* swd.c: a learning switch in user space, with VLANs (given; needs root). It takes every frame that comes in on
 * each of its ports through a packet socket, asks sw_input where it goes, and sends it out of those ports as
 * vlan_egress writes it.
 *
 *     sudo ./swd [-a AGING] [-v] PORT:VLAN ...         for example  sudo ./swd -a 6 p1:10 p2:10 p3:10 p4:20
 *
 * PORT is a network interface. PORT:10 makes it an access port of VLAN 10; PORT:t1 a trunk whose native VLAN is 1.
 * -a sets the aging time in seconds (default 300); -v prints every frame and where it went. On SIGUSR1 it prints
 * its MAC table; on SIGTERM or Ctrl-C it prints the table and its counts, and stops. */
#include "link.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <errno.h>
#include <linux/if_ether.h>
#include <linux/if_packet.h>
#include <net/if.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/socket.h>
#include <unistd.h>

static volatile sig_atomic_t stop, show;
static void on_stop(int s) { (void)s, stop = 1; }
static void on_show(int s) { (void)s, show = 1; }

static int port_socket(const char *ifname) {
    unsigned idx = if_nametoindex(ifname);
    int fd = socket(AF_PACKET, SOCK_RAW, htons(ETH_P_ALL));
    if (idx == 0 || fd < 0)
        return -1;
    struct sockaddr_ll sll = {.sll_family = AF_PACKET, .sll_protocol = htons(ETH_P_ALL), .sll_ifindex = (int)idx};
    struct packet_mreq mr = {.mr_ifindex = (int)idx, .mr_type = PACKET_MR_PROMISC};
    if (bind(fd, (struct sockaddr *)&sll, sizeof sll) < 0 ||
        setsockopt(fd, SOL_PACKET, PACKET_ADD_MEMBERSHIP, &mr, sizeof mr) < 0)
        return -1;                                     /* promiscuous: frames for every MAC address */
    return fd;
}

int main(int argc, char **argv) {
    double aging = 300;
    int verbose = 0, o;
    while ((o = getopt(argc, argv, "a:v")) != -1)
        switch (o) {
        case 'a': aging = atof(optarg); break;
        case 'v': verbose = 1; break;
        default: return 2;
        }
    int np = argc - optind;
    if (np < 2 || np > SW_PORTS) {
        fprintf(stderr, "usage: swd [-a AGING] [-v] PORT:VLAN|PORT:tNATIVE ... (2 to %d ports)\n", SW_PORTS);
        return 2;
    }
    static struct sw s;
    sw_init(&s, np, aging);
    char *names[SW_PORTS];
    struct pollfd pf[SW_PORTS];
    long in[SW_PORTS] = {0}, outc[SW_PORTS] = {0}, floods = 0, filtered = 0;
    for (int p = 0; p < np; p++) {
        names[p] = argv[optind + p];
        char *colon = strchr(names[p], ':');
        if (!colon) {
            fprintf(stderr, "swd: %s: say PORT:VLAN or PORT:tNATIVE\n", names[p]);
            return 2;
        }
        *colon = '\0';
        s.port[p].trunk = colon[1] == 't';
        s.port[p].vid = atoi(colon + 1 + s.port[p].trunk);
        if ((pf[p].fd = port_socket(names[p])) < 0) {
            fprintf(stderr, "swd: port %s: %s\n", names[p], strerror(errno));
            return 1;
        }
        pf[p].events = POLLIN;
        printf("swd: port %d is %s, %s %d\n", p, names[p], s.port[p].trunk ? "a trunk, native VLAN" : "VLAN",
               s.port[p].vid);
    }
    printf("swd: aging time %.0f s\n", aging);
    fflush(stdout);
    struct sigaction sa = {.sa_handler = on_stop}, su = {.sa_handler = on_show};
    sigaction(SIGINT, &sa, NULL), sigaction(SIGTERM, &sa, NULL), sigaction(SIGUSR1, &su, NULL);
    double t0 = now_sec();
    static uint8_t f[2048], e[2048];
    while (!stop) {
        if (show) {
            show = 0;
            printf("swd: the MAC table at %.1f s\n", now_sec() - t0);
            sw_print(&s, now_sec(), (const char *const *)names);
            fflush(stdout);
        }
        int ready = poll(pf, (nfds_t)np, 200);
        sw_age(&s, now_sec());                         /* the aging timer: at least every 200 ms */
        if (ready <= 0)
            continue;
        for (int p = 0; p < np; p++) {
            if (!(pf[p].revents & POLLIN))
                continue;
            struct sockaddr_ll from;
            socklen_t fl = sizeof from;
            ssize_t n = recvfrom(pf[p].fd, f, sizeof f, MSG_TRUNC, (struct sockaddr *)&from, &fl);
            if (n < ETH_HDR || (size_t)n > sizeof f || from.sll_pkttype == PACKET_OUTGOING)
                continue;                              /* our own sends come back as OUTGOING: not new frames */
            in[p]++;
            int known = !mac_is_group(f), out[SW_PORTS], vid;
            int k = sw_input(&s, p, f, (size_t)n, now_sec(), &vid, out);
            known = known && k <= 1 && mac_lookup(&s, f, vid, now_sec()) != FLOOD;
            if (k == 0)
                filtered++;
            else if (!known)
                floods++;
            for (int i = 0; i < k; i++) {
                size_t m = vlan_egress(&s, out[i], vid, f, (size_t)n, e);
                if (send(pf[out[i]].fd, e, m, 0) == (ssize_t)m)
                    outc[out[i]]++;
            }
            if (verbose) {
                char a[18], b[18];
                printf("%8.3f %-4s vlan %-4d %s > %s %02x%02x ->", now_sec() - t0, names[p], vid, mac_str(f + 6, a),
                       mac_str(f, b), f[12], f[13]);
                for (int i = 0; i < k; i++)
                    printf(" %s", names[out[i]]);
                printf("%s\n", k == 0 ? " (dropped or filtered)" : !known ? " (flooded)" : "");
                fflush(stdout);
            }
        }
    }
    printf("swd: the MAC table at %.1f s, when it stopped\n", now_sec() - t0);
    sw_print(&s, now_sec(), (const char *const *)names);
    printf("swd: frames in/out of each port:");
    for (int p = 0; p < np; p++)
        printf("  %s %ld/%ld", names[p], in[p], outc[p]);
    printf("\nswd: frames flooded %ld, filtered or dropped %ld\n", floods, filtered);
    return 0;
}
