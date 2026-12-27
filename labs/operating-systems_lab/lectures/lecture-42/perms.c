/* perms.c: permission bits at work, for the superuser and for an ordinary user. Run as root, it gives up root
 * after the first test, as a well-behaved server does; run as an ordinary user, it skips that test. */
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

static void try(const char *path, int flags, const char *what) {
    int fd = open(path, flags);
    printf("  %-34s %s\n", what, fd >= 0 ? "allowed" : strerror(errno));
    if (fd >= 0)
        close(fd);
}

int main(void) {
    const char *path = "/tmp/course_perms_demo";
    umask(022);                         /* the bits that new files must not have: write for group and others */
    unlink(path);
    int fd = open(path, O_WRONLY | O_CREAT, 0666);  /* asks for rw-rw-rw-; the umask removes ----w--w- */
    if (fd < 0) {
        perror(path);
        return 1;
    }
    close(fd);
    struct stat st;
    stat(path, &st);
    printf("created with mode %03o (asked 666, umask 022)\n", st.st_mode & 0777);
    if (geteuid() == 0) {
        chmod(path, 0);
        printf("as root (user 0), mode 000:\n");
        try(path, O_RDONLY, "open for reading");
        try(path, O_WRONLY, "open for writing");
        /* least privilege: hand the file to the user "nobody" (65534), and become that user for good */
        if (chown(path, 65534, 65534) < 0 || setgid(65534) < 0 || setuid(65534) < 0) {
            perror("dropping root");
            return 1;
        }
        printf("now running as user %d, group %d\n", (int)getuid(), (int)getgid());
    }
    int modes[] = {0644, 0444, 0200, 0};
    for (int i = 0; i < 4; i++) {
        chmod(path, (mode_t)modes[i]);  /* the owner may always change the bits of its own file */
        printf("mode %03o, as its owner:\n", modes[i]);
        try(path, O_RDONLY, "open for reading");
        try(path, O_WRONLY, "open for writing");
    }
    printf("other people's files:\n");
    try("/etc/shadow", O_RDONLY, "read /etc/shadow (the passwords)");
    try("/etc/passwd", O_WRONLY, "write /etc/passwd");
    unlink(path);
    return 0;
}
