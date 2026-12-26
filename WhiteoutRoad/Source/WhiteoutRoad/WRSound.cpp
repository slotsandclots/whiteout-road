// What is heard where: the loops of a place, its single sounds, the cues of an event, and the quiet before something frightening.
// Which sound belongs to which place and event is data/sound.json; docs/sound.md explains it. The mixer itself is WRAudio.cpp.

#include "WRDirector.h"
#include "WRAudio.h"
#include "WRGame.h"
#include "WhiteoutRoad.h"
#include "Misc/Paths.h"

namespace
{
	const TCHAR* LoopNames[] = { TEXT("wind"), TEXT("bed"), TEXT("extra"), TEXT("music") };
	float SndNum(const FWRJ& J, const TCHAR* Key, float Default) { return J.Has(Key) ? (float)J[Key].N() : Default; }
}

/** The event on screen, from its first page to its outcome. Null between events. */
const FWRJ& AWRDirector::SoundEvent() const
{
	if (!Game || !Game->GetSeenEvents().Num()) { return FWRJ::Null(); }
	const FString& Id = Game->GetSeenEvents().Last();
	const FWRJ& Ev = Game->FindEvent(Id);
	if (Ev.IsNull() || Ev[TEXT("title")].S() != Game->GetScreen().Title || IsLeading()) { return FWRJ::Null(); }
	return Id.StartsWith(TEXT("p_"), ESearchCase::CaseSensitive) ? SoundData[TEXT("built")] : SoundData[TEXT("events")][Id]; // a stop the game has built has no entry of its own
}

