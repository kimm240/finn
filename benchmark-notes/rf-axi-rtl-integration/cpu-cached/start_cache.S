.syntax unified
.cpu cortex-a9
.fpu neon
.global _start
_start:
 ldr sp, =0x001fffe0
 mrc p15, 0, r0, c1, c0, 2
 orr r0, r0, #0xF00000
 mcr p15, 0, r0, c1, c0, 2
 isb
 mov r0, #0x40000000
 vmsr fpexc, r0
 bl main
loop: b loop
