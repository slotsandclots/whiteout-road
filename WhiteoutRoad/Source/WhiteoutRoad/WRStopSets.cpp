// The places that belong to one event: the train of s_train, the ferry of s_ferry. data/stop_sets.json, written down in docs/stop-sets.md.
// An event without one, or whose models are not all on this machine, plays on the stage it always had.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "Components/SceneComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

namespace
{
	void SsPut(FWRJ& Obj, const FString& Key, const FWRJ& Value)
	{
		const int32 i = Obj.Keys.IndexOfByKey(Key);
		if (i != INDEX_NONE) { Obj.Vals[i] = Value; return; }
		Obj.Type = FWRJ::EType::Obj;
		Obj.Keys.Add(Key); Obj.Vals.Add(Value);
	}
	FWRJ& SsAt(FWRJ& Obj, const FString& Key, FWRJ::EType Type)
	{
		int32 i = Obj.Keys.IndexOfByKey(Key);
		if (i == INDEX_NONE) { FWRJ New; New.Type = Type; Obj.Type = FWRJ::EType::Obj; i = Obj.Keys.Add(Key); Obj.Vals.Add(New); }
		return Obj.Vals[i];
	}
	/** Objects go into each other, lists get longer, anything else is replaced. */
	void SsAdd(FWRJ& To, const FWRJ& More)
	{
		if (To.IsArr()) { if (More.IsArr()) { To.Arr.Append(More.Arr); } else { To.Arr.Add(More); } return; }
		if (To.IsObj() && More.IsArr()) { FWRJ List; List.Type = FWRJ::EType::Arr; List.Arr.Add(To); List.Arr.Append(More.Arr); To = List; return; } // one piece of snow becomes several
		if (!To.IsObj() || !More.IsObj()) { To = More; return; }
		for (int32 i = 0; i < More.Keys.Num(); ++i)
		{
			const int32 At = To.Keys.IndexOfByKey(More.Keys[i]);
			if (At == INDEX_NONE) { SsPut(To, More.Keys[i], More.Vals[i]); } else { SsAdd(To.Vals[At], More.Vals[i]); }
		}
	}
	FWRJ SsRead(const FString& Text) { FWRJ J; FWRJ::Parse(Text, J); return J; }
	void SsPaths(const FWRJ& J, TSet<FString>& Out)
	{
		if (J.Type == FWRJ::EType::Str && J.S().StartsWith(TEXT("/"))) { Out.Add(J.S()); }
		for (const FWRJ& A : J.Arr) { SsPaths(A, Out); }
		for (const FWRJ& V : J.Vals) { SsPaths(V, Out); }
	}
	/** Beside the old places, which all lie along x = 0, and still on the snow field (4 km square round y = 90000). */
	FVector SsOrigin(int32 Index)
	{
		const int32 Row = Index % 11, Column = Index / 11;
		return FVector((Column % 2 ? -1.0 : 1.0) * 45000.0 * (1 + Column / 2), -60000.0 + 30000.0 * Row, 0);
	}
	/** Event ids, where one with a star at the end stands for all that begin like it. The longest one that fits wins. */
	int32 SsFits(const FWRJ& Events, const FString& Id)
	{
		int32 Best = 0;
		for (const FString& E : Events.Strings())
		{
			if (E == Id) { return MAX_int32; }
			if (E.Len() > 1 && E[E.Len() - 1] == TEXT('*') && Id.StartsWith(E.Left(E.Len() - 1), ESearchCase::CaseSensitive)) { Best = FMath::Max(Best, E.Len()); }
		}
		return Best;
	}
}

