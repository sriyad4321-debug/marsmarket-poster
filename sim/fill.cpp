// pours balls into a stepped building until it is full
#include <cstdio>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std; struct B{float x,y,px,py,h;};
const float CX=540; float T[5]={500,760,1020,1220,1300},HW[4]={160,210,270,360};
float half_(float y){ if(y<T[0])return 130; for(int i=0;i<4;i++) if(y<T[i+1]) return HW[i]; return HW[3]; }
int main(int c,char**v){ float secs=atof(v[1]),r=7.2,total=atof(v[2]); const int FPS=30,SUB=8; float dt=1.f/(FPS*SUB); mt19937 g(5); uniform_real_distribution<float>U(0,1); vector<B>b; FILE*o=fopen("fpos.bin","wb"); float acc=0; float rate=atof(v[3]); bool full=false; 
 for(int f=0;f<(int)(total*FPS);f++){ for(int s=0;s<SUB;s++){ float t=(f+s/(float)SUB)/FPS; if(t<secs){acc+=rate*dt; while(acc>1){acc-=1; float x=CX+(U(g)-.5f)*150; float y=330-U(g)*40; b.push_back({x,y,x-(U(g)-.5f)*60*dt,y-700*dt,t/secs});}}
  for(auto&q:b){float vx=(q.x-q.px)*.9985f,vy=(q.y-q.py)*.9985f; float m=1500*dt,sp=hypot(vx,vy); if(sp>m){vx*=m/sp;vy*=m/sp;} q.px=q.x;q.py=q.y;q.x+=vx;q.y+=vy+1900*dt*dt;}
  for(int it=0;it<6;it++){ float cs=2*r*1.02f; int W=(int)(1080/cs)+2,H=(int)(1500/cs)+2; static vector<int>hd,nx; hd.assign(W*H,-1);nx.assign(b.size(),-1); auto cl=[&](float z,int m){int k=(int)(z/cs);return k<0?0:k>=m?m-1:k;};
   for(size_t i=0;i<b.size();i++){int k=cl(b[i].y,H)*W+cl(b[i].x,W);nx[i]=hd[k];hd[k]=i;}
   for(size_t i=0;i<b.size();i++){int cx=cl(b[i].x,W),cy=cl(b[i].y,H);for(int yy=max(0,cy-1);yy<=min(H-1,cy+1);yy++)for(int xx=max(0,cx-1);xx<=min(W-1,cx+1);xx++)for(int j=hd[yy*W+xx];j>=0;j=nx[j])if((size_t)j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-6){float d=sqrt(d2),k=.5f*(2*r-d)/d*.95f;b[i].x-=dx*k;b[i].y-=dy*k;b[j].x+=dx*k;b[j].y+=dy*k;}}}
   for(auto&q:b){ if(q.y>T[4]-r){q.y=T[4]-r; q.px+=(q.x-q.px)*.05f;} if(q.y<T[0]-60) {float h=90;float d=q.x-CX; if(fabs(d)>h)q.x=CX+copysign(h,d);continue;}
     float d=q.x-CX,a=fabs(d),h=half_(q.y)-r; if(q.y<T[0]) h=min(h,125.f); if(a>h){q.x=CX+copysign(h,d);a=h;}
     for(int k=0;k<4;k++){ float up=k?HW[k-1]:130; if(q.y>=T[k]&&q.y<T[k]+r&&a>up-r){ float down=T[k]+r-q.y,in=a-(up-r); if(down<in) q.y=T[k]+r; else q.x=CX+copysign(up-r,d);} } }
  } }
  int n=b.size(); fwrite(&n,4,1,o); for(auto&q:b){float w[3]={q.x,q.y,q.h};fwrite(w,4,3,o);} }
 int in=0; float top=1e9; for(auto&q:b){if(q.y>T[0])in++; top=min(top,q.y);} printf("made %zu inside %d top %.0f\n",b.size(),in,top); }
