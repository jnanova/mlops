/* links.c: names, inodes, hard links and a symbolic link */
#include <fcntl.h>
#include <stdio.h>
#include <sys/stat.h>
#include <unistd.h>

static ino_t first;                     /* the inode number of the file first made */

static void info(const char *name) {
    struct stat l, st;
    if (lstat(name, &l) < 0) {          /* lstat looks at the name itself, even if it is a symbolic link */
        perror(name);
        return;
    }
    printf("%-10s %-8s links %lu, size %2lld, ", name, S_ISLNK(l.st_mode) ? "symlink" : "file",
           (unsigned long)l.st_nlink, (long long)l.st_size);
    if (stat(name, &st) < 0)            /* stat follows a symbolic link to what it names */
        printf("leads nowhere\n");
    else
        printf("leads to %s\n", st.st_ino == first ? "the first inode" : "another inode");
}

int main(void) {
    unlink("grades.txt"), unlink("copy"), unlink("alias");
    int fd = open("grades.txt", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0 || write(fd, "a 521\nb 439\n", 12) != 12)
        return 1;
    close(fd);
    struct stat st;
    stat("grades.txt", &st);
    first = st.st_ino;
    if (link("grades.txt", "copy") < 0 || symlink("grades.txt", "alias") < 0)
        return 1;
    info("grades.txt");
    info("copy");
    info("alias");
    unlink("grades.txt");               /* remove one name: the inode lives on while a name points to it */
    printf("after unlink(\"grades.txt\"):\n");
    info("copy");
    info("alias");
    return 0;
}
