#include <stdint.h>
extern "C" void rf_integer8(const int8_t*, int32_t*);
#define INPUT ((volatile int8_t *)0x00020000u)
#define OUTPUT ((volatile int32_t *)0x00024000u)
#define STATUS ((volatile uint32_t *)0x00025000u)
static inline void barrier() { __asm__ volatile("dsb sy" ::: "memory"); }
static inline uint32_t cycles() {
 uint32_t x; __asm__ volatile("isb\n\tmrc p15, 0, %0, c9, c13, 0":"=r"(x)::"memory"); return x;
}
static void enable_cycles() {
 uint32_t ctrl, en=0x80000000u;
 __asm__ volatile("mrc p15, 0, %0, c9, c12, 0":"=r"(ctrl));
 ctrl=(ctrl|5u)&~8u;
 __asm__ volatile("mcr p15, 0, %0, c9, c12, 0\n\tmcr p15, 0, %1, c9, c12, 1\n\tisb"::"r"(ctrl),"r"(en):"memory");
}
extern "C" int main() {
 unsigned n=STATUS[1]; STATUS[0]=0;
 if(!n || n>64) {STATUS[0]=0xbad00001u;barrier();return 1;}
 uint32_t sctlr,pmcr;
 __asm__ volatile("mrc p15, 0, %0, c1, c0, 0":"=r"(sctlr));
 enable_cycles(); __asm__ volatile("mrc p15, 0, %0, c9, c12, 0":"=r"(pmcr));
 STATUS[3]=sctlr;STATUS[4]=pmcr;
 for(unsigned k=0;k<n;++k) {
  int8_t input[256];int32_t output[11];
  barrier(); uint32_t t0=cycles();
  for(unsigned i=0;i<256;++i)input[i]=INPUT[k*256+i];
  barrier(); uint32_t t1=cycles();
  rf_integer8(input,output);
  barrier(); uint32_t t2=cycles();
  for(unsigned i=0;i<11;++i)OUTPUT[k*15+i]=output[i];
  barrier(); uint32_t t3=cycles();
  OUTPUT[k*15+11]=0;
  OUTPUT[k*15+12]=t1-t0;
  OUTPUT[k*15+13]=t2-t1;
  OUTPUT[k*15+14]=t3-t2;
 }
 barrier();STATUS[0]=0x5246444e;barrier();return 0;
}