void AWRDirector::UpdateAudio()
{
	if (!Audio || !Game) { return; }
	if (SoundData.IsNull() && !FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("sound.json")), SoundData))
	{
		UE_LOG(LogWhiteout, Warning, TEXT("data/sound.json could not be read: every place sounds the same."));
		FWRJ::Parse(TEXT("{\"places\":{}}"), SoundData);
	}
	const FWRScreen& S = Game->GetScreen();
	const FString W = Game->GetWeatherId();
	const FName WindName = W == TEXT("whiteout") ? (Game->GetDay() >= 2 ? TEXT("wind_call") : TEXT("wind3")) : (W == TEXT("storm") ? TEXT("wind2") : TEXT("wind1"));
	const float WindVol = W == TEXT("clear") ? 0.45f : (W == TEXT("flurry") ? 0.7f : 1.f);
	const bool bEnding = S.Type == EWRScreenType::Ending;
	const FString Phase = Game->GetPhase();
	bTense = IsTenseChoice();

	struct FLoop { FName Name; float Vol; };
	FLoop L[4] = { { WindName, WindVol }, { NAME_None, 0.f }, { NAME_None, 0.f }, { NAME_None, 0.f } };
	enum { Wind = UWRAudio::Wind, Bed = UWRAudio::Bed, Extra = UWRAudio::Extra, Music = UWRAudio::Music };
	const bool bSceneAir = (ShowsEnding() || (PropsEvent.StartsWith(TEXT("h_call/")) && !PropsAreOld())) && !Seq.IsValid(); // the page of an acted ending keeps the air of its last picture; only the music is the page's
	const auto Play = [&]() { for (int32 i = bSceneAir ? Music : 0; i < 4; ++i) { Audio->SetLoop(i, L[i].Vol > 0.f ? L[i].Name : FName(NAME_None), L[i].Vol); } };

	if (bWalking)
	{
		SoundPlace = TEXT("walk"); bHush = false; MusicNow = NAME_None;
		if (!IsVigil()) { L[Music] = { TEXT("m_tense"), 0.6f }; } // on the night watch there is only the wind, the fire and whoever hums (ShowVigil)
		else { L[Wind].Vol *= 0.7f; }
		bMusicRest = false; MusicClock = 0.f; MusicWant = L[Music].Name; MusicWantVol = L[Music].Vol; // or the road's music would come back in the middle of it
		Audio->SetVoiceRoom(TEXT("out"));
		Play();
		if (IsVigil()) { ShowVigil(0.f); }
		return;
	}
	const FString Stage = NextHold.Stage.IsEmpty() ? StageFor(S.Stage) : NextHold.Stage;
	const bool bInCar = Stage != TEXT("coast") && Stages.Contains(Stage) && (Stages[Stage].bSeated || NextHold.bSeated) && !NextHold.bOut;
	const bool bParked = Stage == TEXT("car_interior") && (NextHold.Drive < 0 || (NextHold.Drive == 0 && HasStopped()));
	const bool bDriving = Stage == TEXT("car_interior") && !bParked;
	const bool bFire = Stage == TEXT("campfire") || Stage == TEXT("cabin");
	FString RoomStage;
	const FSceneLook* Room = OpeningRoom(&RoomStage);
	const bool bInRoom = Room && Stage == RoomStage;
	const FSceneLook* Here = RealSets.Contains(Stage) ? SceneLooks.Find(Stage) : nullptr;
	const float Indoors = Here ? Here->Wind : 1.f;
	const FWRJ& Ev = bEnding ? FWRJ::Null() : SoundEvent();
	// the event's own cues: once when it begins, and those of the choice that was made
	const bool bChosen = S.Choices.Num() <= 1;
	const FString Page = bEnding ? TEXT("dawn/") + S.Result : Ev.IsNull() ? FString() : Game->GetSeenEvents().Last() + TEXT("/") + (bChosen ? LastChoice : FString());
	const bool bAlone = Game->GetPresentCompanions().Num() == 0;
	const auto Line = [bAlone](const FWRJ& J, const TCHAR* Key) { return bAlone && J.Has(TEXT("alone")) ? J[TEXT("alone")].S() : J[Key].S(); };
	if (Page != SoundPage)
	{
		SoundPage = Page; SoundCues.Reset(); SoundClock = 0.f; bHushHeard = false; HushAt = -1.f;
		for (FLoopSaid& Q : LoopSaid) { Q = FLoopSaid(); }
		const FWRJ& Cues = bEnding ? SoundData[TEXT("dawn")] : bChosen ? Ev[TEXT("choices")][LastChoice] : Ev[TEXT("cues")];
		for (const FWRJ& C : Cues.Arr)
		{
			if (C.Has(TEXT("only")) && !C[TEXT("only")].Includes(S.Result)) { continue; } // the dawn: one list for all endings
			FSoundCue Q;
			Q.At = SndNum(C, TEXT("at"), 0.f); Q.Vol = SndNum(C, TEXT("vol"), 1.f); Q.Side = SndNum(C, TEXT("side"), 0.f); Q.Hold = SndNum(C, TEXT("hold"), 0.f);
			for (int32 i = 0; i < 4; ++i) { if (C[TEXT("loop")].S() == LoopNames[i]) { Q.Loop = i; } }
			Q.On = Line(C, TEXT("on")); Q.bEnd = C[TEXT("end")].B(); Q.bBare = C[TEXT("bare")].B();
			Q.Sound = C[TEXT("sound")].S().IsEmpty() ? FName(NAME_None) : FName(*C[TEXT("sound")].S());
			SoundCues.Add(Q);
		}
	}
	if (!Seq.IsValid())
	{
		// what has changed for good by the time the text begins: these wait for the acted scene, and then hold
		for (int32 i = SoundCues.Num() - 1; i >= 0; --i)
		{
			const FSoundCue Q = SoundCues[i];
			if (Q.Loop < 0 || !Q.On.IsEmpty() || Q.At > 0.f) { continue; }
			LoopSaid[Q.Loop].bSaid = true; LoopSaid[Q.Loop].Name = Q.Sound; LoopSaid[Q.Loop].Vol = Q.Vol;
			SoundCues.RemoveAt(i);
		}
	}
	const FString After = bChosen && !Seq.IsValid() ? Ev[TEXT("after")][LastChoice].S() : FString();
	SoundPlace = !After.IsEmpty() ? After : Ev.Has(TEXT("place")) ? Ev[TEXT("place")].S() : (bInCar ? FString(TEXT("car")) : PlainStage(Stage));
	const FWRJ& Place = SoundData[TEXT("places")][SoundPlace];

	// the storm: outside as it is, from inside a car through its body, and in a room as much as the room lets in
	if (bInCar) { L[Wind] = { TEXT("wind_car"), WindVol }; }
	else if (Indoors < 1.f) { L[Wind] = { TEXT("wind1"), Indoors }; }
	else if (Stage == TEXT("cabin")) { L[Wind].Vol *= 0.6f; }

	if (bEnding || bParked) {}
	else if (bDriving) { L[Bed] = { TEXT("drive"), 0.9f }; }
	else if (bInCar) { if (Phase == TEXT("night") && Game->GetCamp() == TEXT("car_heater")) { L[Bed] = { TEXT("idle"), 0.5f }; } }
	else if (bFire) { L[Bed] = { TEXT("fire"), Stage == TEXT("cabin") ? 0.5f : 1.f }; }
	else if (Game->HasCar() && !bInRoom && Phase != TEXT("night") && Stage != TEXT("coast") && !bMirror) { L[Bed] = { TEXT("idle"), 0.5f }; }

	if (!bEnding && Game->GetDay() <= 0 && !AfterSound.IsEmpty() && (!Room || bInRoom)) { L[Extra] = { FName(*AfterSound), AfterVolume }; }
	else if (!bEnding && Here && Audio->HasSound(Here->Loop)) { L[Extra] = { Here->Loop, Here->LoopVol }; }

	if (bEnding)
	{
		// the tune comes home only where people are called back by their names; where somebody goes to the Sleeper, it is the Sleeper's
		const bool bCalledBack = S.Result == TEXT("everybody_answers") || S.Result == TEXT("by_name");
		const bool bTaken = S.Result == TEXT("one_over") || S.Result == TEXT("the_ice");
		const TCHAR* Tune1 = bCalledBack ? TEXT("m_dawn") : bTaken ? TEXT("m_sleeper") : TEXT("m_still");
		if (S.Result == TEXT("arrived") && EndingBlackTarget <= 0.f) { Tune1 = TEXT("m_arrival"); }
		// inland, the ones that end well
		if ((S.Result == TEXT("forest_spring") || S.Result == TEXT("city_lights") || S.Result == TEXT("train_through")) && EndingBlackTarget <= 0.f) { Tune1 = TEXT("m_arrival"); }
		L[Music] = { FName(Tune1), 1.f };
	}
	else if (S.Cine == TEXT("death")) { L[Music] = { TEXT("m_still"), 1.f }; }
	else if (bFire) { L[Music] = { TEXT("m_warm"), 0.7f }; }
	else if (Game->GetDay() <= 0) { L[Music] = { TEXT("m_still"), 0.8f }; }
	else { L[Music] = { TEXT("m_road"), bInCar ? 0.8f : 0.5f }; }

	const auto Ask = [&](const FWRJ& J)
	{
		for (int32 i = 0; i < 4; ++i)
		{
			const FWRJ& O = J[LoopNames[i]];
			if (O.IsNull() || (bEnding && i == Music)) { continue; }
			if (O.Has(TEXT("sound"))) { L[i].Name = FName(*O[TEXT("sound")].S()); }
			L[i].Vol = O.Has(TEXT("times")) ? L[i].Vol * (float)O[TEXT("times")].N() : SndNum(O, TEXT("vol"), 1.f);
			if (L[i].Vol > 0.f && !Audio->HasSound(L[i].Name)) { UE_LOG(LogWhiteout, Warning, TEXT("sound.json: there is no sound '%s'."), *L[i].Name.ToString()); }
		}
	};
	Ask(Place); // the place may ask for something else

	// something frightening: the storm is taken away. No drum, no chord; what is left is the people in the picture and how quiet it is
	// It begins with the line that says so, not with the page, or the page itself would be the warning
	const FWRJ& Quiet = Ev[TEXT("quiet")];
	HushOn = Quiet.IsNull() ? FString() : Line(Quiet, TEXT("on"));
	HushDelay = SndNum(Quiet, TEXT("at"), 0.f);
	const float Depth = SndNum(Quiet, TEXT("depth"), 1.f); // not the same everywhere, and not always there: a quiet that never fails is a warning
	HushDepth = Depth;
	bHush = !bEnding && Depth > 0.f && (bTense || (!Quiet.IsNull() && !bChosen)) && (HushOn.IsEmpty() || bHushHeard);
	if (bHush)
	{
		const float Hush = Tune(TEXT("sound.hush"), 0.85f) * Depth, Heart = Tune(TEXT("sound.heart"), 0.f);
		L[Wind].Vol *= FMath::Square(1.f - Hush);
		if (!bDriving && !Place.Has(TEXT("bed"))) { L[Bed].Vol *= 1.f - 0.5f * Hush; }
		L[Music] = { TEXT("m_tense"), Tune(TEXT("sound.dread"), 0.6f) * SndNum(Quiet, TEXT("dread"), 1.f) };
		if (Heart > 0.f) { L[Extra] = { TEXT("heart"), Heart }; }
		else if (L[Extra].Vol <= 0.f) { L[Extra] = { TEXT("air"), Hush }; }
	}
	Ask(Ev); // and the event has the last word, in the quiet too
	for (int32 i = 0; i < 4; ++i) { if (LoopSaid[i].bSaid) { L[i] = { LoopSaid[i].Name, LoopSaid[i].Vol }; } } // what a cue has stopped stays stopped

	// the music of the road and the fire is played through once, and then leaves the storm alone for a while
	MusicWant = L[Music].Name; MusicWantVol = L[Music].Vol;
	if (bMusicRest && (L[Music].Name == TEXT("m_road") || L[Music].Name == TEXT("m_warm"))) { L[Music].Vol = 0.f; }
	MusicNow = L[Music].Vol > 0.f ? L[Music].Name : FName(NAME_None);
	Audio->SetVoiceRoom(Place.Has(TEXT("voice")) ? FName(*Place[TEXT("voice")].S()) : FName(TEXT("out")));
	Play();
}

