#pragma once
#include "../ue.h"
#define PI (3.1415926535897932f)
struct FMath2:FMath{
 using FMath::Max;using FMath::Min;
 static float Max(float a,double b){return a<b?b:a;} static float Max(double a,float b){return a<b?b:a;} static double Max(double a,double b){return a<b?b:a;} static double Min(double a,double b){return a<b?a:b;} static float Max(float a,float b){return a<b?b:a;} static float Min(float a,float b){return a<b?a:b;}
 static float Sin(float x){return sinf(x);} static double Sin(double x){return sin(x);} static float Cos(float x){return cosf(x);} static float Exp(float x){return expf(x);} static float Atan2(float a,float b){return atan2f(a,b);} static float Pow(float a,float b){return powf(a,b);}
 static float Sqrt(float x){return sqrtf(x);} static double Sqrt(double x){return sqrt(x);} static float Abs(float x){return fabsf(x);} static double Abs(double x){return fabs(x);} static int32 Abs(int32 x){return abs(x);} template<class T> static T Square(T x){return x*x;} static float Fmod(float a,float b){return fmodf(a,b);}
 static float FloorToFloat(float x){return floorf(x);} static float DegreesToRadians(float d){return d*(PI/180.f);} static double DegreesToRadians(double d){return d*(3.14159265358979/180);} static float RadiansToDegrees(float d){return d*(180.f/PI);}
 template<class A,class B,class C> static auto Lerp(const A&a,const B&b,const C&t){return a+(b-a)*t;}
 static float SmoothStep(float A,float B,float X){if(X<A)return 0;if(X>=B)return 1;float f=(X-A)/(B-A);return f*f*(3-2*f);}
 static float FInterpConstantTo(float C,float T,float Dt,float S){float D=T-C,m=S*Dt;return C+(D<-m?-m:D>m?m:D);}
};
#define FMath FMath2
struct FRandomStream{ int32 I,S; FRandomStream(int32 s=0):I(s),S(s){} float FRand(){S=(int32)((uint32)S*196314165u+907633515u);uint32 r=0x3F800000u|((uint32)S>>9);float f;memcpy(&f,&r,4);return f-1.f;} float FRandRange(float a,float b){return a+(b-a)*FRand();} };
inline uint32 GetTypeHash(const FString&s){uint32 h=5381;for(auto c:s.s)h=h*33+towupper(c);return h;}
struct FName{std::wstring s;FName(){} FName(const TCHAR*c):s(c){} bool operator==(const FName&o)const{return !wcscasecmp(s.c_str(),o.s.c_str());}};
struct FVector{double X=0,Y=0,Z=0;FVector(){} explicit FVector(double k):X(k),Y(k),Z(k){} FVector(double x,double y,double z):X(x),Y(y),Z(z){}
 FVector operator+(const FVector&o)const{return{X+o.X,Y+o.Y,Z+o.Z};} FVector operator-(const FVector&o)const{return{X-o.X,Y-o.Y,Z-o.Z};} FVector operator-()const{return{-X,-Y,-Z};} FVector operator*(double k)const{return{X*k,Y*k,Z*k};} FVector operator/(double k)const{return{X/k,Y/k,Z/k};} FVector&operator+=(const FVector&o){X+=o.X;Y+=o.Y;Z+=o.Z;return*this;}
 double operator|(const FVector&o)const{return X*o.X+Y*o.Y+Z*o.Z;} FVector operator^(const FVector&o)const{return{Y*o.Z-Z*o.Y,Z*o.X-X*o.Z,X*o.Y-Y*o.X};} double&operator[](int i){return i==0?X:i==1?Y:Z;} double operator[](int i)const{return i==0?X:i==1?Y:Z;}
 double Size()const{return sqrt(*this|*this);} FVector GetSafeNormal()const{double n=Size();return n>1e-4?*this/n:FVector();} bool IsNearlyZero()const{return Size()<1e-4;} static double Dist(const FVector&a,const FVector&b){return(a-b).Size();}
 static const FVector ZeroVector,XAxisVector,YAxisVector,ZAxisVector;};
