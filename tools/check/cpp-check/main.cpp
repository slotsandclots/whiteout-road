#include "WRCheckCommandlet.h"
#include "WRVoiceCommandlet.h"
#include <clocale>
int gErrors=0;
int main(int c,char**v){setlocale(LC_ALL,"C.UTF-8");std::string s;for(int i=2;i<c;i++)s+=std::string(v[i])+" ";std::wstring w(s.begin(),s.end());int r; if(v[1][0]=='c'){UWRCheckCommandlet x;r=x.Main(w);}else{UWRVoiceCommandlet x;r=x.Main(w);} fwprintf(stderr,L"exit %d errors %d\n",r,gErrors);return r||gErrors;}
