/* product.h: one product of the products table as a binary record of 64 bytes (the records of the systems-
 * programming course, carried by the lab files in ../data).
 *
 * products.bin   the records, one after another, in the order of the CSV file (sorted by barcode)
 * products.names the product names, one after another with no separator; record i's name is the name_len bytes
 *                at offset name_off (UTF-8; name_len is 0 when the table gives no name)
 * The numbers are stored in the byte order of the machine (little-endian on x86-64 and on ARM in Linux).
 */
#ifndef PRODUCT_H
#define PRODUCT_H
#include <stddef.h>
#include <stdint.h>

enum { N_ENERGY = 0, N_FAT, N_SATFAT, N_CARBS, N_SUGARS, N_FIBRE, N_PROTEIN, N_SALT, N_NUTR };

struct product {
    float    nutr[N_NUTR];      /*  0: per 100 g (or 100 ml): energy in kcal, then fat, saturated fat, carbohydrates,
                                       sugars, fibre, protein and salt in g; NAN when not given */
    float    quantity;          /* 32: pack size, in g or ml; NAN when not given */
    uint32_t name_off;          /* 36: where the name starts in products.names */
    uint16_t name_len;          /* 40: length of the name in bytes; 0 when there is no name */
    int16_t  additives_n;       /* 42: number of additives; -1 when not given */
    char     code[18];          /* 44: barcode as text, at most 17 digits, padded with NUL bytes */
    int8_t   nova_group;        /* 62: NOVA group 1 to 4; 0 when not given */
    char     nutriscore;        /* 63: Nutri-Score grade 'a' to 'e'; '-' when not given */
};                              /* 64 bytes, with no padding */

_Static_assert(sizeof(struct product) == 64, "struct product must be 64 bytes");

extern const char *const NUTR_NAMES[N_NUTR];

struct product *prod_load(const char *path, size_t *n);    /* the whole of products.bin, in one malloc'ed array */
char *names_load(const char *path, size_t *len);           /* the whole of products.names, NUL-terminated */
const char *prod_name(const struct product *p, const char *names, char *buf, size_t size);
const struct product *prod_find(const struct product *p, size_t n, const char *code);   /* by barcode, or NULL */
#endif
