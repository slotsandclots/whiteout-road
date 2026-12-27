// What is kept between runs. The rules follow reference/profile.js function by function.
#include "WRProfile.h"
#include "WhiteoutRoad.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	const TCHAR* WRCounters[] = { TEXT("runs"), TEXT("arrived"), TEXT("alone"), TEXT("fever"), TEXT("emptyTank"), TEXT("saved"), TEXT("ledger"), TEXT("walked"), TEXT("woken"), TEXT("stranded"), TEXT("pages") };

	bool WRReachedCoast(const FString& Result) { return Result == TEXT("arrived") || Result == TEXT("what_you_ate") || Result == TEXT("one_over") || Result == TEXT("one_short") || Result == TEXT("save_a_seat") || Result == TEXT("everybody_answers"); }

	FString WRQuote(const FString& S)
	{
		FString Out = TEXT("\"");
		for (int32 i = 0; i < S.Len(); ++i)
		{
			const TCHAR C = S[i];
			if (C == '"' || C == '\\') { Out.AppendChar('\\'); Out.AppendChar(C); }
			else if (C == '\n') { Out += TEXT("\\n"); }
			else if (C >= 32) { Out.AppendChar(C); }
		}
		return Out + TEXT("\"");
	}
	FString WRQuoteList(const TArray<FString>& List)
	{
		TArray<FString> Bits;
		for (const FString& S : List) { Bits.Add(WRQuote(S)); }
		return TEXT("[") + FString::Join(Bits, TEXT(", ")) + TEXT("]");
	}
	int32 WRCount(const FWRJ& J) { return FMath::Max(0, J.I()); }
}

void FWRProfile::Init(const FWRJ& InRules, const TMap<FString, FWRJ>& InOpenings)
{
	Rules = &InRules;
	Files = &InOpenings;
	Unlocked.Reset(); Totals.Reset(); Openings.Reset(); History.Reset(); Found.Reset(); Opened.Reset(); Pages.Reset();
	Refresh();
}

TArray<FString> FWRProfile::Ids() const
{
	TArray<FString> Out;
	for (const FWRJ& R : (*Rules)[TEXT("openings")].Arr) { if (Files->Contains(R[TEXT("id")].S())) { Out.Add(R[TEXT("id")].S()); } }
	return Out;
}

FString FWRProfile::Title(const FString& Id) const
{
	const FWRJ* O = Files->Find(Id);
	return O ? (*O)[TEXT("title")].S() : Id;
}

bool FWRProfile::Met(const FWRJ& R) const
{
	if (R[TEXT("id")].S() == (*Rules)[TEXT("first")].S()) { return true; }
	if (R[TEXT("after")].Truthy() && Total(TEXT("runs")) >= R[TEXT("after")].I()) { return true; }
	const FWRJ& When = R[TEXT("when")];
	if (!When.IsObj()) { return false; }
	for (int32 i = 0; i < When.Keys.Num(); ++i) { if (Total(When.Keys[i]) < When.Vals[i].I()) { return false; } }
	return true;
}

TArray<FString> FWRProfile::Refresh()
{
	TArray<FString> Won;
	for (const FString& Id : Ids()) { if (!Unlocked.Contains(Id) && Met(Rule(Id))) { Won.Add(Id); } }
	Unlocked.Append(Won);
	News.Reset();
	for (const FWRJ& R : (*Rules)[TEXT("pools")].Arr) { if (!Opened.Contains(R[TEXT("id")].S()) && Met(R)) { News.Add(R[TEXT("id")].S()); } }
	Opened.Append(News);
	return Won;
}

