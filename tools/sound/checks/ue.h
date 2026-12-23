#pragma once
#include <string>
#include <vector>
#include <list>
#include <memory>
#include <functional>
#include <cmath>
#include <algorithm>
#include <cstdint>
#include <cstring>
#include <cwchar>
#include <cwctype>
#include <fstream>
#include <filesystem>
#include <type_traits>
#include <initializer_list>
typedef int32_t int32; typedef int64_t int64; typedef uint32_t uint32; typedef uint8_t uint8; typedef uint16_t uint16; typedef int16_t int16; typedef uint64_t uint64; typedef wchar_t TCHAR;
#define TEXT(x) L##x
#define INDEX_NONE (-1)
#define check(x) do{ if(!(x)) abort(); }while(0)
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
inline std::wstring WFix(const wchar_t*f){ std::wstring s(f),o; for(size_t i=0;i<s.size();++i){ if(s[i]!=L'%'){o+=s[i];continue;} o+=s[i++]; while(i<s.size()&&(iswdigit(s[i])||wcschr(L"-+ .0#",s[i])))o+=s[i++]; if(s[i]==L's')o+=L"ls"; else o+=s[i]; } return o; }
extern int gErrors;
#define UE_LOG(Cat,Level,Fmt,...) do{ if(std::wstring(L"" #Level)==L"Error")++gErrors; fwprintf(stderr, WFix(Fmt).c_str(), ##__VA_ARGS__); fwprintf(stderr,L"\n"); }while(0)
template<class T> std::remove_reference_t<T>&& MoveTemp(T&& v){ return static_cast<std::remove_reference_t<T>&&>(v); }
namespace ESearchCase{ enum Type{CaseSensitive,IgnoreCase}; } namespace ESearchDir{ enum Type{FromStart,FromEnd}; }
struct FCString{ static int32 Strlen(const TCHAR*s){return wcslen(s);} static int Strncmp(const TCHAR*a,const TCHAR*b,int n){return wcsncmp(a,b,n);} static double Atod(const TCHAR*s){return wcstod(s,0);} };
struct FChar{ static bool IsDigit(TCHAR c){return iswdigit(c);} static bool IsAlpha(TCHAR c){return iswalpha(c);} static bool IsAlnum(TCHAR c){return iswalnum(c);} static bool IsLower(TCHAR c){return iswlower(c);} };
struct FString;
template<class T> struct TArray{
 std::vector<T> v; TArray(){} TArray(std::initializer_list<T> l):v(l){}
 int32 RemoveSingle(const T&x){for(int32 i=0;i<Num();++i)if(v[i]==x){v.erase(v.begin()+i);return 1;}return 0;}
 int32 Num()const{return v.size();} decltype(auto) operator[](int32 i){ if(i<0||i>=Num())abort(); return v[i];} decltype(auto) operator[](int32 i)const{ if(i<0||i>=Num())abort(); return v[i];}
 int32 Add(const T&x){T c(x);v.push_back(std::move(c));return v.size()-1;} void AddUnique(const T&x){if(!Contains(x))Add(x);} T&AddDefaulted_GetRef(){v.emplace_back();return v.back();}
 void Append(const TArray&o){auto c=o.v;v.insert(v.end(),c.begin(),c.end());}
 bool IsValidIndex(int32 i)const{return i>=0&&i<Num();} void Reset(){v.clear();} void Reserve(int){} T*GetData(){return v.data();} const T*GetData()const{return v.data();} void SetNumZeroed(int32 n){v.resize(n);} void SetNumUninitialized(int32 n){v.resize(n);} void AddZeroed(int32 n){v.resize(v.size()+n);} void SetNum(int32 n){v.resize(n);}
 template<class K> int32 IndexOfByKey(const K&k)const{for(int32 i=0;i<Num();++i)if(v[i]==k)return i;return -1;} template<class K> bool Contains(const K&k)const{return IndexOfByKey(k)>=0;}
 template<class P> T* FindByPredicate(P p){for(auto&a:v)if(p(a))return &a;return nullptr;} template<class P> int32 RemoveAll(P p){int32 n=0;for(int32 i=Num()-1;i>=0;--i)if(p(v[i])){v.erase(v.begin()+i);++n;}return n;}
 template<class P> const T* FindByPredicate(P p)const{for(auto&a:v)if(p(a))return &a;return nullptr;} template<class P> bool ContainsByPredicate(P p)const{return FindByPredicate(p);}
 void Insert(const T&x,int32 i){T c(x);v.insert(v.begin()+i,c);} template<class...A> void Emplace(A...a){v.push_back(T(a...));} void RemoveAt(int32 i,int32 n){if(i<0||n<0||i+n>Num())abort();v.erase(v.begin()+i,v.begin()+i+n);}
 void RemoveAt(int32 i){if(i<0||i>=Num())abort();v.erase(v.begin()+i);} int32 Remove(const T&x){T c(x);int32 n=0;for(int32 i=Num()-1;i>=0;--i)if(v[i]==c){v.erase(v.begin()+i);++n;}return n;}
 void Sort(){std::stable_sort(v.begin(),v.end());}  void Swap(int32 a,int32 b){if(a!=b)std::swap(v[a],v[b]);} template<class P> void Sort(P p){std::stable_sort(v.begin(),v.end(),p);} template<class P> void StableSort(P p){std::stable_sort(v.begin(),v.end(),p);}
 T&Last(){if(v.empty())abort();return v.back();} const T&Last()const{if(v.empty())abort();return v.back();} auto begin(){return v.begin();} auto end(){return v.end();} auto begin()const{return v.begin();} auto end()const{return v.end();} };
