#!/bin/bash
set -e
compiler=/tools/Xilinx/Vitis/2024.2/gnu/aarch32/lin/gcc-arm-none-eabi/bin/arm-none-eabi-gcc
"$compiler" -Wall -Wextra -Werror -O2 -mcpu=cortex-a9 -mfpu=neon -mfloat-abi=hard -nostdlib -T runner.ld start.S runner.c -o runner.elf
