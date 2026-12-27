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
#include <set>
bool gLog=true; bool gLow=false;
const FVector FVector::ZeroVector; const FVector FVector::OneVector(1,1,1); const FRotator FRotator::ZeroRotator; const FVector2D FVector2D::ZeroVector; const FLinearColor FLinearColor::White(1,1,1); const FAttachmentTransformRules FAttachmentTransformRules::KeepRelativeTransform{0}; const FAttachmentTransformRules FAttachmentTransformRules::KeepWorldTransform{1};
FString FPaths::ProjectContentDir(){return L"/home/claude/whiteout-road/WhiteoutRoad/Content";}
static std::string N(const std::wstring&w){return std::string(w.begin(),w.end());}
template<> UStaticMesh* LoadObject<UStaticMesh>(void*,const TCHAR*n,void*,int){if(wcsstr(n,L"/Own/"))return nullptr; auto*m=new UStaticMesh; bool p=wcsstr(n,L"vehicle04"),t=wcsstr(n,L"vehicle11");m->B.Min=FVector(-245,-95,0);m->B.Max=FVector(245,95,p?190:t?330:175);return m;}
template<> UAnimSequence* LoadObject<UAnimSequence>(void*,const TCHAR*n,void*,int){return *n?new UAnimSequence:nullptr;}
#include "move_part.inc"
void UWRMoveAnim::Setup(UAnimSequence*a,UAnimSequence*b){Walk=a;Idle=b;}
bool FWRMoveProxy::Evaluate(FPoseContext&){return false;}
bool FWRPoseProxy::Evaluate(FPoseContext&){return false;} void FWRPoseProxy::PreUpdate(UAnimInstance*,float){}
void USkeletalMeshComponent::SetAnimInstanceClass(UClass*c){ if(c==UWRMoveAnim::StaticClass())A=new UWRMoveAnim; }
void UWRAudio::Add(FName n,TArray<float>&b,float pk){ float m=0,r=0; for(float f:b.v){ if(!(fabsf(f)<1e6f)){fprintf(stderr,"BAD SAMPLE\n");break;} m=std::max(m,fabsf(f)); r+=f*f;} printf("#sound %s %.2fs peak %.2f rms/peak %.3f\n",N(n.s).c_str(),b.Num()/22050.f,m,sqrtf(r/b.Num())/m);
 TArray<int16> o; FILE*f=fopen(("/tmp/stub/"+N(n.s)+".raw").c_str(),"wb"); for(float x:b.v){int16 s=(int16)(x/m*pk*32000);fwrite(&s,2,1,f);} fclose(f); Sounds.Add(n,nullptr);}