TArray<FString> FWRProfile::Record(const FWRRunSummary& S)
{
	const bool bHome = WRReachedCoast(S.Result) || (*Rules)[TEXT("inland")].Includes(S.Result);
	auto Add = [this](const TCHAR* Key, int32 N) { Totals.FindOrAdd(FString(Key)) += N; };
	Add(TEXT("runs"), 1); Add(TEXT("ledger"), S.Ledger); Add(TEXT("fever"), S.Fever);
	if (S.bEmptyTank) { Add(TEXT("emptyTank"), 1); }
	Add(TEXT("walked"), S.Walked); Add(TEXT("woken"), S.Woken);
	if (S.Result == TEXT("starved") || S.Result == TEXT("out_of_gas")) { Add(TEXT("stranded"), 1); }
	for (const FString& Id : S.Pages) { Pages.AddUnique(Id); } // kept however the run ended
	Totals.Add(TEXT("pages"), Pages.Num());
	if (bHome)
	{
		Add(TEXT("arrived"), 1); Add(TEXT("saved"), S.Alive.Num());
		if (!S.Alive.Num()) { Add(TEXT("alone"), 1); }
	}
	FWROpeningStats& O = Openings.FindOrAdd(S.Opening);
	O.Plays += 1;
	if (bHome) { O.Arrived += 1; O.Best = FMath::Max(O.Best, S.Alive.Num()); }
	Found.AddUnique(S.Result);
	History.Add(S);
	while (History.Num() > (*Rules)[TEXT("historyMax")].I()) { History.RemoveAt(0); }
	return Refresh();
}

int32 FWRProfile::EndingsFound() const
{
	int32 N = 0;
	for (const FString& Id : (*Rules)[TEXT("results")].Keys) { N += Found.Contains(Id) ? 1 : 0; }
	return N;
}

bool FWRProfile::Recent(FWRPast& Out) const
{
	Out.Ago.Reset(); Out.Found = Found;
	for (int32 i = History.Num() - 1; i >= 0; --i)
	{
		for (const FString& Id : History[i].Events) { if (!Out.Ago.Contains(Id)) { Out.Ago.Add(Id, History.Num() - 1 - i); } }
	}
	return History.Num() > 0;
}

FWRKept FWRProfile::Kept() const
{
	FWRKept Out;
	for (const FWRJ& R : (*Rules)[TEXT("pools")].Arr) { if (!Opened.Contains(R[TEXT("id")].S())) { Out.Locked.Append(R[TEXT("items")].Strings()); } }
	Out.Pages = Pages;
	return Out;
}

FString FWRProfile::PickRandom(double Roll) const
{
	TArray<FString> List;
	for (const FString& Id : Ids()) { if (Unlocked.Contains(Id)) { List.Add(Id); } }
	if (!List.Num()) { return (*Rules)[TEXT("first")].S(); }
	if (List.Num() > 1 && History.Num()) { List.Remove(History.Last().Opening); }
	TArray<double> Weights;
	double T = 0.0;
	for (const FString& Id : List) { Weights.Add(1.0 / (1 + Stats(Id).Plays)); T += Weights.Last(); }
	T *= Roll;
	for (int32 i = 0; i < List.Num(); ++i)
	{
		T -= Weights[i];
		if (T < 0) { return List[i]; }
	}
	return List.Last();
}

FString FWRProfile::Hint(const FString& Id) const
{
	const FWRJ* O = Files->Find(Id);
	const FString Text = O ? (*O)[TEXT("unlock")].S() : FString();
	const FWRJ& After = Rule(Id)[TEXT("after")];
	if (!After.Truthy()) { return Text; }
	return FString::Printf(TEXT("%s, or finish %d runs (%d so far)"), *Text, After.I(), FMath::Min(Total(TEXT("runs")), After.I()));
}

FString FWRProfile::Line(const FWRRunSummary& S) const
{
	const bool bHome = WRReachedCoast(S.Result) || (*Rules)[TEXT("inland")].Includes(S.Result);
	const FWRJ& Known = (*Rules)[TEXT("results")][S.Result];
	FString Out = Known.Truthy() ? Known.S() : S.Result;
	// these say themselves where it was, or never got to the place the car was driving to
	static const TArray<FString> NoPlace = { TEXT("you_stayed"), TEXT("the_gap"), TEXT("too_late"), TEXT("everyone_but_you"), TEXT("all_home"), TEXT("mr_pell"), TEXT("the_lamplight"), TEXT("the_names"), TEXT("it_sleeps"), TEXT("by_name"), TEXT("the_ice") };
	if (!bHome && !NoPlace.Contains(S.Result)) { Out += TEXT(" at ") + S.Place; }
	if (!bHome) { Out += FString::Printf(TEXT(", day %d"), S.Day); }
	Out += TEXT(". ");
	if (bHome) { Out += (S.Alive.Num() ? TEXT("With ") + FString::Join(S.Alive, TEXT(", ")) : FString(TEXT("Alone"))) + TEXT(". "); }
	return Out + FString::Printf(TEXT("%d in the ledger."), S.Ledger);
}

