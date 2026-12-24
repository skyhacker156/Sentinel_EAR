/* ANTIHYDRA-005-B: exact census of one window of consecutive integers.
   For every y in [lo, hi]: depth(y) = number of valid preceding steps of T(a) = floor(3a/2)
   (backward map U(y) = (2y + y mod 3)/3, defined while y mod 3 != 2), and ruin(y) = whether the walk
   started at reserve B (+2 on even, -1 on odd) goes below 0 within L steps of y's forward orbit.
   Prints: all-depth histogram, ruin-depth histogram. Exact integer arithmetic (unsigned __int128). */
#include <stdio.h>
#include <stdlib.h>
typedef unsigned __int128 u128;
static int depth(unsigned long long y){ int d=0; while (y%3!=2){ if (y<=1) return 255; y=(2*y+y%3)/3; d++; if(d>=254) return 254; } return d; }
static int ruin(unsigned long long y0,int B,int L){ u128 x=y0; int r=B; for(int i=0;i<L;i++){ if(x&1){ if(--r<0) return 1; } else r+=2; x=x+(x>>1); } return 0; }
int main(int c,char**v){
  unsigned long long lo=strtoull(v[1],0,10), hi=strtoull(v[2],0,10); int B=atoi(v[3]), L=atoi(v[4]);
  static unsigned long long all[256], bad[256];
  for(unsigned long long y=lo;y<=hi;y++){ int d=depth(y); all[d]++; if(ruin(y,B,L)) bad[d]++; }
  printf("ALL"); for(int d=0;d<256;d++) if(all[d]) printf(" %d:%llu",d,all[d]); printf("\n");
  printf("RUIN"); for(int d=0;d<256;d++) if(bad[d]) printf(" %d:%llu",d,bad[d]); printf("\n");
  return 0; }
