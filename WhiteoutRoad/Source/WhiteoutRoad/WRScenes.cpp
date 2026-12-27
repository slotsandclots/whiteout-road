// The realistic look of the playable scenes: the night camp, the roadside stop and the drive. Where everything stands,
// how it is lit and from where it is filmed is data/scenes.json (explained in docs/scenes.md), so a scene can be tuned
// without a build. People, vehicles, road and pines come from the same packs as the wreck (WRWreck.cpp).
//
// A scene is built only if everything it names is on this machine and everybody and every vehicle of the game has a
// realistic version. If not, that whole scene keeps its basic shapes: the two looks are never mixed. Everything is
// built before the first screen, so nothing appears while it is being looked at.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRPoseAnim.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraActor.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#if WITH_EDITOR
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionTime.h"
#endif
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

namespace
{
	const float ScTile = 1540.f; // one piece of the road, as AddRealRoadTile lays it

	/** Where tree k of a piece of the drive stands: the first four close to the road, the others behind them. */
	FVector ScRoadside(FRandomStream& Rng, int32 k, int32 Trees, float& Yaw, float& Size)
	{
		const float Out = k < 4 ? Rng.FRandRange(950.f, 1500.f) : Rng.FRandRange(1700.f, 2700.f);
		const float Along = -1540.f * (k / 2 + Rng.FRandRange(0.1f, 0.9f)) / FMath::Max(1.f, Trees * 0.5f);
		Yaw = Rng.FRandRange(0.f, 360.f); Size = Rng.FRandRange(0.45f, 0.9f);
		return FVector(Along, ((k % 2) ? 1.f : -1.f) * Out, -6);
	}

	template <class T> T* ScLoad(const FString& Path)
	{
		return Path.IsEmpty() ? nullptr : LoadObject<T>(nullptr, *(Path + TEXT(".") + FPackageName::GetShortName(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	float ScNum(const FWRJ& J, const TCHAR* Key, float Default) { return J.Has(Key) ? (float)J[Key].N() : Default; }
	FVector ScVec(const FWRJ& J) { return FVector(J[0].N(), J[1].N(), J[2].N()); }
	FVector2D ScFlat(const FWRJ& J) { return FVector2D(J[0].N(), J[1].N()); }
	float ScYaw(const FVector2D& From, const FVector2D& To) { return FMath::RadiansToDegrees(FMath::Atan2((float)(To.Y - From.Y), (float)(To.X - From.X))); }

	void ScPaths(const FWRJ& J, TSet<FString>& Out)
	{
		if (J.Type == FWRJ::EType::Str && J.S().StartsWith(TEXT("/"))) { Out.Add(J.S()); }
		for (const FWRJ& A : J.Arr) { ScPaths(A, Out); }
		for (const FWRJ& V : J.Vals) { ScPaths(V, Out); }
	}
	void ScPut(FWRJ& Obj, const FString& Key, const FWRJ& Value)
	{
		const int32 i = Obj.Keys.IndexOfByKey(Key);
		if (i != INDEX_NONE) { Obj.Vals[i] = Value; return; }
		Obj.Type = FWRJ::EType::Obj;
		Obj.Keys.Add(Key); Obj.Vals.Add(Value);
	}
	/** Every value called Name, anywhere in a piece of a recipe, becomes Value. */
	void ScSetNum(FWRJ& J, const TCHAR* Name, double Value)
	{
		for (int32 i = 0; i < J.Keys.Num(); ++i)
		{
			if (J.Keys[i] == Name) { J.Vals[i].Type = FWRJ::EType::Num; J.Vals[i].Num = Value; }
			else { ScSetNum(J.Vals[i], Name, Value); }
		}
		for (FWRJ& A : J.Arr) { ScSetNum(A, Name, Value); }
	}
	/** Gives every cloth colour in a piece of a recipe the same new value. */
	void ScTint(FWRJ& J, const FWRJ& Color)
	{
		for (int32 i = 0; i < J.Keys.Num(); ++i)
		{
			if (J.Keys[i] == TEXT("A_CrowdColor_main")) { const FWRJ Alpha = J.Vals[i][3]; J.Vals[i] = Color; J.Vals[i].Arr.Add(Alpha); }
			else { ScTint(J.Vals[i], Color); }
		}
		for (FWRJ& A : J.Arr) { ScTint(A, Color); }
	}
	void ScHair(FWRJ& Part, const FWRJ& Hair)
	{
		if (Hair.Has(TEXT("melanin")))
		{
			for (const TCHAR* Name : { TEXT("hairMelanin"), TEXT("HairMelanin"), TEXT("BeardMelanin"), TEXT("EyebrowsMelanin"), TEXT("MustacheMelanin") }) { ScSetNum(Part, Name, Hair[TEXT("melanin")].N()); }
			for (const TCHAR* Name : { TEXT("hairRedness"), TEXT("HairRedness"), TEXT("BeardRedness"), TEXT("EyebrowsRedness"), TEXT("MustacheRedness") }) { ScSetNum(Part, Name, 0.05); }
		}
		if (!Hair.Has(TEXT("white")) || !Part.Has(TEXT("groom"))) { return; }
		for (int32 k = 0; k < Part.Keys.Num(); ++k)
		{
			if (Part.Keys[k] != TEXT("mats")) { continue; }
			for (FWRJ& Mat : Part.Vals[k].Arr)
			{
				FWRJ S = Mat[TEXT("s")];
				ScPut(S, TEXT("WhiteAmount"), Hair[TEXT("white")]);
				ScPut(Mat, TEXT("s"), S);
			}
		}
	}
	/** The highest point of a placed mesh near a spot, in the world. */
	float ScTopAt(const UStaticMeshComponent* C, const FVector& Spot, float Reach, float Default)
	{
		const UStaticMesh* Mesh = C ? C->GetStaticMesh() : nullptr;
		const FStaticMeshRenderData* Data = Mesh ? Mesh->GetRenderData() : nullptr;
		if (!Data || Data->LODResources.Num() == 0) { return Default; }
		const FPositionVertexBuffer& Points = Data->LODResources[0].VertexBuffers.PositionVertexBuffer;
		if (!Points.GetVertexData()) { return Default; }
		const FTransform At = C->GetComponentTransform();
		float Top = -1.e6f;
		for (uint32 i = 0; i < Points.GetNumVertices(); ++i)
		{
			const FVector P = At.TransformPosition(FVector(Points.VertexPosition(i)));
			if (FVector::Dist2D(P, Spot) < Reach) { Top = FMath::Max(Top, (float)P.Z); }
		}
		return Top > -1.e5f ? Top : Default;
	}
}

// ------------------------------------------------------------------ which scenes can have it

void AWRDirector::InitRealScenes()
{
	if (!bRealWreck || !FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("scenes.json")), ScenesData)) { return; }

	// more people: somebody of the wreck in other clothes
	FWRJ More;
	if (FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("crew_people.json")), More))
	{
		const FWRJ& New = More[TEXT("people")];
		for (int32 i = 0; i < New.Keys.Num(); ++i)
		{
			FWRJ Copy = WreckPeople[New.Vals[i][TEXT("like")].S()];
			if (!Copy.IsObj()) { UE_LOG(LogWhiteout, Warning, TEXT("Art: '%s' is like '%s', who is not in wreck_people.json."), *New.Keys[i], *New.Vals[i][TEXT("like")].S()); continue; }
			const FWRJ& Tint = New.Vals[i][TEXT("tint")];
			const FWRJ& Hair = New.Vals[i][TEXT("hair")];
			for (int32 k = 0; k < Copy.Keys.Num(); ++k)
			{
				if (Copy.Keys[k] != TEXT("parts")) { continue; }
				for (FWRJ& Part : Copy.Vals[k].Arr)
				{
					const FString Name = Part[TEXT("part")].S();
					if (Tint.Has(*Name)) { ScTint(Part, Tint[Name]); }
					if (Hair.IsObj() && (Name == TEXT("Face") || Part.Has(TEXT("groom")))) { ScHair(Part, Hair); }
				}
			}
			if (New.Vals[i].Has(TEXT("stand"))) { ScPut(Copy, TEXT("stand"), New.Vals[i][TEXT("stand")]); }
			if (New.Vals[i].Has(TEXT("mood"))) { ScPut(Copy, TEXT("mood"), New.Vals[i][TEXT("mood")]); }
			ScPut(WreckPeople, New.Keys[i], Copy);
		}
	}
	// more vehicles: one of the wreck's in another colour
	FWRJ Vehicles = WreckArt[TEXT("vehicles")];
	const FWRJ& Cars = ScenesData[TEXT("cars")];
	for (int32 i = 0; i < Cars.Keys.Num(); ++i)
	{
		if (Vehicles[Cars.Keys[i]].Has(TEXT("else"))) { continue; } // a model of our own that is on this machine: no repainted stand-in
		FWRJ V = Vehicles[Cars.Vals[i][TEXT("like")].S()];
		if (!V.IsObj()) { continue; }
		if (Cars.Vals[i][TEXT("paint")].Len() == 3) { ScPut(V, TEXT("paint"), Cars.Vals[i][TEXT("paint")]); }
		ScPut(Vehicles, Cars.Keys[i], V);
	}
	ScPut(WreckArt, TEXT("vehicles"), Vehicles);
	// a place with a room of our own ("own", see tools/rooms) uses it once all of it is on this machine, and its plain "set" until then
	FWRJ Places = ScenesData[TEXT("scenes")];
	for (int32 i = 0; i < Places.Keys.Num(); ++i)
	{
		FWRJ& Place = Places.Vals[i];
		const int32 At = Place.Keys.IndexOfByKey(TEXT("own"));
		if (At == INDEX_NONE) { continue; }
		const FWRJ Ours = Place.Vals[At];
		Place.Keys.RemoveAt(At); Place.Vals.RemoveAt(At);
		TSet<FString> Models;
		ScPaths(Ours, Models);
		int32 Gone = 0;
		for (const FString& P : Models) { Gone += FPackageName::DoesPackageExist(P) ? 0 : 1; }
		if (Gone == 0) { ScPut(Place, TEXT("set"), Ours); }
		else { UE_LOG(LogWhiteout, Warning, TEXT("Art: '%s' keeps its plain set, %d of our own models are not on this machine."), *Places.Keys[i], Gone); }
	}
	ScPut(ScenesData, TEXT("scenes"), Places);
	const FWRJ& Nights = ScenesData[TEXT("nights")];
	for (int32 i = 0; i < Nights.Keys.Num(); ++i) { NightStages.Add(Nights.Keys[i], Nights.Vals[i].S()); }
}