inline FVector operator*(double k,const FVector&v){return v*k;}
struct FQuat{double X=0,Y=0,Z=0,W=1;FQuat(){} FQuat(double x,double y,double z,double w):X(x),Y(y),Z(z),W(w){} FQuat(const FVector&a,double r){double s=sin(r/2);X=a.X*s;Y=a.Y*s;Z=a.Z*s;W=cos(r/2);}
 FQuat operator*(const FQuat&b)const{const FQuat&a=*this;return{a.W*b.X+a.X*b.W+a.Y*b.Z-a.Z*b.Y,a.W*b.Y-a.X*b.Z+a.Y*b.W+a.Z*b.X,a.W*b.Z+a.X*b.Y-a.Y*b.X+a.Z*b.W,a.W*b.W-a.X*b.X-a.Y*b.Y-a.Z*b.Z};}
 FQuat Inverse()const{return{-X,-Y,-Z,W};} FQuat GetNormalized()const{double n=sqrt(X*X+Y*Y+Z*Z+W*W);return n>1e-8?FQuat(X/n,Y/n,Z/n,W/n):FQuat();} FVector RotateVector(const FVector&v)const{FVector q(X,Y,Z),t=(q^v)*2;return v+t*W+(q^t);}
 static FQuat Slerp(const FQuat&a,const FQuat&b,double t){double c=a.X*b.X+a.Y*b.Y+a.Z*b.Z+a.W*b.W,s=c<0?-1:1;c=fabs(c);double u,v;if(c<.9999){double o=acos(c),i=1/sin(o);u=sin((1-t)*o)*i;v=sin(t*o)*i;}else{u=1-t;v=t;}v*=s;return FQuat(u*a.X+v*b.X,u*a.Y+v*b.Y,u*a.Z+v*b.Z,u*a.W+v*b.W).GetNormalized();}
 void ToSwingTwist(const FVector&ax,FQuat&Sw,FQuat&Tw)const{FVector p=ax*(FVector(X,Y,Z)|ax);Tw=FQuat(p.X,p.Y,p.Z,W);double n=X*0+Tw.X*Tw.X+Tw.Y*Tw.Y+Tw.Z*Tw.Z+Tw.W*Tw.W;Tw=n<1e-12?FQuat():Tw.GetNormalized();Sw=*this*Tw.Inverse();}
 static const FQuat Identity;};
struct FMatR{FVector x,y,z;FQuat ToQuat()const{double m[3][3]={{x.X,y.X,z.X},{x.Y,y.Y,z.Y},{x.Z,y.Z,z.Z}},t=m[0][0]+m[1][1]+m[2][2];FQuat q;if(t>0){double s=sqrt(t+1)*2;q=FQuat((m[2][1]-m[1][2])/s,(m[0][2]-m[2][0])/s,(m[1][0]-m[0][1])/s,s/4);}else{int i=0;if(m[1][1]>m[0][0])i=1;if(m[2][2]>m[i][i])i=2;int j=(i+1)%3,k=(j+1)%3;double s=sqrt(m[i][i]-m[j][j]-m[k][k]+1)*2;double v[3];v[i]=s/4;v[j]=(m[j][i]+m[i][j])/s;v[k]=(m[k][i]+m[i][k])/s;q=FQuat(v[0],v[1],v[2],(m[k][j]-m[j][k])/s);}return q.GetNormalized();}};
struct FRotationMatrix{static FMatR MakeFromXZ(const FVector&X,const FVector&Z){FVector x=X.GetSafeNormal(),n=Z.GetSafeNormal();if(fabs(fabs(x|n)-1)<1e-4)n=fabs(x.Z)<.999?FVector(0,0,1):FVector(1,0,0);FVector y=(n^x).GetSafeNormal();return{x,y,x^y};}};
struct FTransform{FQuat R;FVector T,S=FVector(1);FTransform(){} FTransform(const FQuat&r,const FVector&t):R(r),T(t){} FVector GetLocation()const{return T;} FQuat GetRotation()const{return R;} void SetRotation(const FQuat&q){R=q;} void SetTranslation(const FVector&t){T=t;} FVector GetScale3D()const{return S;} void SetScale3D(const FVector&s){S=s;}
 FTransform operator*(const FTransform&B)const{return FTransform(B.R*R,B.R.RotateVector(T)+B.T);} FVector InverseTransformPosition(const FVector&v)const{return R.Inverse().RotateVector(v-T);} FTransform GetRelativeTransform(const FTransform&B)const{return FTransform(B.R.Inverse()*R,B.InverseTransformPosition(T));} static const FTransform Identity;};
inline const FVector FVector::ZeroVector,FVector::XAxisVector(1,0,0),FVector::YAxisVector(0,1,0),FVector::ZAxisVector(0,0,1);inline const FQuat FQuat::Identity;inline const FTransform FTransform::Identity;
template<class T> struct TObjectPtr{T*p=nullptr;TObjectPtr(){}TObjectPtr(T*q):p(q){} operator T*()const{return p;} T*operator->()const{return p;}};
template<class T> struct TWeakObjectPtr:TObjectPtr<T>{using TObjectPtr<T>::TObjectPtr;T*Get()const{return this->p;}};
