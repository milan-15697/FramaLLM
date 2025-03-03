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
EXEC_TIMES=()

START_TIME=$(date +"%Y-%m-%d %H:%M:%S")
echo "Benchmarking started at: $START_TIME"

for i in $(seq 1 $RUNS); do
    echo "Run $i with flags: $FLAG_STRING..."

    # Measure execution time
    START=$(date +%s.%N)
    python CodeAnalysis.py -p "$FILE_PATH" $FLAG_STRING
    END=$(date +%s.%N)

    # Compute elapsed time using awk
    ELAPSED_TIME=$(awk "BEGIN {print $END - $START}")
    EXEC_TIMES+=("$ELAPSED_TIME")

    echo "Execution time for run $i: ${ELAPSED_TIME} seconds"

    if [ $i -lt $RUNS ]; then
        echo "Waiting for $INTERVAL seconds before the next run..."
        sleep $INTERVAL
    fi
done

END_TIME=$(date +"%Y-%m-%d %H:%M:%S")
echo "Benchmarking ended at: $END_TIME"

# Calculate mean execution time
SUM=0
for TIME in "${EXEC_TIMES[@]}"; do
    SUM=$(awk "BEGIN {print $SUM + $TIME}")
done

MEAN_TIME=$(awk "BEGIN {print $SUM / $RUNS}")

echo "Mean execution time over $RUNS runs: ${MEAN_TIME} seconds"

echo "All runs completed!"

