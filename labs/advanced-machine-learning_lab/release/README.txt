The data set of this lab goes here: Releases 1 and 2 of the course data set, the same files as in
the lab of Machine Learning.

    cd l01_naive_bayes
    make fetch FROM=<your machine-learning_lab folder>

copies products_r1.parquet and the three tables of Release 2 from that lab folder into this folder and checks them
against the reference copy: the check ends with "RELEASE 1 OK" and "RELEASE 2 OK". If you do not have them, or the
check finds problems, use the reference copy: download advanced-machine-learning_reference_release.tar.gz from the web notes of this
course (or ask your teacher for it), unpack it beside the folder advanced-machine-learning_lab, and run, in l01_naive_bayes:

    make fetch FROM=../../advanced-machine-learning_reference_release