/** Somebody starts to speak: the cues that hang on that line begin to count. */
void AWRDirector::SoundOnLine(const FString& Text, float Seconds)
{
	LineHold = 0.f;
	SoundLineOver();
	for (FSoundCue& Q : SoundCues)
	{
		if (Q.On.IsEmpty() && !Q.bLine && Seq.IsValid() && Seq->bPage) { Q.bLine = true; Q.At += SoundClock; } // over an acted moment the page begins with its first line
		if (Q.On.IsEmpty() || !Text.Contains(Q.On)) { continue; }
		Q.On.Reset();
		Q.bLine = true;
		Q.Delay = Q.At;
		Q.At += SoundClock + (Q.bEnd ? Seconds : 0.f);
		if (!Q.bBare || !Moment.IsValid()) { LineHold = FMath::Max(LineHold, Q.Hold); }
	}
	if (!bHushHeard && !HushOn.IsEmpty() && Text.Contains(HushOn))
	{
		if (HushDelay > 0.f) { HushAt = SoundClock + HushDelay; } else { HushNow(); }
	}
}

/** The storm goes: on a line, or when an acted scene shows what is there. */
void AWRDirector::HushNow()
{
	HushAt = -1.f;
	if (!bHushHeard) { bHushHeard = true; UpdateAudio(); }
}

