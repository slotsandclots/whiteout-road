#include "over/WRPoseAnim.cpp"
#include "over/WRCabin.cpp"
#include <map>
#include <thread>
int gErrors=0; typedef FVector V3;
struct Mesh{int nv,nf;std::vector<float>p,n,w;std::vector<uint8>c;std::vector<int>b,f;};
struct Per{std::wstring id;std::string file;int seat;FBoneContainer B;std::vector<FTransform>ref;Mesh m;V3 jaw,eye[2];FWRPoseProxy P;std::vector<float>sp,sn;std::vector<FTransform>now;std::vector<V3>prev;V3 vprev[2];FPoseContext Ctx;};
std::map<std::string,Per*> all; 
template<class T>void rd(FILE*f,std::vector<T>&v,size_t n){v.resize(n);if(fread(v.data(),sizeof(T),n,f)!=n)abort();}
Per* load(const std::string&n,bool mesh){auto*p=new Per;p->file=n;std::ifstream s("/tmp/cab/"+n+".skel");int k;s>>k;auto&S=p->B.Sk;for(int i=0;i<k;++i){std::string nm;int pa;double t[7];s>>nm>>pa;for(auto&x:t)s>>x;S.N.push_back(std::wstring(nm.begin(),nm.end()));S.P.push_back(pa);FTransform T(FQuat(t[3],t[4],t[5],t[6]).GetNormalized(),V3(t[0],t[1],t[2]));p->ref.push_back(T);S.L.push_back(pa<0?T:T.GetRelativeTransform(p->ref[pa]));}
 std::ifstream q("/tmp/cab/"+n+".pts");for(V3*v:{&p->jaw,&p->eye[0],&p->eye[1]})q>>v->X>>v->Y>>v->Z;
 if(mesh){FILE*f=fopen(("/tmp/cab/"+n+".mesh").c_str(),"rb");int h[2];if(fread(h,4,2,f)!=2)abort();auto&m=p->m;m.nv=h[0];m.nf=h[1];rd(f,m.p,h[0]*3);rd(f,m.n,h[0]*3);rd(f,m.c,h[0]*3);rd(f,m.b,h[0]*4);rd(f,m.w,h[0]*4);rd(f,m.f,h[1]*3);fclose(f);}
 p->Ctx.Pose.B=&p->B;return p;}
// ---- renderer
const int SS=2;int W=640*SS,H=360*SS;std::vector<float>Z;std::vector<uint8>Img;
struct Cam{V3 o,x,y,z;double f;};Cam C;
void look(V3 o,V3 at,double fov){C.o=o;C.x=(at-o).GetSafeNormal();C.y=(V3(0,0,1)^C.x).GetSafeNormal();C.z=C.x^C.y;C.f=W/2/tan(fov*PI/360);}
V3 scr(V3 p){V3 d=p-C.o;double x=d|C.x;return V3(W/2+C.f*(d|C.y)/x,H/2-C.f*(d|C.z)/x,x);}
V3 shade(V3 p,V3 n,V3 c){V3 v=(C.o-p).GetSafeNormal();if((n|v)<0)n=-n;V3 L1=(V3(60,0,150)-p),L2=V3(.8,-.5,.35);double d1=L1.Size();double a=.30+.16*n.Z+.75*std::max(0.,(n|L1)/d1)*std::min(1.6,9000/(d1*d1))+.42*std::max(0.,n|L2.GetSafeNormal())+.12*pow(1-std::max(0.,n|v),3);return c*a;}
void tri(const V3*s,const V3*c,int y0,int y1){for(int i=0;i<3;++i)if(s[i].Z<4)return;double A=(s[1].X-s[0].X)*(s[2].Y-s[0].Y)-(s[1].Y-s[0].Y)*(s[2].X-s[0].X);if(fabs(A)<1e-9)return;int a=std::max(y0,(int)std::min({s[0].Y,s[1].Y,s[2].Y})),b=std::min(y1-1,(int)std::max({s[0].Y,s[1].Y,s[2].Y})+1),l=std::max(0,(int)std::min({s[0].X,s[1].X,s[2].X})),r=std::min(W-1,(int)std::max({s[0].X,s[1].X,s[2].X})+1);
 for(int y=a;y<=b;++y)for(int x=l;x<=r;++x){double u=((s[1].X-x)*(s[2].Y-y)-(s[1].Y-y)*(s[2].X-x))/A,v=((s[2].X-x)*(s[0].Y-y)-(s[2].Y-y)*(s[0].X-x))/A,w=1-u-v;if(u<-1e-6||v<-1e-6||w<-1e-6)continue;double iz=u/s[0].Z+v/s[1].Z+w/s[2].Z;float z=(float)iz;float&q=Z[y*W+x];if(z<=q)continue;q=z;V3 k=(c[0]*(u/s[0].Z)+c[1]*(v/s[1].Z)+c[2]*(w/s[2].Z))/iz;uint8*o=&Img[(y*W+x)*3];for(int j=0;j<3;++j)o[j]=(uint8)std::min(255.,std::max(0.,k[j]));}}
