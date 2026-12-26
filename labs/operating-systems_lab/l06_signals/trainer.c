/* trainer.c: a training run that can be stopped with Ctrl-C or SIGTERM and resumed (given).
 *     ./trainer CHECKPOINT [EPOCHS]      trains up to EPOCHS (default 50), saving CHECKPOINT after every epoch
 * Stopped, it says at which epoch; run it again with the same CHECKPOINT and it goes on from there. */
#include "sig.h"
#include "labutil.h"
#include <stdio.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc < 2)
        die("usage: trainer CHECKPOINT [EPOCHS]");
    int epochs = argc > 2 ? atoi(argv[2]) : 50;
    if (install_stop_handlers() < 0)
        die("trainer: sigaction");
    struct state s;
    int r = train_loop(argv[1], epochs, &s);
    if (r < 0)
        die("trainer: %s", argv[1]);
    if (r == 1) {
        printf("trainer: stopped by signal %d after epoch %d (w = %.6f); the checkpoint is saved\n",
               (int)stop_requested, s.epoch, s.w);
        return 1;
    }
    printf("trainer: finished %d epochs, w = %.6f, loss %.3g\n", s.epoch, s.w, s.loss);
    return 0;
}
