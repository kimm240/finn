#include <cstdint>
extern "C" void rf_integer8(const int8_t input[256], int32_t output[11]);
#ifdef ENABLE_CPU_CACHE
extern "C" void setup_cpu_cache_mmu();
#endif
#define INPUT ((volatile int8_t *)0x00018000u)
#define OUTPUT ((volatile int32_t *)0x00020000u)
#define STATUS ((volatile uint32_t *)0x00023000u)
static inline void barrier() { __asm__ volatile("dsb sy" ::: "memory"); }
static inline uint32_t cpu_cycles() {
    uint32_t value;
    __asm__ volatile("isb\n\tmrc p15, 0, %0, c9, c13, 0" : "=r"(value) :: "memory");
    return value;
}
static inline void enable_cpu_cycles() {
    uint32_t ctrl, enable = 0x80000000u;
    __asm__ volatile("mrc p15, 0, %0, c9, c12, 0" : "=r"(ctrl));
    ctrl = (ctrl | 5u) & ~8u;
    __asm__ volatile("mcr p15, 0, %0, c9, c12, 0\n\tmcr p15, 0, %1, c9, c12, 1\n\tisb"
                     :: "r"(ctrl), "r"(enable) : "memory");
}
#ifdef PROFILE_CACHE_EVENTS
static inline void event_select(uint32_t n) {
    __asm__ volatile("mcr p15,0,%0,c9,c12,5\n\tisb" :: "r"(n) : "memory");
}
static inline void event_config(uint32_t n, uint32_t event) {
    event_select(n);
    __asm__ volatile("mcr p15,0,%0,c9,c13,1" :: "r"(event) : "memory");
}
static inline uint32_t event_read(uint32_t n) {
    uint32_t value; event_select(n);
    __asm__ volatile("mrc p15,0,%0,c9,c13,2" : "=r"(value)); return value;
}
static inline void start_cache_events() {
    uint32_t ctrl, en=7;
    event_config(0,0x04); event_config(1,0x03); event_config(2,0x01);
    __asm__ volatile("mrc p15,0,%0,c9,c12,0" : "=r"(ctrl)); ctrl |= 2;
    __asm__ volatile("mcr p15,0,%0,c9,c12,0\n\tmcr p15,0,%1,c9,c12,1\n\tisb"
                     :: "r"(ctrl),"r"(en) : "memory");
}
#endif
extern "C" int main() {
    unsigned n = STATUS[1];
    STATUS[0] = 0;
    if (!n || n > 128) { STATUS[0] = 0xbad00001; barrier(); return 1; }
#ifdef ENABLE_CPU_CACHE
    setup_cpu_cache_mmu();
#endif
    enable_cpu_cycles();
    uint32_t sctlr, pmcr;
    __asm__ volatile("mrc p15, 0, %0, c1, c0, 0" : "=r"(sctlr));
    __asm__ volatile("mrc p15, 0, %0, c9, c12, 0" : "=r"(pmcr));
    STATUS[3] = sctlr;
    STATUS[4] = pmcr;
#ifdef PROFILE_CACHE_EVENTS
    start_cache_events();
#endif
    for (unsigned k = 0; k < n; ++k) {
        int8_t input[256]; int32_t output[11];
        uint32_t begin = cpu_cycles();
        for (unsigned i = 0; i < 256; ++i) input[i] = INPUT[k*256+i];
        barrier();
        uint32_t after_input = cpu_cycles();
        rf_integer8(input, output);
        barrier();
        uint32_t after_compute = cpu_cycles();
        for (unsigned j = 0; j < 11; ++j) OUTPUT[k*15+j] = output[j];
        OUTPUT[k*15+11] = 0; /* no FPGA wrapper on CPU */
        barrier();
        uint32_t after_output = cpu_cycles();
        OUTPUT[k*15+12] = (int32_t)(after_input - begin);
        OUTPUT[k*15+13] = (int32_t)(after_compute - after_input);
        OUTPUT[k*15+14] = (int32_t)(after_output - after_compute);
    }
#ifdef PROFILE_CACHE_EVENTS
    STATUS[5]=event_read(0); STATUS[6]=event_read(1); STATUS[7]=event_read(2);
#endif
    barrier(); STATUS[0] = 0x5246444e; barrier(); return 0;
}
