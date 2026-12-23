// reads prims, renders PPM. lines: C px py pz tx ty tz fov roll | P kind o x y z col em | L kind o d cd rad cone col sh | W w h out
#include <cstdio>
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstring>
#include <thread>
struct V{double x,y,z;V operator+(V o)const{return{x+o.x,y+o.y,z+o.z};}V operator-(V o)const{return{x-o.x,y-o.y,z-o.z};}V operator*(double k)const{return{x*k,y*k,z*k};}};
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}V cross(V a,V b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}V nrm(V a){double l=sqrt(dot(a,a));return a*(1/(l>1e-12?l:1));}
struct P{int k;V o,ix,iy,iz;V col;int em;double r;};struct L{int k;V o,d;double cd,rad,cone;V col;int sh;};
struct F{V o;double w,h;V col;double op,s;};std::vector<F> fs;std::vector<P> ps;std::vector<L> ls;
// unit shapes: box [-1,1]^3, sphere r1, cylinder r1 z+-1, cone
bool hit(const P&p,V ro,V rd,double tmax,double&t,V&n){V oc=p.o-ro;double b=dot(oc,rd),c=dot(oc,oc)-p.r*p.r;if(c>0&&(b<0||b*b<c))return false;V q=ro-p.o;V a{dot(q,p.ix),dot(q,p.iy),dot(q,p.iz)},d{dot(rd,p.ix),dot(rd,p.iy),dot(rd,p.iz)};V ln{0,0,0};double tt=-1;const double e=1e-3;
 if(p.k==0){double t0=-1e18,t1=1e18;int ax=0;double sg=1;double A[3]={a.x,a.y,a.z},D[3]={d.x,d.y,d.z};for(int i=0;i<3;i++){if(fabs(D[i])<1e-14){if(fabs(A[i])>1)return false;continue;}double u=(-1-A[i])/D[i],v=(1-A[i])/D[i];double s=-1;if(u>v){std::swap(u,v);s=1;}if(u>t0){t0=u;ax=i;sg=s;}t1=std::min(t1,v);}if(t0>t1||t0<e||t0>tmax)return false;tt=t0;double N[3]={0,0,0};N[ax]=sg;ln={N[0],N[1],N[2]};}
 else if(p.k==1){double A=dot(d,d),B=dot(a,d),C=dot(a,a)-1,Q=B*B-A*C;if(Q<0)return false;tt=(-B-sqrt(Q))/A;if(tt<e||tt>tmax)return false;ln=a+d*tt;}
 else{double A=d.x*d.x+d.y*d.y,B=a.x*d.x+a.y*d.y,C=a.x*a.x+a.y*a.y-1;double best=1e18;double Q=B*B-A*C;if(A>1e-14&&Q>=0){double u=(-B-sqrt(Q))/A;double z=a.z+d.z*u;if(u>e&&fabs(z)<=1){best=u;ln={a.x+d.x*u,a.y+d.y*u,0};}}if(fabs(d.z)>1e-14)for(double s:{-1.,1.}){double u=(s-a.z)/d.z;double x=a.x+d.x*u,y=a.y+d.y*u;if(u>e&&u<best&&x*x+y*y<=1){best=u;ln={0,0,s};}}if(best>tmax)return false;tt=best;}
 t=tt;n=p.ix*ln.x+p.iy*ln.y+p.iz*ln.z;n=nrm(n);if(dot(n,rd)>0)n=n*-1;return true;}
