#include "Stub.h"
#define private public
#define protected public
#include "WRDirector.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "WRLines.h"
#undef private
#undef protected
#include <cstdio>
bool gLog=true; bool gLow=false;
const FVector FVector::ZeroVector; const FVector FVector::ForwardVector(1,0,0); const FRotator FRotator::ZeroRotator; const FVector2D FVector2D::ZeroVector; const FLinearColor FLinearColor::White(1,1,1); const FAttachmentTransformRules FAttachmentTransformRules::KeepRelativeTransform{0};
FString FPaths::ProjectContentDir(){return WR_ROOT L"/WhiteoutRoad/Content";}
static std::string N(const std::wstring&w){return std::string(w.begin(),w.end());}
template<> UStaticMesh* LoadObject<UStaticMesh>(void*,const TCHAR*n,void*,int){auto*m=new UStaticMesh; bool p=wcsstr(n,L"vehicle04"),t=wcsstr(n,L"vehicle11");m->B.Min=FVector(-245,-95,0);m->B.Max=FVector(245,95,p?190:t?330:175); struct{const TCHAR*n;FVector a,b;}T[]={{L"Army_MastSnow",{},{}},{L"Army_Mast",{-8,-340,-10},{8,220,6}},{L"Snow_Mound",{-260,-120,0},{260,120,6}},{L"Snow_Roof",{-95,-90,-6},{95,90,10}},{L"Army_HutSnow",{},{}},{L"Army_HutGlass",{},{}},{L"Army_BarrierSnow",{},{}},{L"Army_Hut",{-100,-110,0},{100,110,224}},{L"Army_Barrier",{-6,-362,99},{6,340,111}},{L"Army_Flap",{-10,0,-142},{1,183,4}}}; for(auto&q:T)if(wcsstr(n,q.n)){m->B.Min=q.a;m->B.Max=q.b;break;}return m;}
template<> UAnimSequence* LoadObject<UAnimSequence>(void*,const TCHAR*n,void*,int){return *n?new UAnimSequence:nullptr;}
#include "move_part.inc"
void UWRMoveAnim::Setup(UAnimSequence*a,UAnimSequence*b){Walk=a;Idle=b;}
bool FWRMoveProxy::Evaluate(FPoseContext&){return false;}
bool FWRPoseProxy::Evaluate(FPoseContext&){return false;} void FWRPoseProxy::PreUpdate(UAnimInstance*,float){}
void USkeletalMeshComponent::SetAnimInstanceClass(UClass*c){ if(c==UWRMoveAnim::StaticClass())A=new UWRMoveAnim; }
void UWRAudio::Add(FName n,TArray<float>&b,float pk){ float m=0,r=0; for(float f:b.v){ if(!(fabsf(f)<1e6f)){fprintf(stderr,"BAD SAMPLE\n");break;} m=std::max(m,fabsf(f)); r+=f*f;} printf("#sound %s %.2fs peak %.2f rms/peak %.3f\n",N(n.s).c_str(),b.Num()/22050.f,m,sqrtf(r/b.Num())/m);
 TArray<int16> o; FILE*f=fopen(("sounds/"+N(n.s)+".raw").c_str(),"wb"); for(float x:b.v){int16 s=(int16)(x/m*pk*32000);fwrite(&s,2,1,f);} fclose(f); Sounds.Add(n,nullptr);}