FString FWRProfile::Describe(const FWRRunSummary& S, const TArray<FString>& Won, double Roll) const
{
	FString Out = FString::Printf(TEXT("Y:%s|%lld|%s|%d|%s|%s|%d|%d|%d\n"), *S.Opening, S.Seed, *S.Result, S.Day, *S.Place, *FString::Join(S.Alive, TEXT(",")), S.Ledger, S.Fever, S.bEmptyTank ? 1 : 0);
	Out += TEXT("YH:") + Line(S) + TEXT("\n");
	Out += TEXT("YW:") + FString::Join(Won, TEXT(",")) + TEXT("\n");
	TArray<FString> Bits;
	for (const TCHAR* K : WRCounters) { Bits.Add(FString::FromInt(Total(K))); }
	Out += FString::Printf(TEXT("YT:%s|%s|%d|%d/%d\n"), *FString::Join(Bits, TEXT(",")), *FString::Join(Unlocked, TEXT(",")), History.Num(), EndingsFound(), EndingsAll());
	Out += FString::Printf(TEXT("YP:%s|%s|%s|%d|%d\n"), *FString::Join(Opened, TEXT(",")), *FString::Join(News, TEXT(",")), *FString::Join(Pages, TEXT(",")), S.Walked, S.Woken);
	Out += TEXT("YR:") + PickRandom(Roll) + TEXT("\n");
	for (const FString& Id : Ids()) { if (!Unlocked.Contains(Id)) { Out += FString::Printf(TEXT("YL:%s|%s\n"), *Id, *Hint(Id)); } }
	return Out;
}

// ------------------------------------------------------------------ the save file

FString FWRProfile::DefaultPath()
{
	return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("SaveGames"), TEXT("WhiteoutRoad.json"));
}

FString FWRProfile::ToJson() const
{
	FString Out = TEXT("{\n\"version\": 1,\n\"unlocked\": ") + WRQuoteList(Unlocked) + TEXT(",\n\"totals\": {");
	TArray<FString> Bits;
	for (const TCHAR* K : WRCounters) { Bits.Add(FString::Printf(TEXT("%s: %d"), *WRQuote(K), Total(K))); }
	Out += FString::Join(Bits, TEXT(", ")) + TEXT("},\n\"openings\": {");
	Bits.Reset();
	for (const TPair<FString, FWROpeningStats>& O : Openings)
	{
		Bits.Add(FString::Printf(TEXT("%s: {\"plays\": %d, \"arrived\": %d, \"best\": %d}"), *WRQuote(O.Key), O.Value.Plays, O.Value.Arrived, O.Value.Best));
	}
	Out += FString::Join(Bits, TEXT(", ")) + TEXT("},\n\"endings\": ") + WRQuoteList(Found) + TEXT(",\n\"opened\": ") + WRQuoteList(Opened) + TEXT(",\n\"pages\": ") + WRQuoteList(Pages) + TEXT(",\n\"history\": [\n");
	Bits.Reset();
	for (const FWRRunSummary& S : History)
	{
		FString One = FString::Printf(TEXT("{\"opening\": %s, \"seed\": %lld, \"result\": %s, "), *WRQuote(S.Opening), S.Seed, *WRQuote(S.Result));
		One += FString::Printf(TEXT("\"day\": %d, \"place\": %s, \"alive\": %s, "), S.Day, *WRQuote(S.Place), *WRQuoteList(S.Alive));
		One += FString::Printf(TEXT("\"ledger\": %d, \"fever\": %d, \"emptyTank\": %s, \"events\": %s, \"date\": %s}"), S.Ledger, S.Fever, S.bEmptyTank ? TEXT("true") : TEXT("false"), *WRQuoteList(S.Events), *WRQuote(S.Date));
		Bits.Add(One);
	}
	return Out + FString::Join(Bits, TEXT(",\n")) + TEXT("\n]\n}\n");
}

