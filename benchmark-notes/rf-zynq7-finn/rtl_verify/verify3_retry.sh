#!/bin/bash
set -eo pipefail
source /tools/Xilinx/Vivado/2024.2/settings64.sh
source /tools/Xilinx/Vitis/2024.2/settings64.sh
export LD_LIBRARY_PATH="/tools/Xilinx/Vivado/2024.2/lib/lnx64.o:${LD_LIBRARY_PATH:-}"
ulimit -s unlimited
root=/home/user/ai-toolchain-benchmark-20261208
export FINN_ROOT="$root/finn"
export FINN_BUILD_DIR="$root/finn_build_zynq25_20261210"
export NUM_DEFAULT_WORKERS=1
export PATH="$FINN_ROOT/.venv/bin:$PATH"
cd "$root"
exec "$FINN_ROOT/.venv/bin/python" rf/finn_zynq25_20261210/verify3_retry.py
