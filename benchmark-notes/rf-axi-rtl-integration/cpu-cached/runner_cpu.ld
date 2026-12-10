ENTRY(_start)
SECTIONS {
 . = 0x00100000;
 .text : { *(.text*) *(.rodata*) }
 .data : { *(.data*) }
 .bss : { *(.bss*) *(COMMON) }
 ASSERT(. < 0x00200000, "program exceeds reserved DDR region")
}
