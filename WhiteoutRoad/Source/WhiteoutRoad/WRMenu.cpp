// The start screen and the profile, on the director's side: when the menu is up, starting a run from it,
// and writing a finished run to the save file. What the menu looks like is SWRHud::BuildMenu.
#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

void AWRDirector::InitProfile()
{
	Profile.Init(Data->Unlocks, Data->Openings);
	SavePath = FWRProfile::DefaultPath();
	FParse::Value(FCommandLine::Get(), TEXT("WRSave="), SavePath);
	const bool bFound = Profile.Load(SavePath);
	UE_LOG(LogWhiteout, Display, TEXT("Profile: %s, %d finished runs."), bFound ? *SavePath : TEXT("none yet"), Profile.Total(TEXT("runs")));

	const TCHAR* Cmd = FCommandLine::Get();
	// a run that plays itself must not count
	bSaveRuns = !FParse::Param(Cmd, TEXT("WRNoSave")) && AutoSteps <= 0 && AutoEvent.IsEmpty() && AutoChoice.IsEmpty() && AutoWalkMode.IsEmpty();
	// any other -WR... flag asks for something definite, so it goes straight into a run as it always has; -WRMenu shows the menu anyway
	bMenu = FParse::Param(Cmd, TEXT("WRMenu")) || !FString(Cmd).Contains(TEXT("-WR"));
	if (Profile.GetHistory().Num() && Data->Openings.Contains(Profile.GetHistory().Last().Opening)) { MenuOpening = Profile.GetHistory().Last().Opening; }
}

void AWRDirector::ShowMenuBackdrop()
{
	// the run behind the menu is only there to dress the set; it is thrown away
	Seq.Reset();
	LastDay = -1; LastPhase.Reset(); LastCardTitle.Reset(); PendingEvent.Reset(); FocusId.Reset();
	EndingBlack = EndingBlackTarget = 0.f; CardTime = -1.f; CardBlack = 0.f; bTextShown = false;
	OnScreenChanged(true);
}

void AWRDirector::OpenMenu()
{
	if (bWalking || IsBusy()) { return; }
	if (Audio) { Audio->StopVoice(); Audio->StopOnce(); Audio->PlayOnce(TEXT("click"), 0.8f); }
	MenuOpening = Game->GetOpeningId();
	bMenu = true;
	NewRun();
}

void AWRDirector::StartRun(const FString& OpeningId)
{
	if (!bMenu || !Profile.IsUnlocked(OpeningId) || !Data->Openings.Contains(OpeningId)) { return; }
	if (Audio) { Audio->PlayOnce(TEXT("click"), 0.8f); }
	bMenu = false;
	MenuOpening = OpeningId;
	NewRun();
}

void AWRDirector::StartRandomRun()
{
	StartRun(Profile.PickRandom(FMath::FRand() * 0.999999));
}

void AWRDirector::RecordRun()
{
	if (bRecorded || bMenu) { return; }
	bRecorded = true;
	if (!bSaveRuns || bTestRun) { return; } // nor one the debug menu had a hand in
	FWRRunSummary S = Game->GetSummary();
	S.Date = FDateTime::Now().ToString(TEXT("%Y-%m-%d"));
	NewlyUnlocked = Profile.Record(S);
	NewInPools = Profile.GetNews();
	const bool bSaved = Profile.Save(SavePath);
	if (!bSaved) { UE_LOG(LogWhiteout, Warning, TEXT("Could not write the save file %s."), *SavePath); }
	UE_LOG(LogWhiteout, Display, TEXT("Run %d recorded: %s Unlocked: %s."), Profile.Total(TEXT("runs")), *Profile.Line(S), NewlyUnlocked.Num() ? *FString::Join(NewlyUnlocked, TEXT(", ")) : TEXT("nothing new"));
}
