#include "WRVoiceCommandlet.h"
#include "WRGame.h"
#include "WRLines.h"
#include "WhiteoutRoad.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

UWRVoiceCommandlet::UWRVoiceCommandlet()
{
	LogToConsole = true;
}

namespace
{
	struct FVoiceRow
	{
		FString Id, Text, Context;
		bool bDialogue = false, bTokens = false;
		TArray<FString> Speakers;
		struct FWording { FString Variant, Speaker, Text; };
		TArray<FWording> Wordings; // one for each speaker and final words
	};

	FString Csv(const FString& S) { return TEXT("\"") + S.Replace(TEXT("\""), TEXT("\"\"")) + TEXT("\""); }
}

int32 UWRVoiceCommandlet::Main(const FString& Params)
{
	int32 Runs = 3000;
	FParse::Value(*Params, TEXT("runs="), Runs);
	FString OutDir = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectDir(), TEXT(".."), TEXT("data")));
	FParse::Value(*Params, TEXT("out="), OutDir);

	FString Error;
	TSharedPtr<const FWRData> Data = UWRGame::LoadData(UWRGame::DefaultDataDir(), Error);
	if (!Data.IsValid()) { UE_LOG(LogWhiteout, Error, TEXT("WRVoice: %s"), *Error); return 1; }

	auto NamesOf = [](const FWRJ& People)
	{
		TMap<FString, FString> Out;
		for (const FWRJ& C : People.Arr) { Out.Add(C[TEXT("short")].S().ToLower(), C[TEXT("id")].S()); }
		return Out;
	};

	TArray<FString> Places;
	for (const FWRJ& N : Data->Map[TEXT("nodes")].Arr) { Places.Add(N[TEXT("name")].S()); for (const FWRJ& X : N[TEXT("places")].Arr) { Places.Add(X[TEXT("name")].S()); } }
	WRLines::SetPlaces(Places);
	int64 Readouts = 0;

	TMap<FString, FVoiceRow> Rows;
	TArray<FString> Order;
	auto Take = [&](const FWRLine& L, const FString& Context)
	{
		if (L.bReadout) { ++Readouts; return; }
		FVoiceRow* Row = Rows.Find(L.Id);
		if (!Row)
		{
			Row = &Rows.Add(L.Id);
			Row->Id = L.Id; Row->Text = L.Source.IsEmpty() ? L.Text : L.Source; Row->Context = Context; Row->bDialogue = L.bDialogue;
			Order.Add(L.Id);
		}
		Row->bTokens = Row->bTokens || L.bTokens;
		Row->Speakers.AddUnique(L.Speaker);
		if (L.bTokens && !Row->Wordings.ContainsByPredicate([&](const FVoiceRow::FWording& W) { return W.Variant == L.Variant && W.Speaker == L.Speaker; }))
		{
			Row->Wordings.Add({ L.Variant, L.Speaker, L.Text });
		}
	};

	// 1. what the game really says, with the ids it really looks for.
	// tools/voice_lines.js makes the list the voices are made from; this is the check that the list has all of it.
	UWRGame* Game = NewObject<UWRGame>();
	Game->AddToRoot();
	int64 Spoken = 0, WithTemplate = 0;
	// the wreck first, so its lines keep their place in the list; each opening knows only its own people, as the game does
	for (const FString& OpeningId : Data->OpeningIds)
	{
		const TMap<FString, FString> Crew = NamesOf(Data->Crews.FindChecked(OpeningId));
		for (int32 i = 1; i <= Runs; ++i)
		{
			const uint32 Seed = (uint32)i * 7919u;
			uint32 Policy = Seed ^ 0x9E3779B9u;
			Game->NewRun(Data, Seed, OpeningId);
			TMap<FString, FString> Names = Crew;
			if (!Game->GetGuest().IsNull()) { Names.Add(Game->GetGuest()[TEXT("short")].S().ToLower(), Game->GetGuest()[TEXT("id")].S()); }
			for (int32 Guard = 0; Guard < 500; ++Guard)
			{
				const FWRScreen& S = Game->GetScreen();
				if (S.Type == EWRScreenType::Ending)
				{
					for (int32 Step = 0; Step < WRLines::EndingSteps(S); ++Step)
					{
						for (const FString& P : WRLines::EndingParas(S, Step))
						{
							for (const FWRLine& L : WRLines::Split(P, Game->FindTemplate(P), Names)) { Take(L, TEXT("Ending: ") + S.Title); ++Spoken; }
						}
					}
					break;
				}
				for (const FString& P : S.Paras)
				{
					const FString Template = Game->FindTemplate(P);
					for (const FWRLine& L : WRLines::Split(P, Template, Names)) { Take(L, S.Title); ++Spoken; if (!Template.IsEmpty()) { ++WithTemplate; } }
				}
				Game->AutoStep(Policy);
			}
		}
	}
	Game->RemoveFromRoot();

	// 2. write
	FString Lines = TEXT("id,speaker,kind,names_filled_in,wordings,context,text\r\n");
	FString Variants = TEXT("id,variant,speaker,text\r\n");
	TMap<FString, int32> PerSpeaker;
	int32 TokenLines = 0, VariantCount = 0;
	for (const FString& Id : Order)
	{
		FVoiceRow& R = Rows[Id];
		R.Speakers.Sort();
		for (const FString& S : R.Speakers) { PerSpeaker.FindOrAdd(S)++; }
		if (R.bTokens) { ++TokenLines; }
		Lines += FString::Printf(TEXT("%s,%s,%s,%s,%d,%s,%s\r\n"), *R.Id, *FString::Join(R.Speakers, TEXT("+")), R.bDialogue ? TEXT("speech") : TEXT("narration"), R.bTokens ? TEXT("yes") : TEXT("no"),
			R.bTokens ? R.Wordings.Num() : 1, *Csv(R.Context), *Csv(R.Text));
		for (const FVoiceRow::FWording& W : R.Wordings)
		{
			++VariantCount;
			Variants += FString::Printf(TEXT("%s,%s,%s,%s\r\n"), *R.Id, *W.Variant, *W.Speaker, *Csv(W.Text));
		}
	}
	const FString LinesPath = FPaths::Combine(OutDir, TEXT("voice_lines.csv")), VariantsPath = FPaths::Combine(OutDir, TEXT("voice_variants.csv"));
	const bool bOk = FFileHelper::SaveStringToFile(Lines, *LinesPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
		&& FFileHelper::SaveStringToFile(Variants, *VariantsPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d runs, %lld lines shown, %lld of them status read-outs that are not voiced"), Runs, Spoken, Readouts);
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d different lines"), Order.Num());
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d lines have names filled in at runtime; they came out in %d different wordings"), TokenLines, VariantCount);
	PerSpeaker.KeySort([](const FString& A, const FString& B) { return A < B; });
	for (const TPair<FString, int32>& S : PerSpeaker) { UE_LOG(LogWhiteout, Display, TEXT("WRVoice: speaker %-10s %d"), *S.Key, S.Value); }
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %s %s and %s"), bOk ? TEXT("wrote") : TEXT("COULD NOT WRITE"), *LinesPath, *VariantsPath);
	return bOk ? 0 : 1;
}