/** A line is over, perhaps sooner than it was timed because somebody clicked: what waits for its end does not wait any longer. */
void AWRDirector::SoundLineOver()
{
	for (FSoundCue& Q : SoundCues)
	{
		if (!Q.On.IsEmpty() || !Q.bEnd) { continue; }
		Q.At = FMath::Min(Q.At, SoundClock + Q.Delay);
		Q.bEnd = false;
	}
	if (HushAt >= 0.f) { HushNow(); }
}

/** The rest of the page is not going to be spoken. The single sounds go with it; what it would have changed for good is changed now. */
void AWRDirector::SoundSkipLines(const TArray<FString>& Rest)
{
	const auto Said = [&Rest](const FString& On) { return Rest.ContainsByPredicate([&On](const FString& T) { return T.Contains(On); }); };
	const bool bQuiet = HushAt >= 0.f || (!bHushHeard && !HushOn.IsEmpty() && Said(HushOn));
	TArray<FSoundCue> Was = MoveTemp(SoundCues);
	SoundCues.Reset();
	for (const FSoundCue& Q : Was) { if (Q.Loop >= 0 && (Q.On.IsEmpty() || Said(Q.On))) { PlayCue(Q); } }
	LineHold = 0.f;
	if (bQuiet) { HushNow(); }
}

