#!/bin/bash
set -e
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis/2024.2/settings64.sh
ulimit -s unlimited
export FINN_ROOT=/home/user/ai-toolchain-benchmark-20261208/finn
export FINN_BUILD_DIR=/home/user/ai-toolchain-benchmark-20261208/finn_build_zynq25_20261210
export NUM_DEFAULT_WORKERS=1
export PATH="$FINN_ROOT/.venv/bin:$PATH"
exec "$FINN_ROOT/.venv/bin/python" build_finn_zynq.py
