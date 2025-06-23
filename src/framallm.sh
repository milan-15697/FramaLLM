#!/bin/bash

show_usage() {
    echo "Usage: $0 <path_to_file> [flags]"
    echo "Example: $0 sv-benchmarks-cleaned/loop-invariants/odd.c"
    echo "Example: $0 sv-benchmarks-cleaned/loop-invariants/odd.c -c -a"
    echo "Allowed flags: -c, -a, -v (multiple flags allowed)"
    echo "The -b flag is always included automatically"
    exit 1
}

# Check minimum arguments
if [ $# -lt 1 ]; then
    show_usage
fi

FILE_PATH=$1
shift

# Parse flags
FLAGS=()
VALID_FLAGS=("-c" "-a" "-v")

while [[ $# -gt 0 && "$1" =~ ^- ]]; do
    if [[ " ${VALID_FLAGS[*]} " =~ " $1 " ]]; then
        FLAGS+=("$1")
    else
        echo "Error: Invalid flag '$1'. Allowed flags: ${VALID_FLAGS[*]}"
        exit 1
    fi
    shift
done

# Check if file exists
if [ ! -f "$FILE_PATH" ]; then
    echo "Error: File '$FILE_PATH' not found"
    exit 1
fi

# Run the analysis
FLAG_STRING="${FLAGS[*]}"

echo "Running analysis: $FILE_PATH"
echo "Flags: ${FLAG_STRING:-none}"
echo "Started at: $(date '+%Y-%m-%d %H:%M:%S')"
echo

START=$(date +%s.%N)
python CodeAnalysis.py -p "$FILE_PATH" -b $FLAG_STRING
END=$(date +%s.%N)

ELAPSED_TIME=$(awk "BEGIN {printf \"%.3f\", $END - $START}")

echo
echo "Completed at: $(date '+%Y-%m-%d %H:%M:%S')"
echo "Execution time: ${ELAPSED_TIME}s"