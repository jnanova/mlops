/* csv.c: csv_split (see csv.h). */
#include "csv.h"
#include <string.h>

int csv_split(char *line, char **fields, int max) {
    size_t len = strlen(line);
    while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
        line[--len] = '\0';
    int n = 0;
    char *p = line;
    for (;;) {
        if (n == max)
            return -1;
        if (*p == '"') {                /* a quoted field: copy it down over the quotes */
            char *w = p, *r = p + 1;
            fields[n++] = w;
            while (*r != '\0') {
                if (*r == '"' && r[1] == '"') {
                    *w++ = '"';
                    r += 2;
                } else if (*r == '"') {
                    r++;
                    break;
                } else {
                    *w++ = *r++;
                }
            }
            char *after = r;
            *w = '\0';
            if (*after == ',') {
                p = after + 1;
                continue;
            }
            return n;                   /* end of line (or junk after the closing quote) */
        }
        fields[n++] = p;
        char *c = strchr(p, ',');
        if (c == NULL)
            return n;
        *c = '\0';
        p = c + 1;
    }
}
