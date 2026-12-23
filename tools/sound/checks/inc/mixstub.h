#pragma once
#include "../ue.h"
#include <mutex>
#include <set>
struct FName{ std::wstring s; FName(){} FName(const TCHAR*c):s(c){} FString ToString()const{return s;} bool operator==(const FName&o)const{return s==o.s;} bool operator==(const TCHAR*o)const{return ICmp(s,o)==0;} bool operator!=(const FName&o)const{return s!=o.s;} };
#define NAME_None FName()
struct FCriticalSection{std::recursive_mutex m;}; struct FScopeLock{std::lock_guard<std::recursive_mutex> g;FScopeLock(FCriticalSection*c):g(c->m){}};
template<class T> using TObjectPtr=T*; struct AActor:UObject{};
#define Transient 0
enum{SOUNDGROUP_Default,SOUNDGROUP_Voice}; const float INDEFINITELY_LOOPING_DURATION=1e4f;
struct USoundWaveProcedural:UObject{ int32 NumChannels=0; float Duration=0;int SoundGroup=0;bool bLooping=false; std::function<void(USoundWaveProcedural*,int32)> OnSoundWaveProceduralUnderflow; void SetSampleRate(int32){} void QueueAudio(const uint8*,int32){} };
struct FOnSoundWaveProceduralUnderflow{ template<class F> static F CreateLambda(F f){return f;} };
struct UAudioComponent:UObject{ bool bAllowSpatialization,bIsUISound,bAutoDestroy; bool p=false; void SetSound(USoundWaveProcedural*){} void RegisterComponent(){} void SetVolumeMultiplier(float){} void Play(){p=true;} void Stop(){p=false;} bool IsPlaying()const{return p;} };
template<class T> T*NewObject(UObject*){return new T;}
struct FConf{ void GetFloat(const TCHAR*,const TCHAR*,float&,const FString&){} void SetFloat(const TCHAR*,const TCHAR*,float,const FString&){} void Flush(bool,const FString&){} }; extern FConf*GConfig; extern FString GGameUserSettingsIni;
extern FString gTrack; struct FCommandLine{static const TCHAR*Get(){return *gTrack;}};
struct FMemory{ static int Memcmp(const void*a,const void*b,size_t n){return memcmp(a,b,n);} static void Memcpy(void*a,const void*b,size_t n){memcpy(a,b,n);} };
