/* subnet.c: the network, broadcast and host range of 192.0.2.77/26, and 192.0.2.0/24 split into /26s */
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>

static void show(const char *what, uint32_t a) {           /* a in host byte order */
    struct in_addr in = {.s_addr = htonl(a)};
    char s[INET_ADDRSTRLEN];
    printf("%-10s %s\n", what, inet_ntop(AF_INET, &in, s, sizeof s));
}

int main(void) {
    struct in_addr in;
    inet_pton(AF_INET, "192.0.2.77", &in);
    uint32_t a = ntohl(in.s_addr), len = 26;
    uint32_t mask = len ? 0xffffffffu << (32 - len) : 0;   /* 26 ones, then 6 zeros */
    show("mask", mask);
    show("network", a & mask);
    show("broadcast", a | ~mask);
    show("first host", (a & mask) + 1);
    show("last host", (a | ~mask) - 1);
    printf("hosts      %u\n", (1u << (32 - len)) - 2);
    inet_pton(AF_INET, "192.0.2.0", &in);
    uint32_t net = ntohl(in.s_addr);
    for (uint32_t k = 0; k < 4; k++) {                     /* /24 to /26: 2 more bits, 4 subnets */
        struct in_addr sub = {.s_addr = htonl(net | k << 6)};
        char s[INET_ADDRSTRLEN];
        printf("subnet %u   %s/26\n", k, inet_ntop(AF_INET, &sub, s, sizeof s));
    }
    return 0;
}