struct T3{V3 s[3],c[3];};std::vector<T3>Q;
void put(V3 a,V3 b,V3 c,V3 na,V3 nb,V3 nc,V3 ca,V3 cb,V3 cc){T3 t;V3 p[3]={a,b,c},n[3]={na,nb,nc},k[3]={ca,cb,cc};for(int i=0;i<3;++i){t.s[i]=scr(p[i]);t.c[i]=shade(p[i],n[i],k[i]);}Q.push_back(t);}
FTransform Ride;
void box(V3 a,V3 b,V3 c){V3 q[8];for(int i=0;i<8;++i){V3 v(i&1?b.X:a.X,i&2?b.Y:a.Y,i&4?b.Z:a.Z);q[i]=Ride.R.RotateVector(v)+Ride.T;}static int F[6][4]={{0,2,6,4},{1,3,7,5},{0,1,5,4},{2,3,7,6},{0,1,3,2},{4,5,7,6}};static V3 N[6]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1}};
 for(int f=0;f<6;++f){const int G=6;V3 A=q[F[f][0]],B=q[F[f][1]],D=q[F[f][3]];for(int i=0;i<G;++i)for(int j=0;j<G;++j){auto P=[&](int u,int v){return A+(B-A)*(u/(double)G)+(D-A)*(v/(double)G);};put(P(i,j),P(i+1,j),P(i+1,j+1),N[f],N[f],N[f],c,c,c);put(P(i,j),P(i+1,j+1),P(i,j+1),N[f],N[f],N[f],c,c,c);}}}
void cap(V3 a,V3 b,double r0,double r1,V3 c){V3 d=(b-a).GetSafeNormal(),u=(d^V3(.3,.5,.8)).GetSafeNormal(),v=d^u;const int M=10,K=4;auto P=[&](int i,int k,V3&n){double t=i*2*PI/M;V3 e=u*cos(t)+v*sin(t);double h=k*(PI/2)/K;if(k<=K){n=e*sin(h)-d*cos(h);return a+n*r0;}h=(k-K-1)*(PI/2)/K;n=e*cos(h)+d*sin(h);return b+n*r1;};
 for(int k=0;k<2*K+1;++k)for(int i=0;i<M;++i){V3 n[4],p[4]={P(i,k,n[0]),P(i+1,k,n[1]),P(i+1,k+1,n[2]),P(i,k+1,n[3])};put(p[0],p[1],p[2],n[0],n[1],n[2],c,c,c);put(p[0],p[2],p[3],n[0],n[2],n[3],c,c,c);}}
void flush(){std::vector<std::thread>T;for(int t=0;t<4;++t)T.emplace_back([t]{for(auto&q:Q)tri(q.s,q.c,H*t/4,H*(t+1)/4);});for(auto&t:T)t.join();Q.clear();}
void begin(){Z.assign(W*H,0);Img.resize(W*H*3);for(int y=0;y<H;++y)for(int x=0;x<W;++x){double k=y/(double)H;uint8*o=&Img[(y*W+x)*3];o[0]=60+30*k;o[1]=72+34*k;o[2]=92+38*k;}}
// ---- the car
std::vector<V3>Seats;
void car(){V3 g(74,72,70),d(46,46,48);for(auto&s:Seats){double w=fabs(s.Y)<20?17:24;box(s+V3(-24,-w,-26),s+V3(34,w,-11),g);box(s+V3(-37,-w,-12),s+V3(-21,w,46),g);box(s+V3(-35,-11,50),s+V3(-25,11,68),g);}
 box(V3(62,-72,70),V3(98,72,98),d);box(V3(-140,-80,30),V3(98,-73,98),d);box(V3(-140,73,30),V3(98,80,98),d);
 for(int s=-1;s<=1;s+=2){box(V3(-32,s*70-3,98),V3(-24,s*70+3,152),d);}
 box(V3(-150,-76,30),V3(-140,76,100),d);}