void UWRAudio::SetLoop(int32,FName,float){} void UWRAudio::PlayOnce(FName Sound, float Volume, float Side){}
AWRDirector::AWRDirector(){} 
#define VOID(sig) void AWRDirector::sig{}
VOID(TurnWheels(USceneComponent*,const FTransform&,const FTransform&,float,float))
VOID(BeginPlay()) VOID(EndPlay(const EEndPlayReason::Type)) VOID(Tick(float)) 
std::vector<USceneComponent*> All;
template<class T> T* Mk(USceneComponent*P,const FVector&L,const FRotator&R,const char*k){auto*c=new T;c->Up=P;c->L=L;c->R=R;c->kind=k;if(P)P->Kids.push_back(c);All.push_back(c);return c;}
USceneComponent* AWRDirector::AddGroup(USceneComponent*P,const FVector&L,const FRotator&R){return Mk<USceneComponent>(P,L,R,"group");}
UStaticMeshComponent* AWRDirector::AddShape(USceneComponent*P,UStaticMesh*M,const FVector&L,const FRotator&R,const FVector&S,const FLinearColor&C,bool E,bool){auto*c=Mk<UStaticMeshComponent>(P,L,R,"shape");c->S=S;if(M==Plane.Get())c->S.Z=.01;c->Col=C;c->Em=E;c->shape=M==Cylinder.Get()?"cylinder":M==Sphere.Get()?"sphere":M==Cone.Get()?"cone":"box";return c;}
UStaticMeshComponent* AWRDirector::Box(USceneComponent*P,const FVector&L,const FVector&S,const FLinearColor&C,const FRotator&R,bool E){return AddShape(P,Cube,L,R,S/100.0,C,E);}
UPointLightComponent* AWRDirector::AddPointLight(USceneComponent*P,const FVector&L,const FLinearColor&C,float cd,float r,bool sh){auto*c=Mk<UPointLightComponent>(P,L,FRotator(),"point");c->Sh=sh;c->Cd=cd;c->Rad=r;c->Col=C;return c;}
USpotLightComponent* AWRDirector::AddSpotLight(USceneComponent*P,const FVector&L,const FRotator&R,const FLinearColor&C,float cd,float r,float cone,bool sh){auto*c=Mk<USpotLightComponent>(P,L,R,"spot");c->Sh=sh;c->Cd=cd;c->Rad=r;c->Col=C;c->Cone=cone;return c;}
static TArray<FString> EnvList(const char*n){TArray<FString>o;if(const char*e=getenv(n)){std::string p=e,x;for(char c:p+","){if(c==','){if(x.size())o.Add(FString(std::wstring(x.begin(),x.end())));x.clear();}else x+=c;}}return o;}
TArray<FString> UWRGame::OnIce()const{return EnvList("ICE");}
const FWRJ& AWRDirector::ReadSleeper(){if(SleeperData.IsNull())FWRJ::Load(UWRGame::DefaultDataDir()+L"/sleeper.json",SleeperData);return SleeperData;}
USceneComponent* AWRDirector::SleeperPart(USceneComponent*P,const FString&n,const FVector&w){FLinearColor c(.2f,.23f,.28f); auto*G=AddGroup(P,w); if(n==L"Body")AddShape(G,Sphere,FVector(0,0,30000),FRotator(),FVector(300,520,800),c); else if(n==L"Head")AddShape(G,Sphere,FVector(0,0,77000),FRotator(),FVector(200,230,250),c); else if(n==L"Arm")AddShape(G,Sphere,FVector(),FRotator(),FVector(700,90,60),c); else if(n.Contains(L"Finger"))AddShape(G,Sphere,FVector(0,w.Y>0?-9000:9000,0),FRotator(),FVector(40,200,30),FLinearColor(.12f,.14f,.18f)); else if(n==L"Glow")AddShape(G,Sphere,FVector(),FRotator(),FVector(60,60,60),FLinearColor(.7f,.9f,1.f)*2.f,true); return G;}
TArray<USceneComponent*> AWRDirector::AddCrowd(const FVector&On,int32 Many,float Near,float Far,float Wide,float){TArray<USceneComponent*>O;FRandomStream D(1911);for(int g=0;g<5;g++){auto*G=AddGroup(Root,On);for(int i=0;i<Many/5;i++){double X=Near+(Far-Near)*pow(D.FRand(),1.3),Y=(D.FRand()-.5)*Wide*(.35+X/Far);AddShape(G,Sphere,FVector(X,Y,85),FRotator(),FVector(.45,.55,1.75),FLinearColor(.04f,.04f,.05f));}O.Add(G);}return O;}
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
 if(p.Contains(L"vehicle11")){Box(G,FVector(0,0,75),FVector(1040,230,60),c*.6f);Box(G,FVector(400,0,130),FVector(220,240,60),c);Box(G,FVector(300,0,220),FVector(8,240,160),c);Box(G,FVector(400,0,312),FVector(210,240,8),c);Box(G,FVector(490,0,205),FVector(26,236,36),FLinearColor(.02f,.02f,.02f));Box(G,FVector(505,0,185),FVector(10,240,50),c);for(int s=-1;s<=1;s+=2){Box(G,FVector(500,s*114,260),FVector(10,10,100),c);Box(G,FVector(400,s*117,190),FVector(200,5,60),c);Box(G,FVector(335,s*117,260),FVector(10,6,100),c);}for(int s=-1;s<=1;s+=2)for(int x:{-380,-250,360})AddShape(G,Cylinder,FVector(x,s*105,50),FRotator(0,0,90),FVector(1,1,.3),FLinearColor(.02f,.02f,.02f));}
 else if(p.Contains(L"vehicle04"))Car(this,G,c,190,0,-60,110); else Car(this,G,c,175,0,-215,120); return G;}
