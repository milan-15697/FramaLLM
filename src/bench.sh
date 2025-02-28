#!/bin/bash

if [ $# -lt 2 ]; then
    echo "Usage: $0 <path_to_file> <flags> [runs] [interval]"
    echo "Example: $0 sv-benchmarks-cleaned/loop-invariants/odd.c -b -c 3 5"
    echo "Allowed flags: -b, -c, -a, -r (multiple flags allowed)"
    exit 1
fi

FILE_PATH=$1
shift

FLAGS=()
VALID_FLAGS=("-b" "-c" "-a" "-r")

while [[ "$1" =~ ^- ]]; do
    if [[ " ${VALID_FLAGS[@]} " =~ " $1 " ]]; then
        FLAGS+=("$1")
    else
        echo "Error: Invalid flag '$1'. Allowed flags: -b, -c, -a, -r"
        exit 1
    fi
    shift
done

RUNS=${1:-3}
INTERVAL=${2:-5}

FLAG_STRING="${FLAGS[*]}"

for i in $(seq 1 $RUNS); do
    echo "Run $i with flags: $FLAG_STRING..."
    echo "python CodeAnalysis.py -p "$FILE_PATH" $FLAG_STRING"
    python CodeAnalysis.py -p "$FILE_PATH" $FLAG_STRING
    echo "Waiting for $INTERVAL seconds before the next run..."
    sleep $INTERVAL
done

echo "All runs completed!"
