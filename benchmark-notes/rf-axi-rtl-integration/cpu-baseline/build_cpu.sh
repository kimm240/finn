#!/bin/bash
set -e
cxx=/tools/Xilinx/Vitis/2024.2/gnu/aarch32/lin/gcc-arm-none-eabi/bin/arm-none-eabi-g++
"$cxx" -Wall -Wextra -Werror -O2 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -fno-exceptions -fno-rtti -nostdlib -T runner_cpu.ld ../start.S runner_cpu.cpp rf_integer8.cpp -o "${1:-runner_cpu.elf}"
