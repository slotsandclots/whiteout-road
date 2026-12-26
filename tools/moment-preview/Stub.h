#pragma once
#include <string>
#include <vector>
#include <map>
#include <memory>
#include <functional>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <fstream>
#include <mutex>
#include <type_traits>
typedef int32_t int32; typedef int64_t int64; typedef uint32_t uint32; typedef uint8_t uint8; typedef int16_t int16; typedef uint16_t uint16; typedef uint64_t uint64; typedef wchar_t TCHAR;
#define TEXT(x) L##x
#define PI (3.1415926535897932f)
#define INDEX_NONE (-1)
#define UE_ARRAY_COUNT(a) (int32)(sizeof(a)/sizeof(a[0]))
#define UCLASS(...)
#define USTRUCT(...)
#define UENUM(...)
#define UPROPERTY(...)
#define UFUNCTION(...)
#define UMETA(...)
#define GENERATED_BODY()
#define WHITEOUTROAD_API
#define DECLARE_LOG_CATEGORY_EXTERN(a,b,c)
#define DEFINE_LOG_CATEGORY(a)
struct FString; template<class T> struct TArray;
template<class T> struct TArg{static T f(T v){return v;}};
#define UE_LOG(Cat,Level,Fmt,...) do{ if(gLog){ fwprintf(stderr, L"" #Level L": "); fwprintf(stderr, WFix(Fmt).c_str(), ##__VA_ARGS__); fwprintf(stderr,L"\n"); } }while(0)
extern bool gLog; inline std::wstring WFix(const wchar_t*f){ std::wstring s(f),o; for(size_t i=0;i<s.size();++i){ o+=s[i]; if(s[i]==L'%'){ if(s[i+1]==L's'){o+=L"ls";++i;} else if(s[i+1]==L'%'){o+=L'%';++i;} } } return o; }
template<class T> std::remove_reference_t<T>&& MoveTemp(T&& v){ return static_cast<std::remove_reference_t<T>&&>(v); }
namespace ESearchCase{ enum Type{CaseSensitive,IgnoreCase}; }
struct FCString{ static int32 Strlen(const TCHAR*s){return wcslen(s);} static int Strncmp(const TCHAR*a,const TCHAR*b,int n){return wcsncmp(a,b,n);} static double Atod(const TCHAR*s){return wcstod(s,0);} static float Atof(const TCHAR*s){return wcstof(s,0);} };
struct FChar{ static bool IsDigit(TCHAR c){return c>=L'0'&&c<=L'9';} };
template<class T> struct TArray{ void Append(const TArray&o){for(auto&x:o.v)v.push_back(x);} void Insert(const T&x,int i){v.insert(v.begin()+i,x);}
 template<class U> bool Contains(const U&k)const{for(auto&a:v)if(a==k)return true;return false;}
 std::vector<T> v; template<class P> void RemoveAll(P f){v.erase(std::remove_if(v.begin(),v.end(),f),v.end());} int32 Remove(const T&x){auto n=v.size();v.erase(std::remove(v.begin(),v.end(),x),v.end());return n-v.size();} void RemoveAt(int32 i){v.erase(v.begin()+i);} void Init(const T&x,int32 n){v.assign(n,x);} TArray(){} TArray(std::initializer_list<T> l):v(l){}
 int32 Num()const{return v.size();} T&operator[](int32 i){ if(i<0||i>=Num())abort(); return v[i];} const T&operator[](int32 i)const{ if(i<0||i>=Num())abort(); return v[i];}
 void SetNum(int32 n){v.resize(n);} int32 Add(const T&x){v.push_back(x);return v.size()-1;} int32 Add(T&&x){v.push_back(std::move(x));return v.size()-1;} void AddUnique(const T&x){for(auto&a:v)if(a==x)return;v.push_back(x);} T&AddDefaulted_GetRef(){v.emplace_back();return v.back();}
 bool IsValidIndex(int32 i)const{return i>=0&&i<Num();} void Reset(){v.clear();} void SetNumUninitialized(int32 n){v.resize(n);} void SetNumZeroed(int32 n){v.assign(n,T());} int32 IndexOfByKey(const T&k)const{for(int32 i=0;i<Num();++i)if(v[i]==k)return i;return -1;} bool Contains(const T&k)const{return IndexOfByKey(k)>=0;}
 template<class P> void StableSort(P p){std::stable_sort(v.begin(),v.end(),p);} T&Last(){return v.back();} const T&Last()const{return v.back();} T*GetData(){return v.data();} void Reserve(int){}
 typename std::vector<T>::iterator begin(){return v.begin();} typename std::vector<T>::iterator end(){return v.end();} typename std::vector<T>::const_iterator begin()const{return v.begin();} typename std::vector<T>::const_iterator end()const{return v.end();} };