void AWRDirector::BuildRealScenes()
{
	if (!bRealWreck || !ScenesData.IsObj()) { return; }
	int32 Gaps = 0;
	for (const FWRJ* Person : Data->AllPeople())
	{
		if (!WreckPeople[(*Person)[TEXT("id")].S()].IsObj()) { ++Gaps; UE_LOG(LogWhiteout, Warning, TEXT("Art: no realistic person for '%s'."), *(*Person)[TEXT("id")].S()); }
	}
	if (Gaps > 0) { UE_LOG(LogWhiteout, Warning, TEXT("Art: the camp, the stops and the drive keep their low-poly look.")); return; }

	SceneFill = NewObject<UDirectionalLightComponent>(this);
	SceneFill->SetMobility(EComponentMobility::Movable);
	SceneFill->SetupAttachment(Root);
	SceneFill->SetLightColor(FLinearColor(0.55f, 0.72f, 1.f));
	SceneFill->SetCastShadows(false);
	SceneFill->LightingChannels.bChannel0 = false; // people and vehicles only, as at the wreck
	SceneFill->LightingChannels.bChannel1 = true;
	SceneFill->SetHiddenInGame(true);
	SceneFill->RegisterComponent();

	const FWRJ& All = ScenesData[TEXT("scenes")];
	for (int32 i = 0; i < All.Keys.Num(); ++i)
	{
		const FString& Stage = All.Keys[i];
		const bool bOwn = All.Vals[i].Has(TEXT("origin")); // a place the basic shapes do not have: for one opening, or for the night
		if ((!bOwn && !Stages.Contains(Stage)) || !All.Vals[i][TEXT("on")].B()) { continue; }
		TSet<FString> Paths;
		ScPaths(All.Vals[i], Paths);
		int32 Missing = 0;
		for (const FString& P : Paths) { if (!FPackageName::DoesPackageExist(P)) { ++Missing; UE_LOG(LogWhiteout, Warning, TEXT("Art: the scene '%s' needs %s, which is not on this machine."), *Stage, *P); } }
		for (const FWRJ& Rock : All.Vals[i][TEXT("rocks")].Arr) { if (!ArtAsset(Rock[TEXT("slot")].S())) { ++Missing; } }
		if (All.Vals[i].Has(TEXT("fires")) && !ArtAsset(TEXT("campfire_logs"))) { ++Missing; }
		if (!Cast<UMaterialInterface>(ArtAsset(TEXT("snow_ground")))) { ++Missing; }
		if (Missing > 0) { UE_LOG(LogWhiteout, Warning, TEXT("Art: %d things are missing for '%s'. It keeps its low-poly look."), Missing, *Stage); continue; }
		if (bOwn)
		{
			FWRStageDef Def;
			Def.Origin = ScVec(All.Vals[i][TEXT("origin")]);
			Stages.Add(Stage, Def);
			if (All.Vals[i].Has(TEXT("opening"))) { OpeningStages.Add(All.Vals[i][TEXT("opening")].S(), Stage); }
		}
		BuildRealScene(Stage, All.Vals[i]);
		UE_LOG(LogWhiteout, Display, TEXT("Art: the scene '%s' uses its realistic look."), *Stage);
	}
}

// ------------------------------------------------------------------ building one

