/* fields.c: split_fields (see fields.h). */
#include "fields.h"
#include "todo.h"
#include <string.h>

int split_fields(char *line, char **fields, int max) {
    size_t len = strlen(line);
    while (len > 0 && (line[len - 1] == '\n' || line[len - 1] == '\r'))
        line[--len] = '\0';
    int n = 0;
    char *p = line;
    /* TODO 1.2: Walk along the line: a plain field ends at the next comma; a quoted field is copied over its quotes */
    (void)p; (void)n; (void)fields; (void)max;
    TODO("1.2");
}
