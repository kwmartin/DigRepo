// First integer study of the adaptive update of k (2026-12-27; plan ~/.claude/plans/ldi-adaptive-update.md): LDI_RSNTR5's datapath with integers, the update
// with idealized arithmetic. Followed by models/ldi_resonator/ldi_adapt1_model.py, which has the hardware's widths and timing. Results: adaptive_k.txt here.
// Build and run:  gcc -O2 -o /tmp/adaptive_k adaptive_k.c -lm ; /tmp/adaptive_k 1 99 24 16 5 1 .5 0 2 1 .00098 1 4
// Arguments: mode (0: x_s*x_e and x_s^2; 1: sign(x_s)*x_e and |x_s|; 2: as 0, mun rounded to a power of two), fraction bits of x_s and x_e (99 = all; mode 0, 2),
//   fraction bits of k, of P, table (6: one entry replaced per period; 5: all at once), windows of 16 periods before a new k is used beyond the first,
//   tone amplitude, noise rms, divider steps per update (0 = exact division), largest step of k, Pmin, start value of P, average over 16*this many periods.
// Each line: 30 pairs of start and tone frequency; settled = k within 1 % for good; error = mean of k over the last quarter.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef int64_t L; 
static L sx(L v,int n){v&=((L)1<<n)-1;return v>>(n-1)?v-((L)1<<n):v;}
static L T[16];
static L prod(L x){L t=0;for(int i=0;i<6;i++){int d=(x>>(4*i))&15;int sh=16-4*i;L e= (i==5&&d>7)? T[d]-T[8]*2:T[d];t+=sh>=0?e>>sh:e<<-sh;}return t;}
static double q(double v,int b){return b>60?v:floor(ldexp(v,b))/ldexp(1,b);}
static double gs(){double u=(rand()+1.)/(RAND_MAX+2.),v=rand()/(double)RAND_MAX;return sqrt(-2*log(u))*cos(2*M_PI*v);}
int main(int c,char**v){ // mode bits bk bp gen lat A noise
 int mode=atoi(v[1]),b=atoi(v[2]),bk=atoi(v[3]),bp=atoi(v[4]),gen=atoi(v[5]),lat=atoi(v[6]);double A=atof(v[7]),nz=atof(v[8]);int R=atoi(v[9]);double cl=atof(v[10]),PM=atof(v[11]),P0=atof(v[12]);int AS=atoi(v[13]);
 double fs[]={.008,.0156,.03,.045,.06,.075};
 for(int m=10;m<=12;m++){double mu=ldexp(1,-m);int ok=0,slow=0;double we=0,wr=0;
 for(int i=0;i<6;i++)for(int j=0;j<6;j++)if(i!=j){srand(1);
  double f1=fs[j],k=2*sin(M_PI*fs[i]),kt=2*sin(M_PI*f1),P=P0,pn=mu/P0,acc=0,sq=0;L a=0,o=0,K=llround(ldexp(k,20)),Kq[4];for(int z=0;z<4;z++)Kq[z]=K;for(int z=0;z<16;z++)T[z]=z*K;
  int N=nz>0?60000:16000,last=0;double s1=0,s2=0;int n1=0;
  for(int t=0;t<N;t++){L x=llround(8388608*(A*cos(2*M_PI*f1*t)+(nz>0?nz*gs():0)));
   int p=t&15; if(gen==6){T[p]=p*Kq[lat];} else if(!p)for(int z=0;z<16;z++)T[z]=z*Kq[lat];
   L W=sx(prod(sx(~a,24))+(o<<4)+10,28),w=W>>4,pr=prod(w),NN=sx(pr+(a<<5)+10,28),E=sx((x<<4)+NN,28),V=sx(pr+(a<<4)-(E>>4)+10,28);
   a=V>>4;o=w;double xs=sx(W>>3,24)/8388608.,xe=(E>>4)/8388608.;
   double qs=q(xs+ldexp(.5,-b),b),qe=q(xe+ldexp(.5,-b),b);
   if(mode==1){acc+=(xs>=0?1:-1)*xe;sq+=fabs(xs);} else {acc+=qs*qe;sq+=qs*qs;}
   if(p==15){ P=q(P+(sq/16-P)/AS,bp); if(P>1.9)P=1.9;   // average over 16 periods, a=1/64 per period
     if(!R)pn=mu/(P+PM);for(int r=0;r<R;r++)pn=q(pn+mu-pn*(P+PM),bp+8);
     double g=pn; if(mode==2)g=ldexp(1,(int)floor(log2(pn)+.5));
     {double d=g*acc;if(d>cl)d=cl;if(d<-cl)d=-cl;k=q(k-d,bk);} if(k<.03)k=.03; if(k>.4999)k=.4999; acc=sq=0; for(int z=3;z;z--)Kq[z]=Kq[z-1]; Kq[0]=llround(ldexp(k,20)); }
   double kk=Kq[0]/1048576.; if(fabs(kk/kt-1)>.01)last=t+1; if(t>=N*3/4){s1+=kk/kt-1;s2+=(kk/kt-1)*(kk/kt-1);n1++;}}
  if(last<N-100){ok++;if(last>slow)slow=last;} double e=fabs(s1/n1),r=sqrt(s2/n1);if(e>we)we=e;if(r>wr)wr=r;}
 printf("R %d cl %.4f PM %.5f mode %d bits %d k %d P %d gen %d lat %d A %.2f nz %.2f mu 2^-%d: %d/30 slowest %d worst mean err %.5f%% rms %.5f%%\n",R,cl,PM,mode,b,bk,bp,gen,lat,A,nz,m,ok,slow,100*we,100*wr);}}