void AWRDirector::BuildRealScene(const FString& Stage, const FWRJ& J)
{
	FWRStageDef& D = Stages[Stage];
	USceneComponent* R = AddGroup(Root, D.Origin);
	RealSets.Add(Stage, R);
	if (USceneComponent* Old = StageRoots.FindRef(Stage)) { Old->SetHiddenInGame(true, true); }

	FSceneLook& Look = SceneLooks.Add(Stage, FSceneLook());
	Look.Moon = ScNum(J, TEXT("moon"), 0.13f);
	Look.Exposure = ScNum(J, TEXT("exposure"), 0.9f);
	Look.Day = ScNum(J, TEXT("day"), J.Has(TEXT("dry")) ? 0.6f : 1.f); // into a room it comes only through the windows
	if (J.Has(TEXT("haze"))) { Look.Haze = FLinearColor(J[TEXT("haze")][0].N(), J[TEXT("haze")][1].N(), J[TEXT("haze")][2].N()); }
	if (J.Has(TEXT("moontint"))) { Look.MoonTint = FLinearColor(J[TEXT("moontint")][0].N(), J[TEXT("moontint")][1].N(), J[TEXT("moontint")][2].N()); }
	if (J.Has(TEXT("moonfrom"))) { Look.MoonFrom = FRotator(J[TEXT("moonfrom")][0].N(), J[TEXT("moonfrom")][1].N(), 0); }
	if (J.Has(TEXT("fill"))) { Look.Fill = FRotator(J[TEXT("fill")][0].N(), J[TEXT("fill")][1].N(), 0); Look.FillIntensity = J[TEXT("fill")][2].N(); }

	const FWRJ& Car = J[TEXT("car")];
	Look.Lamps = ScNum(Car, TEXT("lamps"), 1.f);
	Look.Cabin = ScNum(Car, TEXT("cabin"), 1.f);
	Look.bLampShadows = Car[TEXT("shadows")].B();
	D.CarPos = FVector(Car[TEXT("at")][0].N(), Car[TEXT("at")][1].N(), 0);
	D.CarYaw = ScNum(Car, TEXT("yaw"), 0.f);
	D.bSeated = J[TEXT("seated")].B();
	if (J.Has(TEXT("player"))) { D.PlayerSpot = FVector(J[TEXT("player")][0].N(), J[TEXT("player")][1].N(), J[TEXT("player")][2].N()); } // the third may be left out, as for the spots
	if (J.Has(TEXT("spots")))
	{
		D.Spots.Reset();
		for (const FWRJ& S : J[TEXT("spots")].Arr)
		{
			if (S.Has(TEXT("yaw"))) { Look.Faces.Add(D.Spots.Num(), S[TEXT("yaw")].N()); }
			if (S.Has(TEXT("move"))) { Look.Moves.Add(D.Spots.Num(), S[TEXT("move")].S()); }
			if (S[TEXT("mirror")].B()) { Look.Mirrors.Add(D.Spots.Num()); }
			if (S.Has(TEXT("pitch"))) { Look.Leans.Add(D.Spots.Num(), FRotator(S[TEXT("pitch")].N(), S[TEXT("yaw")].N(), S[TEXT("roll")].N())); }
			if (S.Has(TEXT("moveAt"))) { Look.MoveAts.Add(D.Spots.Num(), S[TEXT("moveAt")].N()); }
			if (S.Has(TEXT("sit"))) { Look.Sits.Add(D.Spots.Num(), FVector2D(S[TEXT("sit")].N(), S[TEXT("yaw")].N())); }
			D.Spots.Add(FVector(S[TEXT("at")][0].N(), S[TEXT("at")][1].N(), S[TEXT("at")][2].N())); // the third may be left out: on the ground
		}
	}
	if (J.Has(TEXT("pinned")))
	{
		Look.bPinned = true;
		const FWRJ& Pin = J[TEXT("pinned")];
		Look.bPinnedSeat = Pin.Has(TEXT("seat"));
		Look.PinnedAt = Look.bPinnedSeat ? ScVec(Pin[TEXT("seat")]) : FVector(Pin[TEXT("at")][0].N(), Pin[TEXT("at")][1].N(), 0);
		Look.PinnedPitch = ScNum(Pin, TEXT("pitch"), 0.f);
		Look.PinnedYaw = ScNum(J[TEXT("pinned")], TEXT("yaw"), 0.f);
		Look.PinnedMove = Pin[TEXT("move")].S();
		Look.PinnedMoveAt = ScNum(Pin, TEXT("moveAt"), 0.f);
	}
	if (J.Has(TEXT("wayin"))) { Look.WayIn = FVector(J[TEXT("wayin")][0].N(), J[TEXT("wayin")][1].N(), 0).GetSafeNormal(); }
	Look.Until = J[TEXT("until")].S();
	Look.Then = J[TEXT("then")].S();
	for (const FString& Id : J[TEXT("only")].Strings()) { Look.Only.Add(Id); }
	Look.bNoBodies = J[TEXT("nobodies")].B();
	Look.bNoField = J[TEXT("nofield")].B();
	for (const FWRJ& V : J[TEXT("voices")].Arr)
	{
		FWRShot Shot;
		Shot.Pos = ScVec(V[TEXT("from")]); Shot.Look = ScVec(V[TEXT("look")]); Shot.FOV = ScNum(V, TEXT("fov"), 45.f);
		Look.Voices.Add(V[TEXT("who")].S(), Shot);
		if (V[TEXT("always")].B()) { Look.VoicesAlways.Add(V[TEXT("who")].S()); }
		if (V[TEXT("pinned")].B()) { Look.VoicesPinned.Add(V[TEXT("who")].S()); }
	}
	const FWRJ& Snd = J[TEXT("sound")];
	Look.Wind = ScNum(Snd, TEXT("wind"), 1.f);
	if (Snd.Has(TEXT("loop"))) { Look.Loop = FName(*Snd[TEXT("loop")].S()); Look.LoopVol = ScNum(Snd, TEXT("vol"), 0.5f); }
	for (const FWRJ& E : Snd[TEXT("calls")].Arr)
	{
		FSceneLook::FCall C;
		C.Sound = FName(*E[TEXT("sound")].S()); C.Who = E[TEXT("who")].S();
		C.First = ScNum(E, TEXT("first"), 3.f); C.Every = ScNum(E, TEXT("every"), 10.f); C.Vol = ScNum(E, TEXT("vol"), 1.f);
		Look.Calls.Add(C);
	}
	if (J.Has(TEXT("playerseat")))
	{
		const FWRJ& P = J[TEXT("playerseat")];
		Look.bPlayerSeat = true;
		Look.PlayerSeatAt = ScVec(P[TEXT("at")]);
		Look.PlayerSeatRot = FRotator(ScNum(P, TEXT("pitch"), 0.f), ScNum(P, TEXT("yaw"), 0.f), ScNum(P, TEXT("roll"), 0.f));
	}
	for (const FWRJ& B : J[TEXT("dry")].Arr) { Look.Dry.Add(FBox(D.Origin + FVector(B[0].N(), B[1].N(), B[2].N()), D.Origin + FVector(B[3].N(), B[4].N(), B[5].N()))); }
	Look.bWatched = J.Has(TEXT("watched"));
	const auto Film = [&J](const FWRJ& List, TArray<FWRShot>& Out)
	{
		Out.Reset();
		const auto Add = [&Out](const FWRJ& S)
		{
			FWRShot Shot;
			Shot.Pos = ScVec(S[TEXT("from")]); Shot.Look = ScVec(S[TEXT("look")]); Shot.FOV = ScNum(S, TEXT("fov"), 55.f);
			Out.Add(Shot);
		};
		for (const FWRJ& S : List.Arr) { Add(S); }
		if (J.Has(TEXT("watched"))) { Add(J[TEXT("watched")]); }
	};
	Film(J[TEXT("shots")], D.Shots);
	if (J.Has(TEXT("long")))
	{
		const FWRJ& L = J[TEXT("long")];
		Look.bLong = true;
		Look.CarAt[0] = D.CarPos; Look.CarTurn[0] = D.CarYaw; Look.ShotsFor[0] = D.Shots;
		Look.CarAt[1] = FVector(L[TEXT("car")][TEXT("at")][0].N(), L[TEXT("car")][TEXT("at")][1].N(), 0);
		Look.CarTurn[1] = ScNum(L[TEXT("car")], TEXT("yaw"), 0.f);
		Film(L[TEXT("shots")], Look.ShotsFor[1]);
	}

	if (J.Has(TEXT("set"))) // written like the set of an intro
	{
		TMap<FString, USceneComponent*> Named;
		// nothing here has a time, but what swings or flickers goes on doing so while the player thinks
		FWRSetHooks Living;
		Living.Mover = [this](USceneComponent* C, const FWRJ& E, const FVector&, const FRotator& Rot, const FVector&, const FVector&)
		{
			if (!C || !E.Has(TEXT("swing"))) { return; }
			const FWRJ& By = E[TEXT("swing")];
			FAlive A; A.Part = C; A.Rest = Rot;
			A.Swing = FRotator(By[TEXT("rot")][0].N(), By[TEXT("rot")][1].N(), By[TEXT("rot")][2].N());
			A.Every = FMath::Max(0.2f, ScNum(By, TEXT("every"), 3.f)); A.Phase = ScNum(By, TEXT("phase"), 0.f);
			Alive.Add(A);
		};
		Living.Dim = [this](ULightComponent* Light, UStaticMeshComponent* Shape, const FLinearColor& Color, float Full, const FWRJ& E)
		{
			if (!E.Has(TEXT("flicker")) && !E.Has(TEXT("stutter")) && !E.Has(TEXT("blink"))) { return; }
			FAlive A; A.Light = Light; A.Color = Color; A.Full = Full;
			A.Flicker = ScNum(E, TEXT("flicker"), 0.f); A.Stutter = ScNum(E, TEXT("stutter"), 0.f); A.Blink = ScNum(E, TEXT("blink"), 0.f); A.Ends = E[TEXT("ends")].Strings(); A.Phase = ScNum(E, TEXT("phase"), A.Blink > 0.f ? 0.f : Alive.Num() * 1.7f);
			if (Shape)
			{
				UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(EmissiveMat, this);
				Mid->SetVectorParameterValue(TEXT("Color"), Color);
				Shape->SetMaterial(0, Mid);
				A.Glow = Mid;
			}
			Alive.Add(A);
		};
		BuildSet(J[TEXT("set")], R, true, Named, &Living);
		for (const TPair<FString, USceneComponent*>& N : Named) { Look.Named.Add(N.Key, N.Value); }
	}
	if (J.Has(TEXT("before")))
	{
		TMap<FString, USceneComponent*> Named;
		USceneComponent* B = AddGroup(R, FVector::ZeroVector);
		BuildSet(J[TEXT("before")], B, true, Named);
		Look.Before = B;
	}

	// ---------- the road, the rail beside it, the forest
	for (const FWRJ& Road : J[TEXT("roads")].Arr)
	{
		const FVector2D A = ScFlat(Road[TEXT("from")]), B = ScFlat(Road[TEXT("to")]);
		USceneComponent* G = AddGroup(R, FVector(A.X, A.Y, 0), FRotator(0, ScYaw(A, B), 0));
		for (float X = 0.f; X <= (float)FVector2D::Distance(A, B); X += ScTile) { AddRealRoadTile(G, X, 0.f); }
	}
	if (UStaticMesh* Rail = Cast<UStaticMesh>(ArtAsset(TEXT("guardrail"))))
	{
		const FVector Size = Rail->GetBoundingBox().GetSize();
		const float Step = FMath::Max(100.f, FMath::Max((float)Size.X, (float)Size.Y) * (80.f / FMath::Max(1.f, (float)Size.Z)));
		for (const FWRJ& E : J[TEXT("rails")].Arr)
		{
			const FVector2D A = ScFlat(E[TEXT("from")]), B = ScFlat(E[TEXT("to")]);
			USceneComponent* G = AddGroup(R, FVector(A.X, A.Y, 0), FRotator(0, ScYaw(A, B), 0));
			for (float X = 0.f; X < (float)FVector2D::Distance(A, B); X += Step) { PlaceArtMesh(G, TEXT("guardrail"), FVector(X, 0, 0), FRotator::ZeroRotator, 80.f, true); }
		}
	}
	if (J.Has(TEXT("trees")))
	{
		const FWRJ& Wood = J[TEXT("trees")];
		const FWRJ& Area = Wood[TEXT("area")];
		FRandomStream Rng(Wood[TEXT("seed")].I());
		const int32 Want = Wood[TEXT("count")].I();
		const float Gap = ScNum(Wood, TEXT("gap"), 330.f);
		TArray<FVector2D> Trunks;
		for (int32 Try = 0; Try < Want * 14 && Trunks.Num() < Want; ++Try)
		{
			const FVector2D P(Rng.FRandRange((float)Area[0].N(), (float)Area[2].N()), Rng.FRandRange((float)Area[1].N(), (float)Area[3].N()));
			const float Yaw = Rng.FRandRange(0.f, 360.f), Size = Rng.FRandRange((float)Wood[TEXT("size")][0].N(), (float)Wood[TEXT("size")][1].N());
			bool bNo = false;
			for (const FWRJ& K : Wood[TEXT("keep")].Arr) { bNo = bNo || (P.X > K[0].N() && P.Y > K[1].N() && P.X < K[2].N() && P.Y < K[3].N()); }
			for (const FWRJ& K : Wood[TEXT("clear")].Arr) { bNo = bNo || FVector2D::Distance(P, FMath::ClosestPointOnSegment2D(P, ScFlat(K[TEXT("from")]), ScFlat(K[TEXT("to")]))) < K[TEXT("r")].N(); }
			for (const FVector2D& T : Trunks) { bNo = bNo || FVector2D::Distance(P, T) < Gap; }
			if (bNo) { continue; }
			Trunks.Add(P);
			if (J.Has(TEXT("watched")))
			{
				// nothing in front of the camera out there. The place stays taken, so that all the other trees stand where they stood
				const FVector2D Eye = ScFlat(J[TEXT("watched")][TEXT("from")]), At = ScFlat(J[TEXT("watched")][TEXT("look")]);
				if (FVector2D::Distance(P, Eye) < 450.f || FVector2D::Distance(P, FMath::ClosestPointOnSegment2D(P, Eye, At)) < 300.f) { continue; }
			}
			AddRealTree(R, FVector(P.X, P.Y, -6), Yaw, Size);
		}
	}

	// ---------- the drive: pieces of road with their own trees, which go by
	if (J.Has(TEXT("scroll")))
	{
		const FWRJ& S = J[TEXT("scroll")];
		const int32 Tiles = FMath::Max(2, S[TEXT("tiles")].I()), Trees = S[TEXT("trees")].I();
		Look.ScrollSpeed = ScNum(S, TEXT("speed"), 1300.f);
		Look.ScrollSpan = Tiles * ScTile;
		Look.ScrollBack = FMath::Clamp(ScNum(S, TEXT("back"), 0.42f), 0.1f, 0.9f);
		FRandomStream Rng(S[TEXT("seed")].I());
		for (int32 i = 0; i < Tiles; ++i)
		{
			USceneComponent* G = AddGroup(R, FVector((i - Tiles * Look.ScrollBack) * ScTile, 0, 0));
			AddRealRoadTile(G, 0, 0);
			for (int32 k = 0; k < Trees; ++k)
			{
				float Yaw, Size;
				const FVector At = ScRoadside(Rng, k, Trees, Yaw, Size);
				AddRealTree(G, At, Yaw, Size);
			}
			// they rush past: moving shadows would flicker over the road, and cost a new shadow map every frame
			TArray<USceneComponent*> Pines; G->GetChildrenComponents(true, Pines);
			for (USceneComponent* P : Pines) { if (UMeshComponent* Pine = P == G->GetAttachChildren()[0] ? nullptr : Cast<UMeshComponent>(P)) { Pine->SetCastShadow(false); PineSize.Add(Pine, (float)Pine->GetRelativeScale3D().X); } }
			// ploughed banks on both sides, added after the trees were counted
			if (S.Has(TEXT("banks")))
			{
				for (int32 k = 0; k < 4; ++k)
				{
					const float Side = k < 2 ? 1.f : -1.f;
					UStaticMeshComponent* C = AddSnowPiece(G, (k % 2) ? TEXT("snow_bank_b") : TEXT("snow_bank_a"), FVector((k % 2) ? 385.f : -385.f, Side * S[TEXT("banks")].N(), 0), Side > 0 ? 0.f : 180.f);
					if (C) { C->SetCastShadow(false); C->ComponentTags.Add(TEXT("Bank")); }
				}
			}
			SceneScrollers.Add(G);
		}
	}

	// ---------- vehicles somebody left, with the snow of the last days on them
	for (const FWRJ& V : J[TEXT("vehicles")].Arr)
	{
		const FString& Id = V[TEXT("v")].S();
		USceneComponent* G = AddRealVehicle(R, Id, FVector(V[TEXT("at")][0].N(), V[TEXT("at")][1].N(), ScNum(V, TEXT("z"), 0.f)), FRotator(ScNum(V, TEXT("pitch"), 0.f), ScNum(V, TEXT("yaw"), 0.f), ScNum(V, TEXT("roll"), 0.f)));
		if (G && V[TEXT("own")].B())
		{
			FSceneLook::FOwn O;
			O.Id = Id; O.Group = G; O.At = FVector(V[TEXT("at")][0].N(), V[TEXT("at")][1].N(), 0); O.Yaw = ScNum(V, TEXT("yaw"), 0.f);
			Look.Owns.Add(O);
		}
		if (G && V.Has(TEXT("lamps"))) { AddRealLamps(G, Id, V[TEXT("lamps")].N(), 0.6f, 0.6f); }
		if (!G) { UE_LOG(LogWhiteout, Warning, TEXT("Art: '%s' has no vehicle '%s'."), *Stage, *Id); continue; }
		if (!V.Has(TEXT("snow"))) { continue; }
		const FWRJ& Cap = V[TEXT("snow")]; // where its middle is, half its length, half its width
		const UStaticMesh* Body = ScLoad<UStaticMesh>(WreckArt[TEXT("vehicles")][Id][TEXT("parts")][0].S());
		const float Top = Body ? (float)Body->GetBoundingBox().Max.Z : 170.f;
		AddLeeSnow(G, Body);
		if (AddRoofCap(G, Cap, Top)) { continue; }
		ApplyArtSurface(AddShape(G, Sphere, FVector(Cap[0].N(), 0, Top - 5.f), FRotator::ZeroRotator, FVector(Cap[1].N() / 50.0, Cap[2].N() / 50.0, 0.30), FLinearColor(0.8f, 0.84f, 0.92f)), TEXT("snow_ground"), 2.f);
	}

	for (const FWRJ& E : J[TEXT("buildings")].Arr)
	{
		USceneComponent* In = Look.Named.FindRef(E[TEXT("in")].S()).Get(); // part of something in the set that moves: the boat
		BuildHouse(In ? In : R, E);
	}

	// ---------- people who only stand there
	for (const FWRJ& E : J[TEXT("crowd")].Arr)
	{
		// "before": they leave with what is only there until the opening's choice is made
		USceneComponent* On = R;
		if (E[TEXT("before")].B())
		{
			if (!Look.Before.IsValid()) { Look.Before = AddGroup(R, FVector::ZeroVector); }
			On = Look.Before.Get();
		}
		USceneComponent* G = AddGroup(On, FVector(E[TEXT("at")][0].N(), E[TEXT("at")][1].N(), E[TEXT("at")][2].N()), FRotator(0, ScNum(E, TEXT("yaw"), 0.f), 0));
		const float Phase = 1.f + Bystanders.Num() * 1.9f;
		USkeletalMeshComponent* Base = AddRealPerson(G, E[TEXT("who")].S(), Phase);
		if (!Base) { UE_LOG(LogWhiteout, Warning, TEXT("Art: '%s' has no realistic person '%s'."), *Stage, *E[TEXT("who")].S()); continue; }
		Bystanders.Add({ Stage, Base });
		if (!E.Has(TEXT("move"))) { continue; }
		SetupMoveAnim(Base, E[TEXT("who")].S());
		// lying down or bent double, the body is not where the figure stands: without this it would be culled
		TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
		for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(WRPersonBounds); } }
		FPosed P; P.Stage = Stage; P.Move = E[TEXT("move")].S(); P.Base = Base; P.At = ScNum(E, TEXT("moveAt"), 0.f); P.Phase = Phase * 7.f; P.bMirror = E[TEXT("mirror")].B();
		Posed.Add(P);
	}

	AddSnowy(R, J[TEXT("snowy")]);

	// ---------- stones, bags
	for (const FWRJ& E : J[TEXT("rocks")].Arr)
	{
		const bool bSeat = E.Has(TEXT("seat"));
		UStaticMeshComponent* C = PlaceArtMesh(R, E[TEXT("slot")].S(), FVector(E[TEXT("at")][0].N(), E[TEXT("at")][1].N(), -8), FRotator(0, ScNum(E, TEXT("yaw"), 0.f), 0), ScNum(E, TEXT("size"), 180.f), bSeat);
		if (!C || !bSeat) { continue; }
		// a stone to sit on: sunk into the snow, or lifted, until it is as high as a seat where somebody sits
		const FVector Seat = ScVec(E[TEXT("seat")]);
		const float Top = ScTopAt(C, D.Origin + Seat, 26.f, (float)(D.Origin.Z + E[TEXT("size")].N() - 8.0));
		C->AddRelativeLocation(FVector(0, 0, D.Origin.Z + Seat.Z - Top));
		UE_LOG(LogWhiteout, Display, TEXT("Art: the seat in '%s' was %.0f cm high and is now %.0f."), *Stage, Top - D.Origin.Z, Seat.Z);
	}
	for (const FWRJ& E : J[TEXT("bags")].Arr)
	{
		UStaticMesh* Mesh = ScLoad<UStaticMesh>(E[TEXT("mesh")].S());
		if (!Mesh) { continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(R);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		const FRotator Lie(0, ScNum(E, TEXT("yaw"), 0.f), 82.f);
		const FBox Box = Mesh->GetBoundingBox().TransformBy(FTransform(Lie));
		// the middle of the bag goes where the file says, whatever the pivot of the mesh is
		const FVector Mid = Box.GetCenter();
		C->SetRelativeLocationAndRotation(FVector(E[TEXT("at")][0].N() - Mid.X, E[TEXT("at")][1].N() - Mid.Y, -Box.Min.Z - 1.0), Lie);
		C->RegisterComponent();
	}

	// ---------- fires and lamps
	for (const FWRJ& E : J[TEXT("fires")].Arr) { BuildSceneFire(R, E); }
	for (const FWRJ& L : J[TEXT("lights")].Arr)
	{
		const FVector At = ScVec(L[TEXT("at")]);
		const FLinearColor Color(L[TEXT("color")][0].N(), L[TEXT("color")][1].N(), L[TEXT("color")][2].N());
		UPointLightComponent* Made = L.Has(TEXT("to"))
			? AddSpotLight(R, At, (ScVec(L[TEXT("to")]) - At).Rotation(), Color, ScNum(L, TEXT("cd"), 100.f), ScNum(L, TEXT("radius"), 3000.f), ScNum(L, TEXT("cone"), 40.f), L[TEXT("shadow")].B())
			: AddPointLight(R, At, Color, ScNum(L, TEXT("cd"), 5.f), ScNum(L, TEXT("radius"), 3000.f), L[TEXT("shadow")].B());
		Made->SetVolumetricScatteringIntensity(ScNum(L, TEXT("haze"), 0.5f));
	}

	if (J[TEXT("snow")].IsObj()) { BuildSceneSnow(R, J[TEXT("snow")], D); }
	for (const FWRJ& E : J[TEXT("snow")].Arr) { BuildSceneSnow(R, E, D); } // or several pieces
	R->SetHiddenInGame(true, true); // UseLook shows it when the game is there
}

