#include "WRAudio.h"
#include <clocale>
#include <iostream>
#include <sstream>
int gErrors=0; FConf c0; FConf*GConfig=&c0; FString GGameUserSettingsIni; FString gTrack;
// stdin: "<seconds> loop <0-3> <name|-> <vol>" | once <name> <vol> <side> | voice <file> <gain> | room <name|-> | duck <v> | end
int main(int n,char**v){ setlocale(LC_ALL,"C.UTF-8"); auto W=[](std::string s){return std::wstring(s.begin(),s.end());};
 gTrack=FString((L"-WRSoundTrack="+W(v[1])).c_str()); UWRAudio A; A.Init(new AActor);
 double T=0; std::string l; while(std::getline(std::cin,l)){ std::istringstream i(l); double at; std::string k,a; if(!(i>>at>>k))continue; while(T<at){A.Tick(1/60.f);T+=1/60.;}
  if(k=="loop"){int c;float x;i>>c>>a>>x;A.SetLoop(c,a=="-"?FName():FName(W(a).c_str()),x);} else if(k=="once"){float x=1,s=0;i>>a>>x>>s; if(!A.HasSound(FName(W(a).c_str())))std::cerr<<"no "<<a<<"\n";A.PlayOnce(FName(W(a).c_str()),x,s);}
  else if(k=="voice"){float g=1,f=1.6f;i>>a>>g>>f; if(f<=0)f=1.6f; std::cerr<<at<<" "<<a.substr(a.rfind('/')+1)<<" "<<A.PlayVoice(FString(W(a).c_str()),g,0.f,f)<<"\n";} else if(k=="room"){i>>a;A.SetVoiceRoom(a=="-"?FName():FName(W(a).c_str()));} else if(k=="duck"){i>>A.DuckTo;} else if(k=="cut"){A.StopOnce();A.LiftDuck();} } }
