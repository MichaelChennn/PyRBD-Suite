#!/bin/bash
# Builds the C++ modules and installs the five packages into the active Python environment.
# Works with uv and conda. Set CC and CXX to choose the compiler: CC=gcc-11 CXX=g++-11 ./build.sh
set -euo pipefail
cd "$(dirname "$0")/packages"

for package in pyrbd_plusplus pyrbd3 pyrbd_core; do
    rm -rf "$package/build"
    rm -f "$package/src/$package/_core/"*.so
    cmake -S "$package" -B "$package/build" -DPYTHON_EXECUTABLE="$(command -v python)"
    cmake --build "$package/build" --parallel
done

if python -m pip --version > /dev/null 2>&1; then
    install=(python -m pip install)
else
    install=(uv pip install --python "$(command -v python)")
fi
"${install[@]}" -e pyrbd_utils -e pyrbd_plusplus -e pyrbd3 -e fast_mcs -e pyrbd_core
