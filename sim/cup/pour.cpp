// pours balls into any shape: field.bin holds the signed distance to the wall (float32, 540x960, full pixels, positive inside)
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <random>
using namespace std; struct B{float x,y,px,py,a,h;}; static float SD[960*540];
float sd(float x,float y){x=x/2-.5f;y=y/2-.5f;x=fmin(fmax(x,0.f),538.f);y=fmin(fmax(y,0.f),958.f);int i=x,j=y;float u=x-i,w=y-j;return (SD[j*540+i]*(1-u)+SD[j*540+i+1]*u)*(1-w)+(SD[(j+1)*540+i]*(1-u)+SD[(j+1)*540+i+1]*u)*w;}
int main(int c,char**v){ // field out r N rate total sweep nspout x y x y ...
 FILE*f0=fopen(v[1],"rb"); if(fread(SD,4,960*540,f0)<10) return 1; FILE*o=fopen(v[2],"wb"); float r=atof(v[3]); int NM=atoi(v[4]); float rate=atof(v[5]),total=atof(v[6]),sw=atof(v[7]); int ns=atoi(v[8]); const int FPS=30,SUB=8; float dt=1.f/(FPS*SUB); mt19937 g(4); uniform_real_distribution<float>U(0,1); vector<B>b; float acc=0;
 for(int f=0;f<(int)(total*FPS);f++){ for(int s=0;s<SUB;s++){ float t=(f+s/(float)SUB)/FPS; acc+=rate*dt; while(acc>1){acc-=1; if((int)b.size()<NM){int k=b.size()%ns,l=(b.size()/ns)%3; float x=atof(v[9+2*k])+(sw>0?(l-1)*2.25f*r:0)+(U(g)-.5f),y=atof(v[10+2*k]); float vx=sw*sin(t*2.3f)+(sw>0?(l-1)*50:0); b.push_back({x,y,x-vx*dt,y-560*dt,U(g)*6.28f,b.size()/(float)NM});}}
  for(auto&q:b){float vx=(q.x-q.px)*.9985f,vy=(q.y-q.py)*.9985f,m=1250*dt,sp=hypot(vx,vy); if(sp>m){vx*=m/sp;vy*=m/sp;} if(vy<-150*dt)vy=-150*dt; q.a+=vx/r*.7f; q.px=q.x;q.py=q.y;q.x+=vx;q.y+=vy+1700*dt*dt;}
  for(int it=0;it<6;it++){ float cs=2*r*1.02f; int W=1080/cs+2,H=1920/cs+2; static vector<int>hd,nn; hd.assign(W*H,-1);nn.assign(b.size(),-1); auto cl=[&](float z,int m){int k=(int)(z/cs);return k<0?0:k>=m?m-1:k;};
   for(size_t i=0;i<b.size();i++){int k=cl(b[i].y,H)*W+cl(b[i].x,W);nn[i]=hd[k];hd[k]=i;}
   for(size_t i=0;i<b.size();i++){int cx=cl(b[i].x,W),cy=cl(b[i].y,H);for(int yy=max(0,cy-1);yy<=min(H-1,cy+1);yy++)for(int xx=max(0,cx-1);xx<=min(W-1,cx+1);xx++)for(int j=hd[yy*W+xx];j>=0;j=nn[j])if((size_t)j>i){float dx=b[j].x-b[i].x,dy=b[j].y-b[i].y,d2=dx*dx+dy*dy;if(d2<4*r*r&&d2>1e-6){float d=sqrt(d2),k=.5f*(2*r-d)/d*.95f;b[i].x-=dx*k;b[i].y-=dy*k;b[j].x+=dx*k;b[j].y+=dy*k;}}}
   for(auto&q:b){float d=sd(q.x,q.y); if(d<r){float gx=sd(q.x+3,q.y)-sd(q.x-3,q.y),gy=sd(q.x,q.y+3)-sd(q.x,q.y-3),l=hypot(gx,gy)+1e-5f,e=min(r-d,r); q.x+=gx/l*e;q.y+=gy/l*e; q.px+=(q.x-q.px)*.35f;q.py+=(q.y-q.py)*.35f;}}
  } }
  int n=b.size(); fwrite(&n,4,1,o); for(auto&q:b){float w[4]={q.x,q.y,q.a,q.h};fwrite(w,4,4,o);} }
 float top=1e9; for(auto&q:b) top=fmin(top,q.y); printf("balls %zu top %.0f\n",b.size(),top); }
