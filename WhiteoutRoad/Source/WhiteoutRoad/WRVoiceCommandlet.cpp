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
		bool bDialogue = false, bTokens = false, bMet = false;
		TMap<FString, int32> Speakers;
		TMap<FString, TPair<FString, FString>> Variants; // variant -> (speaker, final words)
	};

	FString Csv(const FString& S) { return TEXT("\"") + S.Replace(TEXT("\""), TEXT("\"\"")) + TEXT("\""); }

	// Text a person reads or hears, as opposed to labels, hints and rule descriptions.
	void WalkText(const FWRJ& V, const FString& Key, TArray<FString>& Out)
	{
		static const TCHAR* Skip[] = { TEXT("label"), TEXT("hint"), TEXT("desc"), TEXT("notes"), TEXT("role"), TEXT("name"), TEXT("id"), TEXT("short"), TEXT("stage"), TEXT("cine") };
		if (V.Type == FWRJ::EType::Str)
		{
			for (const TCHAR* K : Skip) { if (Key == K) { return; } }
			const FString S = V.S();
			if (S.Len() > 24 && S.Contains(TEXT(" "))) { Out.Add(S); }
		}
		else if (V.Type == FWRJ::EType::Arr) { for (const FWRJ& X : V.Arr) { WalkText(X, Key, Out); } }
		else if (V.Type == FWRJ::EType::Obj) { for (int32 i = 0; i < V.Keys.Num(); ++i) { WalkText(V.Vals[i], V.Keys[i], Out); } }
	}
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
	for (const FWRJ& N : Data->Map[TEXT("nodes")].Arr) { Places.Add(N[TEXT("name")].S()); }
	WRLines::SetPlaces(Places);
	int64 Readouts = 0;

	TMap<FString, FVoiceRow> Rows;
	TArray<FString> Order;
	auto Take = [&](const FWRLine& L, const FString& Context, bool bMet)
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
		Row->bMet = Row->bMet || bMet;
		if (bMet || !Row->Speakers.Num()) { Row->Speakers.FindOrAdd(L.Speaker)++; }
		if (bMet && L.bTokens && !Row->Variants.Contains(L.Variant)) { Row->Variants.Add(L.Variant, TPair<FString, FString>(L.Speaker, L.Text)); }
	};

	// 1. what the game really says, with the ids it really looks for
	UWRGame* Game = NewObject<UWRGame>();
	Game->AddToRoot();
	int64 Spoken = 0, WithTemplate = 0;
	// the wreck first, so its lines keep their place in the list; each opening knows only its own people, as the game does
	for (const FString& OpeningId : Data->OpeningIds)
	{
		const TMap<FString, FString> Names = NamesOf(Data->Crews.FindChecked(OpeningId));
		for (int32 i = 1; i <= Runs; ++i)
		{
			const uint32 Seed = (uint32)i * 7919u;
			uint32 Policy = Seed ^ 0x9E3779B9u;
			Game->NewRun(Data, Seed, OpeningId);
			for (int32 Guard = 0; Guard < 500; ++Guard)
			{
				const FWRScreen& S = Game->GetScreen();
				if (S.Type == EWRScreenType::Ending)
				{
					for (int32 Step = 0; Step < WRLines::EndingSteps(S); ++Step)
					{
						for (const FString& P : WRLines::EndingParas(S, Step))
						{
							for (const FWRLine& L : WRLines::Split(P, Game->FindTemplate(P), Names)) { Take(L, TEXT("Ending: ") + S.Title, true); ++Spoken; }
						}
					}
					break;
				}
				for (const FString& P : S.Paras)
				{
					const FString Template = Game->FindTemplate(P);
					for (const FWRLine& L : WRLines::Split(P, Template, Names)) { Take(L, S.Title, true); ++Spoken; if (!Template.IsEmpty()) { ++WithTemplate; } }
				}
				Game->AutoStep(Policy);
			}
		}
	}
	Game->RemoveFromRoot();
	const int32 MetCount = Order.Num();

	// 2. lines written in the data that those runs never reached
	struct FFile { const FWRJ* Json; FString Name; const FWRJ* People; };
	TArray<FFile> Files;
	Files.Add({ &Data->Openings.FindChecked(TEXT("wreck")), TEXT("opening"), &Data->Companions });
	Files.Add({ &Data->Events, TEXT("events"), &Data->Companions });
	Files.Add({ &Data->Companions, TEXT("companions"), &Data->Companions });
	Files.Add({ &Data->Scavenge, TEXT("scavenge"), &Data->Companions });
	for (const FString& OpeningId : Data->OpeningIds)
	{
		// an opening's file holds its crew too, so this covers the new people's lines
		if (OpeningId != TEXT("wreck")) { Files.Add({ &Data->Openings.FindChecked(OpeningId), TEXT("opening_") + OpeningId, &Data->Crews.FindChecked(OpeningId) }); }
	}
	for (const FFile& F : Files)
	{
		const TMap<FString, FString> Names = NamesOf(*F.People);
		TArray<FString> Texts;
		WalkText(*F.Json, FString(), Texts);
		for (const FString& T : Texts)
		{
			for (FWRLine L : WRLines::Split(T, T, Names))
			{
				if (L.bDialogue) { L.Speaker = WRLines::TemplateSpeaker(T, Names); }
				Take(L, FString::Printf(TEXT("%s.json (not met in the test runs)"), *F.Name), false);
			}
		}
	}

	// 3. write
	FString Lines = TEXT("id,speaker,kind,names_filled_in,wordings,context,text\r\n");
	FString Variants = TEXT("id,variant,speaker,text\r\n");
	TMap<FString, int32> PerSpeaker;
	int32 TokenLines = 0, VariantCount = 0, DataOnly = 0;
	for (const FString& Id : Order)
	{
		FVoiceRow& R = Rows[Id];
		FString Speaker;
		if (R.Speakers.Num() == 1) { for (const TPair<FString, int32>& S : R.Speakers) { Speaker = S.Key; } }
		else { Speaker = TEXT("varies"); }
		PerSpeaker.FindOrAdd(Speaker)++;
		if (R.bTokens) { ++TokenLines; }
		if (!R.bMet) { ++DataOnly; }
		Lines += FString::Printf(TEXT("%s,%s,%s,%s,%d,%s,%s\r\n"), *R.Id, *Speaker, R.bDialogue ? TEXT("speech") : TEXT("narration"), R.bTokens ? TEXT("yes") : TEXT("no"),
			R.bTokens ? R.Variants.Num() : 1, *Csv(R.Context), *Csv(R.Text));
		for (const TPair<FString, TPair<FString, FString>>& V : R.Variants)
		{
			++VariantCount;
			Variants += FString::Printf(TEXT("%s,%s,%s,%s\r\n"), *R.Id, *V.Key, *V.Value.Key, *Csv(V.Value.Value));
		}
	}
	const FString LinesPath = FPaths::Combine(OutDir, TEXT("voice_lines.csv")), VariantsPath = FPaths::Combine(OutDir, TEXT("voice_variants.csv"));
	const bool bOk = FFileHelper::SaveStringToFile(Lines, *LinesPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
		&& FFileHelper::SaveStringToFile(Variants, *VariantsPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);

	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d runs, %lld lines shown, %lld of them status read-outs that are not voiced"), Runs, Spoken, Readouts);
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d different lines (%d met in play, %d only in the data files)"), Order.Num(), MetCount, DataOnly);
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %d lines have names filled in at runtime; they came out in %d different wordings"), TokenLines, VariantCount);
	PerSpeaker.KeySort([](const FString& A, const FString& B) { return A < B; });
	for (const TPair<FString, int32>& S : PerSpeaker) { UE_LOG(LogWhiteout, Display, TEXT("WRVoice: speaker %-10s %d"), *S.Key, S.Value); }
	UE_LOG(LogWhiteout, Display, TEXT("WRVoice: %s %s and %s"), bOk ? TEXT("wrote") : TEXT("COULD NOT WRITE"), *LinesPath, *VariantsPath);
	return bOk ? 0 : 1;
}
