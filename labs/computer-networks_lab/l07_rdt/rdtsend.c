/* rdtsend.c: the sender of Lab 7 (given), built on rdt_send (7.5).
 *     ./rdtsend [-w WINDOW] HOST PORT FILE        (WINDOW in packets, 1 to 256; 1 is stop-and-wait)
 */
#include "rdt.h"
#include "labutil.h"
#include "netutil.h"
#include <stdio.h>
#include <stdlib.h>
#include <sys/stat.h>
#include <fcntl.h>
#include <unistd.h>

int main(int argc, char **argv) {
    int win = 1, opt;
    while ((opt = getopt(argc, argv, "w:")) != -1)
        win = opt == 'w' ? atoi(optarg) : -1;
    if (optind != argc - 3 || win < 1 || win > MAXWIN) {
        fprintf(stderr, "usage: %s [-w WINDOW] HOST PORT FILE\n", argv[0]);
        return 2;
    }
    int ffd = open(argv[optind + 2], O_RDONLY);
    struct stat st;
    if (ffd < 0 || fstat(ffd, &st) < 0)
        die("rdtsend: %s", argv[optind + 2]);
    uint8_t *data = malloc((size_t)st.st_size + 1);
    if (!data || io_read_full(ffd, data, (size_t)st.st_size) != st.st_size)
        die("rdtsend: cannot read %s", argv[optind + 2]);
    close(ffd);
    struct sockaddr_storage to;
    socklen_t tl;
    int fd = net_udp(argv[optind], argv[optind + 1], &to, &tl);
    if (fd < 0)
        die("rdtsend: %s port %s", argv[optind], argv[optind + 1]);
    static struct snd s;
    snd_init(&s, data, (size_t)st.st_size, win);
    double t0 = now_sec();
    if (rdt_send(fd, (struct sockaddr *)&to, tl, &s) < 0)
        die("rdtsend: sending failed");
    snd_report(&s, now_sec() - t0);
    free(data);
    return 0;
}
