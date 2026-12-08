/* KiriKiri TLG5 LZSS 인코더 (해시 체인). 한 TLG 이미지 = 한 컨텍스트(디코더 링 초기값 0, r=0)
   출력 횟수 t의 바이트는 링 위치 t%4096 에 있음. 초기 0 4096개를 t=0..4095로 둠(다음 쓰기 t=4096 → r=0). */
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#define HB 16
#define HS (1<<HB)
#define CHAIN 256
typedef struct { uint8_t*hist; long cap, T; long head[HS]; long*prev; } Ctx;
static inline unsigned hsh(const uint8_t*p){ return ((p[0]<<10)^(p[1]<<5)^p[2]^((unsigned)p[0]*2654435761u>>20))&(HS-1); }
Ctx* ctx_new(long cap){ Ctx*c=calloc(1,sizeof(Ctx)); c->cap=cap+4096+8; c->hist=calloc(c->cap,1); c->prev=malloc(sizeof(long)*c->cap);
  for(int i=0;i<HS;i++) c->head[i]=-1; c->T=4096;
  for(long t=0;t+2<4096;t++){ unsigned h=hsh(c->hist+t); c->prev[t]=c->head[h]; c->head[h]=t; }
  return c; }
void ctx_free(Ctx*c){ free(c->hist); free(c->prev); free(c); }
static void ins(Ctx*c,long t){ if(t<2) return; long s=t-2; /* 3바이트 키는 s..s+2 가 모두 있어야 */ unsigned h=hsh(c->hist+s); c->prev[s]=c->head[h]; c->head[h]=s; }
static void put(Ctx*c,uint8_t v){ c->hist[c->T]=v; c->T++; ins(c,c->T); }
int compress(Ctx*c,const uint8_t*src,int n,uint8_t*dst){
  int o=0,i=0;
  while(i<n){
    int fpos=o++; uint8_t flags=0;
    for(int b=0;b<8 && i<n;b++){
      int best=0; long bt=0; int maxl=n-i; if(maxl>273) maxl=273;
      if(maxl>=3){
        unsigned h=hsh(src+i); long t=c->head[h]; int ch=0; long T=c->T;
        while(t>=0 && ch<CHAIN){
          if(T-t>4096){ break; }
          /* 디코더 모의: k번째 읽기는 count t+k. t+k>=T 이면 이번 복사 출력 src[i+(t+k-T)] */
          int k=0;
          while(k<maxl){ long q=t+k; uint8_t v = q<T ? c->hist[q] : src[i+(q-T)]; if(v!=src[i+k]) break; k++; }
          if(k>best){best=k;bt=t; if(k==maxl) break;}
          t=c->prev[t]; ch++;
        }
      }
      if(best>=3){
        flags|=1<<b; int bp=(int)(bt&4095);
        if(best>=18){ dst[o++]=bp&0xff; dst[o++]=((bp>>8)&0x0f)|0xf0; dst[o++]=best-18; }
        else { dst[o++]=bp&0xff; dst[o++]=((bp>>8)&0x0f)|((best-3)<<4); }
        for(int k=0;k<best;k++) put(c,src[i+k]);
        i+=best;
      } else { dst[o++]=src[i]; put(c,src[i]); i++; }
    }
    dst[fpos]=flags;
  }
  return o;
}