void AWRDirector::PlayCue(const FSoundCue& Q)
{
	if (!Audio || (Q.bBare && Moment.IsValid())) { return; } // it was heard in the acted scene
	if (Q.Loop < 0) { Audio->PlayOnce(Q.Sound, Q.Vol, Q.Side); return; }
	LoopSaid[Q.Loop].bSaid = true; LoopSaid[Q.Loop].Name = Q.Sound; LoopSaid[Q.Loop].Vol = Q.Vol;
	Audio->SetLoop(Q.Loop, Q.Sound, Q.Vol);
}

void AWRDirector::ResetSound()
{
	SoundPage.Reset(); SoundCues.Reset(); SoundClock = 0.f; LastChoice.Reset();
	NextSingle = -1.f; MusicClock = 0.f; bMusicRest = false; bHush = bHushHeard = false; HushOn.Reset(); HushAt = -1.f; LineHold = 0.f;
	for (FLoopSaid& Q : LoopSaid) { Q = FLoopSaid(); }
}

/** Every frame: the cues of the event, and now and then a single sound of the place. */
void AWRDirector::TickSound(float Dt)
{
	const bool bOver = Seq.IsValid() && Seq->bPage; // the page is spoken over an acted moment: what hangs on its lines is heard there
	if (!Audio || !Game || (Seq.IsValid() && !bOver) || bMenu || bFrozen) { return; }
	SoundClock += Dt;
	for (int32 i = 0; i < SoundCues.Num(); ++i)
	{
		const FSoundCue Q = SoundCues[i];
		if (!Q.On.IsEmpty() || SoundClock < Q.At || (bOver && !Q.bLine)) { continue; }
		SoundCues.RemoveAt(i--);
		PlayCue(Q);
	}
	if (HushAt >= 0.f && SoundClock >= HushAt) { HushNow(); }
	if (bOver) { return; }

	if (bMusicRest || MusicNow == TEXT("m_road") || MusicNow == TEXT("m_warm"))
	{
		MusicClock += Dt;
		if (MusicClock > (bMusicRest ? Tune(TEXT("sound.rest"), 100.f) : 46.f))
		{
			MusicClock = 0.f;
			bMusicRest = !bMusicRest && Tune(TEXT("sound.rest"), 100.f) > 0.f;
			if (bMusicRest) { Audio->SetLoop(UWRAudio::Music, NAME_None, 0.f); MusicNow = NAME_None; }
			else if (!bHush && !LoopSaid[UWRAudio::Music].bSaid) { Audio->SetLoop(UWRAudio::Music, MusicWant, MusicWantVol); MusicNow = MusicWantVol > 0.f ? MusicWant : FName(NAME_None); }
		}
	}

	// nothing in the woods makes a sound while something is wrong, and nothing talks over somebody
	const FWRJ& Place = SoundData[TEXT("places")][SoundPlace];
	const TArray<FWRJ>& Singles = Place[TEXT("singles")].Arr;
	const float Often = Tune(TEXT("sound.often"), 1.f);
	if (!Singles.Num() || Often <= 0.f || Game->GetScreen().Type == EWRScreenType::Ending) { NextSingle = -1.f; return; }
	if (NextSingle < 0.f || SinglePlace != SoundPlace)
	{
		SinglePlace = SoundPlace;
		NextSingle = FMath::FRandRange((float)Place[TEXT("every")][0].N(), (float)Place[TEXT("every")][1].N()) / Often;
	}
	const FLoopSaid& Bed = LoopSaid[UWRAudio::Bed];
	if (bHush || (Bed.bSaid && Bed.Vol <= 0.f) || Audio->IsVoicePlaying()) { return; } // nor in a room that has gone silent
	NextSingle -= Dt;
	if (NextSingle > 0.f) { return; }
	int32 Pick = FMath::RandRange(0, Singles.Num() - 1);
	if (Singles.Num() > 1 && Singles[Pick].S() == LastSingle) { Pick = (Pick + 1) % Singles.Num(); }
	LastSingle = Singles[Pick].S();
	const float Side = FMath::FRandRange(0.3f, 0.9f) * (FMath::RandBool() ? 1.f : -1.f);
	Audio->PlayOnce(FName(*LastSingle), LastSingle.StartsWith(TEXT("call_")) ? 1.f : SndNum(Place, TEXT("vol"), 0.5f) * FMath::FRandRange(0.6f, 1.f), Side); // its call is never a small sound
	NextSingle = -1.f;
}