void UWRAudio::SetLoop(int32,FName,float){} void UWRAudio::PlayOnce(FName,float,float){}
AWRDirector::AWRDirector(){} 
#define VOID(sig) void AWRDirector::sig{}
VOID(BeginPlay()) VOID(EndPlay(const EEndPlayReason::Type)) VOID(Tick(float)) VOID(ClearSeqProps())
std::vector<USceneComponent*> All;
template<class T> T* Mk(USceneComponent*P,const FVector&L,const FRotator&R,const char*k){auto*c=new T;c->Up=P;c->L=L;c->R=R;c->kind=k;if(P)P->Kids.push_back(c);All.push_back(c);return c;}
USceneComponent* AWRDirector::AddGroup(USceneComponent*P,const FVector&L,const FRotator&R){return Mk<USceneComponent>(P,L,R,"group");}
UStaticMeshComponent* AWRDirector::AddShape(USceneComponent*P,UStaticMesh*M,const FVector&L,const FRotator&R,const FVector&S,const FLinearColor&C,bool E,bool){auto*c=Mk<UStaticMeshComponent>(P,L,R,"shape");c->S=S;c->Col=C;c->Em=E;c->shape=M==Cylinder.Get()?"cylinder":M==Sphere.Get()?"sphere":M==Cone.Get()?"cone":"box";return c;}
UStaticMeshComponent* AWRDirector::Box(USceneComponent*P,const FVector&L,const FVector&S,const FLinearColor&C,const FRotator&R,bool E){return AddShape(P,Cube,L,R,S/100.0,C,E);}
UPointLightComponent* AWRDirector::AddPointLight(USceneComponent*P,const FVector&L,const FLinearColor&C,float cd,float r,bool sh){auto*c=Mk<UPointLightComponent>(P,L,FRotator(),"point");c->Sh=sh;c->Cd=cd;c->Rad=r;c->Col=C;return c;}
USpotLightComponent* AWRDirector::AddSpotLight(USceneComponent*P,const FVector&L,const FRotator&R,const FLinearColor&C,float cd,float r,float cone,bool sh){auto*c=Mk<USpotLightComponent>(P,L,R,"spot");c->Sh=sh;c->Cd=cd;c->Rad=r;c->Col=C;c->Cone=cone;return c;}
UStaticMeshComponent* AWRDirector::AddPuff(USceneComponent*P,const FVector&L,float w,float h,const FLinearColor&c,float o){if(gLow)return nullptr;auto*x=AddShape(P,Sphere,L,FRotator(),FVector(w/100,h/100,1),c,true);x->shape="puff";x->Op=o;return x;}
UObject* AWRDirector::ArtAsset(const FString&s){ if(gLow)return nullptr; auto*m=new UStaticMesh;m->B.Max=FVector(400,30,80);return m;}
UStaticMeshComponent* AWRDirector::PlaceArtMesh(USceneComponent*P,const FString&s,const FVector&L,const FRotator&R,float h,bool){ if(s.Contains(L"guardrail"))return AddShape(P,Cube,L+FVector(200,0,55),R,FVector(4,.1,.35),FLinearColor(.2f,.2f,.22f)); return AddShape(P,Sphere,L+FVector(0,0,h*.3),R,FVector(h/45,h/60,h/70),FLinearColor(.3f,.3f,.33f));}
void AWRDirector::ApplyArtSurface(UStaticMeshComponent*c,const FString&,float){c->Col=FLinearColor(.75f,.8f,.9f);}
USkeletalMeshComponent* AWRDirector::AddRealPerson(USceneComponent*P,const FString&W,float){ if(!WreckPeople.Has(*W))return nullptr; auto*c=Mk<USkeletalMeshComponent>(P,FVector(),FRotator(),"person");c->who=W.s;return c;}
void AWRDirector::PoseReal(USkeletalMeshComponent*B,const FString&,bool s,bool,float){B->sit=s;}
float AWRDirector::RealHips(const USkeletalMeshComponent*)const{return 94;}
static void Car(AWRDirector*D,USceneComponent*G,FLinearColor c,double h,double b,double x0,double x1){ // body, pillars, roof
 D->Box(G,FVector(0,0,62),FVector(490,190,75),c); D->Box(G,FVector((x0+x1)/2,0,h-5),FVector(x1-x0,170,10),c);
 for(int s=-1;s<=1;s+=2)for(double x:{x0+6,x0+(x1-x0)*.42,x1-6})D->Box(G,FVector(x,s*82,(100+h)/2),FVector(9,7,h-105),c);
 for(int s=-1;s<=1;s+=2)for(int t=-1;t<=1;t+=2)D->AddShape(G,D->Cylinder,FVector(t*145,s*88,34),FRotator(0,0,90),FVector(.68,.68,.25),FLinearColor(.02f,.02f,.02f)); }
