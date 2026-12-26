/* test_records.c: the tests of Lab 3 (steps 3.1 to 3.6), in order. */
#include "records.h"
#include "layout.h"
#include "csv.h"
#include "labutil.h"
#include <errno.h>
#include <fcntl.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>
#include "labtest.h"

static char *slurp(const char *path, size_t *len) {
    int fd = open(path, O_RDONLY);
    if (fd < 0)
        return NULL;
    struct stat st;
    fstat(fd, &st);
    char *b = malloc((size_t)st.st_size + 1);
    *len = (size_t)io_read_full(fd, b, (size_t)st.st_size);
    b[*len] = '\0';
    close(fd);
    return b;
}

static void test_parse(void) {
    SECTION("3.1 parse_product");
    char line[] = "00000604,banana sily yellow,Weinbrand,weinbrand,700.0,ml,,,,,,,,546.0,kcal,False,33.4,0.0,,58.5,"
                  "0.0,,0.0,3.1,,,,,,\"en:beverages-and-beverages-preparations,en:beverages\",True,False,"
                  "2022-08-22 17:57:19,2025-01-14 12:41:50\n";
    char *f[NCOLS + 1];
    struct product p;
    memset(&p, 0xAB, sizeof p);         /* rubbish: parse_product must set every byte */
    CHECK_INT(parse_product(f, csv_split(line, f, NCOLS + 1), &p), 0);
    CHECK_STR(p.code, "00000604");
    CHECK_NEAR(p.nutr[N_ENERGY], 546.0, 1e-4);
    CHECK_NEAR(p.nutr[N_FAT], 33.4, 1e-4);
    CHECK_NEAR(p.nutr[N_PROTEIN], 3.1, 1e-4);
    CHECK(isnan(p.nutr[N_SALT]));       /* not given */
    CHECK_NEAR(p.quantity, 700.0, 1e-4);
    CHECK_INT(p.nova_group, 0);
    CHECK_INT(p.nutriscore, '-');
    CHECK_INT(p.additives_n, -1);
    CHECK_INT(p.code[17], 0);
    CHECK_INT(p.name_off, 0);
    char shortline[] = "1,2,3";
    CHECK_INT(parse_product(f, csv_split(shortline, f, NCOLS + 1), &p), -1);
}

static void test_convert(void) {
    SECTION("3.2 convert");
    char bin[] = "/tmp/test_records_bin_XXXXXX", names[] = "/tmp/test_records_names_XXXXXX";
    int b1 = mkstemp(bin), b2 = mkstemp(names);
    if (b1 < 0 || b2 < 0)
        die("mkstemp");
    close(b1);
    close(b2);
    CHECK_INT(convert("../data/products.csv", bin, names), 10600);
    size_t a, b, c, d;
    char *x = slurp(bin, &a), *y = slurp("../data/products.bin", &b);
    CHECK_INT(a, 10600 * 64);
    CHECK(x && y && a == b && memcmp(x, y, a) == 0);       /* the same records, byte for byte */
    char *u = slurp(names, &c), *v = slurp("../data/products.names", &d);
    CHECK(u && v && c == d && memcmp(u, v, c) == 0);
    free(x); free(y); free(u); free(v);
    unlink(bin);
    unlink(names);
}

static void test_read_record(void) {
    SECTION("3.3 read_record");
    int fd = open("../data/products.bin", O_RDONLY);
    size_t n;
    char *names = names_load("../data/products.names", &n);
    struct product p;
    char buf[200];
    CHECK_INT(read_record(fd, 324, &p), 1);
    CHECK_STR(p.code, "0723246283326");
    CHECK_STR(prod_name(&p, names, buf, sizeof buf), "Parle-G");
    CHECK_INT(p.nutriscore, 'e');
    CHECK_NEAR(p.nutr[N_SUGARS], 25.0, 1e-4);
    CHECK_INT(read_record(fd, 10599, &p), 1);
    CHECK_INT(read_record(fd, 10600, &p), 0);              /* one past the last record */
    CHECK_INT(read_record(fd, -1, &p), 0);
    CHECK_INT(read_record(-1, 0, &p), -1);
    close(fd);
    free(names);
}

static void test_layout(void) {
    SECTION("3.4 struct reading_good");
    CHECK_INT(sizeof(struct reading_bad), 32);
    CHECK_INT(sizeof(struct reading_good), 16);
    CHECK_INT(offsetof(struct reading_good, value), 0);
    struct reading_good g = {.sensor = 's', .value = 2.5, .unit = 'C', .count = 7, .flag = 1};
    CHECK(g.sensor == 's' && g.value == 2.5 && g.unit == 'C' && g.count == 7 && g.flag == 1);
}

static void put(const char *path, const char *text) {
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    io_write_all(fd, text, strlen(text));
    close(fd);
}

static void test_dir_size(void) {
    SECTION("3.5 dir_size");
    char top[] = "/tmp/test_records_dir_XXXXXX";
    if (!mkdtemp(top))
        die("mkdtemp");
    char p[300];
    snprintf(p, sizeof p, "%s/a.txt", top); put(p, "12345");
    snprintf(p, sizeof p, "%s/sub", top); mkdir(p, 0755);
    snprintf(p, sizeof p, "%s/sub/b.txt", top); put(p, "1234567890");
    snprintf(p, sizeof p, "%s/sub/deeper", top); mkdir(p, 0755);
    snprintf(p, sizeof p, "%s/sub/deeper/c.txt", top); put(p, "x");
    snprintf(p, sizeof p, "%s/sub/loop", top);
    CHECK_INT(symlink(top, p), 0);      /* a link back to the top: never followed */
    snprintf(p, sizeof p, "%s/link.txt", top);
    CHECK_INT(symlink("a.txt", p), 0);
    long files = 0;
    CHECK_INT(dir_size(top, &files), 16);
    CHECK_INT(files, 3);
    CHECK_INT(dir_size("/tmp/no/such/folder", &files), -1);
    char cmd[400];
    snprintf(cmd, sizeof cmd, "rm -rf %s", top);
    if (system(cmd) != 0)
        fprintf(stderr, "could not remove %s\n", top);
}

static void test_save(void) {
    SECTION("3.6 save_atomic");
    char dir[] = "/tmp/test_records_save_XXXXXX";
    if (!mkdtemp(dir))
        die("mkdtemp");
    char path[300], tmp[310];
    snprintf(path, sizeof path, "%s/summary.txt", dir);
    snprintf(tmp, sizeof tmp, "%s.tmp", path);
    CHECK_INT(save_atomic(path, "first version\n", 14), 0);
    CHECK_INT(save_atomic(path, "second\n", 7), 0);
    size_t n;
    char *s = slurp(path, &n);
    CHECK_STR(s, "second\n");
    free(s);
    CHECK(access(tmp, F_OK) != 0);      /* no .tmp is left behind */
    errno = 0;
    CHECK_INT(save_atomic(path, (const void *)1, 100), -1);    /* a bad buffer: write fails with EFAULT */
    CHECK_INT(errno, EFAULT);
    s = slurp(path, &n);
    CHECK_STR(s, "second\n");           /* the old file is untouched */
    free(s);
    CHECK(access(tmp, F_OK) != 0);
    unlink(path);
    rmdir(dir);
}

int main(void) {
    test_parse();
    test_convert();
    test_read_record();
    test_layout();
    test_dir_size();
    test_save();
    return report("test_records");
}
