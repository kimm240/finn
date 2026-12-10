/* Cortex-A9 cache invalidation loop adapted from AMD/Xilinx standalone boot.S.
 * Copyright (c) 2009-2021 Xilinx, Inc.; 2022-2023 Advanced Micro Devices, Inc.
 * SPDX-License-Identifier: MIT
 */
.syntax unified
.cpu cortex-a9
.text
.global invalidate_cpu_caches
.type invalidate_cpu_caches, %function
invalidate_cpu_caches:
 push {r4-r11,lr}
 mov r0, #0
 mcr p15,0,r0,c8,c7,0
 mcr p15,0,r0,c7,c5,0
 mcr p15,0,r0,c7,c5,6
 mrc p15,1,r0,c0,c0,1
 ands r3,r0,#0x7000000
 mov r3,r3,lsr #23
 beq finished
 mov r10,#0
level_loop:
 add r2,r10,r10,lsr #1
 mov r1,r0,lsr r2
 and r1,r1,#7
 cmp r1,#2
 blt next_level
 mcr p15,2,r10,c0,c0,0
 isb
 mrc p15,1,r1,c0,c0,0
 and r2,r1,#7
 add r2,r2,#4
 ldr r4,=0x3ff
 ands r4,r4,r1,lsr #3
 clz r5,r4
 ldr r7,=0x7fff
 ands r7,r7,r1,lsr #13
set_loop:
 mov r9,r4
way_loop:
 orr r11,r10,r9,lsl r5
 orr r11,r11,r7,lsl r2
 mcr p15,0,r11,c7,c6,2
 subs r9,r9,#1
 bge way_loop
 subs r7,r7,#1
 bge set_loop
next_level:
 add r10,r10,#2
 cmp r3,r10
 bgt level_loop
finished:
 mov r10,#0
 mcr p15,2,r10,c0,c0,0
 dsb
 isb
 pop {r4-r11,pc}
