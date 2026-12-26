#!/usr/bin/env bash
# args.sh: show what a script receives from the command line
echo "script name (\$0):  $0"
echo "how many (\$#):     $#"
echo "first (\$1):        $1"
echo "second (\$2):       $2"
for a in "$@"; do
    echo "one argument:      $a"
done