inline int ICmp(const std::wstring&a,const std::wstring&b){return wcscasecmp(a.c_str(),b.c_str());}
struct FString{ std::wstring s; FString(){} FString(const TCHAR*c):s(c?c:L""){} FString(const std::wstring&c):s(c){} const TCHAR*operator*()const{return s.c_str();} int32 Len()const{return s.size();} bool IsEmpty()const{return s.empty();} void Reset(){s.clear();} void Reserve(int){}
 TCHAR operator[](int32 i)const{ if(i<0||i>=Len())abort(); return s[i];} void AppendChar(TCHAR c){s+=c;} void AppendChars(const TCHAR*p,int n){s.append(p,n);}
 bool Equals(const FString&o,ESearchCase::Type c=ESearchCase::CaseSensitive)const{return c?ICmp(s,o.s)==0:s==o.s;}
 bool operator==(const FString&o)const{return ICmp(s,o.s)==0;} bool operator==(const TCHAR*o)const{return ICmp(s,o)==0;} bool operator<(const FString&o)const{return ICmp(s,o.s)<0;}
 FString Left(int32 n)const{return s.substr(0,std::max(0,n));} FString Mid(int32 a,int32 n=1<<30)const{return a>=Len()?FString():FString(s.substr(a,n));}
 TCHAR&operator[](int32 i){ if(i<0||i>=Len())abort(); return s[i];} bool FindChar(TCHAR c,int32&i)const{auto p=s.find(c);i=p==std::wstring::npos?-1:(int32)p;return i>=0;} bool StartsWith(const FString&p,ESearchCase::Type c)const{return c?StartsWith(p):s.rfind(p.s,0)==0;}
 bool StartsWith(const FString&p)const{return ICmp(s.substr(0,p.s.size()),p.s)==0;}
 int32 Find(const FString&w,ESearchCase::Type c=ESearchCase::IgnoreCase,ESearchDir::Type=ESearchDir::FromStart,int32 f=0)const{ std::wstring a=s,b=w.s; if(c){a=ToLower().s;b=w.ToLower().s;} auto p=a.find(b,f<0?0:f); return p==std::wstring::npos?-1:(int32)p; }
 bool Contains(const FString&w)const{return Find(w)>=0;} bool Contains(const FString&w,ESearchCase::Type c)const{return c?Contains(w):s.find(w.s)!=std::wstring::npos;}
 FString ToLower()const{auto r=s;for(auto&c:r)c=towlower(c);return r;} FString ToUpper()const{auto r=s;for(auto&c:r)c=towupper(c);return r;}
 FString TrimStartAndEnd()const{size_t a=0,b=s.size();while(a<b&&iswspace(s[a]))++a;while(b>a&&iswspace(s[b-1]))--b;return s.substr(a,b-a);}
 FString Replace(const TCHAR*f,const TCHAR*t,ESearchCase::Type c=ESearchCase::IgnoreCase)const{FString o;int32 i=0;FString F(f);if(F.IsEmpty())return *this;for(;;){int32 p=Find(F,c,ESearchDir::FromStart,i);if(p<0)break;o.s+=s.substr(i,p-i)+t;i=p+F.Len();}o.s+=s.substr(i);return o;}
 bool Split(const FString&d,FString*a,FString*b)const{int32 p=Find(d);if(p<0)return false;FString l=Left(p),r=Mid(p+d.Len());*a=l;*b=r;return true;}
 int32 ParseIntoArray(TArray<FString>&o,const TCHAR*d,bool cull=true)const{o.Reset();size_t n=wcslen(d),i=0;if(s.empty())return 0;for(;;){auto p=s.find(d,i);auto t=s.substr(i,p==std::wstring::npos?p:p-i);if(!cull||t.size())o.Add(t);if(p==std::wstring::npos)break;i=p+n;}return o.Num();}
 static FString ConstructFromPtrSize(const TCHAR*p,int32 n){return std::wstring(p,n);} static FString FromInt(int32 i){return std::to_wstring(i);}
 static FString Join(const TArray<FString>&a,const TCHAR*d){FString o;for(int32 i=0;i<a.Num();++i){if(i)o.s+=d;o.s+=a[i].s;}return o;}
 template<class...A> static FString Printf(const TCHAR*f,A...a){std::vector<wchar_t> b(1<<16);int n=swprintf(b.data(),b.size(),WFix(f).c_str(),a...);if(n<0)abort();return b.data();} 
 FString&operator+=(const FString&o){s+=o.s;return *this;} FString&operator+=(const TCHAR*o){s+=o;return *this;} };
