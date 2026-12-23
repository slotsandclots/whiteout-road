FString UWRGame::DefaultDataDir(){return L"/home/claude/whiteout-road/data";}
static FWRJ OpeningJ;
namespace WRLines{ FString FindVoiceFile(const FWRLine&){return FString();}
TArray<FWRLine> Split(const FString&F,const FString&,const TMap<FString,FString>&){TArray<FWRLine> o;std::wstring c;int n=0;for(size_t i=0;i<F.s.size();++i){c+=F.s[i];if((F.s[i]==L'.'||F.s[i]==L'?')&&(i+1==F.s.size()||F.s[i+1]==L' ')){if(++n==2||i+1==F.s.size()){FWRLine l;l.Text=c;o.Add(l);c.clear();n=0;++i;}}}if(c.size()){FWRLine l;l.Text=c;o.Add(l);}return o;}}
