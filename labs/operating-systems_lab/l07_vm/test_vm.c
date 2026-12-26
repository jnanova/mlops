/* test_vm.c: the tests of Lab 7 (steps 7.1 to 7.6), in order. */
#include "vm.h"
#include "labutil.h"
#include <fcntl.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "labtest.h"

int a_global = 1;

/* Under AddressSanitizer (make asan) local variables may live in a "fake stack" of anonymous memory, and every
 * access also reads the sanitizer's shadow memory, which adds page faults: those checks are looser there. */
#ifdef __SANITIZE_ADDRESS__
#define ASAN 1
#else
#define ASAN 0
#endif
#define FAULTS_NEAR(f, want) ((f) >= (want) * 0.97 && (f) <= (want) * (ASAN ? 1.3 : 1.03) + 50)

static void test_parse(void) {
    SECTION("7.1 parse_maps_line");
    struct region r;
    CHECK_INT(parse_maps_line("55d0c0a00000-55d0c0a21000 r-xp 00002000 08:01 1234567    /usr/bin/cat\n", &r), 0);
    CHECK(r.start == 0x55d0c0a00000UL && r.end == 0x55d0c0a21000UL);
    CHECK_STR(r.perms, "r-xp");
    CHECK(r.offset == 0x2000);
    CHECK_STR(r.path, "/usr/bin/cat");
    CHECK_INT(parse_maps_line("7ffd1c2e0000-7ffd1c301000 rw-p 00000000 00:00 0                          [stack]\n",
                              &r), 0);
    CHECK_STR(r.path, "[stack]");
    CHECK_INT(parse_maps_line("7f0000000000-7f0000021000 rw-p 00000000 00:00 0 \n", &r), 0);
    CHECK_STR(r.path, "");              /* anonymous memory has no name */
    CHECK_INT(parse_maps_line("7f0000000000-7f0000021000 rw-p 00000000 00:00 0", &r), 0);
    CHECK_STR(r.path, "");              /* no blank and no newline after the inode */
    CHECK_INT(parse_maps_line("not a line of maps\n", &r), -1);
}

static void test_region(void) {
    SECTION("7.2 region_of");
    struct region r;
    int local = 0;
    CHECK_INT(region_of(&local, &r), 1 + local);
    if (!ASAN)
        CHECK_STR(r.path, "[stack]");
    CHECK_STR(r.perms, "rw-p");
    CHECK_INT(region_of((void *)test_region, &r), 1);
    CHECK(r.perms[0] == 'r' && r.perms[2] == 'x');      /* code: readable and executable */
    CHECK(strstr(r.path, "test_vm") != NULL);
    CHECK_INT(region_of(&a_global, &r), 1);
    CHECK(r.perms[1] == 'w' && r.perms[2] == '-');      /* data: writable, not executable */
    CHECK_INT(region_of(NULL, &r), 0);
}

static void test_touch(void) {
    SECTION("7.3 faults_for_touch");
    long f = faults_for_touch(64 << 20, 4096);          /* 16384 pages */
    CHECK(FAULTS_NEAR(f, 16384));
    f = faults_for_touch(64 << 20, 8192);               /* every other page */
    CHECK(FAULTS_NEAR(f, 8192));
    f = faults_for_touch(4 << 20, 64);                  /* 64 writes in each page: still one fault a page */
    CHECK(FAULTS_NEAR(f, 1024));
}

static void test_cow(void) {
    SECTION("7.4 cow_faults");
    int seen = -1;
    long r = cow_faults(16 << 20, 0, &seen);            /* 4096 pages */
    CHECK(r >= 0 && r < 200);                           /* reading shares the parent's frames */
    CHECK_INT(seen, 0);
    long w = cow_faults(16 << 20, 1, &seen);
    CHECK(FAULTS_NEAR(w, 4096));                      /* writing copies every page */
    CHECK_INT(seen, 0);                                 /* the parent does not see the child's 42 */
}

static void test_mmap_sum(void) {
    SECTION("7.5 sum_energy_mmap");
    long n1 = 0, n2 = 0;
    double a = sum_energy_read("../data/products.bin", &n1);
    double b = sum_energy_mmap("../data/products.bin", &n2);
    CHECK_INT(n2, n1);
    CHECK(n1 > 10000);
    CHECK_NEAR(b, a, 1e-6 * a);
    CHECK(isnan(sum_energy_mmap("/no/such/file", &n2)));
}

static void put(const char *path, const char *text) {
    int fd = open(path, O_WRONLY | O_CREAT | O_TRUNC, 0644);
    io_write_all(fd, text, strlen(text));
    close(fd);
}

static char first_byte(const char *path) {
    char c = 0;
    int fd = open(path, O_RDONLY);
    if (read(fd, &c, 1) != 1)
        c = 0;
    close(fd);
    return c;
}

static void test_change(void) {
    SECTION("7.6 change_mapped");
    char path[] = "/tmp/test_vm_XXXXXX";
    close(mkstemp(path));
    put(path, "hello, mapped file\n");
    CHECK_INT(change_mapped(path, 0), 0);
    CHECK_INT(first_byte(path), 'h');   /* private: the change went into a copy */
    CHECK_INT(change_mapped(path, 1), 0);
    CHECK_INT(first_byte(path), 'X');   /* shared: the change is in the file */
    CHECK_INT(change_mapped("/no/such/file", 1), -1);
    unlink(path);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    test_parse();
    test_region();
    test_touch();
    test_cow();
    test_mmap_sum();
    test_change();
    return report("test_vm");
}
