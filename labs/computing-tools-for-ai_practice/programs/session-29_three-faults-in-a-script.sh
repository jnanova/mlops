#!/usr/bin/env bash
# count_png.sh DIR...: the number of PNG images in each folder
for dir in $@; do
    n=$(ls $dir/*.png | wc -l)
    echo $dir: $n
done
