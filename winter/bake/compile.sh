#!/bin/sh
# EMBREE_INCLUDE 指向包含 embree4/ 的目录。系统安装开发包时可省略。
set -eu
g++ -std=c++17 -O3 -fopenmp -ffast-math -I"${EMBREE_INCLUDE:-/usr/include}" "$(dirname "$0")/${2:-light}.cpp" -Wl,-l:libembree4.so.4 -lz -o "$1"
