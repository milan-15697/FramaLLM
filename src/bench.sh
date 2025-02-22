#!/bin/bash

# Check if at least two arguments are provided
if [ $# -lt 2 ]; then
    echo "Usage: $0 <path_to_file> <flags> [runs] [interval]"
    echo "Example: $0 sv-benchmarks-cleaned/loop-invariants/odd.c -b -c 3 5"
    echo "Allowed flags: -b, -c, -a, -r (multiple flags allowed)"
    exit 1
fi

# Read path and shift arguments to get flags
FILE_PATH=$1
shift  # Shift to process multiple flags

FLAGS=()  # Array to store valid flags
VALID_FLAGS=("-b" "-c" "-a" "-r")  # Allowed flags

# Loop through all passed arguments until we find a non-flag (number of runs)
while [[ "$1" =~ ^- ]]; do
    if [[ " ${VALID_FLAGS[@]} " =~ " $1 " ]]; then
        FLAGS+=("$1")  # Store valid flag
    else
        echo "Error: Invalid flag '$1'. Allowed flags: -b, -c, -a, -r"
        exit 1
    fi
    shift  # Move to the next argument
done

# Remaining arguments (optional): Runs and interval
RUNS=${1:-3}    # Default runs = 3 if not specified
INTERVAL=${2:-5} # Default interval = 5 seconds if not specified

# Construct flag string for the command
FLAG_STRING="${FLAGS[*]}"  # Converts array to space-separated string

# Execute command multiple times
for i in $(seq 1 $RUNS); do
    echo "Run $i with flags: $FLAG_STRING..."
    echo "python CodeAnalysis.py -p "$FILE_PATH" $FLAG_STRING"
    python CodeAnalysis.py -p "$FILE_PATH" $FLAG_STRING
    echo "Waiting for $INTERVAL seconds before the next run..."
    sleep $INTERVAL
done

echo "All runs completed!"
