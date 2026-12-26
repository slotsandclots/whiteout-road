// People talk while an acted moment plays: what the page behind it would say is spoken over the scene, and the page goes
// straight to the choices. When each line comes is in data/talk.json, see docs/moments.md, "Words over the scene".

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRGame.h"
#include "WRLines.h"
#include "Misc/Paths.h"

namespace
{
	/** About how long a line takes: at 2.6 words a second, and a breath. A recording takes as long as it takes. */
	float TaLast(const FWRLine& L)
	{
		int32 Words = 1;
		for (const TCHAR C : L.Text) { Words += C == TEXT(' ') ? 1 : 0; }
		return L.bDialogue ? Words / 2.6f + 0.35f : 1.6f + 0.062f * L.Text.Len();
	}
}

const FWRJ& AWRDirector::ReadTalk()
{
	if (TalkData.IsNull() && !FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("talk.json")), TalkData))
	{
		UE_LOG(LogWhiteout, Warning, TEXT("data/talk.json could not be read: lines are spread evenly over every moment."));
		FWRJ::Parse(TEXT("{\"scenes\":{}}"), TalkData);
	}
	return TalkData;
}

/** Whose lips move for this speaker: a stranger speaks by a role ("coat") and looks like somebody of crew_people.json ("walker"). */
FString AWRDirector::FaceOf(const FString& Who)
{
	if (Who.IsEmpty()) { return Who; }
	for (const FWRJ& Look : ReadTalk()[TEXT("faces")][Who].Arr)
	{
		const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = RealFaces.Find(Look.S());
		if (!Heads) { continue; }
		for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads) { if (H.IsValid() && H->IsVisible()) { return Look.S(); } }
	}
	return Who;
}

