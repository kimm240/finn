#!/bin/bash
set -eo pipefail
source /tools/Xilinx/Vitis/2024.2/settings64.sh
exec python3 /home/user/ai-toolchain-benchmark-20261208/rf/arm_cpu_fresh4400_20261211/run_all.py
