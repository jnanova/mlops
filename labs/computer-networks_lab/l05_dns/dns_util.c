/* dns_util.c: Lab 5, given. The data of a record as text, the names of types and codes, printing in the style of
 * dig, and the cache of the resolver. */
#include "dns.h"
#include "labutil.h"
#include <arpa/inet.h>
#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include <strings.h>
#include <sys/random.h>
#include <time.h>

static uint16_t get16(const uint8_t *p) { return (uint16_t)(p[0] << 8 | p[1]); }
static uint32_t get32(const uint8_t *p) { return (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; }

/* The data of a record (rdlen bytes at msg[off]) as text. Names inside the data may be compressed, which is why
 * the whole message is passed and not only the data. */
int dns_rdata_text(const uint8_t *msg, size_t len, size_t off, uint16_t type, uint16_t rdlen, char *out,
                   size_t cap) {
    const uint8_t *d = msg + off;
    char a[DNS_NAMELEN], b[DNS_NAMELEN];
    ssize_t n, m;
    if (off + rdlen > len || cap < 1)
        return -1;
    out[0] = '\0';
    switch (type) {
    case DNS_A:                                        /* 4 bytes */
        return rdlen == 4 && inet_ntop(AF_INET, d, out, (socklen_t)cap) ? 0 : -1;
    case DNS_AAAA:                                     /* 16 bytes */
        return rdlen == 16 && inet_ntop(AF_INET6, d, out, (socklen_t)cap) ? 0 : -1;
    case DNS_NS:
    case DNS_CNAME:                                    /* a name */
        n = dns_read_name(msg, len, off, a, sizeof a);
        return n == rdlen && (size_t)snprintf(out, cap, "%s", a) < cap ? 0 : -1;
    case DNS_MX:                                       /* a preference (lower is preferred), then a name */
        if (rdlen < 3)
            return -1;
        n = dns_read_name(msg, len, off + 2, a, sizeof a);
        return n == rdlen - 2 && (size_t)snprintf(out, cap, "%u %s", get16(d), a) < cap ? 0 : -1;
    case DNS_SOA:                                      /* two names, then five 32-bit numbers */
        n = dns_read_name(msg, len, off, a, sizeof a);
        if (n < 0)
            return -1;
        m = dns_read_name(msg, len, off + (size_t)n, b, sizeof b);
        if (m < 0 || n + m + 20 != rdlen)
            return -1;
        d += n + m;
        return (size_t)snprintf(out, cap, "%s %s %u %u %u %u %u", a, b, get32(d), get32(d + 4), get32(d + 8),
                                get32(d + 12), get32(d + 16)) < cap ? 0 : -1;
    case DNS_TXT: {                                    /* one or more strings, each with its length first */
        size_t used = 0;
        for (size_t i = 0; i < rdlen; i += 1 + d[i]) {
            if (i + 1 + d[i] > rdlen || used + d[i] + 4 > cap)
                return -1;
            used += (size_t)sprintf(out + used, "%s\"%.*s\"", used ? " " : "", d[i], (const char *)d + i + 1);
        }
        return 0;
    }
    default: {                                         /* a type we do not know: RFC 3597's form, \# LENGTH HEX */
        size_t used = (size_t)snprintf(out, cap, "\\# %u ", rdlen);
        for (size_t i = 0; i < rdlen && used + 3 < cap; i++)
            used += (size_t)sprintf(out + used, "%02x", d[i]);
        return 0;
    }
    }
}

static const struct { const char *name; uint16_t code; } TYPES[] = {
    {"A", DNS_A}, {"NS", DNS_NS}, {"CNAME", DNS_CNAME}, {"SOA", DNS_SOA}, {"MX", DNS_MX}, {"TXT", DNS_TXT},
    {"AAAA", DNS_AAAA}};

const char *dns_type_name(uint16_t type) {
    static _Thread_local char other[16];
    for (size_t i = 0; i < sizeof TYPES / sizeof TYPES[0]; i++)
        if (TYPES[i].code == type)
            return TYPES[i].name;
    snprintf(other, sizeof other, "TYPE%u", type);
    return other;
}

int dns_type_code(const char *name) {
    for (size_t i = 0; i < sizeof TYPES / sizeof TYPES[0]; i++)
        if (strcasecmp(TYPES[i].name, name) == 0)
            return TYPES[i].code;
    return -1;
}

const char *dns_rcode_name(int rcode) {
    static const char *names[] = {"NOERROR", "FORMERR", "SERVFAIL", "NXDOMAIN", "NOTIMP", "REFUSED"};
    return rcode >= 0 && rcode < 6 ? names[rcode] : "RCODE?";
}

uint16_t dns_random_id(void) {
    uint16_t id;
    if (getrandom(&id, sizeof id, 0) != sizeof id)    /* from the kernel: a forger cannot guess it */
        id = (uint16_t)(now_sec() * 1e6);
    return id;
}

void dns_canonical(const char *name, char *out, size_t cap) {
    size_t n = 0;
    for (; name[n] && n + 2 < cap; n++)
        out[n] = (char)tolower((unsigned char)name[n]);
    if (n == 0 || out[n - 1] != '.')
        out[n++] = '.';
    out[n] = '\0';
}

int dns_in_zone(const char *name, const char *zone) {
    size_t n = strlen(name), z = strlen(zone);
    if (strcmp(zone, ".") == 0 || strcmp(name, zone) == 0)
        return 1;
    return n > z && strcmp(name + n - z, zone) == 0 && name[n - z - 1] == '.';
}

void dns_print_rr(const struct dns_rr *rr) {
    printf("%-24s %-6u IN  %-5s %s\n", rr->name, rr->ttl, dns_type_name(rr->type), rr->data);
}

void dns_print_msg(const struct dns_msg *m) {
    printf(";; id %u, %s, flags:%s%s%s%s%s; question %d, answer %d, authority %d, additional %d\n", m->id,
           dns_rcode_name(m->rcode), m->qr ? " qr" : "", m->aa ? " aa" : "", m->tc ? " tc" : "", m->rd ? " rd" : "",
           m->ra ? " ra" : "", m->qname[0] != '\0', m->an, m->ns, m->ar);
    if (m->qname[0])
        printf(";; QUESTION    %s %s\n", m->qname, dns_type_name(m->qtype));
    static const char *sect[] = {"ANSWER", "AUTHORITY", "ADDITIONAL"};
    for (int i = 0; i < m->an + m->ns + m->ar; i++) {
        if (i == 0 || m->rr[i].section != m->rr[i - 1].section)
            printf(";; %s\n", sect[m->rr[i].section]);
        dns_print_rr(&m->rr[i]);
    }
}

void dns_hexdump(const uint8_t *buf, size_t n) {
    for (size_t i = 0; i < n; i += 16) {
        printf("  %04zx ", i);
        for (size_t j = i; j < i + 16; j++)
            j < n ? printf(" %02x", buf[j]) : printf("   ");
        printf("  ");
        for (size_t j = i; j < i + 16 && j < n; j++)
            putchar(isprint(buf[j]) ? buf[j] : '.');
        putchar('\n');
    }
}

/* One line for each query the resolver sends: whom it asked, and what kind of reply came back. */
void dns_trace(const char *server, const char *name, uint16_t type, const struct dns_msg *m, int via_tcp) {
    char what[DNS_DATALEN + 2 * DNS_NAMELEN];
    if (m->rcode != DNS_NOERROR)
        snprintf(what, sizeof what, "%s", dns_rcode_name(m->rcode));
    else if (m->an > 0)
        snprintf(what, sizeof what, "answer, %d record%s%s", m->an, m->an == 1 ? "" : "s",
                 m->aa ? " (authoritative)" : "");
    else if (!m->aa && m->ns > 0 && m->rr[0].type == DNS_NS) {
        const char *glue = "no address given";
        for (int i = m->an + m->ns; i < m->an + m->ns + m->ar; i++)
            if (m->rr[i].type == DNS_A && strcmp(m->rr[i].name, m->rr[0].data) == 0)
                glue = m->rr[i].data;
        snprintf(what, sizeof what, "referral to %s (%s at %s)", m->rr[0].name, m->rr[0].data, glue);
    } else
        snprintf(what, sizeof what, "no records of that type");
    printf("  ask %-11s %s %s: %s%s\n", server, name, dns_type_name(type), what,
           via_tcp ? "; over TCP (the UDP reply was truncated)" : "");
}

/* The cache: up to CACHE_MAX records, each kept until its TTL runs out. cache_clock is how far the clock of the
 * cache has been moved on (the tests move it, so as not to wait a minute for a TTL of 60 seconds). */
enum { CACHE_MAX = 512 };
static struct entry { struct dns_rr rr; double expires; } cache[CACHE_MAX];
static int ncache;
double cache_clock = 0;

static double cache_now(void) { return now_sec() + cache_clock; }

void cache_put(const struct dns_rr *rr) {
    if (rr->ttl == 0)
        return;                                        /* a TTL of 0: use it once, never keep it */
    double now = cache_now(), exp = now + rr->ttl;
    int slot = -1;
    for (int i = 0; i < ncache; i++) {
        struct dns_rr *c = &cache[i].rr;
        if (c->type == rr->type && strcmp(c->name, rr->name) == 0 && strcmp(c->data, rr->data) == 0) {
            slot = i;                                  /* the same record again: a new expiry time */
            break;
        }
        if (cache[i].expires <= now && slot < 0)
            slot = i;                                  /* an expired record's place can be taken */
    }
    if (slot < 0 && ncache < CACHE_MAX)
        slot = ncache++;
    if (slot < 0) {                                    /* full: the record that expires first makes room */
        slot = 0;
        for (int i = 1; i < ncache; i++)
            if (cache[i].expires < cache[slot].expires)
                slot = i;
    }
    cache[slot].rr = *rr;
    cache[slot].expires = exp;
}

int cache_get(const char *name, uint16_t type, struct dns_rr *out, int max) {
    double now = cache_now();
    int k = 0;
    for (int i = 0; i < ncache && k < max; i++)
        if (cache[i].expires > now && cache[i].rr.type == type && strcmp(cache[i].rr.name, name) == 0) {
            out[k] = cache[i].rr;
            out[k].ttl = (uint32_t)(cache[i].expires - now);    /* what is left of the TTL */
            out[k++].section = 0;
        }
    return k;
}

/* The closest server the cache knows for name: the deepest zone above name with an NS record whose host has an
 * address in the cache. The root is not in the cache: the resolver is given its address. */
int cache_server(const char *name, char *addr, size_t cap, char *zone, size_t zcap) {
    struct dns_rr ns[16], a;
    for (const char *z = name; z && *z && strcmp(z, ".") != 0; z = strchr(z, '.') ? strchr(z, '.') + 1 : NULL) {
        int k = cache_get(z, DNS_NS, ns, 16);
        for (int i = 0; i < k; i++)
            if (cache_get(ns[i].data, DNS_A, &a, 1) == 1) {
                snprintf(addr, cap, "%s", a.data);
                snprintf(zone, zcap, "%s", z);
                return 1;
            }
    }
    return 0;
}

void cache_clear(void) { ncache = 0; }