struct FString{ auto begin()const{return s.begin();} auto end()const{return s.end();} bool Contains(const FString&o)const{return s.find(o.s)!=std::wstring::npos;}  std::wstring s; FString(){} FString(const TCHAR*c):s(c?c:L""){} FString(const std::wstring&c):s(c){} const TCHAR*operator*()const{return s.c_str();} int32 Len()const{return s.size();} bool IsEmpty()const{return s.empty();}
 TCHAR operator[](int32 i)const{return s[i];} void AppendChar(TCHAR c){s+=c;} bool Equals(const FString&o,ESearchCase::Type=ESearchCase::CaseSensitive)const{return s==o.s;} bool operator==(const FString&o)const{return s==o.s;} bool operator==(const TCHAR*o)const{return s==o;} bool operator!=(const TCHAR*o)const{return s!=o;} bool operator!=(const FString&o)const{return s!=o.s;} bool operator<(const FString&o)const{return s<o.s;}
 FString Left(int32 n)const{return s.substr(0,n);} FString Mid(int32 n)const{return s.substr(n);} bool FindChar(TCHAR c,int32&i)const{auto p=s.find(c);i=p==std::wstring::npos?-1:(int32)p;return i>=0;} bool StartsWith(const TCHAR*p)const{return s.rfind(p,0)==0;} bool Contains(const TCHAR*p)const{return s.find(p)!=std::wstring::npos;}
 static FString Join(const TArray<FString>&a,const TCHAR*sep){std::wstring o;for(int i=0;i<a.Num();i++){if(i)o+=sep;o+=a[i].s;}return o;} static FString ConstructFromPtrSize(const TCHAR*p,int32 n){return std::wstring(p,n);} void Reset(){s.clear();}
 template<class...A> static FString Printf(const TCHAR*f,A...a){wchar_t b[2048];swprintf(b,2048,WFix(f).c_str(),a...);return b;} };
