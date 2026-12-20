// one stadium bowl: floor half width F, top half width P, height HT, balls poured at a fixed rate up to NMAX
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
using namespace std; struct B{float x,y,px,py,a,h;};
int main(int c,char**v){ float F=atof(v[1]),P=atof(v[2]),HT=340,r=11.6,rate=atof(v[3]),total=atof(v[4]); int NM=atoi(v[5]); const int FPS=30,SUB=8; float dt=1.f/(FPS*SUB); mt19937 g(9); uniform_real_distribution<float>U(0,1); vector<B>b; FILE*o=fopen(v[6],"wb"); float acc=0,L=hypot(P-F,HT),nx=HT/L,ny=(P-F)/L; // y: 0 rim, HT floor
 for(int f=0;f<(int)(total*FPS);f++){ for(int s=0;s<SUB;s++){ acc+=rate*dt; while(acc>1){acc-=1; if((int)b.size()<NM){int sl=b.size()%4; float x=(sl-1.5f)*26+(U(g)-.5f)*2,y=-116; b.push_back({x,y,x-((sl-1.5f)*70+(U(g)-.5f)*60+P*1.75f*sin((f+s/(float)SUB)/FPS*2.6f))*dt,y-560*dt,U(g)*6.28f,b.size()/(float)NM});}}
  for(auto&q:b){float vx=(q.x-q.px)*.9985f,vy=(q.y-q.py)*.9985f,m=1300*dt,sp=hypot(vx,vy); if(sp>m){vx*=m/sp;vy*=m/sp;} if(vy<-170*dt)vy=-170*dt; q.a+=vx/r*.7f; q.px=q.x;q.py=q.y;q.x+=vx;q.y+=vy+1700*dt*dt;}
  for(int it=0;it<6;it++){ float cs=2*r*1.02f; int W=50,H=26; static vector<int>hd,nn; hd.assign(W*H,-1);nn.assign(b.size(),-1); auto cl=[&](float z,int m){int k=(int)(z/cs);return k<0?0:k>=m?m-1:k;};
   for(size_t i=0;i<b.size();i++){int k=cl(b[i].y+160,H)*W+cl(b[i].x+560,W);nn[i]=hd[k];hd[k]=i;}
   for(size_t i=0;i<b.size();i++){int cx=cl(b[i].x+560,W),cy=cl(b[i].y+160,H);for(int yy=max(0,cy-1);yy<=min(H-1,cy+1);yy++)for(int xx=max(0,cx-1);xx<=min(W-1,cx+1);xx++)for(int j=hd[yy*W+xx];j>=0;j=nn[j])if((size_t)j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-6){float d=sqrt(d2),k=.5f*(2*r-d)/d*.95f;b[i].x-=dx*k;b[i].y-=dy*k;b[j].x+=dx*k;b[j].y+=dy*k;}}}
   for(auto&q:b){ if(q.y>HT-r){q.y=HT-r;q.px+=(q.x-q.px)*.06f;} float S=q.x<0?-1:1,a=fabs(q.x); float d=(a-F)*nx+(q.y-HT)*ny; if(q.y>-30&&d>-r){float e=d+r; a-=e*nx; q.y-=e*ny; q.x=S*a; q.px+=(q.x-q.px)*.4f; q.py+=(q.y-q.py)*.4f;} }
  } }
  int n=b.size(); fwrite(&n,4,1,o); for(auto&q:b){float w[4]={q.x,q.y,q.a,q.h};fwrite(w,4,4,o);} }
 float top=1e9; int up=0; for(auto&q:b){if(q.y<0)up++; top=fmin(top,q.y);} printf("balls %zu over rim %d top %.0f\n",b.size(),up,top); }