/** "own": a building of data/own_buildings.json. Its models become props in a group that stands where the building stands. */
void AWRDirector::PlaceOwn(FWRJ& Place, const FWRJ& E, TArray<FString>& Missing)
{
	const FWRJ& House = StopHouses[E[TEXT("of")].S()];
	if (!House.IsObj()) { Missing.Add(E[TEXT("of")].S()); return; }
	const FVector At(E[TEXT("at")][0].N(), E[TEXT("at")][1].N(), E[TEXT("at")].Len() > 2 ? E[TEXT("at")][2].N() : -House[TEXT("ground")].N());
	const double Yaw = E[TEXT("yaw")].N();
	const bool bLit = E[TEXT("lit")].B();
	const auto Here = [bLit](const FWRJ& X) { return !X.Has(TEXT("when")) || (X[TEXT("when")].S() == TEXT("lit")) == bLit; };
	FWRJ& Set = SsAt(Place, TEXT("set"), FWRJ::EType::Obj);
	FWRJ& Props = SsAt(Set, TEXT("props"), FWRJ::EType::Arr);
	const FString Name = E.Has(TEXT("id")) ? E[TEXT("id")].S() : FString::Printf(TEXT("own%d"), Props.Arr.Num());
	Props.Arr.Add(SsRead(FString::Printf(TEXT("{\"shape\":\"group\",\"id\":\"%s\",\"at\":[%f,%f,%f],\"rot\":[0,%f,0]%s}"), *Name, At.X, At.Y, At.Z, Yaw,
		E.Has(TEXT("in")) ? *FString::Printf(TEXT(",\"in\":\"%s\""), *E[TEXT("in")].S()) : TEXT(""))));
	for (const FWRJ& M : House[TEXT("place")].Arr)
	{
		const FString Part = M[TEXT("id")].S();
		if (!Here(M) || E[TEXT("leave")].Includes(M[TEXT("model")].S()) || (!Part.IsEmpty() && E[TEXT("leave")].Includes(Part)) || (E[TEXT("room")].B() && M.Has(TEXT("when")))) { continue; }
		const double Turn = M[TEXT("yaw")].N() + (Part.IsEmpty() ? 0.0 : E[TEXT("open")][Part].N()); // a door that stands open
		Props.Arr.Add(SsRead(FString::Printf(TEXT("{\"shape\":\"model\",\"in\":\"%s\",\"id\":\"%s\",\"mesh\":\"%s%s\",\"at\":[%f,%f,%f],\"rot\":[0,%f,0]}"),
			*Name, *(Name + TEXT(".") + (Part.IsEmpty() ? M[TEXT("model")].S() : Part)), *House[TEXT("folder")].S(), *M[TEXT("model")].S(), M[TEXT("at")][0].N(), M[TEXT("at")][1].N(), M[TEXT("at")][2].N(), Turn)));
	}
	const double Cd = E.Has(TEXT("lamps")) ? E[TEXT("lamps")].N() : 6.0;
	if (Cd <= 0.0) { return; }
	FWRJ& Lights = SsAt(Set, TEXT("lights"), FWRJ::EType::Arr);
	for (const FWRJ& L : House[TEXT("lamps")].Arr)
	{
		if (!Here(L)) { continue; }
		const FWRJ& Tint = L[TEXT("color")]; // a cold tube, the red lamp of a mast; warm when the list says nothing
		Lights.Arr.Add(SsRead(FString::Printf(TEXT("{\"in\":\"%s\",\"at\":[%f,%f,%f],\"cd\":%f,\"radius\":1100,\"color\":[%f,%f,%f]}"), *Name, L[TEXT("at")][0].N(), L[TEXT("at")][1].N(), L[TEXT("at")][2].N(), Cd,
			Tint.Len() == 3 ? Tint[0].N() : 1.0, Tint.Len() == 3 ? Tint[1].N() : 0.7, Tint.Len() == 3 ? Tint[2].N() : 0.4)));
	}
}

/** Everything a place names that is not on this machine. */
void AWRDirector::StopMissing(const FWRJ& J, TArray<FString>& Missing)
{
	TSet<FString> Paths;
	SsPaths(J, Paths);
	for (const FWRJ& V : J[TEXT("vehicles")].Arr)
	{
		const FWRJ& Model = WreckArt[TEXT("vehicles")][V[TEXT("v")].S()];
		if (!Model.IsObj()) { Missing.AddUnique(TEXT("vehicle ") + V[TEXT("v")].S()); continue; }
		SsPaths(Model[TEXT("parts")], Paths);
	}
	for (const FString& P : Paths) { if (!FPackageName::DoesPackageExist(P)) { Missing.AddUnique(P); } }
	for (const FWRJ& P : J[TEXT("set")][TEXT("props")].Arr) { if (P[TEXT("shape")].S() == TEXT("art") && !ArtAsset(P[TEXT("slot")].S())) { Missing.AddUnique(TEXT("art ") + P[TEXT("slot")].S()); } }
	for (const FWRJ& R : J[TEXT("rocks")].Arr) { if (!ArtAsset(R[TEXT("slot")].S())) { Missing.AddUnique(TEXT("art ") + R[TEXT("slot")].S()); } }
	if (J.Has(TEXT("fires")) && !ArtAsset(TEXT("campfire_logs"))) { Missing.AddUnique(TEXT("art campfire_logs")); }
	if (!ArtAsset(TEXT("snow_ground"))) { Missing.AddUnique(TEXT("art snow_ground")); }
}