inline FString operator+(const FString&a,const FString&b){return a.s+b.s;} inline FString operator+(const FString&a,const TCHAR*b){return a.s+b;} inline FString operator+(const TCHAR*a,const FString&b){return a+b.s;}
inline FString& operator+=(FString&a,const FString&b){a.s+=b.s;return a;}
enum EName{NAME_None}; struct FName{ std::wstring s; FName(){} FName(EName){} FName(const TCHAR*c):s(c){} FName(const wchar_t*c,int):s(c){} bool operator<(const FName&o)const{return s<o.s;} bool operator==(const FName&o)const{return s==o.s;} };
// TEXT literals convert to FName implicitly in Unreal
struct FNameArg{};
template<class K,class V> struct TPair{K Key;V Value;};
template<class K,class V> struct TMap{ std::map<K,V> m; V*Find(const K&k){auto i=m.find(k);return i==m.end()?nullptr:&i->second;} const V*Find(const K&k)const{auto i=m.find(k);return i==m.end()?nullptr:&i->second;} V&Add(const K&k,const V&v){return m[k]=v;} V&FindChecked(const K&k){return m.at(k);} const V&FindChecked(const K&k)const{return m.at(k);} V FindRef(const K&k)const{auto*p=Find(k);return p?*p:V();} bool Contains(const K&k)const{return m.count(k)>0;} V&operator[](const K&k){if(!m.count(k))abort();return m[k];} const V&operator[](const K&k)const{if(!m.count(k))abort();return m.at(k);} struct It{typename std::map<K,V>::const_iterator i; TPair<K,V> operator*()const{return {i->first,i->second};} It&operator++(){++i;return *this;} bool operator!=(const It&o)const{return i!=o.i;}}; It begin()const{return{m.begin()};} It end()const{return{m.end()};} void Remove(const K&k){m.erase(k);} int32 Num()const{return m.size();} void Reset(){m.clear();} };
template<class T> struct TSet{ std::vector<T> v; void Add(const T&x){for(auto&a:v)if(a==x)return;v.push_back(x);} void Remove(const T&x){for(size_t i=0;i<v.size();i++)if(v[i]==x){v.erase(v.begin()+i);return;}} void Reset(){v.clear();} bool Contains(const T&x)const{for(auto&a:v)if(a==x)return true;return false;} int32 Num()const{return v.size();} auto begin(){return v.begin();} auto end(){return v.end();} };
template<class F> using TFunction=std::function<F>; template<class F> using TFunctionRef=const std::function<F>&;
enum class ESPMode{NotThreadSafe,ThreadSafe};
template<class T,ESPMode M=ESPMode::ThreadSafe> struct TSharedPtr{ std::shared_ptr<T> p; TSharedPtr(){} TSharedPtr(std::nullptr_t){} TSharedPtr(std::shared_ptr<T> q):p(q){} template<class U,class=std::enable_if_t<std::is_convertible_v<U*,T*>>> TSharedPtr(const TSharedPtr<U,M>&o):p(o.p){} T*operator->()const{return p.get();} T&operator*()const{return *p;} bool IsValid()const{return !!p;} void Reset(){p.reset();} T*Get()const{return p.get();} };
template<class T,ESPMode M=ESPMode::ThreadSafe> TSharedPtr<T,M> MakeShared(){return TSharedPtr<T,M>(std::make_shared<T>());}
template<class T> struct TObjectPtr{ T*p=nullptr; TObjectPtr(){} TObjectPtr(T*q):p(q){} T*Get()const{return p;} T*operator->()const{return p;} operator T*()const{return p;} };
template<class T> struct TWeakObjectPtr{ T*p=nullptr; TWeakObjectPtr(){} TWeakObjectPtr(std::nullptr_t){} TWeakObjectPtr(T*q):p(q){} T*Get()const{return p;} bool IsValid()const{return p;} T*operator->()const{return p;} void operator=(T*q){p=q;} };
struct FMath{ static int32 CeilToInt32(double a){return (int32)std::ceil(a);} template<class T> static T Square(T a){return a*a;}
 template<class T> static T Max(const T&a,const T&b){return a<b?b:a;} static double Max(double a,float b){return a<b?b:a;} static double Max(float a,double b){return a<b?b:a;}
 template<class T> static T Min(const T&a,const T&b){return b<a?b:a;} static double Min(double a,float b){return a<b?a:b;} static double Min(float a,double b){return a<b?a:b;}
 template<class T> static T Clamp(const T&x,const T&a,const T&b){return x<a?a:x>b?b:x;} static double Clamp(double x,float a,float b){return x<a?a:x>b?b:x;}
 template<class T,class U> static T Lerp(const T&a,const T&b,const U&k){return (T)(a+(b-a)*k);}
 static float Exp(float x){return expf(x);} static double Exp(double x){return exp(x);} static float Tan(float a){return tanf(a);} static float Sin(float x){return sinf(x);} static double Sin(double x){return sin(x);} static float Cos(float x){return cosf(x);} static float Atan(float x){return atanf(x);} static float Atan2(float y,float x){return atan2f(y,x);} static double Atan2(double y,double x){return atan2(y,x);} static float Fmod(float a,float b){return fmodf(a,b);} static float Abs(float x){return fabsf(x);} static double Abs(double x){return fabs(x);}
 static float SmoothStep(float a,float b,float x){if(x<a)return 0;if(x>=b)return 1;float t=(x-a)/(b-a);return t*t*(3-2*t);} static float Pow(float a,float b){return powf(a,b);} static float FloorToFloat(float x){return floorf(x);} template<class T> static T Max3(const T&a,const T&b,const T&c){return std::max(a,std::max(b,c));} static int32 RoundToInt32(double x){return (int32)floor(x+.5);} static int32 RoundToInt32(float x){return (int32)floorf(x+.5f);} static float RadiansToDegrees(float r){return r*180.f/PI;} static double RadiansToDegrees(double r){return r*180.0/3.14159265358979;} static float DegreesToRadians(float r){return r*PI/180.f;} static int32 FloorToInt32(double x){return (int32)floor(x);} static float Sqrt(float x){return sqrtf(x);} };