USceneComponent* AWRDirector::AddRealVehicle(USceneComponent*P,const FString&Id,const FVector&L,const FRotator&R,bool){ const FWRJ&V=WreckArt[L"vehicles"][Id]; if(!V.IsObj())return nullptr; auto*G=AddGroup(P,L,R); FLinearColor c(V[L"paint"][0].N(),V[L"paint"][1].N(),V[L"paint"][2].N()); const FString&p=V[L"parts"][0].S();
 if(p.Contains(L"SM_Army_Truck")){Box(G,FVector(230,0,170),FVector(320,240,230),c);Box(G,FVector(400,0,130),FVector(60,220,100),c);Box(G,FVector(-155,0,120),FVector(420,242,14),c);Box(G,FVector(-155,0,312),FVector(420,250,8),c*1.5f);for(int s=-1;s<=1;s+=2){Box(G,FVector(-155,s*122,220),FVector(420,6,190),c*1.5f);Box(G,FVector(-362,s*110,220),FVector(6,16,190),c*1.5f);}Box(G,FVector(-364,0,152),FVector(6,242,52),c);for(int s=-1;s<=1;s+=2)for(int x:{-250,-110,255})AddShape(G,Cylinder,FVector(x,s*97,58),FRotator(0,0,90),FVector(1.16,1.16,.3),FLinearColor(.02f,.02f,.02f));}
 else if(p.Contains(L"vehicle11")){Box(G,FVector(0,0,75),FVector(1040,230,60),c*.6f);Box(G,FVector(400,0,130),FVector(220,240,60),c);Box(G,FVector(300,0,220),FVector(8,240,160),c);Box(G,FVector(400,0,312),FVector(210,240,8),c);Box(G,FVector(490,0,205),FVector(26,236,36),FLinearColor(.02f,.02f,.02f));Box(G,FVector(505,0,185),FVector(10,240,50),c);for(int s=-1;s<=1;s+=2){Box(G,FVector(500,s*114,260),FVector(10,10,100),c);Box(G,FVector(400,s*117,190),FVector(200,5,60),c);Box(G,FVector(335,s*117,260),FVector(10,6,100),c);}for(int s=-1;s<=1;s+=2)for(int x:{-380,-250,360})AddShape(G,Cylinder,FVector(x,s*105,50),FRotator(0,0,90),FVector(1,1,.3),FLinearColor(.02f,.02f,.02f));}
 else if(p.Contains(L"vehicle04"))Car(this,G,c,190,0,-60,110); else Car(this,G,c,175,0,-215,120); return G;}
