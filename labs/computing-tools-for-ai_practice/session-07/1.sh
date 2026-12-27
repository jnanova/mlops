#!/usr/bin/env bash
# first.sh: how many reviews and how many images are in the data pack?
echo "Reviews: $(tail -n +2 ../data/reviews.csv | wc -l)"
echo "Images:  $(find ../data/leaves -type f | wc -l)"
