#include "WRGame.h"
#include <clocale>
#include <random>
int gErrors=0;
static void W(const char*p,const std::string&s){std::ofstream(p,std::ios::binary)<<s;}
static bool Ex(const char*p){return std::filesystem::exists(p);}
#define T(n,c) printf("%s %s\n",(c)?"ok  ":"BAD ",n)
int main(){setlocale(LC_ALL,"C.UTF-8"); FString E; auto D=UWRGame::LoadData(UWRGame::DefaultDataDir(),E); if(!D.IsValid())return 1;
 namespace fs=std::filesystem; fs::remove_all("sv"); FString P=L"sv/deep/s.json"; const char*p="sv/deep/s.json";const char*b="sv/deep/s.json.bak";
 auto Mk=[&]{FWRProfile x;x.Init(D->Unlocks,D->Openings);return x;};
 auto Safe=[&](FWRProfile&x){ for(auto&i:x.Ids()){x.Hint(i);x.Title(i);x.Card(i);x.Stats(i);} for(auto&h:x.GetHistory())x.Line(h); FString r=x.PickRandom(.5); return x.IsUnlocked(L"wreck")&&D->Openings.Contains(r)&&x.IsUnlocked(r); };
 FWRRunSummary S; S.Opening=L"wreck";S.Result=L"arrived";S.Place=L"A \"q\" \\ \u00e9";S.Day=4;S.Alive={L"Mara"};S.Seed=4000000000;S.Date=L"2026-12-21";
 {auto x=Mk(); T("missing save",!x.Load(P)&&Safe(x)); x.Record(S); T("first save makes folder",x.Save(P)&&Ex(p)); auto y=Mk(); T("reload same",y.Load(P)&&y.ToJson()==x.ToJson()); x.Record(S);x.Save(P); T("backup kept",Ex(b));}
 std::string good; {std::ifstream f(p);good.assign(std::istreambuf_iterator<char>(f),{});}
 {W(p,good.substr(0,good.size()/2)); auto y=Mk(); T("truncated -> backup",y.Load(P)&&y.Total(L"runs")==1&&Safe(y)&&Ex((std::string(p)+".damaged").c_str())); y.Record(S); T("save after recovery",y.Save(P)); auto z=Mk(); T("reload after recovery",z.Load(P)&&z.Total(L"runs")==2);}
 {fs::remove(p); auto y=Mk(); T("only backup",y.Load(P)&&Safe(y));}
 {W(p,"");W(b,"garbage"); auto y=Mk(); T("both damaged -> fresh",!y.Load(P)&&Safe(y)&&y.Total(L"runs")==0); y.Record(S);T("then saves",y.Save(P));}
 const char*odd[]={R"({"version":1,"totals":{}})",R"({"version":1,"totals":{"runs":-5,"arrived":"x"},"unlocked":"wreck","openings":[],"history":{}})",R"({"version":1,"totals":{"runs":3},"unlocked":["gone",5,null],"openings":{"gone":3,"wreck":null},"history":[null,1,"a",{},{"opening":"gone","alive":[1]}]})",R"({"version":9,"totals":{"runs":1e300},"history":[{"seed":1e300,"day":-1}]})","\xef\xbb\xbf{\"version\":1,\"totals\":{\"runs\":2}}",R"({"version":1,"totals":{"runs":2},"unlocked":["WRECK","Avalanche"]})"};
 for(auto o:odd){fs::remove(b);W(p,o);auto y=Mk();bool l=y.Load(P);bool s=Safe(y);y.Record(S);auto z=Mk();T(o,l&&s&&z.FromJson(y.ToJson())&&z.ToJson()==y.ToJson());}
 // a file from before unlocks and pages (Dec 23 2026): it loads, nothing is lost, and its totals open what they have earned
 {fs::remove(b);W(p,R"({"version":1,"unlocked":["wreck","avalanche","checkpoint"],"totals":{"runs":2,"arrived":1,"alone":0,"fever":0,"emptyTank":0,"saved":2,"ledger":9},"openings":{"wreck":{"plays":2,"arrived":1,"best":2}},"endings":["arrived","starved"],"history":[{"opening":"wreck","seed":7,"result":"starved","day":2,"place":"X","alive":[],"ledger":5,"fever":0,"emptyTank":false,"date":"2026-12-21"},{"opening":"wreck","seed":8,"result":"arrived","day":4,"place":"Port Ansel","alive":["Mara","Walt"],"ledger":4,"fever":0,"emptyTank":false,"date":"2026-12-22"}]})");
  auto y=Mk(); bool l=y.Load(P); auto k=y.Kept(); T("old save loads, all kept",l&&Safe(y)&&y.Total(L"runs")==2&&y.Total(L"ledger")==9&&y.IsUnlocked(L"checkpoint")&&y.GetHistory().Num()==2&&y.Stats(L"wreck").Best==2&&y.GetPages().Num()==0);
  T("old save opens what it earned",!k.Locked.Contains(L"event:s_storage")&&!k.Locked.Contains(L"place:camp_tamarack")&&!k.Locked.Contains(L"who:inmate")&&k.Locked.Contains(L"find:book"));
  FWRRunSummary Q=S; Q.Pages={L"school",L"mill"}; Q.Woken=1; Q.Walked=2; y.Record(Q); T("pages and counts recorded",y.GetPages().Num()==2&&y.Total(L"pages")==2&&y.Total(L"woken")==1&&y.Total(L"walked")==2&&!y.Kept().Locked.Contains(L"find:coat")&&y.GetNews().Contains(L"coat"));
  y.Record(Q); T("a page counts once",y.Total(L"pages")==2); y.Save(P); auto z=Mk(); T("and read back",z.Load(P)&&z.ToJson()==y.ToJson()&&z.Kept().Pages.Num()==2&&z.Kept().Locked.Num()==y.Kept().Locked.Num());}
 {FWRProfile y=Mk();for(int i=0;i<70;i++)y.Record(S);T("history cap",y.GetHistory().Num()==50&&y.Total(L"runs")==70);}
 std::mt19937 r(1);int loaded=0;for(int i=0;i<4000;i++){std::string s=good;int n=1+r()%4;for(int k=0;k<n;k++){int a=r()%s.size();switch(r()%3){case 0:s[a]="{}[]\",:0x\\-e"[r()%12];break;case 1:s.erase(a,r()%40);break;default:s.insert(a,s.substr(r()%s.size(),r()%30));}if(s.empty())s="x";}
  FString t;W("fz",s);FFileHelper::LoadFileToString(t,L"fz");auto y=Mk();if(y.FromJson(t))loaded++;if(!Safe(y)){printf("BAD fuzz %d\n%s\n",i,s.c_str());return 1;}y.Record(S);auto z=Mk();if(!z.FromJson(y.ToJson())){printf("BAD fuzz resave %d\n",i);return 1;}}
 printf("fuzz 4000 ok, %d still loadable\n",loaded);
}
