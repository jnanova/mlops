/* train.c: a stand-in for a training run, to be launched many times (given; no steps).
 *     ./train --lr RATE [--epochs N] [--fail-at E] [-v]
 * The loss starts at 10 and each epoch multiplies it by |1 - RATE|, one epoch every 20 ms. The run
 *   converges when the loss falls below 0.01          (prints the result, exit status 0)
 *   stops after N epochs (default 30)                 (exit status 0: it ran out of epochs)
 *   diverges when the loss rises above 1000           (exit status 2)
 *   aborts at epoch E with --fail-at E                (killed by SIGABRT: a crash in the middle of training)
 * -v prints the loss after every epoch. */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>

int main(int argc, char **argv) {
    double lr = -1;
    int epochs = 30, fail_at = -1, verbose = 0;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--lr") == 0 && i + 1 < argc)
            lr = atof(argv[++i]);
        else if (strcmp(argv[i], "--epochs") == 0 && i + 1 < argc)
            epochs = atoi(argv[++i]);
        else if (strcmp(argv[i], "--fail-at") == 0 && i + 1 < argc)
            fail_at = atoi(argv[++i]);
        else if (strcmp(argv[i], "-v") == 0)
            verbose = 1;
        else {
            fprintf(stderr, "usage: train --lr RATE [--epochs N] [--fail-at E] [-v]\n");
            return 1;
        }
    }
    if (lr <= 0) {
        fprintf(stderr, "train: give a learning rate above 0 with --lr\n");
        return 1;
    }
    double loss = 10.0;
    const struct timespec epoch_time = {0, 20 * 1000 * 1000};
    for (int e = 1; e <= epochs; e++) {
        if (e == fail_at) {
            fprintf(stderr, "train lr=%g: something went wrong at epoch %d\n", lr, e);
            abort();
        }
        nanosleep(&epoch_time, NULL);
        loss *= fabs(1.0 - lr);
        if (verbose)
            printf("epoch %2d  loss %.4g\n", e, loss);
        if (loss > 1000) {
            printf("train lr=%g (pid %d): diverged at epoch %d, loss %.4g\n", lr, (int)getpid(), e, loss);
            return 2;
        }
        if (loss < 0.01) {
            printf("train lr=%g (pid %d): converged at epoch %d, loss %.4g\n", lr, (int)getpid(), e, loss);
            return 0;
        }
    }
    printf("train lr=%g (pid %d): %d epochs, loss %.4g, not converged yet\n", lr, (int)getpid(), epochs, loss);
    return 0;
}