/** Key: the event, or "event/choice" for what came of it. */
void AWRDirector::SayDuring(FWRSequence& S, const FString& Key)
{
	const FWRScreen& Now = Game->GetScreen();
	if (S.Subs.Num() || S.bTextShown || Now.Type == EWRScreenType::Ending || Tune(TEXT("pace.talkover"), 1.f) < 0.5f) { return; }
	TArray<FWRLine> Lines;
	int32 Late = -1, Num = 0;
	for (const FString& Para : GetPageParas()) { if (Num++ == S.LateFrom) { Late = Lines.Num(); } for (const FWRLine& L : WRLines::Split(Para, Game->FindTemplate(Para), NameToId)) { Lines.Add(L); } }
	if (!Lines.Num()) { return; }

	// it is all said before the picture goes dark
	FWRSeqFade* Close = nullptr;
	for (FWRSeqFade& F : S.Fades) { if (F.A1 > 0.9f && F.T1 > S.Length - 0.1f) { Close = &F; } }
	const float Start = 0.9f, Breath = 0.4f; // nobody answers in the same instant
	float Tail = 0.8f; // and the last word is not the end of the picture

	// some lines wait for a picture: [words, which cut, seconds after it]; -1: they do not wait. A fourth number: how long it is quiet after them
	const TArray<FWRJ>& Marks = ReadTalk()[TEXT("scenes")][Key].Arr;
	TArray<float> At, Quiet; At.Init(-1.f, Lines.Num()); Quiet.Init(Breath, Lines.Num());
	bool bMarked = false;
	int32 From = 0;
	for (const FWRJ& Mark : Marks)
	{
		const int32 Cut = Mark[1].I();
		if (Cut >= S.Cams.Num()) { continue; }
		for (int32 i = From; i < Lines.Num(); ++i)
		{
			if (!Lines[i].Text.Contains(Mark[0].S()) && Lines[i].Speaker != Mark[0].S()) { continue; }
			if (Cut >= 0) { At[i] = S.Cams[Cut].T + (float)Mark[2].N(); bMarked = true; }
			if (Mark.Arr.Num() > 3) { Quiet[i] = (float)Mark[3].N(); }
			From = i + 1;
			break;
		}
	}
	if (At.IsValidIndex(Late)) { At[Late] = FMath::Max(At[Late], S.LateAt); bMarked = true; }
	if (Quiet.Last() > Breath) { Tail = Quiet.Last(); }
	const float End = (Close ? Close->T0 : S.Length) - Tail;
	// the others are spread evenly over what is left, up to the next one that waits, or up to the end
	float T = Start;
	for (int32 i = 0; i < Lines.Num(); )
	{
		int32 To = i; float Words = 0.f;
		do { Words += TaLast(Lines[To]); ++To; } while (To < Lines.Num() && At[To] < 0.f);
		T = FMath::Max(T, At[i]);
		const float Until = To < Lines.Num() ? At[To] : End, Gap = FMath::Clamp((Until - T - Words) / FMath::Max(1, To - i - (To < Lines.Num() ? 0 : 1)), Breath, bMarked ? 1.2f : 4.f);
		for (; i < To; ++i)
		{
			FWRSeqSub Sub; Sub.Line = Lines[i]; Sub.Who = Lines[i].Speaker; Sub.T0 = T; Sub.T1 = T + TaLast(Lines[i]);
			S.Subs.Add(Sub);
			T = Sub.T1 + FMath::Max(Gap, Quiet[i]);
		}
	}
	// a long talk through the car's window: whoever answers from inside is seen while they do. The last line belongs to the last picture
	for (int32 i = 0; S.Listen.Num() && i < S.Subs.Num() - 1; ++i)
	{
		FWRSeqSub& Sub = S.Subs[i];
		Sub.bListen = Sub.T0 > S.Cams.Last().T + 1.f && Sub.T1 - Sub.T0 > 1.f && (Sub.Who == TEXT("player") || Game->GetPresentCompanions().Contains(Sub.Who));
	}
	S.bTextShown = S.bPage = true;
	// more words than scene: the last picture stays, and the dark waits
	const float More = S.Subs.Last().T1 - End;
	if (Close) { S.HoldAt = Close->T0; }
	if (More > 0.f && Close) { S.HoldAt += More; Close->T0 += More; Close->T1 += More; }
	if (More > 0.f)
	{
		for (FWRSeqCue& C : S.Cues) { if (C.T > S.Length - 0.05f) { C.T += More; } } // where things end, for when it is skipped
		for (FWRSeqMove& M : S.Moves) { if (M.T1 > S.Length - 0.6f) { M.T1 += More; } } // what is still on its way takes longer over it
		S.Length += More;
	}
}

float AWRDirector::SayLength(int32 From, int32 To)
{
	const TArray<FString> All = GetPageParas();
	float Sum = 0.f;
	for (int32 i = FMath::Max(0, From); i < FMath::Min(To, All.Num()); ++i) { for (const FWRLine& L : WRLines::Split(All[i], Game->FindTemplate(All[i]), NameToId)) { Sum += TaLast(L) + 0.4f; } }
	return Sum;
}

TArray<FString> AWRDirector::GetPageParas() const
{
	TArray<FString> Out;
	const TArray<FString>& All = Game->GetScreen().Paras;
	for (int32 i = LeadNow > 0 ? 0 : LeadDone; i < (LeadNow > 0 ? FMath::Min(LeadNow, All.Num()) : All.Num()); ++i) { Out.Add(All[i]); }
	return Out;
}

void AWRDirector::OnLeadSaid()
{
	LeadDone = LeadNow;
	LeadNow = 0;
	NextHold = FWRHold();
	if (TSharedPtr<FWRSequence> Next = BuildEventIntro(PendingEvent); Next.IsValid()) { SayDuring(*Next, PendingEvent); PlaySequence(Next); }
	else { OnScreenChanged(false); }
	if (ActHow() == TEXT("missed")) { PendingEvent.Reset(); } // there is nothing left to answer
}