void AWRDirector::AddRealRoadTile(USceneComponent*P,float X,float Y,float){Box(P,FVector(X+770,Y,-2),FVector(1540,820,6),FLinearColor(.16f,.17f,.2f));}
void AWRDirector::AddRealTree(USceneComponent*P,const FVector&L,float,float s){AddShape(P,Cone,L+FVector(0,0,600*s),FRotator(),FVector(4*s,4*s,12*s),FLinearColor(.02f,.04f,.03f));}
void AWRDirector::AddTree(USceneComponent*P,const FVector&L,float s){AddRealTree(P,L,0,s*.67f);}
USceneComponent* AWRDirector::AddVehicle(USceneComponent*P,const FVector&L,float y,const FLinearColor&c,float){auto*G=AddGroup(P,L,FRotator(0,y,0));Car(this,G,c,160,0,-140,90);return G;}
USceneComponent* AWRDirector::AddFigure(USceneComponent*P,const FVector&L,const FLinearColor&c,float){auto*k=Mk<USkeletalMeshComponent>(P,L,FRotator(),"person");k->who=L"low";return k;}
#include "extra.inc"
static void V3(const char*k,FVector v){printf("\"%s\":[%.2f,%.2f,%.2f],",k,v.X,v.Y,v.Z);}
int main(int ac,char**av){ setlocale(LC_ALL,"C.UTF-8"); gLow=ac>3&&!strcmp(av[3],"low"); std::string id=av[1]; std::wstring wid(id.begin(),id.end());
 auto*D=new AWRDirector; auto M=[]{return new UStaticMesh;}; D->Cube=M();D->Sphere=M();D->Cylinder=M();D->Cone=M(); D->Audio=new UWRAudio; D->Root=new USceneComponent; D->bRealWreck=!gLow;
 D->Game=new UWRGame; const FString dir=UWRGame::DefaultDataDir(); if(!FWRJ::Load(dir+FString(L"/opening_")+wid+L".json",OpeningJ))return 2; D->Game->OpeningData=&OpeningJ;
 FWRJ art; FWRJ::Load(dir+L"/art.json",art); std::function<const FWRJ*(const FWRJ&)> f=[&](const FWRJ&j)->const FWRJ*{ if(j.Has(L"vehicles")&&j[L"vehicles"].Has(L"minivan"))return &j; for(auto&v:j.Vals)if(auto*r=f(v))return r; return nullptr;}; D->WreckArt=*f(art);
 FWRJ pp; FWRJ::Load(dir+L"/wreck_people.json",pp); std::function<const FWRJ*(const FWRJ&)> g=[&](const FWRJ&j)->const FWRJ*{ if(j.Has(L"rider1"))return &j; for(auto&v:j.Vals)if(auto*r=g(v))return r; return nullptr;}; D->WreckPeople=*g(pp);
 for(auto*n:{L"static",L"bus",L"click",L"crash",L"door",L"drive",L"engines",L"fire",L"heart",L"hover",L"idle",L"m_arrival",L"m_road",L"m_still",L"m_tense",L"m_warm",L"radio",L"ring",L"shot",L"step1",L"step2",L"tick",L"wind1",L"wind2",L"wind3",L"wolves"})D->Audio->Sounds.Add(n,nullptr);
 auto Q=D->BuildIntro(wid); if(!Q.IsValid()){printf("null\n");return 1;} auto&S=*Q; fprintf(stderr,"length %.1f cues %d subs %d cams %d real %d comps %zu\n",S.Length,S.Cues.Num(),S.Subs.Num(),S.Cams.Num(),(int)D->bRealIntro,All.size());
 for(auto&s:S.Subs)printf("#sub %.1f-%.1f %s\n",s.T0,s.T1,N(s.Line.Text.s).c_str());
 std::map<const void*,std::string> mv; FWRJ mj; FWRJ::Load(dir+FString(L"/moves_")+wid+L".json",mj);
 std::vector<float> ts; { std::string a=av[2]; size_t p=0; auto tm=[&](const std::string&x){return (float)atof(x.c_str());};
  if(a[0]=='n'){int n=atoi(a.c_str()+1);for(int i=0;i<S.Cams.Num();i++){float q=S.Cams[i].T,b=i+1<S.Cams.Num()?S.Cams[i+1].T:S.Length;for(int k=0;k<n;k++)ts.push_back(q+(b-q)*(k+.5f)/n);}} else while(p<a.size()){size_t c=a.find(',',p);if(c==std::string::npos)c=a.size();ts.push_back(tm(a.substr(p,c-p)));p=c+1;} }
 size_t ci=0; for(float T:ts){ S.Tick(T); for(auto&c:S.Cues.v)if(!c.bDone&&T>=c.T){c.bDone=true;if(c.Fn)c.Fn();}
  int cu=0; for(int i=0;i<S.Cams.Num();i++)if(T>=S.Cams[i].T)cu=i; auto&C=S.Cams[cu]; float e=cu+1<S.Cams.Num()?S.Cams[cu+1].T:S.Length,A=(T-C.T)/(e-C.T); float fade=0; for(auto&F:S.Fades.v)if(T>=F.T0)fade=F.A0+(F.A1-F.A0)*FMath::Clamp((T-F.T0)/FMath::Max(.01f,F.T1-F.T0),0.f,1.f); FVector p=C.P0+(C.P1-C.P0)*A,l=C.L0+(C.L1-C.L0)*A;
  printf("{\"t\":%.2f,\"shot\":%d,\"fov\":%.2f,\"roll\":%.2f,\"fade\":%.2f,",T,cu,C.FOV0,C.Roll0+(C.Roll1-C.Roll0)*A,fade);V3("p",p);V3("l",l);printf("\"c\":[");bool first=true;
  for(auto*c:All){ if(c->kind=="group"||!c->Vis)continue; if(c->Bone.s.size())continue; if(auto*mm=dynamic_cast<UStaticMeshComponent*>(c);mm&&mm->Mesh){ auto&b=mm->Mesh->B; if(b.Max.X<=b.Min.X)continue; FVector m=(b.Min+b.Max)*.5,h=(b.Max-b.Min)*.5; printf("%s{",first?"":",");first=false; FVector o=c->W(m); V3("o",o);V3("x",c->W(m+FVector(h.X,0,0))-o);V3("y",c->W(m+FVector(0,h.Y,0))-o);V3("z",c->W(m+FVector(0,0,h.Z))-o);printf("\"col\":[0.05,0.055,0.04],\"em\":0,\"op\":1,\"k\":\"box\"}");continue;} printf("%s{",first?"":",");first=false; FVector o=c->W(FVector()); V3("o",o);
   if(c->kind=="shape"){auto*s=(UStaticMeshComponent*)c;if(s->Mid)s->Col=s->Mid->Col;V3("x",c->W(FVector(50,0,0))-o);V3("y",c->W(FVector(0,50,0))-o);V3("z",c->W(FVector(0,0,50))-o);printf("\"col\":[%.3f,%.3f,%.3f],\"em\":%d,\"op\":%.3f,\"k\":\"%s\"}",s->Col.R,s->Col.G,s->Col.B,(int)s->Em,s->Op,s->shape.c_str());}
   else if(c->kind=="person"){auto*s=(USkeletalMeshComponent*)c; V3("x",c->W(FVector(1,0,0))-o);V3("y",c->W(FVector(0,1,0))-o); std::string col="[0.1,0.1,0.1]"; printf("\"who\":\"%s\",\"sit\":%d,",N(s->who).c_str(),(int)s->sit); if(s->A){auto&st=static_cast<UWRMoveAnim*>(s->A)->GetProxyOnGameThread<FWRMoveProxy>().State; auto nameOf=[&](const FWRMove*M){std::string nm; if(M)for(size_t i=0;i<mj.Keys.v.size();i++)if(fabs(mj.Vals[i][L"length"].N()-M->Length)<1e-4&&fabs(mj.Vals[i][L"tracks"][L"handR"][0][1].N()-M->Tracks[8].V[0].X)<1e-3&&fabs(mj.Vals[i][L"tracks"][L"head"][0][1].N()-M->Tracks[6].V[0].X)<1e-3)nm=N(mj.Keys[i].s); return nm;}; std::string nm=nameOf(st.Move.IsValid()?&*st.Move:nullptr),hn=nameOf(st.Hold.IsValid()?&*st.Hold:nullptr); if(st.Hold.IsValid())printf("\"hv\":\"%s\",\"ht\":%.3f,\"hw\":%.3f,\"hir\":%d,",hn.c_str(),st.HoldTime,st.HoldWeight,(int)st.bHoldMirror); printf("\"mv\":\"%s\",\"mt\":%.3f,\"mw\":%.3f,\"mir\":%d,\"wt\":%.3f,\"ww\":%.3f,",nm.c_str(),st.MoveTime,st.MoveWeight,(int)st.bMirror,st.WalkTime,st.WalkWeight);} printf("\"k\":\"person\"}");}
   else {auto*s=(ULightComponent*)c;V3("d",c->W(FVector(1,0,0))-o);printf("\"sh\":%d,\"cd\":%.2f,\"rad\":%.0f,\"cone\":%.1f,\"col\":[%.2f,%.2f,%.2f],\"k\":\"%s\"}",(int)s->Sh,s->Cd,s->Rad,s->Cone,s->Col.R,s->Col.G,s->Col.B,c->kind.c_str());}
  } printf("]}\n"); } }