/** One entry of stop_sets.json as a place of scenes.json. False: something it cannot do without is not here. */
bool AWRDirector::WriteStopSet(const FWRJ& E, FWRJ& Place, TArray<FString>& Missing)
{
	Place = FWRJ(); Place.Type = FWRJ::EType::Obj;
	if (E.Has(TEXT("like")))
	{
		Place = ScenesData[TEXT("scenes")][E[TEXT("like")].S()];
		if (!Place.IsObj()) { Missing.Add(TEXT("place ") + E[TEXT("like")].S()); return false; }
	}
	for (const FString& Key : E[TEXT("without")].Strings()) { const int32 i = Place.Keys.IndexOfByKey(Key); if (i != INDEX_NONE) { Place.Keys.RemoveAt(i); Place.Vals.RemoveAt(i); } }
	static const TCHAR* const Ours[] = { TEXT("note"), TEXT("events"), TEXT("like"), TEXT("without"), TEXT("plus"), TEXT("own"), TEXT("maybe"), TEXT("moves"), TEXT("map") };
	for (int32 i = 0; i < E.Keys.Num(); ++i)
	{
		bool bOurs = false;
		for (const TCHAR* O : Ours) { bOurs = bOurs || E.Keys[i] == O; }
		if (!bOurs) { SsPut(Place, E.Keys[i], E.Vals[i]); }
	}
	SsAdd(Place, E[TEXT("plus")].IsObj() ? E[TEXT("plus")] : SsRead(TEXT("{}")));
	for (const FWRJ& O : E[TEXT("own")].Arr) { PlaceOwn(Place, O, Missing); }
	StopMissing(Place, Missing);
	if (Missing.Num()) { return false; }
	// what the place can do without: each piece alone, as soon as its own models are here
	for (const FWRJ& M : E[TEXT("maybe")].Arr)
	{
		FWRJ More = M;
		const int32 At = More.Keys.IndexOfByKey(TEXT("own"));
		TArray<FString> Gone;
		if (At != INDEX_NONE) { const FWRJ Houses = More.Vals[At]; More.Keys.RemoveAt(At); More.Vals.RemoveAt(At); for (const FWRJ& O : Houses.Arr) { PlaceOwn(More, O, Gone); } }
		StopMissing(More, Gone);
		if (Gone.Num() == 0) { SsAdd(Place, More); } else { UE_LOG(LogWhiteout, Display, TEXT("Stop sets: left out, not on this machine: %s"), *FString::Join(Gone, TEXT(", "))); }
	}
	return true;
}

