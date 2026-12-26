/* records.h: the products table as binary records, directories, and atomic saves (Lab 3).
 * The record is struct product of ../common/product.h: 64 bytes, with the names in a separate file. */
#ifndef RECORDS_H
#define RECORDS_H
#include "product.h"
#include <stddef.h>

int  parse_product(char **f, int nf, struct product *p);   /* 0, or -1 if nf is not NCOLS; name_off/len not set */
long convert(const char *csv, const char *bin, const char *names);   /* records written, or -1 */
int  read_record(int fd, long i, struct product *p);       /* 1 if record i was read, 0 if there is none, -1 */
long dir_size(const char *path, long *nfiles);             /* bytes in the regular files under path, or -1 */
int  save_atomic(const char *path, const void *buf, size_t n);   /* 0, or -1 with the old file left as it was */
float num_or_nan(const char *s);                           /* the number in s, or NAN if s is empty */
#endif
