#include "WRCheckCommandlet.h"
#include "WRGame.h"
#include "WhiteoutRoad.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"

UWRCheckCommandlet::UWRCheckCommandlet()
{
	LogToConsole = true;
}

namespace
{
	// True if the text still holds a {token} that was never filled in.
	bool WRHasToken(const FString& T)
	{
		const int32 N = T.Len();
		for (int32 i = 0; i < N; ++i)
		{
			if (T[i] != '{') { continue; }
			int32 j = i + 1;
			while (j < N && ((T[j] >= 'a' && T[j] <= 'z') || (T[j] >= 'A' && T[j] <= 'Z'))) { ++j; }
			if (j > i + 1 && j < N && T[j] == '}') { return true; }
		}
		return false;
	}
}

int32 UWRCheckCommandlet::Main(const FString& Params)
{
	int32 Runs = 600;
	FParse::Value(*Params, TEXT("runs="), Runs);
	FString TracePath;
	FParse::Value(*Params, TEXT("trace="), TracePath);
	int32 TraceRuns = 300;
	FParse::Value(*Params, TEXT("traceRuns="), TraceRuns);

	FString Error;
	TSharedPtr<const FWRData> Data = UWRGame::LoadData(UWRGame::DefaultDataDir(), Error);
	if (!Data.IsValid())
	{
		UE_LOG(LogWhiteout, Error, TEXT("WRCheck: %s"), *Error);
		return 1;
	}

	FString OpeningId = TEXT("wreck");
	FParse::Value(*Params, TEXT("opening="), OpeningId);
	if (!Data->Openings.Contains(OpeningId))
	{
		UE_LOG(LogWhiteout, Error, TEXT("WRCheck: there is no opening_%s.json"), *OpeningId);
		return 1;
	}

	UWRGame* Game = NewObject<UWRGame>();
	Game->AddToRoot();

	TMap<FString, int32> Endings;
	TSet<FString> SeenEvents;
	TArray<FString> Problems;
	int64 Screens = 0;
	int32 Stuck = 0;
	FString Trace;
	// every traced run also goes into one profile (in memory only), so the unlock rules are compared too
	FWRProfile Profile;
	Profile.Init(Data->Unlocks, Data->Openings);

	for (int32 i = 1; i <= Runs; ++i)
	{
		const uint32 Seed = (uint32)i * 7919u;
		uint32 Policy = Seed ^ 0x9E3779B9u;
		const bool bTrace = !TracePath.IsEmpty() && i <= TraceRuns;
		// every other traced run remembers the ones before it, as in reference/trace.js
		FWRPast Recent;
		const bool bRecent = bTrace && i % 2 == 0 && Profile.Recent(Recent);
		// and what it has opened. Every eighth has everything locked, and a few pages of 1911, from none to all of them
		FWRKept Kept = Profile.Kept();
		if (i % 8 == 0)
		{
			Kept = FWRKept();
			for (const FWRJ& R : Data->Unlocks[TEXT("pools")].Arr) { Kept.Locked.Append(R[TEXT("items")].Strings()); }
			const TArray<FWRJ>& All = Data->Names1911[TEXT("pages")].Arr;
			for (int32 k = 0; k < (i / 8) % (All.Num() + 1); ++k) { Kept.Pages.Add(All[k][TEXT("id")].S()); }
		}
		Game->NewRun(Data, Seed, OpeningId, bRecent ? &Recent : nullptr, bTrace && i % 2 == 0 ? &Kept : nullptr);
		if (bTrace) { Trace += FString::Printf(TEXT("== seed %u\n"), Seed); }

		int32 Guard = 0;
		for (;;)
		{
			const FString Text = Game->DescribeScreen();
			++Screens;
			if (bTrace) { Trace += Text; }
			if (WRHasToken(Text) && Problems.Num() < 25)
			{
				Problems.Add(FString::Printf(TEXT("seed %u: unresolved token in screen '%s'"), Seed, *Game->GetScreen().Title));
			}
			if (Game->GetScreen().Type == EWRScreenType::Ending) { break; }
			if (++Guard > 500)
			{
				++Stuck;
				Problems.Add(FString::Printf(TEXT("seed %u: stuck on screen '%s'"), Seed, *Game->GetScreen().Title));
				break;
			}
			const FString Step = Game->AutoStep(Policy);
			if (bTrace) { Trace += Step + TEXT("\n"); }
			if (Step.StartsWith(TEXT("> !")))
			{
				++Stuck;
				Problems.Add(FString::Printf(TEXT("seed %u: %s on screen '%s'"), Seed, *Step, *Game->GetScreen().Title));
				break;
			}
		}
		if (bTrace && Game->GetScreen().Type == EWRScreenType::Ending)
		{
			const FWRRunSummary Sum = Game->GetSummary();
			const TArray<FString> Won = Profile.Record(Sum);
			uint32 Roll = Seed;
			Trace += Profile.Describe(Sum, Won, UWRGame::Mulberry(Roll));
		}
		Endings.FindOrAdd(Game->GetScreen().Type == EWRScreenType::Ending ? Game->GetScreen().Result : FString(TEXT("(did not finish)"))) += 1;
		for (const FString& Ev : Game->GetSeenEvents()) { SeenEvents.Add(Ev); }
	}

	{
		// what is written to the save file must read back as the same profile
		FWRProfile Again;
		Again.Init(Data->Unlocks, Data->Openings);
		if (!Again.FromJson(Profile.ToJson()) || Again.ToJson() != Profile.ToJson())
		{
			Problems.Add(TEXT("the save file does not read back as it was written"));
		}
	}

	Endings.KeySort([](const FString& A, const FString& B) { return A < B; });
	UE_LOG(LogWhiteout, Display, TEXT("WRCheck: opening %s, %d runs, %lld screens"), *OpeningId, Runs, Screens);
	for (const TPair<FString, int32>& E : Endings)
	{
		UE_LOG(LogWhiteout, Display, TEXT("WRCheck: ending %-16s %5d  (%.1f%%)"), *E.Key, E.Value, 100.0 * E.Value / FMath::Max(1, Runs));
	}
	UE_LOG(LogWhiteout, Display, TEXT("WRCheck: events seen %d (written ones: %d, the rest are built)"), SeenEvents.Num(), Data->Events.Len());
	UE_LOG(LogWhiteout, Display, TEXT("WRCheck: problems %d, runs that did not finish %d"), Problems.Num(), Stuck);
	for (const FString& Pb : Problems) { UE_LOG(LogWhiteout, Warning, TEXT("WRCheck:   %s"), *Pb); }

	if (!TracePath.IsEmpty())
	{
		const bool bSaved = FFileHelper::SaveStringToFile(Trace, *TracePath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogWhiteout, Display, TEXT("WRCheck: trace of %d runs %s %s"), FMath::Min(Runs, TraceRuns), bSaved ? TEXT("written to") : TEXT("FAILED to write to"), *TracePath);
	}

	Game->RemoveFromRoot();
	const bool bPass = Problems.Num() == 0 && Stuck == 0;
	UE_LOG(LogWhiteout, Display, TEXT("WRCheck: %s"), bPass ? TEXT("PASS") : TEXT("FAIL"));
	return bPass ? 0 : 1;
}