FQuat hnd(const FTransform&n,const FTransform&r){return n.R*r.R.Inverse();}
int main(int c,char**v){
 // prev <script> <outdir> <fps> <t0> <t1> <render 0/1> [seed clock] ; the script: lines "seat id file", "cam name", "say t len who text", "shot t cam", "tense t0 t1", "dial life look hands idle road"
 std::ifstream s(v[1]);std::string out=v[2],k;double fps=atof(v[3]),t0=atof(v[4]),t1=atof(v[5]);bool draw=atoi(v[6]);double C0=c>7?atof(v[7]):50;
 std::vector<Per*>P;struct Say{double t,l;std::wstring who,tx;};std::vector<Say>S;struct Sh{double t;std::string c;};std::vector<Sh>Sc;double ten[2]={1e9,1e9},stop=1e9;FWRCabinDial D;FWRCabin Cab;
 FWRJ J;{std::ifstream f("/home/claude/whiteout-road/data/cabin.json");}
 std::string l;while(std::getline(s,l)){std::istringstream i(l);if(!(i>>k)||k[0]=='#')continue;
  if(k=="car"){double x,y,z;while(i>>x>>y>>z)Seats.push_back(V3(x,y,z));}
  if(k=="seat"){int n;std::string id,f;i>>n>>id>>f;Per*p=load(f,draw);p->id=std::wstring(id.begin(),id.end());p->seat=n;P.push_back(p);double e,t,fi,w,la;int b;i>>e>>t>>fi>>w>>la>>b;int hb=0;i>>hb;FWRSeatNature N;N.Habit=(EWRHabit)hb;N.Energy=e;N.TalkHands=t;N.Fidget=fi;N.Window=w;N.Lap=la;N.bBroad=b;Cab.SetNature(p->id,N);}
  if(k=="say"){Say a;std::string w,t;i>>a.t>>a.l>>w;std::getline(i,t);a.who=std::wstring(w.begin(),w.end());a.tx=std::wstring(t.begin(),t.end());S.push_back(a);}
  if(k=="shot"){Sh a;i>>a.t>>a.c;Sc.push_back(a);} if(k=="tense")i>>ten[0]>>ten[1]; if(k=="stop")i>>stop; if(k=="dial")i>>D.Life>>D.Look>>D.Hands>>D.Idle>>D.Road;}
 float ride=1;const double dt=1/fps;int fr=0;std::map<std::wstring,double>maxElb,maxHand,maxHead,maxTw,maxVelJump;
 for(auto*p:P){p->P.bSit=true;p->P.bDrive=p->seat==0;p->P.Phase=(GetTypeHash(p->id)%97)*.31f;}
 std::map<Per*,FTransform>At; FWRSpoken Sd;int cur=-1;
 for(double t=0;t<t1;t+=dt,++fr){float Clk=C0+t;
  for(size_t i=0;i<S.size();++i)if(t>=S[i].t&&(int)i>cur){cur=i;Sd.Who=S[i].who;++Sd.Line;Sd.Age=0;Sd.Length=S[i].l;Sd.bHot=S[i].tx.find(L'!')!=std::wstring::npos;Sd.bAsks=S[i].tx.back()==L'?';}
  Sd.Age+=dt;if(Sd.Who.Len()&&Sd.Age>Sd.Length)Sd.Who.Reset();
  FWRSpoken A=Sd;if(A.Who.Len())A.Loud=.7f*FMath::Max(0.f,FMath::Sin(A.Age*12.5f))*(.6f+.4f*FMath::Sin(A.Age*2.9f+1));if(A.Who==FString(L"radio")){A.bVoiceSeen=true;A.Voice=Seats[0]+V3(62,-Seats[0].Y,22);}
  bool mov=t<stop;ride=FMath::FInterpConstantTo(ride,mov?1:0,dt,.8f);auto R=FWRCabin::RideAt(Clk);float K=ride*D.Road;
  Ride=FTransform(FQuat(V3(0,1,0),-R.Pitch*K*PI/180)*FQuat(V3(1,0,0),-R.Roll*K*PI/180),V3(0,0,R.Up*K));
  TArray<FWRSeated>Pe;for(auto*p:P){double hip=p->ref[p->B.Sk.FindBoneIndex(L"pelvis")].T.Z;V3 sp=Seats[p->seat]-V3(0,0,hip);FWRSeated q;q.Who=p->id;q.Eyes=sp+V3(5,0,hip*EYES);q.bDrives=p->seat==0&&mov;q.Window=fabs(q.Eyes.Y)<20?0:q.Eyes.Y<0?-1:1;Pe.Add(q);At[p]=FTransform(FQuat(),sp);p->P.bDrive=q.bDrives;}
  for(auto&q:Pe)for(auto&o:Pe)if(o.Who.s!=q.Who.s&&fabs(o.Eyes.X-q.Eyes.X)<45){double d=o.Eyes.Y-q.Eyes.Y;if(fabs(d)<60)q.bBeside[d<0?0:1]=true;if(d*q.Eyes.Y>0)q.Window=0;}
  Cab.Tick(dt,Clk,Pe,A,mov,t>=ten[0]&&t<ten[1],D);
  bool shot=t>=t0-1e-6;
  for(auto*p:P){auto*a=Cab.Act(p->id);p->P.Act=*a;p->P.PreUpdate(nullptr,dt);p->P.Evaluate(p->Ctx);auto&Lo=p->Ctx.Pose.L;p->now.resize(Lo.size());for(size_t i=0;i<Lo.size();++i){int q=p->B.Sk.P[i];p->now[i]=q<0?Lo[i]:Lo[i]*p->now[q];}
   auto B=[&](const wchar_t*n){return p->now[p->B.Sk.FindBoneIndex(n)];};
   for(int h=0;h<2;++h){V3 u=B(h?L"upperarm_r":L"upperarm_l").T,e=B(h?L"lowerarm_r":L"lowerarm_l").T,w=B(h?L"hand_r":L"hand_l").T;double an=180-acos(((u-e).GetSafeNormal())|((w-e).GetSafeNormal()))*57.3;auto&m=maxElb[p->id];
     if(an>m){m=an;}V3 vv=(w-p->vprev[h])/dt;if(fr>1){auto&q=maxHand[p->id];q=std::max(q,vv.Size());}p->vprev[h]=w;
     // the wrist against the forearm
     int hi=p->B.Sk.FindBoneIndex(h?L"hand_r":L"hand_l"),li=p->B.Sk.FindBoneIndex(h?L"lowerarm_r":L"lowerarm_l");FQuat dq=(hnd(p->now[hi],p->ref[hi])*hnd(p->now[li],p->ref[li]).Inverse()).GetNormalized();double tw=2*acos(std::min(1.,fabs(dq.W)))*57.3;auto&x=maxTw[p->id];if(tw>x){x=tw;if(tw>75){FVector ax=(w-e).GetSafeNormal();FQuat sw,tt;dq.ToSwingTwist(ax,sw,tt);printf("WRIST %.2f %ls %d all %.0f swing %.0f twist %.0f w %.2f\n",t,p->id.c_str(),h,tw,2*acos(std::min(1.,fabs(sw.W)))*57.3,2*acos(std::min(1.,fabs(tt.W)))*57.3,a->HandWeight[h]);}}}
   if(p->prev.size()){double mv=0;int bi=0;for(size_t i=0;i<p->now.size();++i){double q=(p->now[i].T-p->prev[i]).Size();if(q>mv){mv=q;bi=i;}}if(mv>150*dt){printf("JUMP %6.3f %ls %ls %.1f cm\n",t,p->id.c_str(),p->B.Sk.N[bi].c_str(),mv);}}
   p->prev.clear();for(auto&x:p->now)p->prev.push_back(x.T);
   if(fr==0){V3 h=p->now[p->B.Sk.FindBoneIndex(L"head")].T;int hi=p->B.Sk.FindBoneIndex(L"head");V3 ey=p->now[hi].R.RotateVector(p->ref[hi].R.Inverse().RotateVector((p->eye[0]+p->eye[1])*.5-p->ref[hi].T))+h;double hip=p->ref[p->B.Sk.FindBoneIndex(L"pelvis")].T.Z;printf("%ls hip %.1f eyes at %.1f %.1f %.1f = hip x %.3f\n",p->id.c_str(),hip,ey.X,ey.Y,ey.Z,ey.Z/hip);}
  }
  if(getenv("ACT")){for(auto*p:P){auto*a=Cab.Act(p->id);auto hy=[&](const wchar_t*n){int i=p->B.Sk.FindBoneIndex(n);return At[p].T.Y-p->now[i].T.X;};printf("M %.3f %ls %.1f %.1f %.1f %.1f\n",t,p->id.c_str(),a->HeadYaw-a->Chest,a->HeadYaw+a->EyeYaw,hy(L"middle_01_l"),hy(L"middle_01_r"));printf("%.2f %ls yaw %.0f eye %.0f pit %.0f chest %.0f hands %.2f %.2f fold %.2f blink %.2f\n",t,p->id.c_str(),a->HeadYaw,a->EyeYaw,a->HeadPitch,a->Chest,a->HandWeight[0],a->HandWeight[1],a->Folded,a->Blink);}}
  static int EV=getenv("EVERY")?atoi(getenv("EVERY")):1;if(!draw||!shot||fr%EV)continue;
  std::string cam="wide";for(auto&x:Sc)if(t>=x.t)cam=x.c;
  // cameras: wide, or "in:<id>" as GetFocusView, "side:<id>"
  begin();Per*f=nullptr;std::string who=cam.substr(cam.find(':')+1);for(auto*p:P)if(std::string(p->id.begin(),p->id.end())==who)f=p;
  if(cam=="wide")look(V3(165,0,158),V3(-30,0,112),62);
  else if(f){double hip=f->ref[f->B.Sk.FindBoneIndex(L"pelvis")].T.Z;V3 In=At[f].T+V3(5,0,hip*EYES-7);bool front=f->seat<2;V3 O=front?V3(In.X+66,fabs(In.Y)<20?34:-In.Y*.35,In.Z-1):V3(In.X+72,fabs(In.Y)<20?6:-In.Y*.1,In.Z+3);double fov=front?73:71;if(cam[0]=='s'){O=In+V3(58,In.Y<0?46:-46,-4);fov=52;}if(cam[0]=='c'){O=In+V3(50,In.Y<0?10:-10,-8);fov=60;}look(O,In+V3(0,0,cam[0]=='i'?-14:-14),fov);}
  car();
  for(auto*p:P){auto*a=Cab.Act(p->id);auto&m=p->m;int nb=p->now.size();std::vector<FTransform>M(nb+3);auto rel=[&](const FTransform&n,const FTransform&r){FQuat q=n.R*r.R.Inverse();return FTransform(q,n.T-q.RotateVector(r.T));};for(int i=0;i<nb;++i)M[i]=rel(p->now[i],p->ref[i]);int hd=p->B.Sk.FindBoneIndex(L"head");
   auto piv=[&](V3 o,FQuat q){return FTransform(q,o-q.RotateVector(o));};double open=A.Who==FString(p->id)?A.Loud:0;M[nb]=piv(p->jaw,FQuat(V3(1,0,0),-open*11*PI/180))*M[hd];for(int e=0;e<2;++e)M[nb+1+e]=piv(p->eye[e],FQuat(V3(0,0,1),FMath::Clamp(a->EyeYaw,-22.f,22.f)*PI/180)*FQuat(V3(1,0,0),FMath::Clamp(a->EyePitch,-12.f,12.f)*PI/180))*M[hd];
   FTransform w2=At[p]*Ride;std::vector<V3>vp(m.nv),vn(m.nv);std::vector<std::thread>T;auto toCar=[&](V3 q){return w2.R.RotateVector(V3(q.Y,-q.X,q.Z))+w2.T;};
   for(int th=0;th<4;++th)T.emplace_back([&,th]{for(int i=m.nv/4*th;i<(th==3?m.nv:m.nv/4*(th+1));++i){V3 o(m.p[i*3],m.p[i*3+1],m.p[i*3+2]),n(m.n[i*3],m.n[i*3+1],m.n[i*3+2]),op,on;for(int j=0;j<4;++j){double w=m.w[i*4+j];if(w<=0)continue;auto&X=M[m.b[i*4+j]];op+=(X.R.RotateVector(o)+X.T)*w;on+=X.R.RotateVector(n)*w;}vp[i]=toCar(op);vn[i]=w2.R.RotateVector(V3(on.Y,-on.X,on.Z)).GetSafeNormal();}});for(auto&x:T)x.join();
   std::vector<V3>sc(m.nv),cl(m.nv);T.clear();for(int th=0;th<4;++th)T.emplace_back([&,th]{for(int i=m.nv/4*th;i<(th==3?m.nv:m.nv/4*(th+1));++i){sc[i]=scr(vp[i]);cl[i]=shade(vp[i],vn[i],V3(m.c[i*3],m.c[i*3+1],m.c[i*3+2]));}});for(auto&x:T)x.join();
   T.clear();for(int th=0;th<4;++th)T.emplace_back([&,th]{for(int i=0;i<m.nf;++i){int*q=&m.f[i*3];V3 s[3]={sc[q[0]],sc[q[1]],sc[q[2]]},k[3]={cl[q[0]],cl[q[1]],cl[q[2]]};tri(s,k,H*th/4,H*(th+1)/4);}});for(auto&x:T)x.join();
   auto BP=[&](std::wstring n){int i=p->B.Sk.FindBoneIndex(n.c_str());return i<0?V3():toCar(p->now[i].T);};V3 sk(176,136,114);
   for(auto sd:{std::wstring(L"_l"),std::wstring(L"_r")}){V3 h=BP(L"hand"+sd);for(auto fn:{L"index",L"middle",L"ring",L"pinky",L"thumb"}){std::wstring F(fn);V3 a1=BP(F+L"_01"+sd),b1=BP(F+L"_02"+sd),c1=BP(F+L"_03"+sd);double r=F==L"thumb"?1.15:.95;cap(h,a1,F==L"thumb"?1.5:1.7,1.2,sk);cap(a1,b1,1.1*r,r,sk);cap(b1,c1,r,.9*r,sk);cap(c1,c1+(c1-b1)*.8,.9*r,.75*r,sk);}}
   if(p->P.bDrive){V3 hub;{static bool got=false;static V3 cc;if(!got){got=true;auto G=[&](const wchar_t*n){return p->now[p->B.Sk.FindBoneIndex(n)].T;};V3 m=(G(L"hand_l")+G(L"hand_r"))*.5+V3(0,.92,-.39)*7.5;cc=V3(m.Y,-m.X,m.Z)+At[p].T;}hub=Ride.R.RotateVector(cc)+Ride.T;}
    double wa=a->Wheel*PI/180;V3 u(0,1,0),q(-.39,0,-.92);auto rp=[&](double g){return hub+(u*cos(g+wa)+q*sin(g+wa))*18;};for(int i=0;i<24;++i)cap(rp(i*2*PI/24),rp((i+1)*2*PI/24),1.4,1.4,V3(30,30,32));for(double g:{0.,PI*1.0,PI*.5})cap(hub,rp(g),1.6,1.1,V3(44,44,46));cap(hub-V3(.92,0,-.39),hub+V3(2,0,-1),4,5,V3(52,52,54));}
  }
  flush();char nm[300];snprintf(nm,300,"%s/%05d.ppm",out.c_str(),(int)round((t-t0)*fps));FILE*fo=fopen(nm,"wb");fprintf(fo,"P6 %d %d 255\n",W/SS,H/SS);std::vector<uint8>o(W/SS*H/SS*3);for(int y=0;y<H/SS;++y)for(int x=0;x<W/SS;++x)for(int j=0;j<3;++j){int a=0;for(int q=0;q<SS*SS;++q)a+=Img[((y*SS+q/SS)*W+x*SS+q%SS)*3+j];o[(y*(W/SS)+x)*3+j]=a/(SS*SS);}fwrite(o.data(),1,o.size(),fo);fclose(fo);}
 for(auto*p:P)printf("%ls: elbow at most %.0f deg, hand at most %.0f cm/s, wrist at most %.0f deg\n",p->id.c_str(),maxElb[p->id],maxHand[p->id],maxTw[p->id]);
}