void AWRDirector::AddRealRoadTile(USceneComponent*P,float X,float Y,float){Box(P,FVector(X+770,Y,-2),FVector(1540,820,6),FLinearColor(.16f,.17f,.2f));}
void AWRDirector::AddRealTree(USceneComponent*P,const FVector&L,float,float s){AddShape(P,Cone,L+FVector(0,0,600*s),FRotator(),FVector(4*s,4*s,12*s),FLinearColor(.02f,.04f,.03f));}
void AWRDirector::AddTree(USceneComponent*P,const FVector&L,float s){AddRealTree(P,L,0,s*.67f);}
USceneComponent* AWRDirector::AddVehicle(USceneComponent*P,const FVector&L,float y,const FLinearColor&c,float){auto*G=AddGroup(P,L,FRotator(0,y,0));Car(this,G,c,160,0,-140,90);return G;}
USceneComponent* AWRDirector::AddFigure(USceneComponent*P,const FVector&L,const FLinearColor&c,float){auto*k=Mk<USkeletalMeshComponent>(P,L,FRotator(),"person");k->who=L"low";return k;}
FString UWRGame::DefaultDataDir(){return L"/home/claude/whiteout-road/data";}
void AWRDirector::AddBlinker(USceneComponent* P,const FVector& L,const FLinearColor& C,float cd,float,float){AddShape(P,Sphere,L,FRotator::ZeroRotator,FVector(0.16f),C,true,false);AddPointLight(P,L,C,cd,1400.f,false);}
USceneComponent* AWRDirector::AddSeqVehicle(bool r,const TCHAR*Id,const FVector&L,float y,const FLinearColor&c,float cd){auto*G=r?AddRealVehicle(Root,Id,L,FRotator(0,y,0)):AddVehicle(Root,L,y,c,cd); if(!r){if(cd>0)for(int s=-1;s<=1;s+=2)AddSpotLight(G,FVector(236,s*62,70),FRotator(-3,s*2,0),FLinearColor(1,.93f,.8f),cd,6500,30,s<0);} else if(cd>0)AddRealLamps(G,Id,cd,.6f,0);G->name=L"veh";return G;}
void AWRDirector::AddRealLamps(USceneComponent*V,const FString&Id,float H,float T,float Cb){auto&v=WreckArt[L"vehicles"][Id];FVector l(v[L"lamp"][0].N(),v[L"lamp"][1].N(),v[L"lamp"][2].N()); if(H>0)for(int s=-1;s<=1;s+=2){AddSpotLight(V,FVector(l.X+10,s*l.Y,l.Z),FRotator(-4,s*2,0),FLinearColor(1,.93f,.8f),H,6500,32,s<0);AddShape(V,Sphere,FVector(l.X+8,s*l.Y,l.Z),FRotator(),FVector(.22),FLinearColor(3,2.8f,2.4f),true);} if(T>0)AddPointLight(V,FVector(v[L"tail"].N()-45,0,l.Z+10),FLinearColor(1,.05f,.03f),T,700); if(Cb>0){auto&f=v[L"seats"][0];AddPointLight(V,FVector(f[0].N()+25,0,f[2].N()+62),FLinearColor(1,.74f,.48f),Cb,380);}}
bool AWRDirector::DressFigure(USceneComponent*,const FString&){return true;}
void AWRDirector::ClearSeqProps(){EndMoment();}
void AWRDirector::Flash(const FVector&,const FLinearColor&,float){}
struct Boom{};
FVector USkeletalMeshComponent::GetBoneLocation(const TCHAR*n)const{ FVector q(-23,8,92); if(wcsstr(n,L"_l"))q.X=23; bool arm=wcsstr(n,L"lowerarm"); if(arm)q.Z+=24; if(A){auto&st=static_cast<UWRMoveAnim*>(A)->GetProxyOnGameThread<FWRMoveProxy>().State; if(st.Move.IsValid()&&st.MoveWeight>.02f){bool l=wcsstr(n,L"_l"); if(st.bMirror)l=!l; FVector h=st.Move->At(arm?(l?FWRMove::ElbowL:FWRMove::ElbowR):(l?FWRMove::HandL:FWRMove::HandR),st.MoveTime); if(st.bMirror)h.X=-h.X; q=q+(h-q)*st.MoveWeight;}} return W(FVector(q.Y,-q.X,q.Z)); }
std::vector<FWRPersonStatus> Pst; std::vector<std::wstring> gAll={L"walt",L"mara",L"dale",L"irene",L"toby",L"vivian"},gParty; bool gCar=true;
TArray<FString> UWRGame::GetPresentCompanions()const{TArray<FString>o;for(auto&s:gParty)o.Add(FString(s));return o;} TArray<FString> UWRGame::GetAllCompanionIds()const{TArray<FString>o;for(auto&s:gAll)o.Add(FString(s));return o;}
// WORN=mara:tired,walt:hurt : how somebody is. hurt, critical, sick or tired; two of them with a +
const FWRPerson* UWRGame::DebugPerson(const FString&Id)const{static std::map<std::wstring,FWRPerson> K;FWRPerson&p=K[Id.s];p=FWRPerson();p.Id=Id;std::string e=getenv("WORN")?getenv("WORN"):"",n(Id.s.begin(),Id.s.end());auto i=(","+e).find(","+n+":");if(i!=std::string::npos){std::string v=e.substr(i+n.size()+1);v=v.substr(0,v.find(','));auto h=[&](const char*w){return v.find(w)!=std::string::npos;};p.bTired=h("tired");p.Health=h("critical")?2:h("hurt")||h("sick")?1:0;if(h("sick"))p.Kind=TEXT("sick");}return &p;}
TArray<FWRPersonStatus> UWRGame::GetPeopleStatus()const{TArray<FWRPersonStatus>o;for(auto&p:Pst)o.Add(p);return o;}
TArray<FString> UWRGame::Aboard()const{return Party;}
#include "scene.inc"

