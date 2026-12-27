/* holes.c: a file with a hole: its size and the space it takes */
#include <fcntl.h>
#include <stdio.h>
#include <sys/stat.h>
#include <unistd.h>

int main(void) {
    int fd = open("holes.bin", O_WRONLY | O_CREAT | O_TRUNC, 0644);
    if (fd < 0 || write(fd, "start", 5) != 5)
        return 1;
    off_t where = lseek(fd, 1 << 30, SEEK_SET);   /* 1 GiB on, beyond the end of the file */
    if (where < 0 || write(fd, "end", 3) != 3)
        return 1;
    struct stat st;
    fstat(fd, &st);
    printf("offset after lseek %lld\n", (long long)where);
    printf("size %lld bytes, but only %lld bytes of disk\n", (long long)st.st_size, (long long)st.st_blocks * 512);
    char buf[4];
    int in = open("holes.bin", O_RDONLY);
    if (pread(in, buf, 4, 1000) != 4)    /* read 4 bytes inside the hole */
        return 1;
    printf("bytes in the hole: %d %d %d %d\n", buf[0], buf[1], buf[2], buf[3]);
    close(in);
    close(fd);
    unlink("holes.bin");
    return 0;
}
