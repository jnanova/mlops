/* applog.c: four processes append 2000 records each to one log file, in four ways */
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/file.h>
#include <sys/wait.h>
#include <unistd.h>

static void writer(int how, int id) {
    int fd = open("shared.log", O_WRONLY | (how > 0 ? O_APPEND : 0));
    char rec[64];
    for (int i = 0; i < 2000; i++) {
        int head = snprintf(rec, sizeof rec, "[worker %d] ", id);
        int len = head + snprintf(rec + head, sizeof rec - (size_t)head, "record %d\n", i);
        if (how == 0)
            lseek(fd, 0, SEEK_END);     /* find the end, then write there: another may write there first */
        if (how == 3)
            flock(fd, LOCK_EX);         /* two writes for one record: keep them together */
        int ok = how < 2 ? write(fd, rec, (size_t)len) == len    /* the record in one write */
                         : write(fd, rec, (size_t)head) == head && write(fd, rec + head, (size_t)(len - head)) == len - head;
        if (how == 3)
            flock(fd, LOCK_UN);
        if (!ok)
            _exit(1);
    }
    _exit(0);
}

int main(void) {
    const char *names[] = {"lseek to the end, then write", "O_APPEND, one write", "O_APPEND, two writes",
                           "O_APPEND, two writes, flock"};
    for (int how = 0; how < 4; how++) {
        close(open("shared.log", O_WRONLY | O_CREAT | O_TRUNC, 0644));
        for (int id = 0; id < 4; id++)
            if (fork() == 0)
                writer(how, id);
        while (wait(NULL) > 0)
            ;
        FILE *f = fopen("shared.log", "r");
        char line[200], end;
        int good = 0, bad = 0, w, r;
        while (fgets(line, sizeof line, f))     /* a good line is exactly "[worker W] record R" */
            if (sscanf(line, "[worker %d] record %d%c", &w, &r, &end) == 3 && end == '\n' && strlen(line) < 30)
                good++;
            else
                bad++;
        fclose(f);
        printf("%-29s %5d good lines, %5d broken, of 8000\n", names[how], good, bad);
    }
    unlink("shared.log");
    return 0;
}