/** Drifts and lumps shaped here, trodden flat where people stand, with footprints along the paths the file names. */
void AWRDirector::BuildSceneSnow(USceneComponent* Parent, const FWRJ& J, const FWRStageDef& D)
{
	UMaterialInterface* Snow = Cast<UMaterialInterface>(ArtAsset(TEXT("snow_ground")));
	if (!Snow) { return; }
	const FVector2D From = ScFlat(J[TEXT("from")]), Size = ScFlat(J[TEXT("size")]);
	const float Step = FMath::Max(5.f, ScNum(J, TEXT("step"), 9.f));
	const int32 NX = FMath::RoundToInt32((float)Size.X / Step), NY = FMath::RoundToInt32((float)Size.Y / Step);

	struct FPrint { FVector2D At, Dir; };
	TArray<FPrint> Prints;
	FRandomStream Feet(7);
	for (const FWRJ& T : J[TEXT("trails")].Arr)
	{
		const FVector2D A = ScFlat(T[0]), Z = ScFlat(T[1]);
		const FVector2D Dir = (Z - A).GetSafeNormal(), Side(-Dir.Y, Dir.X);
		int32 N = 0;
		for (float L = 20.f; L < (float)FVector2D::Distance(A, Z); L += Feet.FRandRange(38.f, 58.f))
		{
			const float Off = ((++N % 2) ? 11.f : -11.f) + Feet.FRandRange(-6.f, 6.f);
			const float Turn = Feet.FRandRange(-14.f, 14.f);
			Prints.Add({ A + Dir * L + Side * Off, Dir.GetRotated(Turn) });
		}
	}

	TArray<float> H; H.SetNumUninitialized((NX + 1) * (NY + 1));
	const auto At = [&](int32 X, int32 Y) -> float& { return H[FMath::Clamp(Y, 0, NY) * (NX + 1) + FMath::Clamp(X, 0, NX)]; };
	for (int32 Y = 0; Y <= NY; ++Y)
	{
		for (int32 X = 0; X <= NX; ++X)
		{
			const FVector2D P = From + FVector2D(X, Y) * Step;
			float Z = 5.f + 7.f * FMath::PerlinNoise2D(P / 170.0) + 4.5f * FMath::PerlinNoise2D(P / 61.0 + FVector2D(9, 4)) + 2.2f * FMath::PerlinNoise2D(P / 23.0 + FVector2D(3, 8));
			Z = FMath::Max(Z, 0.8f);
			// trodden flat where somebody stands, so that nobody floats or wades
			float Near = (float)FVector2D::Distance(P, FVector2D(D.PlayerSpot));
			for (const FVector& Spot : D.Spots) { Near = FMath::Min(Near, (float)FVector2D::Distance(P, FVector2D(Spot))); }
			Z = FMath::Lerp(1.2f, Z, FMath::SmoothStep(24.f, 80.f, Near));
			for (const FWRJ& F : J[TEXT("flat")].Arr) { Z = FMath::Lerp((float)F[TEXT("z")].N(), Z, FMath::SmoothStep((float)F[TEXT("r")][0].N(), (float)F[TEXT("r")][1].N(), (float)FVector2D::Distance(P, ScFlat(F[TEXT("at")])))); }
			for (const FPrint& Pr : Prints)
			{
				const FVector2D To = P - Pr.At;
				if (To.SizeSquared() > 1600.0) { continue; }
				const float R = FMath::Sqrt(FMath::Square((float)(To | Pr.Dir) / 17.f) + FMath::Square((float)(To ^ Pr.Dir) / 9.f));
				Z += R < 1.f ? -4.5f * (1.f - R * R) : 1.5f * FMath::Max(0.f, 1.f - FMath::Abs(R - 1.35f) * 2.5f);
			}
			const float Edge = (float)FMath::Min(FMath::Min(P.X - From.X, From.X + Size.X - P.X), FMath::Min(P.Y - From.Y, From.Y + Size.Y - P.Y));
			At(X, Y) = FMath::Lerp(-3.f, FMath::Max(Z, 0.4f), FMath::SmoothStep(0.f, 220.f, Edge));
		}
	}

	FMeshDescription Desc;
	FStaticMeshAttributes Attr(Desc);
	Attr.Register();
	const FPolygonGroupID Group = Desc.CreatePolygonGroup();
	Desc.ReserveNewVertices(H.Num()); Desc.ReserveNewVertexInstances(H.Num()); Desc.ReserveNewTriangles(NX * NY * 2);
	TArray<FVertexInstanceID> Inst; Inst.Reserve(H.Num());
	for (int32 Y = 0; Y <= NY; ++Y)
	{
		for (int32 X = 0; X <= NX; ++X)
		{
			const FVector2D P = From + FVector2D(X, Y) * Step;
			const FVertexID V = Desc.CreateVertex();
			Attr.GetVertexPositions()[V] = FVector3f(P.X, P.Y, At(X, Y));
			const FVertexInstanceID I = Desc.CreateVertexInstance(V);
			const FVector3f N = FVector3f((At(X - 1, Y) - At(X + 1, Y)) / (2 * Step), (At(X, Y - 1) - At(X, Y + 1)) / (2 * Step), 1.f).GetSafeNormal();
			Attr.GetVertexInstanceNormals()[I] = N;
			Attr.GetVertexInstanceTangents()[I] = FVector3f(1, 0, 0).Cross(N).Cross(N).GetSafeNormal() * -1.f;
			Attr.GetVertexInstanceBinormalSigns()[I] = 1.f;
			Attr.GetVertexInstanceUVs().Set(I, 0, FVector2f(P / 1000.0));
			Inst.Add(I);
		}
	}
	for (int32 Y = 0; Y < NY; ++Y)
	{
		for (int32 X = 0; X < NX; ++X)
		{
			const FVertexInstanceID A = Inst[Y * (NX + 1) + X], B = Inst[Y * (NX + 1) + X + 1], C = Inst[(Y + 1) * (NX + 1) + X], E = Inst[(Y + 1) * (NX + 1) + X + 1];
			Desc.CreateTriangle(Group, { A, C, B });
			Desc.CreateTriangle(Group, { B, C, E });
		}
	}
	UStaticMesh* Mesh = NewObject<UStaticMesh>(this);
	Mesh->GetStaticMaterials().Add(FStaticMaterial(Snow));
	UStaticMesh::FBuildMeshDescriptionsParams Params;
	Params.bFastBuild = true;
	Params.bBuildSimpleCollision = false;
	Mesh->BuildFromMeshDescriptions({ &Desc }, Params);

	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent);
	C->SetStaticMesh(Mesh);
	C->bDisallowNanite = true;
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent();
	ApplyArtSurface(C, TEXT("snow_ground"), 1.f);
}

