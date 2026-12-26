#!/usr/bin/env bash
# fragile.sh CLASS: copy the images of one class into work/ and count them
class=$1
mkdir -p work
cp ../data/leaves/$clas/*.png work/
echo "copied $(ls work | wc -l) images of class $class"