struct FVector2D{double X=0,Y=0; FVector2D(){} FVector2D(double x,double y):X(x),Y(y){} FVector2D operator+(const FVector2D&o)const{return{X+o.X,Y+o.Y};} FVector2D operator-(const FVector2D&o)const{return{X-o.X,Y-o.Y};} FVector2D operator*(double k)const{return{X*k,Y*k};} double operator|(const FVector2D&o)const{return X*o.X+Y*o.Y;} FVector2D GetSafeNormal()const{double l=Size();return l>1e-8?FVector2D(X/l,Y/l):FVector2D();} double Size()const{return sqrt(X*X+Y*Y);} static double Distance(const FVector2D&a,const FVector2D&b){return (a-b).Size();} static const FVector2D ZeroVector;};
struct FBox2DDummy{};struct FBox2D{FVector2D Min,Max;};
struct FRotator;
struct FVector{ static const FVector OneVector;double X=0,Y=0,Z=0; bool IsZero()const{return X==0&&Y==0&&Z==0;} double&operator[](int i){return i==0?X:i==1?Y:Z;} double operator[](int i)const{return i==0?X:i==1?Y:Z;} FVector(){} explicit FVector(double k):X(k),Y(k),Z(k){} FVector(double x,double y,double z):X(x),Y(y),Z(z){} FVector operator+(const FVector&o)const{return{X+o.X,Y+o.Y,Z+o.Z};} FVector&operator+=(const FVector&o){X+=o.X;Y+=o.Y;Z+=o.Z;return*this;} FVector GetClampedToMaxSize(double m)const{double l=sqrt(X*X+Y*Y+Z*Z);return l>m?FVector(X*m/l,Y*m/l,Z*m/l):*this;} FVector operator-(const FVector&o)const{return{X-o.X,Y-o.Y,Z-o.Z};} FVector operator*(double k)const{return{X*k,Y*k,Z*k};} FVector operator/(double k)const{return{X/k,Y/k,Z/k};} double Size()const{return sqrt(X*X+Y*Y+Z*Z);} double Size2D()const{return sqrt(X*X+Y*Y);} static double Dist(const FVector&a,const FVector&b){return (a-b).Size();} FRotator Rotation()const; FVector operator-()const{return{-X,-Y,-Z};} FVector GetSafeNormal()const{double n=Size();return n>1e-6?*this/n:FVector();} FVector GetSafeNormal2D()const{double n=Size2D();return n>1e-6?FVector(X/n,Y/n,0):FVector();} static double Dist2D(const FVector&a,const FVector&b){return (a-b).Size2D();} static const FVector ForwardVector; static const FVector ZeroVector;};
inline FVector operator*(double k,const FVector&v){return v*k;}
struct FQuat; struct FRotator{double Pitch=0,Yaw=0,Roll=0; FQuat Quaternion()const; FRotator(){} FRotator(double p,double y,double r):Pitch(p),Yaw(y),Roll(r){} static float NormalizeAxis(float a){a=fmodf(a,360);if(a<0)a+=360;if(a>180)a-=360;return a;} static double NormalizeAxis(double a){a=fmod(a,360);if(a<0)a+=360;if(a>180)a-=360;return a;} FVector RotateVector(const FVector&v)const; static const FRotator ZeroRotator; FRotator operator*(double k)const{return FRotator(Pitch*k,Yaw*k,Roll*k);} FRotator operator+(const FRotator&o)const{return FRotator(Pitch+o.Pitch,Yaw+o.Yaw,Roll+o.Roll);} FRotator operator-(const FRotator&o)const{return FRotator(Pitch-o.Pitch,Yaw-o.Yaw,Roll-o.Roll);} };
inline FRotator FVector::Rotation()const{return FRotator(atan2(Z,sqrt(X*X+Y*Y))*57.29577951,atan2(Y,X)*57.29577951,0);}
inline FVector FRotator::RotateVector(const FVector&v)const{ double sp=sin(Pitch/57.29577951),cp=cos(Pitch/57.29577951),sy=sin(Yaw/57.29577951),cy=cos(Yaw/57.29577951),sr=sin(Roll/57.29577951),cr=cos(Roll/57.29577951); FVector X(cp*cy,cp*sy,sp),Y(sr*sp*cy-cr*sy,sr*sp*sy+cr*cy,-sr*cp),Z(-(cr*sp*cy+sr*sy),cy*sr-cr*sp*sy,cr*cp); return X*v.X+Y*v.Y+Z*v.Z; }
struct FQuat{ double X=0,Y=0,Z=0,W=1; static const FQuat Identity; FQuat(){} FQuat(double x,double y,double z,double w):X(x),Y(y),Z(z),W(w){} // to and from FRotator as Unreal does it
 FQuat(const FRotator&r){const double k=.00872664626,p=r.Pitch*k,y=r.Yaw*k,l=r.Roll*k,SP=sin(p),CP=cos(p),SY=sin(y),CY=cos(y),SR=sin(l),CR=cos(l);X=CR*SP*SY-SR*CP*CY;Y=-CR*SP*CY-SR*CP*SY;Z=CR*CP*SY-SR*SP*CY;W=CR*CP*CY+SR*SP*SY;}
 FQuat operator*(const FQuat&b)const{return FQuat(W*b.X+X*b.W+Y*b.Z-Z*b.Y,W*b.Y-X*b.Z+Y*b.W+Z*b.X,W*b.Z+X*b.Y-Y*b.X+Z*b.W,W*b.W-X*b.X-Y*b.Y-Z*b.Z);}
 static FQuat Slerp(const FQuat&a,const FQuat&b,double k){double d=a.X*b.X+a.Y*b.Y+a.Z*b.Z+a.W*b.W,s=d<0?-1:1,x=a.X+(s*b.X-a.X)*k,y=a.Y+(s*b.Y-a.Y)*k,z=a.Z+(s*b.Z-a.Z)*k,w=a.W+(s*b.W-a.W)*k,n=sqrt(x*x+y*y+z*z+w*w);return FQuat(x/n,y/n,z/n,w/n);}
 operator FRotator()const{const double t=Z*X-W*Y,g=57.29577951;return FRotator(asin(fmax(-1,fmin(1,2*t)))*g,atan2(2*(W*Z+X*Y),1-2*(Y*Y+Z*Z))*g,atan2(-2*(W*X+Y*Z),1-2*(X*X+Y*Y))*g);}
}; inline const FQuat FQuat::Identity{}; inline FQuat FRotator::Quaternion()const{return FQuat(*this);}
struct FLinearColor{float R=0,G=0,B=0,A=1; FLinearColor(){} FLinearColor(float r,float g,float b,float a=1):R(r),G(g),B(b),A(a){} FLinearColor operator*(float k)const{return{R*k,G*k,B*k,A*k};} FLinearColor operator+(const FLinearColor&o)const{return{R+o.R,G+o.G,B+o.B,A+o.A};} FLinearColor operator-(const FLinearColor&o)const{return{R-o.R,G-o.G,B-o.B,A-o.A};} static const FLinearColor White;};
inline FLinearColor operator*(float k,const FLinearColor&c){return c*k;}
struct USceneComponent; struct FTransform{static const FTransform Identity; FRotator Rotator()const; FVector T; const USceneComponent*C=nullptr; FRotator Rt; FTransform(){} FTransform(const FRotator&r,const FVector&t):T(t),Rt(r){} FVector GetTranslation()const{return T;} FVector GetLocation()const{return T;} FVector TransformPosition(const FVector&v)const; FVector InverseTransformPosition(const FVector&v)const{double a=-Rt.Yaw/57.29578;double x=v.X-T.X,y=v.Y-T.Y;return FVector(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),v.Z-T.Z);} };
struct FBox{FVector Min,Max; FBox(){} FBox(FVector a,FVector b):Min(a),Max(b){} bool IsInside(const FVector&p)const{return p.X>Min.X&&p.X<Max.X&&p.Y>Min.Y&&p.Y<Max.Y&&p.Z>Min.Z&&p.Z<Max.Z;} FVector GetSize()const{return Max-Min;}};
struct FRandomStream{uint32 S; explicit FRandomStream(int32 s):S(s){} float FRand(){S=S*196314165u+907633515u;return (S>>9)/8388608.f;} float FRandRange(float a,float b){return a+(b-a)*FRand();}};
struct UClass{}; struct UObject{ virtual ~UObject(){} template<class T> static T* X(); }; 
#define SC static UClass* StaticClass(){static UClass c;return &c;}
template<class T,class U> T* Cast(U*p){return dynamic_cast<T*>(p);} template<class T> T* Cast(const TObjectPtr<UObject>&p){return dynamic_cast<T*>(p.p);}
inline uint32 GetTypeHash(const FString&f){uint32 h=0;for(wchar_t c:f.s)h=h*31+c;return h;}
enum class EVisibilityBasedAnimTickOption{AlwaysTickPoseAndRefreshBones};
struct FRotationMatrix{FVector z;static FRotationMatrix MakeFromZ(const FVector&v){return{v};} FRotator Rotator()const{FRotator r=z.Rotation();return FRotator(r.Pitch-90,r.Yaw,0);} };
enum{LOAD_NoWarn=1,LOAD_Quiet=2};
struct UMaterialInterface; struct UStaticMesh:UObject{ FBox B; TArray<int> Mt; TArray<int>&GetStaticMaterials(){return Mt;} UMaterialInterface*GetMaterial(int){return nullptr;} FBox GetBoundingBox()const{return B;} };
struct FAnimExtractContext{ FAnimExtractContext(){} }; struct UAnimSequence:UObject{ float GetPlayLength()const{return 2.f;} FTransform ExtractRootMotionFromRange(double,double,const FAnimExtractContext&)const{FTransform t;t.T=FVector(0,260,0);return t;} };
template<class T> T* LoadObject(void*,const TCHAR*n,void*,int);
struct FPackageName{ static FString GetShortName(const FString&p){return p.s.substr(p.s.rfind(L'/')+1);} static bool DoesPackageExist(const FString&){return true;} };
struct FPaths{ template<class...A> static FString Combine(const FString&a,A...r){ std::wstring o=a.s; ((o+=L"/"+FString(r).s),...); return o;} static bool FileExists(const FString&p){return std::ifstream(std::string(p.s.begin(),p.s.end())).good();} static FString ProjectContentDir(); };
struct FFileHelper{ static bool LoadFileToArray(TArray<uint8>&o,const TCHAR*p){std::wstring w(p);std::ifstream f(std::string(w.begin(),w.end()),std::ios::binary);if(!f)return false;o.v.assign(std::istreambuf_iterator<char>(f),{});return true;}
 static bool LoadFileToString(FString&o,const TCHAR*p){TArray<uint8>b;if(!LoadFileToArray(b,p))return false;o.s.clear();for(size_t i=0;i<b.v.size();){uint32 c=b.v[i];int n=c<128?1:c<224?2:c<240?3:4;uint32 r=n==1?c:c&(255>>(n+1));for(int k=1;k<n;k++)r=r<<6|(b.v[i+k]&63);o.s+=(wchar_t)r;i+=n;}return true;} };
