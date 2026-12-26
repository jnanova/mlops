# table.awk: a LaTeX table of the best validation accuracy for each learning rate.
# Use: awk -f table.awk ../data/logs/runs/*.log > table.tex
$4 == "start" {                       # start run=lr0.01_seed1 lr=0.01 seed=1 ...
    lr = substr($6, 4)                # "lr=0.01" -> "0.01"
    if (!(lr in runs)) order[++n] = lr
    runs[lr]++
}
$4 == "done" {                        # done best_epoch=9 best_val_loss=0.4226 best_val_acc=0.9084
    acc = substr($7, 14)              # "best_val_acc=0.9084" -> "0.9084"
    used[lr]++; sum[lr] += acc; sumsq[lr] += acc * acc
}
END {
    print "\\begin{tabular}{lcccc}"
    print "  \\toprule"
    print "  Learning rate & Runs used & Runs diverged & Mean best accuracy & Standard deviation \\\\"
    print "  \\midrule"
    for (i = 1; i <= n; i++) {
        lr = order[i]; k = used[lr]
        mean = sum[lr] / k
        sd = sqrt((sumsq[lr] - k * mean * mean) / (k - 1))
        printf "  %s & %d & %d & %.4f & %.4f \\\\\n", lr, k, runs[lr] - k, mean, sd
    }
    print "  \\bottomrule"
    print "\\end{tabular}"
}
