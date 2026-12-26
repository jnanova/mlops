/* arpq.c: asks who has an IPv4 address on the LAN, with an ARP request that it builds itself, and prints each
 * answer and how long it took (given; needs root).
 *
 *     sudo ./arpq IFNAME IPV4 [COUNT]          for example  sudo ip netns exec h3 ./arpq eth0 10.0.1.2 3
 */
#include "link.h"
#include "labutil.h"
#include "netutil.h"
#include <arpa/inet.h>
#include <linux/if_ether.h>
#include <linux/if_packet.h>
#include <net/if.h>
#include <netinet/in.h>
#include <poll.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <unistd.h>

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: arpq IFNAME IPV4 [COUNT]\n");
        return 2;
    }
    int count = argc > 3 ? atoi(argv[3]) : 1;
    struct arp q = {.op = 1};
    if (inet_pton(AF_INET, argv[2], q.tpa) != 1) {
        fprintf(stderr, "arpq: %s is not an IPv4 address\n", argv[2]);
        return 2;
    }
    int fd = socket(AF_PACKET, SOCK_RAW, htons(ETH_P_ARP));   /* ARP frames only */
    struct ifreq ifr = {0};
    snprintf(ifr.ifr_name, sizeof ifr.ifr_name, "%s", argv[1]);
    if (fd < 0 || ioctl(fd, SIOCGIFINDEX, &ifr) < 0) {
        perror("arpq");
        return 1;
    }
    int idx = ifr.ifr_ifindex;
    if (ioctl(fd, SIOCGIFHWADDR, &ifr) < 0)            /* my MAC address ... */
        return 1;
    memcpy(q.sha, ifr.ifr_hwaddr.sa_data, MAC_LEN);
    ifr.ifr_addr.sa_family = AF_INET;
    if (ioctl(fd, SIOCGIFADDR, &ifr) < 0) {            /* ... and my IPv4 address */
        perror("arpq: the interface has no IPv4 address");
        return 1;
    }
    memcpy(q.spa, &((struct sockaddr_in *)&ifr.ifr_addr)->sin_addr, 4);
    struct sockaddr_ll sll = {.sll_family = AF_PACKET, .sll_protocol = htons(ETH_P_ARP), .sll_ifindex = idx};
    if (bind(fd, (struct sockaddr *)&sll, sizeof sll) < 0)
        return 1;
    char me[INET_ADDRSTRLEN], mac[18];
    inet_ntop(AF_INET, q.spa, me, sizeof me);
    printf("arpq: %s (%s) asks who has %s\n", me, mac_str(q.sha, mac), argv[2]);
    int got = 0;
    for (int i = 0; i < count; i++) {
        uint8_t f[64] = {0}, r[2048];
        arp_build(f, &q);                              /* 42 bytes; sent as 60, padded with zeros */
        double t0 = now_sec(), end = t0 + 1.0;
        if (send(fd, f, 60, 0) != 60)
            return 1;
        int ok = 0;
        while (!ok && now_sec() < end) {
            struct pollfd p = {.fd = fd, .events = POLLIN};
            if (poll(&p, 1, (int)((end - now_sec()) * 1000) + 1) <= 0)
                break;
            ssize_t n = recv(fd, r, sizeof r, 0);
            struct arp a;
            if (n > 0 && arp_parse(r, (size_t)n, &a) == 0 && a.op == 2 && memcmp(a.spa, q.tpa, 4) == 0) {
                printf("  reply %d: %s is at %s, after %.3f ms\n", i + 1, argv[2], mac_str(a.sha, mac),
                       (now_sec() - t0) * 1000);
                ok = 1;
            }
        }
        if (!ok)
            printf("  request %d: no reply from %s within 1 s\n", i + 1, argv[2]);
        got += ok;
        if (i + 1 < count)
            ms_sleep(200);
    }
    close(fd);
    return got == 0;
}
