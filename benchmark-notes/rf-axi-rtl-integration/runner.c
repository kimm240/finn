#include <stdint.h>
#define REG(a) (*(volatile uint32_t *)(uintptr_t)(a))
#define BASE 0x40000000u
#define INPUT ((volatile int8_t *)0x00018000u)
#define OUTPUT ((volatile int32_t *)0x00020000u)
#define STATUS ((volatile uint32_t *)0x00023000u)
static inline void barrier(void) { __asm__ volatile("dsb sy" ::: "memory"); }
int main(void) {
    unsigned n = STATUS[1];
    STATUS[0] = 0;
    if (!n || n > 128) { STATUS[0] = 0xbad00001; barrier(); return 1; }
    for (unsigned k = 0; k < n; ++k) {
        for (unsigned i = 0; i < 256; ++i)
            REG(BASE + 0x400 + 4*i) = (uint8_t)INPUT[k*256+i];
        barrier(); REG(BASE) = 1; barrier();
        unsigned tries = 0;
        while (!(REG(BASE) & 1)) {
            if (++tries == 10000000) {
                STATUS[2] = k; STATUS[0] = 0xbad00002; barrier(); return 1;
            }
        }
        for (unsigned j = 0; j < 11; ++j)
            OUTPUT[k*12+j] = (int32_t)REG(BASE+0x800+4*j);
        OUTPUT[k*12+11] = (int32_t)REG(BASE+4);
    }
    barrier(); STATUS[0] = 0x5246444e; barrier(); return 0;
}
