/* test_shell.c: the tests of Lab 5 (steps 5.1 to 5.6, then msh as a whole), in order. */
#include "shell.h"
#include <errno.h>
#include <fcntl.h>
#include <limits.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>
#include "labtest.h"

static char *tok[MAX_WORDS + 1];

static int parse(const char *text, struct cmd *c) {
    static char line[1000];
    snprintf(line, sizeof line, "%s", text);
    int n = tokenize(line, tok, MAX_WORDS);
    return n < 0 ? -2 : parse_cmd(tok, n, c);
}

static void test_tokenize(void) {
    SECTION("5.1 tokenize");
    char a[] = "  sort -n\t< in.txt   >  out.txt\n";
    CHECK_INT(tokenize(a, tok, MAX_WORDS), 6);
    CHECK_STR(tok[0], "sort");
    CHECK_STR(tok[1], "-n");
    CHECK_STR(tok[2], "<");
    CHECK_STR(tok[5], "out.txt");
    char b[] = " \t \n";
    CHECK_INT(tokenize(b, tok, MAX_WORDS), 0);
    char c[] = "a b c d e";
    CHECK_INT(tokenize(c, tok, 4), -1);         /* five words do not fit in four */
    char d[] = "a b c d";
    CHECK_INT(tokenize(d, tok, 4), 4);
}

static void test_parse(void) {
    SECTION("5.2 parse_cmd");
    struct cmd c;
    CHECK_INT(parse("sort -n < in.txt > out.txt", &c), 0);
    CHECK_STR(c.argv[0], "sort");
    CHECK_STR(c.argv[1], "-n");
    CHECK(c.argv[2] == NULL);
    CHECK_STR(c.in, "in.txt");
    CHECK_STR(c.out, "out.txt");
    CHECK(c.append == 0 && c.background == 0);
    CHECK_INT(parse("echo hi >> log.txt &", &c), 0);
    CHECK(c.append == 1 && c.background == 1 && c.in == NULL);
    CHECK_STR(c.out, "log.txt");
    CHECK_INT(parse("", &c), 0);
    CHECK(c.argv[0] == NULL);
    CHECK_INT(parse("cat <", &c), -1);
    CHECK_STR(c.error, "a file name must follow < > or >>");
    CHECK_INT(parse("cat > > x", &c), -1);
    CHECK_INT(parse("sleep 1 & echo", &c), -1);
    CHECK_STR(c.error, "& must be the last word");
    CHECK_INT(parse("> out.txt", &c), -1);
    CHECK_STR(c.error, "no command");
}

static void test_builtin(void) {
    SECTION("5.3 run_builtin");
    struct cmd c;
    int quit = 0;
    char start[PATH_MAX], now[PATH_MAX];
    if (getcwd(start, sizeof start) == NULL)
        perror("getcwd");
    parse("cd /tmp", &c);
    CHECK_INT(run_builtin(&c, &quit), 0);
    CHECK_STR(getcwd(now, sizeof now), "/tmp");
    fprintf(stderr, "(the next line is expected: cd to a folder that does not exist)\n");
    parse("cd /no/such/folder", &c);
    CHECK_INT(run_builtin(&c, &quit), 1);
    CHECK_STR(getcwd(now, sizeof now), "/tmp");     /* unchanged */
    setenv("HOME", start, 1);
    parse("cd", &c);
    CHECK_INT(run_builtin(&c, &quit), 0);
    CHECK_STR(getcwd(now, sizeof now), start);
    parse("echo cd", &c);
    CHECK_INT(run_builtin(&c, &quit), -1);
    CHECK_INT(quit, 0);
    parse("exit 4", &c);
    CHECK_INT(run_builtin(&c, &quit), 4);
    CHECK_INT(quit, 1);
}

/* Runs apply_redirects and then the shell's own echo in a child; returns the child's exit status. */
static int child_with(const char *line, const char *text) {
    struct cmd c;
    parse(line, &c);
    fflush(stdout);
    pid_t pid = fork();
    if (pid == 0) {
        if (apply_redirects(&c) < 0)
            _exit(1);
        char buf[100];
        ssize_t n = c.in ? read(0, buf, sizeof buf) : 0;    /* copies the input, if any, then the text */
        if (n > 0 && write(1, buf, (size_t)n) != n)
            _exit(2);
        if (write(1, text, strlen(text)) < 0)
            _exit(2);
        _exit(0);
    }
    int st;
    waitpid(pid, &st, 0);
    return WEXITSTATUS(st);
}

static void test_redirects(void) {
    SECTION("5.4 apply_redirects");
    char path[] = "/tmp/test_shell_XXXXXX", line[200], buf[100] = "";
    int fd = mkstemp(path);
    close(fd);
    snprintf(line, sizeof line, "x > %s", path);
    CHECK_INT(child_with(line, "one\n"), 0);
    snprintf(line, sizeof line, "x >> %s", path);
    CHECK_INT(child_with(line, "two\n"), 0);
    fd = open(path, O_RDONLY);
    CHECK_INT(read(fd, buf, sizeof buf - 1), 8);
    close(fd);
    CHECK_STR(buf, "one\ntwo\n");
    char copy[] = "/tmp/test_shell_copy_XXXXXX";
    close(mkstemp(copy));
    snprintf(line, sizeof line, "x < %s > %s", path, copy);   /* both at once */
    CHECK_INT(child_with(line, "three\n"), 0);
    memset(buf, 0, sizeof buf);
    fd = open(copy, O_RDONLY);
    CHECK_INT(read(fd, buf, sizeof buf - 1), 14);
    close(fd);
    CHECK_STR(buf, "one\ntwo\nthree\n");
    fprintf(stderr, "(the next line is expected: an input file that does not exist)\n");
    CHECK_INT(child_with("x < /no/such/file", "never\n"), 1);
    unlink(path);
    unlink(copy);
}

static void test_run_cmd(void) {
    SECTION("5.5 run_cmd");
    struct cmd c;
    parse("true", &c);
    CHECK_INT(run_cmd(&c), 0);
    parse("false", &c);
    CHECK_INT(run_cmd(&c), 1);
    fprintf(stderr, "(the next line is expected: a command that does not exist)\n");
    parse("no-such-command-401", &c);
    CHECK_INT(run_cmd(&c), 127);
    char kill_self[] = "kill -KILL $$", *argv[] = {"sh", "-c", kill_self, NULL};
    memset(&c, 0, sizeof c);
    memcpy(c.argv, argv, sizeof argv);
    CHECK_INT(run_cmd(&c), 128 + 9);
    parse("sleep 0.2 &", &c);
    printf("(the next line is the background job's process ID)\n");
    CHECK_INT(run_cmd(&c), 0);          /* at once, without waiting */
    CHECK(waitpid(-1, NULL, WNOHANG) == 0);   /* the background child is still running */
}

static void test_reap(void) {
    SECTION("5.6 reap_background");
    CHECK_INT(reap_background(1), 0);   /* the sleeper of 5.5 is still running */
    usleep(300000);
    CHECK_INT(reap_background(0), 1);   /* now it has finished, and is reaped */
    CHECK_INT(reap_background(0), 0);
    CHECK(waitpid(-1, NULL, WNOHANG) < 0 && errno == ECHILD);
}

static void test_msh(void) {
    SECTION("msh as a whole");
    fflush(stdout);
    int st = system("sh test_msh.sh");
    CHECK(WIFEXITED(st) && WEXITSTATUS(st) == 0);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    test_tokenize();
    test_parse();
    test_builtin();
    test_redirects();
    test_run_cmd();
    test_reap();
    test_msh();
    return report("test_shell");
}