// ------------------------------------------------------------------ fire

/** A flame drawn by a small shader made here: no pack on this machine has one. One card, and what is drawn on it. */
void AWRDirector::MakeFlame()
{
	if (FlameCard) { return; }
#if WITH_EDITOR
	UMaterial* M = NewObject<UMaterial>(this);
	M->MaterialDomain = MD_Surface;
	M->BlendMode = BLEND_Additive;
	M->SetShadingModel(MSM_Unlit);
	M->TwoSided = true;
	const auto Add = [M](UMaterialExpression* E) { E->Material = M; M->GetExpressionCollection().AddExpression(E); };
	UMaterialExpressionTextureCoordinate* UV = NewObject<UMaterialExpressionTextureCoordinate>(M); Add(UV);
	UMaterialExpressionTime* Time = NewObject<UMaterialExpressionTime>(M); Add(Time);
	UMaterialExpressionScalarParameter* Seed = NewObject<UMaterialExpressionScalarParameter>(M); Seed->ParameterName = TEXT("Seed"); Add(Seed);
	UMaterialExpressionScalarParameter* Glow = NewObject<UMaterialExpressionScalarParameter>(M); Glow->ParameterName = TEXT("Glow"); Glow->DefaultValue = 1.f; Add(Glow);
	UMaterialExpressionCustom* Draw = NewObject<UMaterialExpressionCustom>(M); Add(Draw);
	Draw->OutputType = CMOT_Float3;
	Draw->Description = TEXT("Flame");
	Draw->Inputs.Reset();
	const auto Plug = [Draw](const TCHAR* Name, UMaterialExpression* E) { FCustomInput In; In.InputName = Name; In.Input.Connect(0, E); Draw->Inputs.Add(In); };
	Plug(TEXT("UV"), UV); Plug(TEXT("T"), Time); Plug(TEXT("Seed"), Seed); Plug(TEXT("Glow"), Glow);
	// noise that runs upward bends and tears a tongue that is widest near the logs. V is the height, 0 at the bottom
	Draw->Code = TEXT(R"(
float x = UV.x * 2.0 - 1.0, v = UV.y;
float2 q = float2(x * 1.5 + Seed * 7.3, v * 2.0 - fmod(T, 600.0) * 2.1 + Seed * 3.1);
float a = 0.0, amp = 0.5;
for (int i = 0; i < 4; i++)
{
	float2 c = floor(q), f = q - c;
	f = f * f * (3.0 - 2.0 * f);
	float4 k = float4(dot(c, float2(127.1, 311.7)), dot(c + float2(1, 0), float2(127.1, 311.7)), dot(c + float2(0, 1), float2(127.1, 311.7)), dot(c + float2(1, 1), float2(127.1, 311.7)));
	float4 h = frac(abs(sin(fmod(k, 6.28318))) * 43758.5453);
	a += amp * lerp(lerp(h.x, h.y, f.x), lerp(h.z, h.w, f.x), f.y);
	q = q * 2.03 + float2(1.7, 9.2);
	amp *= 0.5;
}
float n = a - 0.47;
float w = 0.62 * sqrt(saturate(v * 9.0 + 0.25)) * pow(saturate(1.0 - v), 0.75) + 0.02;
float d = 1.0 - abs(x + n * 1.3 * v) / w;
float s = saturate(d * 1.25 + n * 2.4 * pow(max(v, 0.0001), 0.6) - v * 0.55 + 0.12);
s *= saturate(v * 14.0) * saturate((1.0 - v) * 5.0) * saturate((1.0 - abs(x)) * 6.0);
return float3(s * 3.6, pow(s, 2.1) * 2.1, pow(s, 4.0) * 0.9) * Glow;
)");
	M->GetEditorOnlyData()->EmissiveColor.Connect(0, Draw);
	M->PostEditChange();
	FlameMat = M;
#endif
	if (!FlameMat) { return; }

	// a card one metre wide and one metre high that stands on its lower edge and faces +X
	FMeshDescription Desc;
	FStaticMeshAttributes Attr(Desc);
	Attr.Register();
	const FPolygonGroupID Group = Desc.CreatePolygonGroup();
	FVertexInstanceID I[4];
	for (int32 k = 0; k < 4; ++k)
	{
		const float U = (float)(k % 2), V = (float)(k / 2);
		const FVertexID P = Desc.CreateVertex();
		Attr.GetVertexPositions()[P] = FVector3f(0, (U - 0.5f) * 100.f, V * 100.f);
		I[k] = Desc.CreateVertexInstance(P);
		Attr.GetVertexInstanceNormals()[I[k]] = FVector3f(1, 0, 0);
		Attr.GetVertexInstanceTangents()[I[k]] = FVector3f(0, 1, 0);
		Attr.GetVertexInstanceBinormalSigns()[I[k]] = 1.f;
		Attr.GetVertexInstanceUVs().Set(I[k], 0, FVector2f(U, V));
	}
	Desc.CreateTriangle(Group, { I[0], I[2], I[1] });
	Desc.CreateTriangle(Group, { I[1], I[2], I[3] });
	FlameCard = NewObject<UStaticMesh>(this);
	FlameCard->GetStaticMaterials().Add(FStaticMaterial(FlameMat));
	UStaticMesh::FBuildMeshDescriptionsParams Params;
	Params.bFastBuild = true;
	Params.bBuildSimpleCollision = false;
	FlameCard->BuildFromMeshDescriptions({ &Desc }, Params);
}

