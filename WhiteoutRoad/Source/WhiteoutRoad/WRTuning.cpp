#include "WRTuning.h"
#include "WhiteoutRoad.h"
#include "WRGame.h"
#include "HAL/FileManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace
{
	bool TuSame(double A, double B) { return FMath::Abs(A - B) < 1.e-6; }

	double TuNum(const FWRJ& J, const TCHAR* Key, double Default) { return J.Has(Key) ? J[Key].N() : Default; }

	/** Shortest text that reads back as the number a person set. */
	FString TuText(double V)
	{
		FString S = FString::Printf(TEXT("%.5f"), V);
		while (S.EndsWith(TEXT("0"))) { S = S.Left(S.Len() - 1); }
		if (S.EndsWith(TEXT("."))) { S = S.Left(S.Len() - 1); }
		return S == TEXT("-0") ? FString(TEXT("0")) : S;
	}
}

bool FWRTuning::Init(const FString& KnobFile, FWRData* InData)
{
	Data = InData;
	Tabs.Reset(); Changes.Reset();
	FWRJ J;
	if (!FWRJ::Load(KnobFile, J)) { UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: could not read %s."), *KnobFile); return false; }
	bButton = J[TEXT("button")].Truthy();
	for (const FWRJ& T : J[TEXT("tabs")].Arr)
	{
		FWRKnobTab Tab;
		Tab.Name = T[TEXT("name")].S(); Tab.Panel = T[TEXT("panel")].S();
		for (const FWRJ& G : T[TEXT("groups")].Arr)
		{
			FWRKnobGroup Group;
			Group.Name = G[TEXT("name")].S(); Group.Note = G[TEXT("note")].S();
			for (const FWRJ& N : G[TEXT("knobs")].Arr)
			{
				FWRKnob K;
				K.Label = N[TEXT("label")].S(); K.Hint = N[TEXT("hint")].S(); K.Path = N[TEXT("path")].S();
				K.bSwitch = N[TEXT("switch")].Truthy();
				K.Min = TuNum(N, TEXT("min"), 0.0); K.Max = TuNum(N, TEXT("max"), 1.0);
				K.Step = K.bSwitch ? 1.0 : TuNum(N, TEXT("step"), 0.1); K.Default = TuNum(N, TEXT("default"), 1.0);
				if (K.Path.Contains(TEXT("/")) && !IsData(K.Path)) { UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: nothing in the data at '%s'."), *K.Path); continue; }
				Group.Knobs.Add(K);
			}
			Tab.Groups.Add(Group);
		}
		Tabs.Add(Tab);
	}
	return Tabs.Num() > 0;
}

FWRJ* FWRTuning::Find(const FString& Path) const
{
	TArray<FString> Steps;
	Path.ParseIntoArray(Steps, TEXT("/"));
	if (!Data || Steps.Num() < 2) { return nullptr; }
	FWRJ* At = nullptr;
	if (Steps[0] == TEXT("config")) { At = &Data->Config; }
	else if (Steps[0] == TEXT("scavenge")) { At = &Data->Scavenge; }
	else if (Steps[0] == TEXT("map")) { At = &Data->Map; }
	else if (Steps[0] == TEXT("parts")) { At = &Data->Parts; }
	else if (Steps[0] == TEXT("ending")) { At = &Data->Ending; }
	else if (Steps[0] == TEXT("names1911")) { At = &Data->Names1911; }
	else if (Steps[0] == TEXT("places")) { At = &Data->Places; }
	else if (Steps[0] == TEXT("events")) { At = &Data->Events; }
	else if (Steps[0].StartsWith(TEXT("opening_"))) { At = Data->Openings.Find(Steps[0].Mid(8)); }
	for (int32 i = 1; At && i < Steps.Num(); ++i)
	{
		FWRJ* Next = nullptr;
		for (int32 k = 0; !Next && k < At->Keys.Num(); ++k) { if (At->Keys[k].Equals(Steps[i], ESearchCase::CaseSensitive)) { Next = &At->Vals[k]; } }
		for (int32 k = 0; !Next && k < At->Arr.Num(); ++k) { if ((At->Arr[k])[TEXT("id")].S().Equals(Steps[i], ESearchCase::CaseSensitive)) { Next = &At->Arr[k]; } }
		if (!Next && At->IsArr() && Steps[i].IsNumeric() && At->Arr.IsValidIndex(FCString::Atoi(*Steps[i]))) { Next = &At->Arr[FCString::Atoi(*Steps[i])]; }
		At = Next;
	}
	return At && At->Type == FWRJ::EType::Num ? At : nullptr;
}

double FWRTuning::Original(const FString& Path, double Default) const
{
	if (const FChange* C = Changes.Find(Path)) { return C->Was; }
	const FWRJ* J = Find(Path);
	return J ? J->Num : Default;
}

double FWRTuning::Shown(const FWRKnob& K) const
{
	return Get(K.Path, Original(K.Path, K.Default));
}

void FWRTuning::Set(const FString& Path, double Value, double Default)
{
	FWRJ* J = Find(Path);
	const double Was = Original(Path, Default);
	if (J) { J->Num = Value; }
	if (TuSame(Value, Was)) { Changes.Remove(Path); if (J) { J->Num = Was; } return; }
	FChange C;
	C.Value = Value; C.Was = Was;
	Changes.Add(Path, C);
}

void FWRTuning::Reset(const FString& Path)
{
	if (const FChange* C = Changes.Find(Path)) { if (FWRJ* J = Find(Path)) { J->Num = C->Was; } }
	Changes.Remove(Path);
}

void FWRTuning::ResetAll()
{
	for (const TPair<FString, FChange>& C : Changes) { if (FWRJ* J = Find(C.Key)) { J->Num = C.Value.Was; } }
	Changes.Reset();
}

bool FWRTuning::ChangesRules() const
{
	for (const TPair<FString, FChange>& C : Changes) { if (IsData(C.Key)) { return true; } }
	return false;
}

FString FWRTuning::Describe() const
{
	FString Out;
	for (const TPair<FString, FChange>& C : Changes) { Out += FString::Printf(TEXT("%s: %s -> %s\n"), *C.Key, *TuText(C.Value.Was), *TuText(C.Value.Value)); }
	return Out;
}

// ------------------------------------------------------------------ the file

FString FWRTuning::ToJson() const
{
	TArray<FString> Bits;
	for (const TPair<FString, FChange>& C : Changes) { Bits.Add(FString::Printf(TEXT("\"%s\": [%s, %s]"), *C.Key, *TuText(C.Value.Value), *TuText(C.Value.Was))); }
	return TEXT("{\n\"version\": 1,\n\"note\": \"Changes made in the debug menu: [new value, value in the game's files]. Delete this file to undo them all.\",\n\"values\": {\n")
		+ FString::Join(Bits, TEXT(",\n")) + TEXT("\n}\n}\n");
}

bool FWRTuning::FromJson(const FString& Text, int32* OutLost)
{
	FWRJ J;
	if (!FWRJ::Parse(Text, J) || J[TEXT("version")].I() < 1 || !J[TEXT("values")].IsObj()) { return false; }
	ResetAll();
	int32 Lost = 0;
	const FWRJ& V = J[TEXT("values")];
	for (int32 i = 0; i < V.Keys.Num(); ++i)
	{
		const FString& Path = V.Keys[i];
		const FWRJ& Pair = V.Vals[i];
		if (Pair.Len() != 2 || Pair[0].Type != FWRJ::EType::Num || Pair[1].Type != FWRJ::EType::Num) { ++Lost; continue; }
		const double Value = Pair[0].N(), Was = Pair[1].N();
		// places and shots ("scenes/...", "shot/...", "voice/...") are not in the data files the rules read, so they are only kept
		const bool bOurs = !Path.Contains(TEXT("/")) || Path.StartsWith(TEXT("scenes/")) || Path.StartsWith(TEXT("shot/")) || Path.StartsWith(TEXT("voice/"));
		const FWRJ* Now = Find(Path);
		// an outcome is found by its number in the list. If the list has changed since, the change could land on another outcome
		if ((!bOurs && !Now) || (Now && Path.Contains(TEXT("/outcomes/")) && !TuSame(Now->Num, Was) && !TuSame(Now->Num, Value)))
		{
			UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: the change of '%s' no longer fits the data and was left out."), *Path);
			++Lost;
			continue;
		}
		Set(Path, Value, Was);
	}
	if (OutLost) { *OutLost = Lost; }
	return true;
}

bool FWRTuning::Load(const FString& Path)
{
	FString Text;
	if (!FPaths::FileExists(Path) || !FFileHelper::LoadFileToString(Text, *Path)) { return false; }
	if (FromJson(Text)) { return true; }
	UE_LOG(LogWhiteout, Warning, TEXT("Debug menu: the file %s is damaged. It was put aside as .damaged."), *Path);
	IFileManager::Get().Move(*(Path + TEXT(".damaged")), *Path, true);
	return false;
}

bool FWRTuning::Save(const FString& Path) const
{
	IFileManager& Disk = IFileManager::Get();
	const FString New = Path + TEXT(".new");
	Disk.MakeDirectory(*FPaths::GetPath(Path), true);
	if (!FFileHelper::SaveStringToFile(ToJson(), *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) { return false; }
	return Disk.Move(*Path, *New, true);
}

double FWRTuning::Snap(double Value, double Min, double Max, double Step)
{
	if (Step > 0.0) { Value = Min + FMath::RoundToDouble((Value - Min) / Step) * Step; }
	return FMath::Clamp(Value, Min, Max);
}
