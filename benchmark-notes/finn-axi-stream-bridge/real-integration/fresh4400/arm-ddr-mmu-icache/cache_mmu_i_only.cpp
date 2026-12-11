#include <cstdint>
extern "C" void invalidate_cpu_caches();

/* Flat map, section-aligned page table in DDR at 2 MiB. OCM (0..1 MiB)
   remains strongly ordered for JTAG-visible buffers; DDR from 1..3 MiB is
   normal cacheable, using the AMD standalone Cortex-A9 descriptor. AXI at
   0x40000000 is strongly ordered. Other addresses fault unless mapped. */
extern "C" void setup_cpu_cache_mmu() {
    volatile uint32_t *table = reinterpret_cast<volatile uint32_t *>(0x00200000u);
    for (unsigned i=0; i<4096; ++i) table[i] = 0;
    table[0] = 0x00000c02u;
    table[1] = 0x00115de6u;
    table[2] = 0x00215de6u;
    table[0x400] = 0x40000c02u;
    table[0xf8f] = 0xf8f00c06u;
    __asm__ volatile("dsb" ::: "memory");
    invalidate_cpu_caches();
    uint32_t zero=0, ttb=0x0020005bu, domains=0xffffffffu, control;
    __asm__ volatile("mcr p15,0,%0,c2,c0,2\n\t" /* TTBCR=0 */
                     "mcr p15,0,%1,c2,c0,0\n\t" /* TTBR0 */
                     "mcr p15,0,%2,c3,c0,0\n\t" /* all domains manager */
                     "dsb\n\tisb" :: "r"(zero),"r"(ttb),"r"(domains) : "memory");
    __asm__ volatile("mrc p15,0,%0,c1,c0,0" : "=r"(control));
    control = (control | 0x1001u) & ~4u;
    __asm__ volatile("mcr p15,0,%0,c1,c0,0\n\tdsb\n\tisb" :: "r"(control) : "memory");
}
