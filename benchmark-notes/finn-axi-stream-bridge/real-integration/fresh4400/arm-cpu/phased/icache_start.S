.syntax unified
.cpu cortex-a9
.fpu neon
.global _start
_start:
 ldr sp, =0x0002fff0
 mrc p15, 0, r0, c1, c0, 2
 orr r0, r0, #0xF00000
 mcr p15, 0, r0, c1, c0, 2
 isb
 mov r0, #0x40000000
 vmsr fpexc, r0
 mov r0, #0
 mcr p15, 0, r0, c7, c5, 0
 dsb sy
 isb
 mrc p15, 0, r0, c1, c0, 0
 orr r0, r0, #0x1000
 mcr p15, 0, r0, c1, c0, 0
 dsb sy
 isb
 bl main
loop: b loop