inline FString operator+(const FString&a,const FString&b){return a.s+b.s;} inline FString operator+(const FString&a,const TCHAR*b){return a.s+b;} inline FString operator+(const TCHAR*a,const FString&b){return a+b.s;}
template<class K,class V> struct TPair{K Key;V Value; TPair(){} TPair(const K&k,const V&x):Key(k),Value(x){} };
// insertion order, like a TMap nothing was removed from; FString keys compare without case, like Unreal
template<class K,class V> struct TMap{ std::list<TPair<K,V>> m; int n=0; TMap(){} TMap(std::initializer_list<TPair<K,V>> l){for(auto&x:l)Add(x.Key,x.Value);} V*Find(const K&k){for(auto&p:m)if(p.Key==k)return &p.Value;return nullptr;} const V*Find(const K&k)const{for(auto&p:m)if(p.Key==k)return &p.Value;return nullptr;}
 V&Add(const K&k,const V&v){if(auto*p=Find(k)){*p=v;return *p;}m.push_back(TPair<K,V>(k,v));return m.back().Value;} int32 Remove(const K&k){for(auto i=m.begin();i!=m.end();++i)if(i->Key==k){m.erase(i);return 1;}return 0;} V&Add(const K&k){return Add(k,V());} V&FindOrAdd(const K&k){if(auto*p=Find(k))return *p;return Add(k,V());} V&FindChecked(const K&k){auto*p=Find(k);if(!p)abort();return *p;} const V&FindChecked(const K&k)const{auto*p=Find(k);if(!p)abort();return *p;}
 V FindRef(const K&k)const{auto*p=Find(k);return p?*p:V();} bool Contains(const K&k)const{return Find(k);} V&operator[](const K&k){return FindChecked(k);} const V&operator[](const K&k)const{return FindChecked(k);} int32 Num()const{return m.size();} void Reset(){m.clear();} const K*FindKey(const V&v)const{for(auto&p:m)if(p.Value==v)return &p.Key;return nullptr;}
 template<class P> void KeySort(P p){m.sort([&](auto&a,auto&b){return p(a.Key,b.Key);});} auto begin(){return m.begin();} auto end(){return m.end();} auto begin()const{return m.begin();} auto end()const{return m.end();} };
