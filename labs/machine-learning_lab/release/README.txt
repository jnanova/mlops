The data set of this lab goes here: Releases 1 and 2 of the data set made in the course
Data Wrangling and Visualisation, Sessions 4 and 8.

    cd l03_handoff
    make fetch FROM=<your data-wrangling_lab folder>

copies products_r1.parquet (and the three tables of Release 2, when you have made them) from your lab folder of
that course into this folder and checks them against the reference copy: the check ends with "RELEASE 1 OK".
If you have not made the release, or the check finds problems, use the reference copy: download
machine-learning_reference_release.tar.gz from the web notes of this course (or ask your teacher for it), unpack it beside
the folder machine-learning_lab, and run, in l03_handoff:

    make fetch FROM=../../machine-learning_reference_release
