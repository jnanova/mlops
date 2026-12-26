/* link_util.c: the given parts of Lab 13: MAC addresses as text, a switch's first state, printing its table. */
#include "link.h"
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void sw_init(struct sw *s, int nports, double aging) {
    memset(s, 0, sizeof *s);
    s->nports = nports < SW_PORTS ? nports : SW_PORTS;
    s->aging = aging;
    for (int p = 0; p < s->nports; p++)
        s->port[p].vid = 1, s->port[p].trunk = 0;      /* as a new switch: every port in VLAN 1, untagged */
}

void sw_age(struct sw *s, double now) {
    for (int i = 0; i < SW_TABLE; i++)
        if (s->t[i].used && now - s->t[i].seen > s->aging)
            s->t[i].used = 0, s->aged++;
}

const char *mac_str(const uint8_t *m, char *buf) {
    sprintf(buf, "%02x:%02x:%02x:%02x:%02x:%02x", m[0], m[1], m[2], m[3], m[4], m[5]);
    return buf;
}

int mac_parse(const char *s, uint8_t *mac) {
    unsigned v[MAC_LEN];
    char end;
    if (sscanf(s, "%x:%x:%x:%x:%x:%x%c", &v[0], &v[1], &v[2], &v[3], &v[4], &v[5], &end) != 6)
        return -1;
    for (int i = 0; i < MAC_LEN; i++) {
        if (v[i] > 0xff)
            return -1;
        mac[i] = (uint8_t)v[i];
    }
    return 0;
}

int mac_is_group(const uint8_t *mac) { return mac[0] & 1; }

static int by_vid_port(const void *x, const void *y) {
    const struct macent *a = *(const struct macent *const *)x, *b = *(const struct macent *const *)y;
    if (a->vid != b->vid)
        return a->vid - b->vid;
    if (a->port != b->port)
        return a->port - b->port;
    return memcmp(a->mac, b->mac, MAC_LEN);
}

void sw_print(const struct sw *s, double now, const char *const *names) {
    const struct macent *e[SW_TABLE];
    int k = 0;
    for (int i = 0; i < SW_TABLE; i++)
        if (s->t[i].used && now - s->t[i].seen <= s->aging)
            e[k++] = &s->t[i];
    qsort(e, (size_t)k, sizeof *e, by_vid_port);
    printf("    VLAN  MAC                port  age (s)\n");
    for (int i = 0; i < k; i++) {
        char m[18], pn[16];
        if (names)
            snprintf(pn, sizeof pn, "%s", names[e[i]->port]);
        else
            snprintf(pn, sizeof pn, "%d", e[i]->port);
        printf("    %4d  %s  %-4s  %7.1f\n", e[i]->vid, mac_str(e[i]->mac, m), pn, now - e[i]->seen);
    }
    if (k == 0)
        printf("    (empty)\n");
    printf("    learnt %ld, moved %ld, aged out %ld\n", s->learnt, s->moved, s->aged);
}