struct FParse{static int HexDigit(TCHAR c){return c<=L'9'?c-L'0':(c|32)-L'a'+10;}};
struct FMemory{static int Memcmp(const void*a,const void*b,size_t n){return memcmp(a,b,n);}};
struct FCriticalSection{};
struct UMaterialInterface:UObject{}; struct UMaterialInstanceDynamic:UMaterialInterface{ FLinearColor Col; static UMaterialInstanceDynamic*Create(UMaterialInterface*,void*){return new UMaterialInstanceDynamic;} void SetVectorParameterValue(const TCHAR*,const FLinearColor&c){Col=c;} };
struct FAttachmentTransformRules{ int k; static const FAttachmentTransformRules KeepRelativeTransform; static const FAttachmentTransformRules KeepWorldTransform; };
namespace EComponentMobility{enum Type{Movable};}
struct USceneComponent:UObject{ TArray<FName> ComponentTags; bool ComponentHasTag(const FName&n)const{for(auto&t:ComponentTags.v)if(t.s==n.s)return true;return false;} USceneComponent*Up=nullptr; FVector L,S=FVector(1); FRotator R; bool Vis=true; std::string kind="group"; std::wstring name; std::vector<USceneComponent*> Kids; FName Bone;
 void SetVisibility(bool b,bool prop=false){Vis=b;if(prop)for(auto*k:Kids)k->SetVisibility(b,true);} bool IsVisible()const{return Vis;} bool GetVisibleFlag()const{return Vis;} USceneComponent*GetAttachParent()const{return Up;} FVector GetRelativeScale3D()const{return S;} FTransform GetComponentTransform()const{FTransform t;t.C=this;return t;}
 void SetRelativeLocation(const FVector&v){L=v;} void SetRelativeScale3D(const FVector&v){S=v;} void SetRelativeRotation(const FRotator&r){R=r;} void SetRelativeLocationAndRotation(const FVector&v,const FRotator&r){L=v;R=r;}
 FVector W(const FVector&v)const{ FVector q=L+R.RotateVector(FVector(v.X*S.X,v.Y*S.Y,v.Z*S.Z)); return Up?Up->W(q):q; }
 void SetWorldLocationAndRotation(const FVector&v,const FRotator&r){ if(Up){FRotator u=Up->GetComponentRotation(); L=FRotator(0,-u.Yaw,0).RotateVector(v-Up->W(FVector())); R=FRotator(r.Pitch,r.Yaw-u.Yaw,r.Roll);} else {L=v;R=r;} }
 bool AttachToComponent(USceneComponent*p,const FAttachmentTransformRules&k,FName n=FName()){if(n.s.size()){Bone=n;return true;} FVector w=W(FVector());FRotator r=GetComponentRotation(); if(Up){auto&K=Up->Kids;K.erase(std::remove(K.begin(),K.end(),this),K.end());} Up=p; if(p)p->Kids.push_back(this); if(k.k==1)SetWorldLocationAndRotation(w,r); return true;}
 FVector GetComponentScale()const{return FVector(1,1,1);} FVector GetComponentLocation()const{return W(FVector());} FRotator GetComponentRotation()const{FRotator u=Up?Up->GetComponentRotation():FRotator();return FRotator(R.Pitch+u.Pitch,R.Yaw+u.Yaw,R.Roll+u.Roll);} void SetWorldRotation(const FRotator&r){SetWorldLocationAndRotation(GetComponentLocation(),r);} void SetWorldScale3D(const FVector&v){S=v;} void SetWorldLocation(const FVector&v){SetWorldLocationAndRotation(v,GetComponentRotation());} FVector GetRelativeLocation()const{return L;} void GetChildrenComponents(bool,TArray<USceneComponent*>&o){for(auto*k:Kids){o.Add(k);k->GetChildrenComponents(true,o);}} };
