#!/bin/bash
set -e

COMPILER="${CC:-${CXX:-g++}}"
echo "use $COMPILER"
rm -f ./bin_index
"$COMPILER" -O3 -ffp-contract=off -std=c++17 -w index.cpp -lpthread -o ./bin_index
CONFIG="middle.js" ./bin_index "$@"
