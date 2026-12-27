/* order.c: a port and an address in host and network byte order */
#include <arpa/inet.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

static void bytes(const char *what, const void *p, size_t n) {
    printf("%-26s", what);
    for (size_t i = 0; i < n; i++)
        printf(" %02x", ((const uint8_t *)p)[i]);
    printf("\n");
}

int main(void) {
    uint16_t port = 8080, nport = htons(port);
    bytes("8080 as a uint16_t", &port, 2);
    bytes("htons(8080)", &nport, 2);
    struct in_addr a;
    inet_pton(AF_INET, "10.0.0.2", &a);              /* text to binary, network order */
    bytes("inet_pton(\"10.0.0.2\")", &a, 4);
    uint32_t h = ntohl(a.s_addr);
    bytes("ntohl of it", &h, 4);
    printf("as a number: 0x%08x = %u\n", h, h);
    struct in6_addr a6;
    inet_pton(AF_INET6, "2001:db8::2", &a6);
    char back[INET6_ADDRSTRLEN];
    printf("back to text: %s and %s\n", inet_ntop(AF_INET, &a, back, sizeof back),
           inet_ntop(AF_INET6, &a6, (char[INET6_ADDRSTRLEN]){0}, INET6_ADDRSTRLEN));
    return 0;
}
