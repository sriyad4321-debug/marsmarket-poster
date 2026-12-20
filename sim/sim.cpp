// every wall hit splits a ball in two until the ring bursts
#include <cstdio>
#include <cmath>
#include <vector>
#include <random>
#include <algorithm>
using namespace std;
struct B{float x,y,px,py,r,hue;int gold;float cool;};
int main(){
 const int FPS=30,SUB=10,F=(int)(24.2*FPS); const float R=470,CX=540,CY=930,dt=1.f/(FPS*SUB); mt19937 g(7); uniform_real_distribution<float> U(0,1);
 vector<B> b; auto add=[&](float x,float y,float vx,float vy,float h,int go){b.push_back({x,y,x-vx*dt,y-vy*dt,34,h,go,0});};
 add(CX-60,CY-120,620,-260,.12f,1);
 FILE*o=fopen("pos.bin","wb"),*e=fopen("ev.txt","w"); const int MAX=2200; float burst=19.0; float rt=34;
 for(int f=0;f<F;f++){ for(int s=0;s<SUB;s++){ float t=(f+s/(float)SUB)/FPS; bool br=t>=burst;
  int cap= t<15.5? (int)min((double)MAX,max(1.0,floor(pow(2.0,t*0.85+0.6)))) : MAX;
  float fill= t<15.5?0.60f:min(.86f,.60f+(t-15.5f)*.10f); 
  float want=min(34.f,(float)(R*sqrt(fill/b.size()))); if(!br) rt+=(want-rt)*min(1.f,dt*6);
  size_t n0=b.size(); float G= br?1900.f:0.f;
  for(size_t i=0;i<n0;i++){ B&q=b[i]; q.r= q.gold? max(rt*1.25f,14.f):rt; q.cool-=dt; float vx=(q.x-q.px)/dt,vy=(q.y-q.py)/dt; float sp=hypot(vx,vy)+1e-3; 
   if(!br){float tg=680; float k=1+(tg/sp-1)*min(1.f,dt*(b.size()<400?4.f:1.2f)); vx*=k;vy*=k;} else {vy+=G*dt;}
   float m=br?2600:900; sp=hypot(vx,vy); if(sp>m){vx*=m/sp;vy*=m/sp;}
   if(br&&q.gold){vx=vy=0; float k=min(1.f,dt*2.2f); vx=(CX-60-q.x)*2.2f; vy=(CY-120-q.y)*2.2f;}
   q.px=q.x;q.py=q.y;q.x+=vx*dt;q.y+=vy*dt;}
  if(!br) for(size_t i=0;i<n0;i++){ B q=b[i]; float dx=q.x-CX,dy=q.y-CY,d=hypot(dx,dy); if(d>R-q.r){ float nx=dx/d,ny=dy/d; float vx=(q.x-q.px),vy=(q.y-q.py),vn=vx*nx+vy*ny; q.x=CX+nx*(R-q.r);q.y=CY+ny*(R-q.r); if(vn>0){vx-=2*vn*nx;vy-=2*vn*ny;} 
     if(b.size()<1500){float a=(U(g)-.5f)*.5f; float c=cos(a),s2=sin(a),t1=vx*c-vy*s2; vy=vx*s2+vy*c; vx=t1;}
     q.px=q.x-vx;q.py=q.y-vy;
     if((int)b.size()<cap&&q.cool<=0){ q.cool=.25; B n=q; n.gold=0; float a=.9f; float c=cos(a),s2=sin(a); n.px=n.x-(vx*c-vy*s2); n.py=n.y-(vx*s2+vy*c); n.hue=fmod(b.size()*0.0009f*1.0f+.5f+U(g)*.04f,1.f); n.cool=.25; n.r=rt; b.push_back(n); fprintf(e,"split %.4f %zu\n",t,b.size()); }
     else if(b.size()<40) fprintf(e,"hit %.4f %zu\n",t,b.size());
     b[i]=q; } }
  // collisions
  for(int it=0;it<(b.size()>600?3:1);it++){ float cs=max(2*rt*1.3f,30.f); int W=(int)(1400/cs)+3,H=(int)(2600/cs)+3; static vector<int> head,nx; head.assign(W*H,-1); nx.assign(b.size(),-1);
   auto cell=[&](const B&q){int a=min(W-1,max(0,(int)((q.x+160)/cs))),c=min(H-1,max(0,(int)((q.y+200)/cs)));return c*W+a;};
   for(size_t i=0;i<b.size();i++){int c=cell(b[i]);nx[i]=head[c];head[c]=i;}
   for(size_t i=0;i<b.size();i++){int c=cell(b[i]),cy=c/W,cx=c%W; for(int yy=max(0,cy-1);yy<=min(H-1,cy+1);yy++)for(int xx=max(0,cx-1);xx<=min(W-1,cx+1);xx++)for(int j=head[yy*W+xx];j>=0;j=nx[j]) if((size_t)j>i){ B&p=b[i],&q=b[j]; if(br&&(p.gold||q.gold))continue; float dx=q.x-p.x,dy=q.y-p.y,d2=dx*dx+dy*dy,rr=p.r+q.r; if(d2<rr*rr&&d2>1e-6){float d=sqrt(d2),k=.5f*(rr-d)/d; float ax=dx*k,ay=dy*k; p.x-=ax;p.y-=ay;q.x+=ax;q.y+=ay;}}}
  }
  if(!br&&t>=burst-dt){ for(auto&q:b){float dx=q.x-CX,dy=q.y-CY,d=hypot(dx,dy)+1; float v=500+d*2.6f+U(g)*500; q.px=q.x-dx/d*v*dt; q.py=q.y-(dy/d*v-350)*dt;} fprintf(e,"burst %.4f %zu\n",t,b.size()); }
 }
  int n=b.size(); fwrite(&n,4,1,o); for(auto&q:b){float w[5]={q.x,q.y,q.r,q.hue,(float)q.gold};fwrite(w,4,5,o);} }
 printf("balls %zu r %.1f\n",b.size(),rt);
}
