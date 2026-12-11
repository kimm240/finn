ENTRY(_start)
SECTIONS {
 . = 0x00010000;
 .text : { *(.text*) *(.rodata*) }
 .data : { *(.data*) }
 .bss : { *(.bss*) *(COMMON) }
 ASSERT(. < 0x00020000, "program overlaps input")
}
