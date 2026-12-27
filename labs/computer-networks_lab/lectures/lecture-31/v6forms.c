/* v6forms.c: IPv6 addresses read in any form and written in the one canonical form (RFC 5952) */
#include <arpa/inet.h>
#include <stdio.h>

int main(void) {
    const char *in[] = {"2001:0db8:0000:0000:0000:ff00:0042:8329", "2001:DB8:0:0:1:0:0:1", "2001:db8:0:1:1:1:1:1",
                        "fe80:0000:0000:0000:5e1d:93ab:47c2:8e10", "0:0:0:0:0:0:0:1", "::ffff:192.0.2.77",
                        "2001:db8::1::2"};
    for (int i = 0; i < 7; i++) {
        unsigned char a[16];
        char out[INET6_ADDRSTRLEN];
        if (inet_pton(AF_INET6, in[i], a) != 1) {
            printf("%-40s  not an IPv6 address\n", in[i]);
            continue;
        }
        printf("%-40s  %s\n", in[i], inet_ntop(AF_INET6, a, out, sizeof out));
    }
    return 0;
}