/** The event has just been drawn: builds its place the first time it is needed. Nothing is shown yet. */
void AWRDirector::PrepareStopSet(const FString& EventId)
{
	StopClock = 0.f;
	if (!bRealWreck || !RealSets.Num() || EventId.IsEmpty() || StopSetOf.Contains(EventId) || Tune(TEXT("look.stopsets"), 1.f) < 0.5f) { return; }
	if (StopSets.IsNull())
	{
		if (!FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("stop_sets.json")), StopSets)) { UE_LOG(LogWhiteout, Warning, TEXT("Stop sets: data/stop_sets.json could not be read.")); FWRJ::Parse(TEXT("{\"sets\":{}}"), StopSets); }
		if (!FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("own_buildings.json")), StopHouses)) { FWRJ::Parse(TEXT("{}"), StopHouses); }
	}
	// the one that names the event most exactly; of two that name it alike, the first that is complete
	const FWRJ& All = StopSets[TEXT("sets")];
	TArray<TPair<int32, int32>> Fit;
	for (int32 i = 0; i < All.Keys.Num(); ++i) { if (const int32 How = SsFits(All.Vals[i][TEXT("events")], EventId)) { Fit.Add({ How, i }); } }
	Fit.StableSort([](const TPair<int32, int32>& A, const TPair<int32, int32>& B) { return A.Key > B.Key; });
	FString Chosen; // stays empty when there is none, so that this is not tried again for every screen
	for (const TPair<int32, int32>& F : Fit)
	{
		const FString Stage = TEXT("set_") + All.Keys[F.Value];
		const FWRJ& E = All.Vals[F.Value];
		if (!RealSets.Contains(Stage))
		{
			FWRJ Place; TArray<FString> Missing;
			if (!WriteStopSet(E, Place, Missing)) { UE_LOG(LogWhiteout, Warning, TEXT("Stop sets: '%s' keeps the plain place, not on this machine: %s"), *All.Keys[F.Value], *FString::Join(Missing, TEXT(", "))); continue; }
			const double From = FPlatformTime::Seconds();
			FWRStageDef Def;
			Def.Origin = SsOrigin(F.Value);
			Stages.Add(Stage, Def);
			StopPlain.Add(Stage, E.Has(TEXT("like")) ? E[TEXT("like")].S() : FString(TEXT("roadside")));
			BuildRealScene(Stage, Place);
			ReadyRealWreck(); // in the editor: no grey surfaces the first time after an import
			ApplyTuning(); // what the debug menu has saved for this place
			for (const FWRJ& M : E[TEXT("moves")].Arr)
			{
				USceneComponent* Part = ScenePart(Stage, M[TEXT("id")].S());
				if (!Part) { UE_LOG(LogWhiteout, Warning, TEXT("Stop sets: nothing in '%s' is called '%s'."), *Stage, *M[TEXT("id")].S()); continue; }
				FStopMove Mv; Mv.Stage = Stage; Mv.Part = Part; Mv.From = Part->GetRelativeLocation();
				Mv.By = FVector(M[TEXT("by")][0].N(), M[TEXT("by")][1].N(), M[TEXT("by")][2].N());
				Mv.First = M[TEXT("first")].N(); Mv.Every = M[TEXT("every")].N(); Mv.Stop = M[TEXT("stop")].N();
				StopMoves.Add(Mv);
			}
			UE_LOG(LogWhiteout, Display, TEXT("Stop sets: '%s' built in %.2f s."), *All.Keys[F.Value], FPlatformTime::Seconds() - From);
		}
		Chosen = Stage;
		break;
	}
	StopSetOf.Add(EventId, Chosen);
}

/** The place of the event on screen, from its first page to its outcome. Empty: it has none. */
FString AWRDirector::StopSetNow() const
{
	if (!Game || !Game->GetSeenEvents().Num() || IsLeading() || Tune(TEXT("look.stopsets"), 1.f) < 0.5f) { return FString(); }
	const FString& Id = Game->GetSeenEvents().Last();
	const FString* Stage = StopSetOf.Find(Id);
	if (!Stage || !RealSets.Contains(*Stage)) { return FString(); }
	return Game->FindEvent(Id)[TEXT("title")].S() == Game->GetScreen().Title ? *Stage : FString();
}

/** The place an event's own place was made from: whoever only knows the old ones (the sound) goes by that. */
FString AWRDirector::PlainStage(const FString& Stage) const
{
	const FString* Like = StopPlain.Find(Stage);
	return Like ? *Like : Stage;
}

void AWRDirector::TickStopSet(float Dt)
{
	if (!StopPlain.Contains(CurStage)) { return; }
	StopClock += Dt;
	for (const FStopMove& M : StopMoves)
	{
		USceneComponent* Part = M.Stage == CurStage ? M.Part.Get() : nullptr;
		const double Speed = M.By.Size();
		if (!Part || Speed <= 0.0) { continue; }
		double Way = Speed * StopClock;
		if (M.Stop > 0.0) { Way = M.Stop * (1.0 - FMath::Exp(-Way / M.Stop)); } // slower and slower, and never quite there
		else if (M.Every > 0.0 && Way > M.First) { Way = M.First + FMath::Fmod(Way - M.First, M.Every); } // a train of cars that are all alike has no end
		Part->SetRelativeLocation(M.From + M.By * (Way / Speed));
	}
}