inline FVector FTransform::TransformPosition(const FVector&v)const{return C?C->W(v):T+Rt.RotateVector(v);}
inline const FTransform FTransform::Identity{}; inline FRotator FTransform::Rotator()const{return C?C->GetComponentRotation():Rt;} inline FTransform operator*(const FTransform&a,const FTransform&b){return FTransform(FRotator(b.Rotator().Quaternion()*a.Rotator().Quaternion()),b.TransformPosition(a.GetLocation()));}
struct UPrimitiveComponent:USceneComponent{void SetBoundsScale(float){} void SetLightingChannels(bool,bool,bool){}};
struct UMeshComponent:UPrimitiveComponent{}; struct UStaticMeshComponent:UMeshComponent{ FLinearColor Col; bool Em=false; std::string shape; bool Snowy=false; UMaterialInstanceDynamic*Mid=nullptr; void SetMaterial(int,UMaterialInstanceDynamic*m){Mid=m;} void SetMaterial(int,UMaterialInterface*){} void SetMaterial(int,std::nullptr_t){} void SetScalarParameterValueOnMaterials(const TCHAR*,float){} };
struct USkinnedAsset{};
struct UInstancedStaticMeshComponent; struct UDirectionalLightComponent:USceneComponent{}; struct UExponentialHeightFogComponent; class ACameraActor;
struct ULightComponent:USceneComponent{ float Cd=0,Rad=0,Cone=0,Haze=0; bool Sh=false; FLinearColor Col; void SetVolumetricScatteringIntensity(float h){Haze=h;} void SetIntensity(float c){Cd=c;} }; struct UPointLightComponent:ULightComponent{}; struct USpotLightComponent:UPointLightComponent{};
struct FBoneContainer; struct FPoseContext{};
struct UAnimInstance; struct FAnimInstanceProxy{ FAnimInstanceProxy(){} FAnimInstanceProxy(UAnimInstance*){} virtual ~FAnimInstanceProxy(){} virtual void PreUpdate(UAnimInstance*,float){} virtual bool Evaluate(FPoseContext&){return false;} };
struct UAnimInstance:UObject{ FAnimInstanceProxy*P=nullptr; virtual FAnimInstanceProxy*CreateAnimInstanceProxy(){return new FAnimInstanceProxy(this);} template<class T> T&GetProxyOnGameThread(){ if(!P)P=CreateAnimInstanceProxy(); return *static_cast<T*>(P);} SC };
struct USkeletalMeshComponent:UMeshComponent{ UAnimInstance*A=nullptr; std::wstring who; bool sit=false, bare=false; bool bPauseAnims=false; EVisibilityBasedAnimTickOption VisibilityBasedAnimTickOption; FVector GetBoneLocation(const TCHAR*n)const; void SetAnimInstanceClass(UClass*); void AddTickPrerequisiteActor(void*){} UAnimInstance*GetAnimInstance()const{return A;} };
namespace EEndPlayReason{enum Type{Q};}
struct AActor:UObject{ virtual void BeginPlay(){} virtual void Tick(float){} virtual void EndPlay(const EEndPlayReason::Type){} }; struct AGameModeBase:AActor{virtual void StartPlay(){}}; struct APlayerController:AActor{}; struct UAudioComponent; struct USoundWaveProcedural;
struct AActorX:AActor{};
template<class T> struct TSoftObjectPtr{};
inline const FVector FVector::ForwardVector(1,0,0);
