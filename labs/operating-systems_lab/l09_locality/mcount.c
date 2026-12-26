/* mcount.c: a library that counts the calls to malloc and free of any program (steps 9.6 and 9.7).
 *     make libmcount.so
 *     LD_PRELOAD=./libmcount.so ls        at the end: "mcount: 123 malloc, 45 calloc, 6 realloc, 100 free"
 * The dynamic linker loads the library first, so its malloc is the one every call finds. It passes each call on
 * to the C library's own __libc_malloc. When the program ends, a destructor prints the counts with write: printf
 * itself may call malloc. Some programs (ls, sort and the other GNU tools) close their standard error at exit,
 * before the destructors of libraries run, so the library keeps a copy of descriptor 2 of its own from the start. */
#include <fcntl.h>
#include <stddef.h>
#include <unistd.h>

void *__libc_malloc(size_t n);
void *__libc_calloc(size_t m, size_t n);
void *__libc_realloc(void *p, size_t n);
void __libc_free(void *p);

static unsigned long n_malloc, n_calloc, n_realloc, n_free;
static int err = 2;                     /* where the report goes: a copy of the standard error */

__attribute__((constructor)) static void keep_stderr(void) {
    int fd = fcntl(2, F_DUPFD_CLOEXEC, 100);    /* a copy numbered 100 or more, closed by exec */
    if (fd >= 0)
        err = fd;
}

void *malloc(size_t n) {
    /* TODO 9.6: Count the call (atomically: a program may have threads) and pass it on to __libc_malloc */
    return __libc_malloc(n);
}

void free(void *p) {
    /* TODO 9.7: The same for free; free(NULL) does nothing and is not counted */
    __libc_free(p);
}

void *calloc(size_t m, size_t n) {
    __atomic_fetch_add(&n_calloc, 1, __ATOMIC_RELAXED);
    return __libc_calloc(m, n);
}

void *realloc(void *p, size_t n) {
    __atomic_fetch_add(&n_realloc, 1, __ATOMIC_RELAXED);
    return __libc_realloc(p, n);
}

/* Appends the decimal digits of v and then the text to the buffer at *at. */
static void put(char **at, unsigned long v, const char *text) {
    char digits[24];
    int k = 0;
    do
        digits[k++] = (char)('0' + v % 10);
    while ((v /= 10) > 0);
    while (k > 0)
        *(*at)++ = digits[--k];
    while (*text)
        *(*at)++ = *text++;
}

__attribute__((destructor)) static void report(void) {
    char line[160], *at = line;
    put(&at, n_malloc, " malloc, ");
    put(&at, n_calloc, " calloc, ");
    put(&at, n_realloc, " realloc, ");
    put(&at, n_free, " free\n");
    if (write(err, "mcount: ", 8) < 0 || write(err, line, (size_t)(at - line)) < 0)
        return;
}