void AWRDirector::BuildSceneFire(USceneComponent* Parent, const FWRJ& J)
{
	USceneComponent* G = AddGroup(Parent, FVector(J[TEXT("at")][0].N(), J[TEXT("at")][1].N(), ScNum(J, TEXT("z"), 0.f)));
	const float Wide = ScNum(J, TEXT("logs"), 110.f), Cd = ScNum(J, TEXT("cd"), 22.f);
	if (Wide > 60.f) { if (bCaptureSeq) { SeqNamed.Add(TEXT("fire"), G); } else { CampFire = G; } } // one lit for an event can go out too
	if (Wide > 60.f) // a smaller one burns in a drum
	{
		// three crossed, not one big one. The flames stand right on them and would burn them out to white, so they have a weak light of their own
		const float Long = Wide * 0.68f;
		const FVector At[] = { FVector(-6, -9, 0), FVector(8, 6, 3), FVector(-2, 4, 12) };
		const FRotator Turn[] = { FRotator(0, 14, 0), FRotator(4, 82, 0), FRotator(-9, 141, 0) };
		for (int32 i = 0; i < 3; ++i)
		{
			if (UStaticMeshComponent* Log = PlaceArtMesh(G, TEXT("campfire_logs"), At[i], Turn[i], Long, false)) { Log->SetLightingChannels(false, false, true); }
		}
		UPointLightComponent* Low = AddPointLight(G, FVector(0, 0, 70), FLinearColor(1.f, 0.42f, 0.14f), 1.4f, 200.f, false);
		Low->SetLightingChannels(false, false, true);
		FlickerLights.Add(Low); FlickerBase.Add(1.4f);
	}
	// the coals, glowing between the logs
	AddShape(G, Sphere, FVector(0, 0, 5), FRotator::ZeroRotator, FVector(Wide * 0.0055f, Wide * 0.0048f, 0.16f), FLinearColor(1.f, 0.16f, 0.02f) * 2.2f, true);

	if (J.Has(TEXT("flames"))) { MakeFlame(); }
	int32 Index = 0;
	for (const FWRJ& F : J[TEXT("flames")].Arr) // where, how wide, how high
	{
		if (!FlameCard) { break; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(G);
		C->SetStaticMesh(FlameCard);
		C->bDisallowNanite = true;
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetRelativeLocation(FVector(F[0].N(), F[1].N(), 10));
		C->SetRelativeScale3D(FVector(1.0, F[2].N() / 100.0, F[3].N() / 100.0));
		UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(FlameMat, this);
		Mid->SetScalarParameterValue(TEXT("Seed"), 1.f + 1.7f * Index++);
		C->SetMaterial(0, Mid);
		C->RegisterComponent();
		if (bCaptureSeq) { SeqParts.Add(C); }
		FlameCards.Add(C);
	}
	FRandomStream Rng(31);
	for (int32 i = 0; i < 16; ++i)
	{
		FEmber E;
		E.From = FVector(Rng.FRandRange(-22.f, 22.f), Rng.FRandRange(-22.f, 22.f), 25.f);
		E.Phase = Rng.FRandRange(0.f, 5.f);
		E.Life = Rng.FRandRange(1.6f, 3.4f);
		E.Dot = AddShape(G, Sphere, E.From, FRotator::ZeroRotator, FVector(0.007f), FLinearColor(1.f, 0.35f, 0.05f) * 7.f, true, false);
		Embers.Add(E);
	}

	// the one strong light of the scene: low and warm, everybody's shadow runs away from it
	UPointLightComponent* L = AddPointLight(G, FVector(0, 0, ScNum(J, TEXT("height"), 58.f)), FLinearColor(1.f, 0.46f, 0.16f), Cd, 2400.f, true);
	L->SetSourceRadius(12.f);
	L->SetVolumetricScatteringIntensity(0.5f);
	FlickerLights.Add(L); FlickerBase.Add(Cd);
}

void AWRDirector::DouseFire(bool bOut)
{
	const USceneComponent* Camp = CampFire.Get();
	const USceneComponent* Lit = SeqNamed.FindRef(TEXT("fire")).Get();
	if (!Camp && !Lit) { return; }
	const auto Of = [Camp, Lit](const USceneComponent* C) { const USceneComponent* On = C ? C->GetAttachParent() : nullptr; return On && (On == Camp || On == Lit); };
	for (USceneComponent* C : FlameCards) { if (Of(C)) { C->SetVisibility(!bOut); } }
	if (Lit) { for (USceneComponent* C : Lit->GetAttachChildren()) { if (C && C->ComponentHasTag(TEXT("flame"))) { C->SetVisibility(!bOut); } } }
	for (const FEmber& E : Embers) { if (UStaticMeshComponent* Dot = E.Dot.Get()) { if (Of(Dot)) { Dot->SetVisibility(!bOut); } } }
	for (UPointLightComponent* L : FlickerLights) { if (Of(L)) { L->SetVisibility(!bOut); } }
}

// ------------------------------------------------------------------ showing it, and what moves in it

void AWRDirector::SetCarLamps(const FSceneLook& Look)
{
	if (!RealCar) { return; }
	if (CarLampsOf.Get() != RealCar)
	{
		// a new car: how bright its lamps are made is what "1" means in the file
		CarLampsOf = RealCar;
		CarLamps.Reset();
		TArray<USceneComponent*> Parts; RealCar->GetChildrenComponents(true, Parts);
		for (USceneComponent* P : Parts)
		{
			if (UPointLightComponent* L = Cast<UPointLightComponent>(P))
			{
				FCarLamp C; C.Light = L; C.Base = L->Intensity; C.bCabin = FMath::IsNearlyEqual(L->AttenuationRadius, 380.f, 1.f); C.bShadow = L->CastShadows;
				CarLamps.Add(C);
			}
		}
	}
	for (const FCarLamp& C : CarLamps)
	{
		if (UPointLightComponent* L = C.Light.Get())
		{
			L->SetIntensity(C.Base * (C.bCabin ? Look.Cabin : Look.Lamps) * Tune(TEXT("look.lamps"), 1.f));
			L->SetCastShadows(C.bShadow || (Look.bLampShadows && L->IsA<USpotLightComponent>()));
		}
	}
}

FVector AWRDirector::CarStand(const FWRStageDef& D) const
{
	if (Hold.bCar) { return Hold.CarAt; }
	if (D.bSeated || !RealCar || !Game || !RealSets.Contains(CurStage)) { return D.CarPos; }
	const float Front = CarFront();
	return D.CarPos - FRotator(0, D.CarYaw, 0).RotateVector(FVector(FMath::Max(0.f, Front - 240.f), 0, 0));
}

void AWRDirector::ShowRealScene(bool bReal)
{
	const bool bHere = bReal && !bRealIntro && RealSets.Contains(CurStage);
	for (const TPair<FString, TObjectPtr<USceneComponent>>& S : RealSets) { if (S.Value) { S.Value->SetHiddenInGame(!(bHere && S.Key == CurStage), true); } }
	if (bHere && Game)
	{
		const FSceneLook& Now = SceneLooks[CurStage];
		if (USceneComponent* B = Now.Before.Get()) { B->SetHiddenInGame(Game->HasCar(), true); }
		for (const FSceneLook::FOwn& O : Now.Owns) { if (USceneComponent* V = O.Group.Get()) { V->SetHiddenInGame(Game->HasCar() && Game->GetCarId() == O.Id, true); } }
	}
	// nobody pays for people who are not on show
	for (const TPair<FString, TObjectPtr<USkeletalMeshComponent>>& B : Bystanders)
	{
		TArray<USceneComponent*> Parts; B.Value->GetChildrenComponents(true, Parts); Parts.Add(B.Value);
		for (USceneComponent* P : Parts) { P->SetComponentTickEnabled(bHere && B.Key == CurStage); }
	}
	const FSceneLook Plain; // the wreck: its lamps as they were made
	FSceneLook Look = bHere ? SceneLooks[CurStage] : Plain;
	if (bHere && IsParked()) { Look.Lamps *= Game->GetPhase() == TEXT("night") ? 0.f : 0.5f; Look.Cabin *= 0.6f; }
	// asleep in the car with the engine off: only what is left of a torch. The heater keeps the dashboard lit
	if (bHere && Game && Stages[CurStage].bSeated && Game->GetPhase() == TEXT("night") && Game->GetCamp() == TEXT("car")) { Look.Cabin *= 0.4f; }
	Look.Cabin *= 1.f - 0.3f * DayWanted(); // the lamp in the car does less by day
	if (SceneFill)
	{
		SceneFill->SetHiddenInGame(!bHere);
		SceneFill->SetWorldRotation(Look.Fill);
		SceneFill->SetIntensity(Look.FillIntensity);
	}
	SetCarLamps(Look);
}

void AWRDirector::TickScene(float Dt)
{
	TickCalls();
	TickStopSet(Dt);
	if (!bLookReal || !Camera || !FlameCards.Num() || !RealSets.Contains(CurStage)) { return; }
	const FVector Eye = Camera->GetActorLocation();
	for (USceneComponent* C : FlameCards)
	{
		if (C) { C->SetWorldRotation(FRotator(0, (Eye - C->GetComponentLocation()).Rotation().Yaw, 0)); }
	}
	for (const FEmber& E : Embers)
	{
		UStaticMeshComponent* Dot = E.Dot.Get();
		if (!Dot) { continue; }
		const float A = FMath::Frac((Clock + E.Phase) / E.Life), T = A * E.Life;
		// up, swaying, taken by the wind, and out
		Dot->SetRelativeLocation(E.From + FVector(-34.f * A * T + 7.f * FMath::Sin(T * 3.1f + E.Phase), 9.f * FMath::Sin(T * 2.3f + E.Phase * 2.f), 75.f * T));
		Dot->SetRelativeScale3D(FVector(0.007f * (1.f - A * A)));
	}
}

USceneComponent* AWRDirector::ScenePart(const FString& Stage, const FString& Id) const
{
	const FSceneLook* Look = SceneLooks.Find(Stage);
	const TWeakObjectPtr<USceneComponent>* Part = Look ? Look->Named.Find(Id) : nullptr;
	return Part ? Part->Get() : nullptr;
}

void AWRDirector::ScrollScene(float Dt)
{
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	if (!Look || Look->ScrollSpan <= 0.f) { return; }
	const float Back = -Look->ScrollSpan * Look->ScrollBack - ScTile, Front = Back + Look->ScrollSpan;
	for (USceneComponent* G : SceneScrollers)
	{
		if (!G) { continue; }
		FVector P = G->GetRelativeLocation();
		P.X -= Look->ScrollSpeed * Dt;
		// a piece that has gone by comes again far ahead with its trees set anew: the player may sit here for an hour and never pass the same wood twice
		const bool bAgain = P.X < Back;
		if (bAgain) { P.X += Look->ScrollSpan; }
		G->SetRelativeLocation(P);
		// at both ends, far out in the haze, the trees come up and go down slowly, so none of them pops in or out
		const float Tall = FMath::SmoothStep(0.f, 3600.f, Front - (float)P.X) * FMath::SmoothStep(0.f, 2400.f, (float)P.X - Back);
		if (Tall >= 1.f && G->ComponentTags.Num()) { continue; } // full grown, and has been told so
		G->ComponentTags.Reset();
		if (Tall >= 1.f) { G->ComponentTags.Add(TEXT("Tall")); }
		int32 k = 0;
		int32 Trees = 0;
		for (USceneComponent* C : G->GetAttachChildren()) { Trees += PineSize.Contains(C) ? 1 : 0; }
		for (USceneComponent* C : G->GetAttachChildren())
		{
			float* Size = PineSize.Find(C);
			if (!Size) { if (C->ComponentHasTag(TEXT("Bank"))) { C->SetRelativeScale3D(FVector(1, 1, FMath::Max(0.004f, Tall))); } continue; }
			const bool bOwn = C->IsA<UStaticMeshComponent>(); // ours keep their size, which fits their shape, and their snow side to the wind
			if (bAgain)
			{
				float Yaw, Fresh;
				const FVector At = ScRoadside(RoadRng, k, Trees, Yaw, Fresh);
				if (!bOwn) { *Size = Fresh; }
				C->SetRelativeLocationAndRotation(At, FRotator(0, bOwn ? PineYaw(G, Yaw) : Yaw, 0));
			}
			++k;
			const double Now = FMath::Max(0.004f, *Size * Tall);
			C->SetRelativeScale3D(FVector(Now, C->GetRelativeScale3D().Y < 0.0 ? -Now : Now, Now));
		}
	}
}

/** What the lens of the car that drives beside them does: it rides on the same bad road, so theirs sways against it, and the far wood does not. */
FVector AWRDirector::RideShake() const
{
	if (CurStage != TEXT("car_interior") || Seq.IsValid() || IsParked()) { return FVector::ZeroVector; }
	const float Rough = 0.65f + 0.35f * FMath::Sin(Clock * 0.37f) * FMath::Sin(Clock * 0.23f + 1.f);
	return Rough * FVector(1.6f * FMath::Sin(Clock * 0.53f),
		1.5f * FMath::Sin(Clock * 1.9f) + 0.5f * FMath::Sin(Clock * 5.3f + 2.f),
		1.7f * FMath::Sin(Clock * 3.1f + 1.f) + 0.9f * FMath::Sin(Clock * 7.7f) * FMath::Sin(Clock * 0.9f));
}

/** Sits somebody down at their spot if the scene has a seat there. */
bool AWRDirector::SitAtSpot(const FString& Who, USceneComponent* Fig, const USkeletalMeshComponent* Base)
{
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	const FWRStageDef& D = Stages[CurStage];
	const int32 Index = Who == TEXT("player") ? INDEX_NONE : SpotOf(Who);
	if (!Look || !D.Spots.IsValidIndex(Index)) { return false; }
	const FVector2D* Sit = Look->Sits.Find(Index);
	if (!Sit) { return false; }
	if (Hold.bAlarm)
	{
		// on their feet, a step in front of where they sat
		Fig->SetRelativeLocation(D.Origin + D.Spots[Index] + FRotator(0, Sit->Y, 0).RotateVector(FVector(62, 0, 0)));
		return false;
	}
	if (Look->Moves.Contains(Index)) { return false; } // a movement of its own brings the height of the seat with it
	// the hips are about 10 cm above what they rest on
	Fig->SetRelativeLocationAndRotation(D.Origin + D.Spots[Index] + FVector(0, 0, Sit->X + 10.0 - RealHips(Base)), FRotator(0, Sit->Y, 0));
	return true;
}

// ------------------------------------------------------------------ cars of the events. The people are in WRMoments.cpp

/** An orange lamp that goes on and off, every so many seconds: the bulb and what it lights. On a car of an event it is gone with that car. */
void AWRDirector::AddBlinker(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Color, float Candelas, float Every, float Phase)
{
	Alive.RemoveAll([](const FAlive& Old) { return !Old.Light.IsValid() && !Old.Glow.IsValid() && !Old.Part.IsValid(); });
	FAlive A;
	UStaticMeshComponent* Bulb = AddShape(Parent, Sphere, Loc, FRotator::ZeroRotator, FVector(0.16f), Color, true, false);
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(EmissiveMat, this);
	Bulb->SetMaterial(0, Mid);
	A.Light = AddPointLight(Parent, Loc + FVector(-14, 0, 6), Color, Candelas, 1400.f, false);
	A.Glow = Mid; A.Color = Color * 14.f; A.Full = Candelas; A.Blink = Every; A.Phase = Phase;
	Alive.Add(A);
}

USceneComponent* AWRDirector::AddSeqVehicle(bool bReal, const TCHAR* RealId, const FVector& Loc, float Yaw, const FLinearColor& Color, float Candelas)
{
	USceneComponent* G = bReal ? AddRealVehicle(Root, RealId, Loc, FRotator(0, Yaw, 0)) : nullptr;
	if (!G) { return AddVehicle(Root, Loc, Yaw, Color, Candelas); }
	if (Candelas > 0.f) { AddRealLamps(G, RealId, Candelas, 0.6f, 0.f); }
	return G;
}