bool FWRProfile::FromJson(const FString& Text)
{
	FWRJ J;
	if (!FWRJ::Parse(Text, J) || !J.IsObj() || J[TEXT("version")].I() < 1 || !J[TEXT("totals")].IsObj()) { return false; }
	Unlocked.Reset(); Totals.Reset(); Openings.Reset(); History.Reset(); Found.Reset(); Opened.Reset(); Pages.Reset();
	// an opening whose file is missing today stays unlocked for the day it is back
	for (const FString& Id : J[TEXT("unlocked")].Strings()) { if (!Id.IsEmpty()) { Unlocked.AddUnique(Id); } }
	for (const TCHAR* K : WRCounters) { Totals.Add(FString(K), WRCount(J[TEXT("totals")][K])); }
	const FWRJ& Os = J[TEXT("openings")];
	for (int32 i = 0; i < Os.Keys.Num(); ++i)
	{
		FWROpeningStats O;
		O.Plays = WRCount(Os.Vals[i][TEXT("plays")]); O.Arrived = WRCount(Os.Vals[i][TEXT("arrived")]); O.Best = WRCount(Os.Vals[i][TEXT("best")]);
		Openings.Add(Os.Keys[i], O);
	}
	for (const FString& Id : J[TEXT("endings")].Strings()) { if (!Id.IsEmpty()) { Found.AddUnique(Id); } }
	for (const FWRJ& H : J[TEXT("history")].Arr)
	{
		FWRRunSummary S;
		S.Opening = H[TEXT("opening")].S(); S.Seed = (int64)H[TEXT("seed")].N(); S.Result = H[TEXT("result")].S();
		S.Day = WRCount(H[TEXT("day")]); S.Place = H[TEXT("place")].S(); S.Alive = H[TEXT("alive")].Strings();
		S.Ledger = WRCount(H[TEXT("ledger")]); S.Fever = WRCount(H[TEXT("fever")]); S.bEmptyTank = H[TEXT("emptyTank")].Truthy(); S.Events = H[TEXT("events")].Strings(); S.Date = H[TEXT("date")].S();
		History.Add(S);
		if (!S.Result.IsEmpty()) { Found.AddUnique(S.Result); } // a file from before the endings were kept
	}
	// not in files from before Dec 23 2026: then nothing is open yet, and the totals open what they have earned
	for (const FString& Id : J[TEXT("opened")].Strings()) { if (!Id.IsEmpty()) { Opened.AddUnique(Id); } }
	for (const FString& Id : J[TEXT("pages")].Strings()) { if (!Id.IsEmpty()) { Pages.AddUnique(Id); } }
	Totals.Add(TEXT("pages"), Pages.Num());
	Refresh(); // the rules may have changed since it was written
	return true;
}

bool FWRProfile::Load(const FString& Path)
{
	for (const FString& Try : { Path, Path + TEXT(".bak") })
	{
		FString Text;
		if (!FPaths::FileExists(Try) || !FFileHelper::LoadFileToString(Text, *Try)) { continue; }
		if (FromJson(Text)) { return true; }
		UE_LOG(LogWhiteout, Warning, TEXT("The save file %s is damaged."), *Try);
		// keep it aside instead of writing over it
		IFileManager::Get().Move(*(Try + TEXT(".damaged")), *Try, true);
	}
	return false;
}

bool FWRProfile::Save(const FString& Path) const
{
	IFileManager& Disk = IFileManager::Get();
	const FString New = Path + TEXT(".new");
	Disk.MakeDirectory(*FPaths::GetPath(Path), true);
	if (!FFileHelper::SaveStringToFile(ToJson(), *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) { return false; }
	if (FPaths::FileExists(Path)) { Disk.Move(*(Path + TEXT(".bak")), *Path, true); }
	return Disk.Move(*Path, *New, true);
}