int main(int c,char**v){char k;V cp,cl;double fov=50,roll=0;int W=640,H=268;char out[200]="o.ppm";double expo=1;V amb{.035,.05,.085};double fogd=9000;
 while(scanf(" %c",&k)==1){if(k=='C')scanf("%lf%lf%lf%lf%lf%lf%lf%lf",&cp.x,&cp.y,&cp.z,&cl.x,&cl.y,&cl.z,&fov,&roll);else if(k=='P'){P p;V x,y,z;scanf("%d%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%d",&p.k,&p.o.x,&p.o.y,&p.o.z,&x.x,&x.y,&x.z,&y.x,&y.y,&y.z,&z.x,&z.y,&z.z,&p.col.x,&p.col.y,&p.col.z,&p.em);auto iv=[](V a){return a*(1/std::max(1e-9,dot(a,a)));};p.ix=iv(x);p.iy=iv(y);p.iz=iv(z);p.r=sqrt(dot(x,x)+dot(y,y)+dot(z,z));ps.push_back(p);}
  else if(k=='F'){F q;scanf("%lf%lf%lf%lf%lf%lf%lf%lf%lf",&q.o.x,&q.o.y,&q.o.z,&q.w,&q.h,&q.col.x,&q.col.y,&q.col.z,&q.op);q.s=q.o.x*.7+q.o.y*1.3;fs.push_back(q);}else if(k=='L'){L l;scanf("%d%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%lf%d",&l.k,&l.o.x,&l.o.y,&l.o.z,&l.d.x,&l.d.y,&l.d.z,&l.cd,&l.rad,&l.cone,&l.col.x,&l.col.y,&l.col.z,&l.sh);l.d=nrm(l.d);if(l.cd>0)ls.push_back(l);}else if(k=='W')scanf("%d%d%lf%199s",&W,&H,&expo,out);}
 V f=nrm(cl-cp),r=nrm(cross({0,0,1},f)),u=cross(f,r);double a=roll*M_PI/180;V r2=r*cos(a)-u*sin(a),u2=u*cos(a)+r*sin(a);r=r2;u=u2;double foc=W/2/tan(fov*M_PI/360);std::vector<unsigned char> im(W*H*3);V moon=nrm({-cos(-38*M_PI/180)*cos(55*M_PI/180),-cos(38*M_PI/180)*sin(55*M_PI/180),sin(38*M_PI/180)});
 std::sort(fs.begin(),fs.end(),[&](const F&a,const F&b){return dot(a.o-cp,a.o-cp)>dot(b.o-cp,b.o-cp);});auto row=[&](int y0){for(int y=y0;y<H;y+=4)for(int x=0;x<W;x++){V d=nrm(f*foc+r*(x+.5-W/2)+u*(H/2-y-.5));double tb=60000;V n;const P*hp=0;for(auto&p:ps){double t;V m;if(hit(p,cp,d,tb,t,m)){tb=t;n=m;hp=&p;}}V col{.012,.018,.035};
   if(hp){V q=cp+d*tb;if(hp->em)col=hp->col;else{V l=amb*(.6+.4*n.z);double md=dot(n,moon);if(md>0){bool s=false;for(auto&p:ps){double t;V m;if(!p.em&&hit(p,q+n*.3,moon,1e5,t,m)){s=true;break;}}if(!s)l=l+V{.05,.065,.1}*md;}
     for(auto&L:ls){V w=L.o-q;double d2=dot(w,w),dd=sqrt(d2);if(dd>L.rad)continue;V wn=w*(1/dd);double c=dot(wn,n);if(c<=0)continue;double e=L.cd*1e4/std::max(d2,400.)*pow(1-pow(dd/L.rad,4),2)*c*.12;if(L.k){double ca=-dot(wn,L.d),co=cos(L.cone*M_PI/180),ci=cos(L.cone*.55*M_PI/180);double g=(ca-co)/(ci-co);if(g<=0)continue;g=std::min(1.,g);e*=g*g;}if(e<1e-4)continue;if(L.sh){bool s=false;for(auto&p:ps){double t;V m;if(!p.em&&hit(p,q+n*.3,wn,dd-.5,t,m)){s=true;break;}}if(s)continue;}l=l+L.col*e;}
     col={hp->col.x*l.x,hp->col.y*l.y,hp->col.z*l.z};}
    double fg=1-exp(-tb/fogd);col=col*(1-fg)+V{.02,.03,.05}*fg;}
   for(auto&q:fs){V to=nrm(cp-q.o);double dn=dot(d,to);if(dn>-1e-3)continue;double t=dot(q.o-cp,to)/dn;if(t<1||t>tb)continue;V h=cp+d*t-q.o;V sd=nrm(cross({0,0,1},to)),ov=cross(to,sd);double a=dot(h,sd)*2/q.w,b=dot(h,ov)*2/q.h,e=1-1.06*(a*a+b*b);if(e<=0)continue;double nz=.5+.25*sin(a*5+q.s)*sin(b*6+q.s*1.7)+.15*sin(a*13+q.s*2.1)*sin(b*11+q.s);double A=q.op*std::min(1.,e*e*(.35+1.3*nz));col=col*(1-A)+q.col*A;}
   double cc[3]={col.x,col.y,col.z};for(int i=0;i<3;i++){double z=cc[i]*3.2*expo;z=z/(1+z);im[(y*W+x)*3+i]=255*pow(std::min(1.,std::max(0.,z)),1/2.2);}}};
 std::vector<std::thread> th;for(int i=0;i<4;i++)th.emplace_back(row,i);for(auto&t:th)t.join();FILE*o=fopen(out,"wb");fprintf(o,"P6 %d %d 255\n",W,H);fwrite(im.data(),1,im.size(),o);fclose(o);}
