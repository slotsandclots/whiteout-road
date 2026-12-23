FString UWRGame::DefaultDataDir(){return WR_ROOT L"/data";}
static FWRJ OpeningJ;
FString AWRDirector::GetSpeakerLabel(const FString&I)const{std::wstring w=I.s;if(w==L"player")return FString(L"You");if(w.size())w[0]=towupper(w[0]);FString o;o.s=w;return o;}
namespace WRLines{ FString Hash(const FString&T){return T;} FString FindVoiceFile(const FWRLine&){return FString();}
TArray<FWRLine> Split(const FString&F,const FString&,const TMap<FString,FString>&){TArray<FWRLine> o;std::wstring c;int n=0;for(size_t i=0;i<F.s.size();++i){c+=F.s[i];if((F.s[i]==L'.'||F.s[i]==L'?')&&(i+1==F.s.size()||F.s[i+1]==L' ')){if(++n==2||i+1==F.s.size()){FWRLine l;l.Text=c;o.Add(l);c.clear();n=0;++i;}}}if(c.size()){FWRLine l;l.Text=c;o.Add(l);}return o;}}
FWRCtx UWRGame::AboutCtx(const FString&,const TMap<FString,FString>&)const{return FWRCtx();} TArray<FString> UWRGame::Say(const FWRJ&,const FWRCtx&)const{return TArray<FString>();} FString UWRGame::FindTemplate(const FString&)const{return FString();}
