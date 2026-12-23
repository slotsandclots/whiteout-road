// Runs WRStopSets.cpp over data/stop_sets.json: see check.sh
#include "ue.h"
#define MAX_int32 INT32_MAX
struct FMathToo : FMath { static double Exp(double X) { return exp(X); } static double Fmod(double A, double B) { return fmod(A, B); } };
#define FMath FMathToo
#include "WRStopSets.cpp"
#include "WRJson.cpp"
std::set<std::wstring> GHave; bool GHaveAll = true; int gErrors = 0;
static void Write(std::wostream& O, const FWRJ& J)
{
	switch (J.Type)
	{
	case FWRJ::EType::Null: O << L"null"; break;
	case FWRJ::EType::Bool: O << (J.bVal ? L"true" : L"false"); break;
	case FWRJ::EType::Num: O << J.Num; break;
	case FWRJ::EType::Str: O << L'"' << J.Str.s << L'"'; break;
	case FWRJ::EType::Arr: O << L'['; for (int32 i = 0; i < J.Arr.Num(); ++i) { if (i) { O << L','; } Write(O, J.Arr[i]); } O << L']'; break;
	default: O << L'{'; for (int32 i = 0; i < J.Keys.Num(); ++i) { if (i) { O << L','; } O << L'"' << J.Keys[i].s << L"\":"; Write(O, J.Vals[i]); } O << L'}';
	}
}
#define MUST(X) do { if (!(X)) { std::wcout << L"FAILED: " #X L"\n"; ++gErrors; } } while (0)
int main(int N, char** A) // data folder, where to write, a list of the models that are there (all, without one)
{
	const auto W = [](const char* S) { return FString(std::wstring(S, S + strlen(S))); };
	UWRGame::GData = W(A[1]);
	if (N > 3) { GHaveAll = false; std::ifstream F(A[3]); std::string L; while (F >> L) { GHave.insert(std::wstring(L.begin(), L.end())); } }
	AWRDirector D; UWRGame G; D.Game = &G;
	FWRJ Art; FWRJ::Load(W(A[1]) + TEXT("/scenes.json"), D.ScenesData); FWRJ::Load(W(A[1]) + TEXT("/art.json"), Art);
	D.WreckArt = Art[TEXT("wreck")]; D.Slots = Art[TEXT("environment")];
	const int32 V = D.WreckArt.Keys.IndexOfByKey(TEXT("vehicles")); // as InitRealScenes does it
	const FWRJ& Cars = D.ScenesData[TEXT("cars")];
	for (int32 i = 0; i < Cars.Keys.Num(); ++i) { SsPut(D.WreckArt.Vals[V], Cars.Keys[i], FWRJ(D.WreckArt.Vals[V][Cars.Vals[i][TEXT("like")].S()])); }
	D.RealSets.Add(TEXT("roadside"), nullptr);
	FWRJ Sets; if (!FWRJ::Load(W(A[1]) + TEXT("/stop_sets.json"), Sets)) { std::wcout << L"stop_sets.json cannot be read\n"; return 1; }
	std::wofstream O(A[2]); O << L"{\"0\":0";
	for (const FWRJ& S : Sets[TEXT("sets")].Vals)
	{
		for (const FString& E : S[TEXT("events")].Strings())
		{
			const FString Id = E.Replace(TEXT("*"), TEXT("_x"));
			D.PrepareStopSet(Id);
			const FString Stage = D.StopSetOf[Id];
			std::wcout << Id.s << L" -> " << (Stage.IsEmpty() ? L"plain" : Stage.s) << L"\n";
			if (Stage.IsEmpty()) { continue; }
			O << L",\"" << Id.s << L"\":"; Write(O, D.Built[Stage]);
			// it is seen as long as the event's title is on screen, and not a moment longer
			G.Seen.Reset(); G.Seen.Add(Id); FWRJ::Parse(TEXT("{\"title\":\"T\"}"), G.Ev); G.Screen.Title = TEXT("T"); MUST(D.StopSetNow() == Stage);
			D.bLeading = true; MUST(D.StopSetNow().IsEmpty()); D.bLeading = false; G.Screen.Title = TEXT("The map"); MUST(D.StopSetNow().IsEmpty());
			D.CurStage = Stage; int32 Mine = 0; double Last = -1.;
			for (const AWRDirector::FStopMove& M : D.StopMoves) { Mine += M.Stage == Stage; }
			MUST(Mine == S[TEXT("moves")].Len());
			for (int32 i = 0; i < 6000; ++i) { D.TickStopSet(0.1f); }
			for (const AWRDirector::FStopMove& M : D.StopMoves) { if (M.Stage == Stage) { Last = (M.Part.Get()->At + M.From * -1.).Size(); MUST(Last <= (M.Stop > 0. ? M.Stop : M.First + M.Every) + 0.01); } }
		}
	}
	O << L"}"; std::wcout << (gErrors ? L"FAULTS" : L"OK") << L"\n"; return gErrors ? 1 : 0;
}