template<class T> struct TSet{ std::vector<T> v; void Add(const T&x){if(!Contains(x))v.push_back(x);} bool Contains(const T&x)const{for(auto&a:v)if(a==x)return true;return false;} int32 Num()const{return v.size();} void Reset(){v.clear();} void Remove(const T&x){v.erase(std::remove(v.begin(),v.end(),x),v.end());} auto begin()const{return v.begin();} auto end()const{return v.end();} };
template<class F> struct TFunction:std::function<F>{ using std::function<F>::function; TFunction(){} TFunction(std::nullptr_t){} };
template<class F> using TFunctionRef=const std::function<F>&;
enum class ESPMode{NotThreadSafe,ThreadSafe};
template<class T,ESPMode M=ESPMode::ThreadSafe> struct TSharedPtr{ std::shared_ptr<T> p; TSharedPtr(){} TSharedPtr(std::nullptr_t){} TSharedPtr(std::shared_ptr<T> q):p(q){} template<class U,class=std::enable_if_t<std::is_convertible_v<U*,T*>>> TSharedPtr(const TSharedPtr<U,M>&o):p(o.p){} T*operator->()const{return p.get();} T&operator*()const{return *p;} bool IsValid()const{return !!p;} void Reset(){p.reset();} T*Get()const{return p.get();} };
template<class T,ESPMode M=ESPMode::ThreadSafe> TSharedPtr<T,M> MakeShared(){return TSharedPtr<T,M>(std::make_shared<T>());}
#define MAX_flt 3e38f
#define MIN_int32 INT32_MIN
struct FMath{ static float Exp(float x){return expf(x);} template<class T> static T Square(T x){return x*x;} static float Sin(float x){return sinf(x);} static float Cos(float x){return cosf(x);} static float Sign(float x){return x<0?-1:x>0;} static float Tanh(float x){return tanhf(x);} static double Fmod(double a,double b){return fmod(a,b);} static float Lerp(float a,float b,float k){return a+(b-a)*k;} static float Sqrt(float x){return sqrtf(x);} static float Abs(float x){return fabsf(x);} static float Pow(float a,float b){return powf(a,b);} static float FInterpTo(float c,float t,float d,float v){float x=t-c;return x*x<1e-8f?t:c+x*std::min(1.f,std::max(0.f,d*v));} static double FloorToDouble(double x){return floor(x);} template<class T> static T Max(const T&a,const T&b){return a<b?b:a;} template<class T> static T Min(const T&a,const T&b){return b<a?b:a;} template<class T> static T Clamp(const T&x,const T&a,const T&b){return x<a?a:x>b?b:x;} static int32 FloorToInt32(double x){return (int32)floor(x);} static int32 CeilToInt32(double x){return (int32)ceil(x);} static int32 RoundToInt32(double x){return (int32)floor(x+.5);} };
inline std::string U8(const std::wstring&w){std::string o;for(wchar_t c:w){if(c<128)o+=(char)c;else if(c<0x800){o+=0xC0|c>>6;o+=0x80|(c&63);}else{o+=0xE0|c>>12;o+=0x80|(c>>6&63);o+=0x80|(c&63);}}return o;}
struct FTCHARToUTF8{std::string b;FTCHARToUTF8(const TCHAR*t):b(U8(t)){} const char*Get()const{return b.data();} int32 Length()const{return b.size();}};
struct FPaths{ static FString GetCleanFilename(const FString&p){auto i=p.s.rfind(L'/');return i==std::wstring::npos?p.s:p.s.substr(i+1);} static FString Combine(const FString&a){return a;} template<class...A> static FString Combine(const FString&a,const FString&b,A...r){return Combine(FString(a.s+L"/"+b.s),r...);} static bool FileExists(const FString&p){return std::filesystem::is_regular_file(U8(p.s));} static FString ProjectContentDir(){return getenv("WRC")?FString(std::wstring(getenv("WRC"),getenv("WRC")+strlen(getenv("WRC")))):FString(L"/tmp/ue/Content");} static FString ProjectSavedDir(){return L"/tmp/ue/Saved";} static FString ProjectDir(){return L"/tmp/ue/p";} static FString ConvertRelativePathToFull(const FString&a){return a;} static FString GetPath(const FString&p){auto i=p.s.rfind(L'/');return i==std::wstring::npos?L"":p.s.substr(0,i);} };
struct IFileManager{ static IFileManager&Get(){static IFileManager f;return f;} bool FileExists(const TCHAR*p){return FPaths::FileExists(p);} bool MakeDirectory(const TCHAR*p,bool){std::error_code e;std::filesystem::create_directories(U8(p),e);return !e;} bool Move(const TCHAR*to,const TCHAR*from,bool rep=true){std::error_code e;if(!rep&&FileExists(to))return false;std::filesystem::rename(U8(from),U8(to),e);return !e;} };
struct FFileHelper{ static bool LoadFileToArray(TArray<uint8>&o,const TCHAR*p){std::ifstream f(U8(p),std::ios::binary);if(!f)return false;o.v.assign((std::istreambuf_iterator<char>(f)),{});return true;} static bool SaveArrayToFile(const TArray<uint8>&o,const TCHAR*p){std::ofstream f(U8(p),std::ios::binary);f.write((const char*)o.v.data(),o.v.size());return f.good();} struct EEncodingOptions{enum T{ForceUTF8WithoutBOM};};
 static bool LoadFileToString(FString&o,const TCHAR*p){std::ifstream f(U8(p),std::ios::binary);if(!f)return false;std::string b((std::istreambuf_iterator<char>(f)),{});o.s.clear();for(size_t i=0;i<b.size();){uint32 c=(uint8)b[i];int n=c<128?1:c<224?2:c<240?3:4;uint32 r=n==1?c:c&(255>>(n+1));for(int k=1;k<n&&i+k<b.size();k++)r=r<<6|(b[i+k]&63);o.s+=(wchar_t)r;i+=n;}return true;}
 static bool SaveStringToFile(const FString&s,const TCHAR*p,int){std::ofstream f(U8(p),std::ios::binary);f<<U8(s.s);return f.good();} };
struct FParse{static int HexDigit(TCHAR c){return c<=L'9'?c-L'0':(c|32)-L'a'+10;} static bool Raw(const TCHAR*c,const TCHAR*k,FString&o){std::wstring s(c);auto p=s.find(k);if(p==std::wstring::npos)return false;p+=wcslen(k);auto e=s.find(L' ',p);o=s.substr(p,e==std::wstring::npos?e:e-p);return true;} static bool Value(const TCHAR*c,const TCHAR*k,int32&o){FString t;if(!Raw(c,k,t))return false;o=(int32)wcstol(*t,0,10);return true;} static bool Value(const TCHAR*c,const TCHAR*k,FString&o){return Raw(c,k,o);} };
struct UObject{ void AddToRoot(){} void RemoveFromRoot(){} }; template<class T> T* NewObject(){return new T;}
struct UCommandlet:UObject{ bool LogToConsole=false; virtual ~UCommandlet(){} virtual int32 Main(const FString&){return 0;} };
#ifndef PI
#define PI 3.14159265f
#endif
#ifndef UE_SQRT_2
#define UE_SQRT_2 1.41421356f
#endif
