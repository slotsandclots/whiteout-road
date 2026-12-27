// The realistic look of the opening wreck: real people, vehicles, forest road and pines from the packs that
// data/art.json names under "wreck". The other scenes that have a realistic look are in WRScenes.cpp.
//
// The two looks are never mixed. If one asset is missing, or wreck.look is "lowpoly" (or the game is started
// with -WRLowPoly), the whole scene stays low-poly. The people and the car are shared with the other scenes, so
// they carry both looks and UseLook() shows one of them, with bHiddenInGame: the rules use visibility, and the
// two never get in each other's way.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "AssetCompilingManager.h"
#include "StaticMeshAttributes.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimInstance.h"
#include "AnimationRuntime.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture.h"
#include "GroomAsset.h"
#include "GroomBindingAsset.h"
#include "GroomComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace
{
	const TCHAR* WkMood = TEXT("/Game/CitySampleCrowd/Character/Anims/Facial/Crowd_Concerned");
	const FLinearColor WkLamp(1.f, 0.90f, 0.72f);
	/** Where the drive before the crash is filmed: a stretch of road of its own, far from every stage. */
	const FVector WkDrive(0, 230000, 0);
	/** The radio on the dashboard, in the space of the bus. */
	const FVector WkRadio(514, -22, 124);
	/** When the wreck settles under everybody, at the end of the opening. */
	// the opening, in seconds: the bus lands on its side, the picture goes, comes back inside, goes outside
	const float WkHit = 26.1f, WkBlack = 26.85f, WkBack = 28.5f, WkOut = 39.4f, WkRate = 1.18f;
	const float WkLurch = 101.4f, WkDaleOut = 50.55f; // until he is out nobody is seen behind him
	const float WkRoadScale = 2.f, WkTile = 770.f * WkRoadScale;
	const int32 WkTiles = 12;
	/** How fast the bus drives, and the ground under it: centimetres a second. */
	const float WkSpeed = 1300.f;

	/** The movement of the body on its springs while the bus drives: slow heave, roll and pitch, and a knock every few seconds. */
	FTransform WkSway(float T)
	{
		const float K = FMath::Frac(T / 2.7f + 0.3f) * 2.7f, Knock = FMath::Exp(-5.f * K) * FMath::Sin(24.f * K), Side = FMath::Sin(FMath::FloorToFloat(T / 2.7f + 0.3f) * 2.4f);
		return FTransform(FRotator(0.3f * FMath::Sin(T * 3.4f + 0.5f) + 0.4f * Knock, 0.f, 0.6f * (0.7f * FMath::Sin(T * 2.3f) + 0.3f * FMath::Sin(T * 4.1f + 2.f)) + 0.6f * Side * Knock),
			FVector(0, 0, 1.5f * (0.6f * FMath::Sin(T * 5.1f) + 0.4f * FMath::Sin(T * 8.3f + 1.f)) + 2.2f * Knock));
	}

	/** A bank of ploughed snow as long as one piece of road, its two ends alike so that one runs on into the next. */
	UStaticMesh* WkBank(UObject* Outer, UMaterialInterface* Snow, float Height, bool bEnds = false)
	{
		const int32 NX = 77, NY = 16;
		const float SX = WkTile / NX, SY = 16.f;
		const auto At = [&](int32 X, int32 Y)
		{
			const float U = 2.f * PI * (float)X / NX, V = FMath::Clamp((float)Y / NY, 0.f, 1.f);
			const float Lump = 0.78f + 0.12f * FMath::Sin(U * 3.f + V * 4.f) + 0.10f * FMath::Sin(U * 7.f + 1.3f - V * 7.f) + 0.07f * FMath::Sin(U * 17.f + V * 11.f);
			const float End = bEnds ? FMath::SmoothStep(0.f, 0.2f, (float)X / NX) * (1.f - FMath::SmoothStep(0.8f, 1.f, (float)X / NX)) : 1.f; // or it runs out into the field at both ends
			return End * Height * Lump * FMath::SmoothStep(0.f, 0.32f, V) * (1.f - FMath::SmoothStep(0.45f, 1.f, V)) - 3.f; // steep to the road, long to the field
		};
		FMeshDescription Desc;
		FStaticMeshAttributes Attr(Desc);
		Attr.Register();
		const FPolygonGroupID Group = Desc.CreatePolygonGroup();
		TArray<FVertexInstanceID> Inst;
		for (int32 Y = 0; Y <= NY; ++Y)
		{
			for (int32 X = 0; X <= NX; ++X)
			{
				const FVertexID V = Desc.CreateVertex();
				Attr.GetVertexPositions()[V] = FVector3f(X * SX - WkTile * 0.5f, Y * SY, At(X, Y));
				const FVertexInstanceID I = Desc.CreateVertexInstance(V);
				const FVector3f N = FVector3f((At(X - 1, Y) - At(X + 1, Y)) / (2 * SX), (At(X, Y - 1) - At(X, Y + 1)) / (2 * SY), 1.f).GetSafeNormal();
				Attr.GetVertexInstanceNormals()[I] = N;
				Attr.GetVertexInstanceTangents()[I] = FVector3f(1, 0, 0).Cross(N).Cross(N).GetSafeNormal() * -1.f;
				Attr.GetVertexInstanceBinormalSigns()[I] = 1.f;
				Attr.GetVertexInstanceUVs().Set(I, 0, FVector2f(X * SX / 770.f, Y * SY / 770.f));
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
		UStaticMesh* Mesh = NewObject<UStaticMesh>(Outer);
		Mesh->GetStaticMaterials().Add(FStaticMaterial(Snow));
		UStaticMesh::FBuildMeshDescriptionsParams Params;
		Params.bFastBuild = true;
		Params.bBuildSimpleCollision = false;
		Mesh->BuildFromMeshDescriptions({ &Desc }, Params);
		return Mesh;
	}

	template <class T> T* WkLoad(const FString& Path)
	{
		return Path.IsEmpty() ? nullptr : LoadObject<T>(nullptr, *(Path + TEXT(".") + FPackageName::GetShortName(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	FVector WkVec(const FWRJ& J) { return FVector(J[0].N(), J[1].N(), J[2].N()); }
	FLinearColor WkColor(const FWRJ& J) { return FLinearColor(J[0].N(), J[1].N(), J[2].N(), J.Len() > 3 ? J[3].N() : 1.0); }

	/** Every asset path anywhere in a piece of the data. */
	void WkPaths(const FWRJ& J, TSet<FString>& Out)
	{
		if (J.Type == FWRJ::EType::Str && J.S().StartsWith(TEXT("/")) ) { Out.Add(J.S()); }
		for (const FWRJ& A : J.Arr) { WkPaths(A, Out); }
		for (const FWRJ& V : J.Vals) { WkPaths(V, Out); }
	}
	FWRSeqCam WkCut(float T, const FVector& P0, const FVector& P1, const FVector& L0, const FVector& L1, float FOV, float Shake = 0.f, float Roll0 = 0.f, float Roll1 = 0.f)
	{
		FWRSeqCam C; C.T = T; C.P0 = P0; C.P1 = P1; C.L0 = L0; C.L1 = L1; C.FOV0 = C.FOV1 = FOV; C.Shake = Shake; C.Roll0 = Roll0; C.Roll1 = Roll1;
		return C;
	}
	/**
	 * Two clocks. The film has its own; the people getting out of the bus keep the one their movements were made for ("story" seconds,
	 * tools/anim/leave_bus.js). At a cut the story may jump: what is only waiting and climbing is left out, or shown from somewhere else.
	 * Every time in TickLeavers and AimRealKey is story time, and so is WkLurch; a cut, a line or a sound at a story time goes through WkFilm.
	 */
	struct FWkPart { float Film, Story; };
	const float WkStoryOut = 41.4f, WkStart = WkStoryOut - 4.88f / WkRate; // from WkStart on everybody moves
	const FWkPart WkParts[] = { // film seconds are counted from WkOut
		{ 0.f, WkStoryOut }, // Dale in the opening, then the radio
		{ 4.35f, 50.75f },   // he is up, the boy behind him
		{ 6.85f, 56.f },     // "Do not stop for what?"
		{ 8.85f, 72.f },     // Vivian is out already
		{ 11.6f, 63.f },     // he listens
		{ 13.35f, 65.3f },   // Mara comes out
		{ 15.35f, 72.1f },   // what she sees
		{ 17.35f, 71.9f },   // she counts; the way in, where nothing moves
		{ 22.75f, 79.3f },  // the boy; what he says goes on over the next
		{ 23.75f, 80.85f },  // his hand and hers, and on to the end
	};
	float WkStory(float Film)
	{
		const float F = Film - WkOut + 0.0005f;
		if (F < 0.f) { return Film - WkOut + WkStoryOut; }
		int32 i = UE_ARRAY_COUNT(WkParts) - 1;
		while (i > 0 && F < WkParts[i].Film) { --i; }
		return WkParts[i].Story + FMath::Max(0.f, Film - WkOut - WkParts[i].Film);
	}
	/** When a moment of the story is seen, the last time if there are two; what has been left out falls on the cut after it. */
	float WkFilm(float Story)
	{
		for (int32 i = UE_ARRAY_COUNT(WkParts) - 1; i >= 0; --i)
		{
			const float Long = i + 1 < UE_ARRAY_COUNT(WkParts) ? WkParts[i + 1].Film - WkParts[i].Film : 1000.f;
			if (Story >= WkParts[i].Story - 0.001f && Story < WkParts[i].Story + Long) { return WkOut + WkParts[i].Film + Story - WkParts[i].Story; }
		}
		float Next = 1000.f, At = WkOut;
		for (const FWkPart& P : WkParts) { if (P.Story > Story && P.Story < Next) { Next = P.Story; At = WkOut + P.Film; } }
		return At;
	}
	void WkCue(FWRSequence& S, float T, TFunction<void()> Fn, bool bSound = false)
	{
		FWRSeqCue C; C.T = T; C.Fn = MoveTemp(Fn); C.bSound = bSound;
		S.Cues.Add(MoveTemp(C));
	}
	void WkFade(FWRSequence& S, float T0, float T1, float A0, float A1)
	{
		FWRSeqFade F; F.T0 = T0; F.T1 = T1; F.A0 = A0; F.A1 = A1;
		S.Fades.Add(F);
	}
}

// ------------------------------------------------------------------ is the realistic look possible here

void AWRDirector::InitRealWreck()
{
	bRealWreck = false;
	FWRJ Art, People;
	if (!FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("art.json")), Art)) { return; }
	WreckArt = Art[TEXT("wreck")];
	if (FParse::Param(FCommandLine::Get(), TEXT("WRLowPoly")) || WreckArt[TEXT("look")].S() != TEXT("realistic"))
	{
		UE_LOG(LogWhiteout, Display, TEXT("Art: the wreck uses its low-poly look (asked for)."));
		return;
	}
	FString PeopleFile = FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("wreck_people.json"));
	FParse::Value(FCommandLine::Get(), TEXT("WRPeople="), PeopleFile); // try other looks without touching the game's own file
	if (!FWRJ::Load(PeopleFile, People))
	{
		UE_LOG(LogWhiteout, Warning, TEXT("Art: no wreck_people.json. The wreck uses its low-poly look."));
		return;
	}
	WreckPeople = People[TEXT("people")];
	// a person of our own ("else", see tools/characters) who is not on this machine yet looks the way they did before
	const FWRJ Folk = WreckPeople;
	for (int32 i = 0; i < Folk.Keys.Num(); ++i)
	{
		const FWRJ& Before = Folk[Folk.Vals[i][TEXT("else")].S()];
		if (!Before.IsObj()) { continue; }
		TSet<FString> Needs;
		WkPaths(Folk.Vals[i], Needs);
		int32 Gone = 0;
		for (const FString& P : Needs) { Gone += FPackageName::DoesPackageExist(P) ? 0 : 1; }
		if (Gone == 0) { continue; }
		WreckPeople.Vals[i] = Before;
		UE_LOG(LogWhiteout, Warning, TEXT("Art: our own '%s' is not on this machine (%d files missing), the earlier look stands in."), *Folk.Keys[i], Gone);
	}
	// a vehicle of our own ("else", see tools/vehicles) that is not on this machine yet gives its place to the ready-made one it replaced, in its own colour
	FWRJ Vehicles = WreckArt[TEXT("vehicles")];
	const FWRJ Made = Vehicles;
	for (int32 i = 0; i < Made.Keys.Num(); ++i)
	{
		if (!Made.Vals[i].Has(TEXT("else"))) { continue; }
		auto Missing = [](const FWRJ& Car) { int32 N = 0; for (const FWRJ& Part : Car[TEXT("parts")].Arr) { N += FPackageName::DoesPackageExist(Part.S()) ? 0 : 1; } return N; };
		const int32 Gone = Missing(Made.Vals[i]);
		if (Gone == 0) { continue; }
		// the one it names may be ours as well and not here either (snowplow with loose wheels -> snowplow in one piece -> truck)
		FString Stand = Made.Vals[i][TEXT("else")].S(); FWRJ V = Made[Stand];
		for (int32 Step = 0; Step < 3 && V.Has(TEXT("else")) && Missing(V) > 0; ++Step) { Stand = V[TEXT("else")].S(); V = FWRJ(Made[Stand]); }
		const int32 Paint = V.Keys.IndexOfByKey(TEXT("paint"));
		if (Paint != INDEX_NONE) { V.Vals[Paint] = Made.Vals[i][TEXT("paint")]; }
		Vehicles.Vals[i] = V; // nothing at all if there is no other: then it is simply not there
		UE_LOG(LogWhiteout, Warning, TEXT("Art: our own '%s' is not on this machine (%d parts missing), '%s' stands in."), *Made.Keys[i], Gone, *Stand);
	}
	const int32 AtVehicles = WreckArt.Keys.IndexOfByKey(TEXT("vehicles"));
	if (AtVehicles != INDEX_NONE) { WreckArt.Vals[AtVehicles] = Vehicles; }
	TSet<FString> Paths;
	WkPaths(WreckArt, Paths); WkPaths(WreckPeople, Paths); Paths.Add(WkMood);
	int32 Missing = 0;
	for (const FString& P : Paths)
	{
		if (!FPackageName::DoesPackageExist(P)) { ++Missing; UE_LOG(LogWhiteout, Warning, TEXT("Art: the wreck needs %s, which is not on this machine."), *P); }
	}
	if (Missing > 0 || !WreckPeople.IsObj())
	{
		UE_LOG(LogWhiteout, Warning, TEXT("Art: %d of the wreck's %d assets are missing. The whole scene uses its low-poly look."), Missing, Paths.Num());
		return;
	}
	bRealWreck = true;
	UE_LOG(LogWhiteout, Display, TEXT("Art: the wreck uses its realistic look (%d assets, all here)."), Paths.Num());
}

// ------------------------------------------------------------------ people

UMaterialInterface* AWRDirector::RealMaterial(const FWRJ& M)
{
	UMaterialInterface* Parent = WkLoad<UMaterialInterface>(M[TEXT("m")].S());
	if (!Parent || M.Len() < 2) { return Parent; }
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Parent, this);
	const FWRJ& S = M[TEXT("s")];
	for (int32 i = 0; i < S.Keys.Num(); ++i) { Mid->SetScalarParameterValue(*S.Keys[i], S.Vals[i].N()); }
	const FWRJ& V = M[TEXT("v")];
	for (int32 i = 0; i < V.Keys.Num(); ++i) { Mid->SetVectorParameterValue(*V.Keys[i], WkColor(V.Vals[i])); }
	const FWRJ& T = M[TEXT("t")];
	for (int32 i = 0; i < T.Keys.Num(); ++i) { if (UTexture* Tex = WkLoad<UTexture>(T.Vals[i].S())) { Mid->SetTextureParameterValue(*T.Keys[i], Tex); } }
	return Mid;
}

void AWRDirector::HideBoots(USkeletalMeshComponent* Base, bool bBare)
{
	UStaticMesh* Foot[2] = { WkLoad<UStaticMesh>(TEXT("/Game/Own/People/SM_BareFoot_L")), WkLoad<UStaticMesh>(TEXT("/Game/Own/People/SM_BareFoot_R")) };
	if (!Base || (bBare && (!Foot[0] || !Foot[1]))) { return; }
	TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
	bool bHid = false;
	for (USceneComponent* Part : Parts)
	{
		if (Part->ComponentHasTag(TEXT("BareFoot"))) { if (!bBare) { Part->DestroyComponent(); } else { bHid = true; } continue; }
		USkeletalMeshComponent* C = Cast<USkeletalMeshComponent>(Part);
		if (!C || !C->GetSkeletalMeshAsset()) { continue; }
		const TArray<FName> Slots = C->GetMaterialSlotNames();
		for (int32 i = 0; i < Slots.Num(); ++i)
		{
			if (!Slots[i].ToString().Contains(TEXT("Boots"))) { continue; }
			for (int32 Lod = 0; Lod < C->GetNumLODs(); ++Lod) { C->ShowMaterialSection(i, INDEX_NONE, !bBare, Lod); }
		}
	}
	if (!bBare || bHid) { return; }
	const FReferenceSkeleton& Ref = Base->GetSkeletalMeshAsset()->GetRefSkeleton();
	for (int32 i = 0; i < 2; ++i)
	{
		// the foot was made straight, its toes along +Y; at rest the person stands with the feet turned out a little
		const int32 Bone = Ref.FindBoneIndex(i ? TEXT("foot_r") : TEXT("foot_l")), Ball = Ref.FindBoneIndex(i ? TEXT("ball_r") : TEXT("ball_l"));
		if (Bone == INDEX_NONE || Ball == INDEX_NONE) { continue; }
		const FTransform At = FAnimationRuntime::GetComponentSpaceTransformRefPose(Ref, Bone);
		const FVector To = FAnimationRuntime::GetComponentSpaceTransformRefPose(Ref, Ball).GetLocation() - At.GetLocation();
		const FQuat Turn = FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)) - 90., 0).Quaternion();
		UStaticMeshComponent* F = NewObject<UStaticMeshComponent>(this);
		F->SetMobility(EComponentMobility::Movable);
		F->SetupAttachment(Base, i ? TEXT("foot_r") : TEXT("foot_l"));
		F->SetStaticMesh(Foot[i]);
		F->SetRelativeRotation(At.GetRotation().Inverse() * Turn);
		F->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		F->SetLightingChannels(true, true, false); // like the rest of them
		F->ComponentTags.Add(TEXT("BareFoot"));
		F->RegisterComponent();
	}
}

/** The boots somebody took off: ours, if they have been brought into Unreal. */
bool AWRDirector::LeftBoots(USceneComponent* Under)
{
	UStaticMesh* Mesh = WkLoad<UStaticMesh>(TEXT("/Game/Own/People/SM_LeftBoots"));
	if (!Mesh) { return false; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Under);
	C->SetStaticMesh(Mesh);
	C->SetRelativeRotation(FRotator(0, -90, 0));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent();
	if (bCaptureSeq) { SeqParts.Add(C); }
	return true;
}

/** Builds one real person under Parent, facing its +X with the feet at its origin. Null if there is no recipe for them. */
USkeletalMeshComponent* AWRDirector::AddRealPerson(USceneComponent* Parent, const FString& Who, float Phase)
{
	const FWRJ& P = WreckPeople[Who];
	if (!P.IsObj()) { return nullptr; }
	USkeletalMeshComponent* Base = nullptr;
	USceneComponent* Face = nullptr;
	auto Keep = [this](USceneComponent* C) { if (bCaptureSeq) { SeqParts.Add(C); } };
	for (const FWRJ& Part : P[TEXT("parts")].Arr)
	{
		const FString& Name = Part[TEXT("part")].S();
		UMeshComponent* Made = nullptr;
		if (Part.Has(TEXT("groom")))
		{
			if (!Face) { continue; }
			UGroomComponent* G = NewObject<UGroomComponent>(this);
			G->SetMobility(EComponentMobility::Movable);
			G->SetupAttachment(Face);
			G->SetGroomAsset(WkLoad<UGroomAsset>(Part[TEXT("groom")].S()), WkLoad<UGroomBindingAsset>(Part[TEXT("bind")].S()));
			Made = G;
		}
		else
		{
			USkeletalMesh* Mesh = WkLoad<USkeletalMesh>(Part[TEXT("mesh")].S());
			if (!Mesh) { continue; }
			if (Part.Has(TEXT("dna")))
			{
				// a face of our own comes out of Blender without the data that turns "smile" into bones: it borrows that of the face it was made from
				const auto Dna = [](USkeletalMesh* M) -> UAssetUserData* { if (M) { for (UAssetUserData* D : *M->GetAssetUserDataArray()) { if (D && D->GetClass()->GetName() == TEXT("DNAAsset")) { return D; } } } return nullptr; };
				if (!Dna(Mesh))
				{
					if (UAssetUserData* From = Dna(WkLoad<USkeletalMesh>(Part[TEXT("dna")].S()))) { Mesh->AddAssetUserData(From); }
					else { UE_LOG(LogWhiteout, Warning, TEXT("Art: no face data for %s. The face will not move."), *Who); }
				}
			}
			USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetupAttachment(Base ? (USceneComponent*)Base : Parent);
			C->SetSkeletalMeshAsset(Mesh);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
			if (!Base)
			{
				Base = C;
				C->SetRelativeRotation(FRotator(0, -90, 0)); // characters are authored facing +Y
				if (P.Has(TEXT("size"))) { C->SetRelativeScale3D(FVector(P[TEXT("size")].N())); } // all bodies are the tall ones; a child is smaller
			}
			if (Name == TEXT("Face"))
			{
				// the head has a rig of its own: it follows the neck of the body it hangs on and drives the face
				Face = C;
				C->SetAnimInstanceClass(UWRFaceAnim::StaticClass());
				C->AddTickPrerequisiteComponent(Base);
				TArray<TWeakObjectPtr<USkeletalMeshComponent>>& Heads = RealFaces.FindOrAdd(Who);
				Heads.RemoveAll([](const TWeakObjectPtr<USkeletalMeshComponent>& H) { return !H.IsValid(); });
				Heads.Add(C);
			}
			else if (C != Base) { C->SetLeaderPoseComponent(Base); }
			if (Name == TEXT("Pack")) { C->ComponentTags.Add(TEXT("Pack")); }
			Made = C;
		}
		const FWRJ& Mats = Part[TEXT("mats")];
		for (int32 i = 0; i < Mats.Len(); ++i)
		{
			// our own faces name the slot: Unreal does not always keep the order Blender wrote them in
			const int32 Named = Mats[i].Has(TEXT("slot")) ? Made->GetMaterialIndex(FName(*Mats[i][TEXT("slot")].S())) : INDEX_NONE;
			if (UMaterialInterface* M = RealMaterial(Mats[i])) { Made->SetMaterial(Named == INDEX_NONE ? i : Named, M); }
		}
		Made->SetLightingChannels(true, true, false);
		if (Cast<USkeletalMeshComponent>(Made)) { Made->SetBoundsScale(WRPersonBounds); }
		Made->RegisterComponent();
		Keep(Made);
		if (Made != Face && !Part.Has(TEXT("groom")) && !Name.Contains(TEXT("Lash"))) { LetSettle(Made); } // snow lies on coats and hoods, never on a face
	}
	if (!Base) { return nullptr; }
	// things worn on one bone, like a hat: placed where they were modelled around the unposed body, then carried by the bone
	for (const FWRJ& W : P[TEXT("wear")].Arr)
	{
		USkeletalMeshComponent* On = Face && W[TEXT("on")].S() != TEXT("Body") ? Cast<USkeletalMeshComponent>(Face) : Base;
		const FName Bone(*W[TEXT("bone")].S());
		UStaticMesh* Mesh = WkLoad<UStaticMesh>(W[TEXT("mesh")].S());
		const FReferenceSkeleton& Rest = On->GetSkeletalMeshAsset()->GetRefSkeleton();
		int32 At = Rest.FindBoneIndex(Bone);
		if (!Mesh || At == INDEX_NONE) { UE_LOG(LogWhiteout, Warning, TEXT("Art: %s cannot wear %s."), *Who, *W[TEXT("mesh")].S()); continue; }
		FTransform BoneAt = FTransform::Identity;
		for (; At != INDEX_NONE; At = Rest.GetParentIndex(At)) { BoneAt = BoneAt * Rest.GetRefBonePose()[At]; }
		const FWRJ& L = W[TEXT("loc")];
		const FWRJ& Z = W[TEXT("scale")];
		const FTransform Item(FRotator(W[TEXT("pitch")].N(), 0.f, W[TEXT("roll")].N()), FVector(L.Arr[0].N(), L.Arr[1].N(), L.Arr[2].N()), FVector(Z.Arr[0].N(), Z.Arr[1].N(), Z.Arr[2].N()));
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetupAttachment(On, Bone);
		C->SetRelativeTransform(Item.GetRelativeTransform(BoneAt));
		const FWRJ& Mats = W[TEXT("mats")];
		for (int32 i = 0; i < Mats.Len(); ++i) { if (UMaterialInterface* M = RealMaterial(Mats[i])) { C->SetMaterial(i, M); } }
		C->SetLightingChannels(true, true, false);
		C->RegisterComponent();
		Keep(C);
		LetSettle(C);
	}
	if (P.Has(TEXT("hold")))
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetStaticMesh(WkLoad<UStaticMesh>(P[TEXT("hold")].S()));
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetupAttachment(Base, TEXT("Accessory_Briefcase_r"));
		C->SetLightingChannels(true, true, false);
		C->RegisterComponent();
		Keep(C);
		RealCase = C;
	}
	if (USkeletalMeshComponent* Head = Cast<USkeletalMeshComponent>(Face))
	{
		// nobody here has anything to smile about, except the people in the church hall
		FString Mood = WkMood;
		if (P[TEXT("mood")].S() == TEXT("glad"))
		{
			const FString Path = TEXT("/Game/CitySampleCrowd/Character/Anims/Facial/Crowd_Happy");
			if (FPackageName::DoesPackageExist(Path)) { Mood = Path; }
			else { UE_LOG(LogWhiteout, Warning, TEXT("Art: no smiling face for %s in Anims/Facial."), *Who); }
		}
		if (UWRFaceAnim* A = Cast<UWRFaceAnim>(Head->GetAnimInstance()))
		{
			A->Setup(WkLoad<UAnimSequence>(Mood), Phase * 2.3f);
			if (P.Has(TEXT("feel"))) { A->SoftenFace((float)P[TEXT("feel")].N()); }
			if (P.Has(TEXT("head"))) { A->SizeHead((float)P[TEXT("head")].N()); } // a child's head is large for the body
		}
		else { UE_LOG(LogWhiteout, Warning, TEXT("Art: the face of %s will not move."), *Who); }
	}
	PoseReal(Base, Who, false, false, Phase);
	return Base;
}

/** Another look on somebody's face, on a cut or in the dark: a clip of Anims/Facial, or none to keep the one they have. Held, it does not move any more: a smile that stays too long. */
void AWRDirector::SetMood(const FString& Who, const TCHAR* Clip, bool bHeld)
{
	const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = RealFaces.Find(Who);
	if (!Heads) { return; }
	const FString Path = FString(TEXT("/Game/CitySampleCrowd/Character/Anims/Facial/")) + (Clip ? Clip : TEXT(""));
	UAnimSequence* Mood = Clip && FPackageName::DoesPackageExist(Path) ? WkLoad<UAnimSequence>(Path) : nullptr;
	for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads) { if (UWRFaceAnim* A = H.IsValid() ? Cast<UWRFaceAnim>(H->GetAnimInstance()) : nullptr) { A->Wear(Mood, bHeld); } }
}

void AWRDirector::BeginTalk(const FString& Who, const FString& File, const FString& Text)
{
	EndTalk();
	if (Who.IsEmpty() || File.IsEmpty() || !bRealWreck) { return; }
	TSharedPtr<FWRSpeech> S = MakeShared<FWRSpeech>();
	if (S->Load(File, Text)) { Talk = S; TalkWho = Who; }
}

void AWRDirector::EndTalk()
{
	if (const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = TalkWho.IsEmpty() ? nullptr : RealFaces.Find(TalkWho))
	{
		for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads) { if (UWRFaceAnim* A = H.IsValid() ? Cast<UWRFaceAnim>(H->GetAnimInstance()) : nullptr) { A->Speak(FWRMouth()); } }
	}
	Talk.Reset(); TalkWho.Reset(); TalkTime = 0.f;
}

/** How far left or right the voice is: where the head of the speaker is, seen from the camera. Away: how many metres off, if it is known. */
float AWRDirector::VoicePan(const FString& Who, float* Away) const
{
	if (Who.IsEmpty() || !Camera || SeqFade > 0.98f) { return 0.f; }
	FVector At = Who == TEXT("radio") && RealBus && !SeqNamed.FindRef(TEXT("bus")).IsValid() ? RealExit().GetLocation() : FVector::ZeroVector;
	if (Who == TEXT("radio") && RealBus) { At = RealExit().TransformPosition(FVector(-150, 0, 150)); }
	if (const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = RealFaces.Find(Who))
	{
		float Best = 5000.f; // the same person can be on the bus and at the wreck: the near one speaks
		for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads)
		{
			if (!H.IsValid()) { continue; }
			const FVector P = H->GetBoneLocation(TEXT("head")); const float Far = FVector::Dist(P, Camera->GetActorLocation());
			if (Far < Best) { Best = Far; At = P; }
		}
	}
	if (Away && !At.IsZero()) { *Away = FVector::Dist(At, Camera->GetActorLocation()) / 100.f; }
	return At.IsZero() ? 0.f : 0.7f * FVector::DotProduct((At - Camera->GetActorLocation()).GetSafeNormal(), Camera->GetActorRightVector());
}

float AWRDirector::TalkLoud(const FString& Who) const { return Talk.IsValid() && Who == TalkWho ? Talk->At(TalkTime).Loud : 0.f; }

void AWRDirector::TickTalk(float Dt)
{
	if (!Talk.IsValid()) { return; }
	TalkTime += Dt;
	const bool bDone = TalkTime > Talk->Length;
	if (const TArray<TWeakObjectPtr<USkeletalMeshComponent>>* Heads = RealFaces.Find(TalkWho))
	{
		for (const TWeakObjectPtr<USkeletalMeshComponent>& H : *Heads) { if (UWRFaceAnim* A = H.IsValid() ? Cast<UWRFaceAnim>(H->GetAnimInstance()) : nullptr) { A->Speak(bDone ? FWRMouth() : Talk->At(TalkTime)); } }
	}
	if (bDone) { EndTalk(); }
}

bool AWRDirector::FaceLineUp(FVector& Pos, FRotator& Rot, float& FOV, float& Focus)
{
	static TArray<FString> Who;
	static float Far = 330.f, Turn = 0.f, Up = 160.f;
	static bool bRead = false;
	const FVector O(0, 0, 60000); // far above every stage
	if (!bRead)
	{
		bRead = true;
		FString List;
		if (!FParse::Value(FCommandLine::Get(), TEXT("WRFaces="), List, false)) { return false; }
		List.ParseIntoArray(Who, TEXT(","));
		FParse::Value(FCommandLine::Get(), TEXT("WRFaceFar="), Far);
		FParse::Value(FCommandLine::Get(), TEXT("WRFaceTurn="), Turn);
		FParse::Value(FCommandLine::Get(), TEXT("WRFaceUp="), Up);
		USceneComponent* G = AddGroup(nullptr, O, FRotator::ZeroRotator);
		for (int32 i = 0; i < Who.Num(); ++i)
		{
			USceneComponent* One = AddGroup(nullptr, O + FVector(0, (i - (Who.Num() - 1) * 0.5f) * 72.f, 0), FRotator(0, Turn, 0));
			if (!AddRealPerson(One, Who[i], 0.f)) { UE_LOG(LogWhiteout, Warning, TEXT("Faces: nobody called %s."), *Who[i]); }
		}
		AddPointLight(G, FVector(320, -260, 250), FLinearColor(1.f, 0.96f, 0.9f), 38.f, 2000.f, true);
		AddPointLight(G, FVector(330, 300, 190), FLinearColor(0.85f, 0.92f, 1.f), 20.f, 2000.f, false);
		AddPointLight(G, FVector(-260, 60, 280), FLinearColor(0.8f, 0.88f, 1.f), 20.f, 2000.f, false);
	}
	if (!Who.Num()) { return false; }
	{
		// -WRSay=talk_mara_heads_down: the first one says this recording over and over
		FString Say;
		if (!Talk.IsValid() && FParse::Value(FCommandLine::Get(), TEXT("WRSay="), Say)) { BeginTalk(Who[0], FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("Radio"), Say + TEXT(".wav")), TEXT("Heads down get your heads down")); }
	}
	Pos = O + FVector(Far, 0, Up); Rot = FRotator(0, 180, 0); FOV = 50.f; Focus = Far;
	return true;
}

void AWRDirector::PoseReal(USkeletalMeshComponent* Base, const FString& Who, bool bSit, bool bDrive, float Phase)
{
	if (!Base) { return; }
	// nobody sits down with a backpack on: it would go through the seat (made tiny, because scenes switch everything on a person visible again)
	for (USceneComponent* C : Base->GetAttachChildren()) { if (C && C->ComponentHasTag(TEXT("Pack"))) { C->SetRelativeScale3D(FVector(bSit ? 0.001f : 1.f)); } }
	if (bSit)
	{
		Base->SetAnimInstanceClass(UWRSitAnim::StaticClass());
		if (UWRSitAnim* A = Cast<UWRSitAnim>(Base->GetAnimInstance())) { A->Setup(bDrive, Phase); }
	}
	else if (UAnimSequence* Idle = WkLoad<UAnimSequence>(WreckPeople[Who][TEXT("idle")].S()))
	{
		// nobody shifts their weight in step: each starts somewhere else in their own idle, at their own pace
		Base->PlayAnimation(Idle, true);
		Base->SetPosition(FMath::Fmod(Phase * 3.1f, Idle->GetPlayLength()), false);
		Base->SetPlayRate(0.88f + 0.05f * FMath::Fmod(Phase, 4.f));
	}
}

/** How high the hips are above the feet when standing: a seat is given as where the hips go. */
float AWRDirector::RealHips(const USkeletalMeshComponent* Base) const
{
	const USkeletalMesh* Mesh = Base ? Base->GetSkeletalMeshAsset() : nullptr;
	if (!Mesh) { return 96.f; }
	const FReferenceSkeleton& Ref = Mesh->GetRefSkeleton();
	const int32 Bone = Ref.FindBoneIndex(TEXT("pelvis"));
	return Bone == INDEX_NONE ? 96.f : (float)FAnimationRuntime::GetComponentSpaceTransformRefPose(Ref, Bone).GetLocation().Z;
}

void AWRDirector::BuildRealFigures()
{
	if (!bRealWreck) { return; }
	float Phase = 0.7f;
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		Phase += 1.37f;
		if (USkeletalMeshComponent* Base = AddRealPerson(Fig.Value, Fig.Key, Phase)) { RealBase.Add(Fig.Key, Base); }
		else if (Fig.Key == TEXT("player") || Data->Companions.FindId(Fig.Key).IsObj()) { UE_LOG(LogWhiteout, Warning, TEXT("Art: no realistic person for '%s'."), *Fig.Key); } // the other openings' people never stand at the wreck
	}
}

// ------------------------------------------------------------------ vehicles

USceneComponent* AWRDirector::AddRealVehicle(USceneComponent* Parent, const FString& Id, const FVector& Loc, const FRotator& Rot, bool bBroken)
{
	const FWRJ& V = WreckArt[TEXT("vehicles")][Id];
	if (!V.IsObj()) { return nullptr; }
	USceneComponent* G = AddGroup(Parent, Loc, Rot);
	const bool bPaint = V[TEXT("paint")].Len() == 3;
	for (const FWRJ& Path : V[TEXT("parts")].Arr)
	{
		if (bBroken && Path.S().Contains(TEXT("_Trans"))) { continue; } // all its glass is gone
		UStaticMesh* Mesh = WkLoad<UStaticMesh>(Path.S());
		if (!Mesh) { continue; }
		// every part is authored in the space of the whole vehicle, wheels included
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(G);
		C->SetStaticMesh(Mesh);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetLightingChannels(true, true, false);
		// parts of the driver's place in the bus have no material of their own and show a checkerboard: the matte plastic of the rest
		const int32 Bare = C->GetMaterialIndex(TEXT("Default_Material")), Matte = C->GetMaterialIndex(TEXT("veh_plastic_matte"));
		const int32 Sign = Id == TEXT("bus") ? C->GetMaterialIndex(TEXT("veh_sign")) : INDEX_NONE, Gloss = C->GetMaterialIndex(TEXT("veh_plastic_gloss"));
		if (Sign != INDEX_NONE && Gloss != INDEX_NONE) { C->SetMaterial(Sign, C->GetMaterial(Gloss)); } // it does not go downtown
		if (Bare != INDEX_NONE && Matte != INDEX_NONE) { C->SetMaterial(Bare, C->GetMaterial(Matte)); }
		// remove bright/emissive bus interior ad banners ("LETAWS LEGAL SERVICE", "STOCK / READ CHARTS") that break horror mood
		if (Id == TEXT("bus") && Matte != INDEX_NONE)
		{
			UMaterialInterface* DarkMat = C->GetMaterial(Matte);
			const TArray<FName> SlotNames = C->GetMaterialSlotNames();
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
			{
				const FString SlotStr = SlotNames.IsValidIndex(i) ? SlotNames[i].ToString().ToLower() : FString();
				UMaterialInterface* M = C->GetMaterial(i);
				const FString MatStr = M ? M->GetName().ToLower() : FString();
				const bool bIsAd = SlotStr.Contains(TEXT("ad")) || SlotStr.Contains(TEXT("poster")) || SlotStr.Contains(TEXT("banner")) || SlotStr.Contains(TEXT("billboard")) || SlotStr.Contains(TEXT("screen")) || SlotStr.Contains(TEXT("display"))
					|| MatStr.Contains(TEXT("ad_")) || MatStr.Contains(TEXT("_ad")) || MatStr.Contains(TEXT("advert")) || MatStr.Contains(TEXT("poster")) || MatStr.Contains(TEXT("banner")) || MatStr.Contains(TEXT("billboard"));
				if (bIsAd && !SlotStr.Contains(TEXT("head")) && !SlotStr.Contains(TEXT("tail")) && !SlotStr.Contains(TEXT("light")) && !SlotStr.Contains(TEXT("glass")))
				{
					C->SetMaterial(i, DarkMat);
				}
			}
		}
		for (int32 i = 0; i < C->GetNumMaterials(); ++i)
		{
			UMaterialInterface* M = C->GetMaterial(i);
			if (!bPaint || !M || !M->GetBaseMaterial() || M->GetBaseMaterial()->GetName() != TEXT("M_Veh_CarPaint")) { continue; }
			UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(M, this);
			Mid->SetVectorParameterValue(TEXT("BaseColor"), WkColor(V[TEXT("paint")]));
			C->SetMaterial(i, Mid);
		}
		C->RegisterComponent(); // only now: a material changed on a mesh that is already drawn can race the renderer
		if (bCaptureSeq) { SeqParts.Add(C); }
		if (bCaptureParts) { WalkParts.Add(C); }
	}
	return G;
}

/** Headlights, tail glow and a dim cabin light for a real vehicle. */
void AWRDirector::AddRealLamps(USceneComponent* Vehicle, const FString& Id, float Head, float Tail, float Cabin)
{
	const FWRJ& V = WreckArt[TEXT("vehicles")][Id];
	const FVector Lamp = WkVec(V[TEXT("lamp")]);
	if (Head > 0.f)
	{
		for (int32 sy = -1; sy <= 1; sy += 2)
		{
			AddSpotLight(Vehicle, FVector(Lamp.X + 10, sy * Lamp.Y, Lamp.Z), FRotator(-5, sy * 2.f, 0), WkLamp, Head, 6500.f, 30.f, sy < 0)->SetVolumetricScatteringIntensity(1.6f);
			AddPointLight(Vehicle, FVector(Lamp.X + 14, sy * Lamp.Y, Lamp.Z), WkLamp, 2.5f, 40.f); // the glass itself, lit up
		}
	}
	if (Tail > 0.f) { AddPointLight(Vehicle, FVector(V[TEXT("tail")].N() - 45, 0, Lamp.Z + 10), FLinearColor(1.f, 0.05f, 0.03f), Tail, 700.f); }
	if (Cabin > 0.f)
	{
		const FVector Front = WkVec(V[TEXT("seats")][0]);
		const float Ceiling = CarCeiling(Id); // the lamp is under it, or it would light the paint outside
		AddPointLight(Vehicle, FVector(Front.X + 25, 0, Ceiling > 0.f ? FMath::Min((float)Front.Z + 62.f, Ceiling - 10.f) : (float)Front.Z + 62.f), FLinearColor(1.f, 0.74f, 0.48f), Cabin, 380.f);
	}
}

/** How high the ceiling of a car is over the ground, cm. "roof" in art.json; without that a little under the highest point of its body. 0: not known. */
float AWRDirector::CarCeiling(const FString& Id) const
{
	const FWRJ& V = WreckArt[TEXT("vehicles")][Id];
	if (V.Has(TEXT("roof"))) { return V[TEXT("roof")].N(); }
	const UStaticMesh* Body = V[TEXT("parts")].Len() ? WkLoad<UStaticMesh>(V[TEXT("parts")][0].S()) : nullptr;
	if (!Body) { return 0.f; }
	const FBoxSphereBounds Bounds = Body->GetBounds();
	return (float)(Bounds.Origin.Z + Bounds.BoxExtent.Z) - 7.f;
}

/** Nobody's head goes through the roof: how far the seats of a car go down until the tallest of them, hat and all, fits under it. */
float AWRDirector::SeatDrop(const FString& Id) const
{
	const FWRJ& Seats = WreckArt[TEXT("vehicles")][Id][TEXT("seats")];
	const float Roof = Seats.Len() ? CarCeiling(Id) : 0.f, Tallest = 89.f;
	return Roof > 0.f ? FMath::Clamp((float)Seats[0][2].N() + Tallest - Roof, 0.f, 22.f) : 0.f;
}

/** Nobody's shoes go through the floor: how far the feet come up. "floor" in art.json is how high it is over the ground; without that 30 cm, less in a low car. */
float AWRDirector::SeatLegs(const FString& Id) const
{
	const FWRJ& V = WreckArt[TEXT("vehicles")][Id];
	if (!V[TEXT("seats")].Len()) { return 0.f; }
	const float Seat = (float)V[TEXT("seats")][0][2].N(), Floor = V.Has(TEXT("floor")) ? (float)V[TEXT("floor")].N() : FMath::Min(30.f, Seat * 0.36f), Hang = 59.f;
	return FMath::Clamp(Floor + Hang - (Seat - SeatDrop(Id)), 0.f, 22.f);
}

void AWRDirector::BuildRealCar(const FString& CarId)
{
	if (RealCar) { TArray<USceneComponent*> Old; RealCar->GetChildrenComponents(true, Old); for (USceneComponent* C : Old) { if (C) { C->DestroyComponent(); } } RealCar->DestroyComponent(); RealCar = nullptr; }
	RealSeats.Reset(); SeatsDown = LegsUp = 0.f;
	if (!bRealWreck) { return; }
	RealCar = AddRealVehicle(CarRoot, CarId, FVector::ZeroVector, FRotator::ZeroRotator);
	if (!RealCar) { UE_LOG(LogWhiteout, Warning, TEXT("Art: no realistic vehicle for '%s'."), *CarId); return; }
	RealCarId = CarId;
	for (const FWRJ& S : WreckArt[TEXT("vehicles")][CarId][TEXT("seats")].Arr) { RealSeats.Add(WkVec(S)); }
	SeatsDown = SeatDrop(CarId); LegsUp = SeatLegs(CarId);
	for (FVector& Seat : RealSeats) { Seat.Z -= SeatsDown; }
	AddRealLamps(RealCar, CarId, 60.f, 0.6f, 0.9f);
}

// ------------------------------------------------------------------ the place

void AWRDirector::AddRealRoadTile(USceneComponent* Parent, float X, float Y, float Under)
{
	UStaticMesh* Mesh = WkLoad<UStaticMesh>(WreckArt[TEXT("road")].S());
	if (!Mesh) { return; }
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent);
	C->SetStaticMesh(Mesh);
	// sunk into the snowfield, so snow lies over it and only the higher ground of the track shows through
	C->SetRelativeLocation(FVector(X, Y, -Under));
	C->SetRelativeScale3D(FVector(WkRoadScale));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent();
	if (bCaptureSeq) { SeqParts.Add(C); }
	if (bCaptureParts) { WalkParts.Add(C); }
}

void AWRDirector::AddRealTree(USceneComponent* Parent, const FVector& Loc, float Yaw, float Scale)
{
	if (AddOwnTree(Parent, Loc, Yaw, Scale)) { return; }
	USkeletalMesh* Mesh = WkLoad<USkeletalMesh>(WreckArt[TEXT("tree")].S());
	if (!Mesh) { return; }
	USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent);
	C->SetSkeletalMeshAsset(Mesh);
	C->SetRelativeLocationAndRotation(Loc, FRotator(0, Yaw, 0));
	C->SetRelativeScale3D(FVector(Scale));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->bNoSkeletonUpdate = true; // it never bends: no reason to pay for its bones
	C->SetComponentTickEnabled(false);
	// the pines of the drive rush past: their shadows would black out the road, and cost a new shadow map every frame
	C->SetCastShadow(!bCaptureSeq);
	// frost: the needles go pale and lose most of their green
	for (int32 i = 0; i < C->GetNumMaterials(); ++i)
	{
		UMaterialInterface* M = C->GetMaterial(i);
		if (!M || !M->GetName().Contains(TEXT("Foliage"))) { continue; }
		if (!FrostMat) { FrostMat = UMaterialInstanceDynamic::Create(M, this); FrostMat->SetVectorParameterValue(TEXT("BaseColor Tint"), FLinearColor(0.72f, 0.82f, 0.95f)); }
		C->SetMaterial(i, FrostMat);
	}
	C->RegisterComponent();
	if (bCaptureSeq) { SeqParts.Add(C); }
	if (bCaptureParts) { WalkParts.Add(C); }
}

/** The snow of the clearing: drifts, lumps, and the footprints of everybody who came out of the bus. Shaped here, no asset. */
void AWRDirector::BuildRealSnow(USceneComponent* Parent, const FWRStageDef& D)
{
	UMaterialInterface* Snow = Cast<UMaterialInterface>(ArtAsset(TEXT("snow_ground")));
	if (!Snow) { return; }
	const FVector2D From(-900, -800), Size(2400, 1900);
	const float Step = 9.f;
	const int32 NX = FMath::RoundToInt32(Size.X / Step), NY = FMath::RoundToInt32(Size.Y / Step);

	struct FPrint { FVector2D At, Dir; };
	TArray<FPrint> Prints;
	const FVector2D Out(575, 330);
	FRandomStream Feet(5);
	const auto Trail = [&](const FVector2D& A, const FVector2D& Z)
	{
		const FVector2D Dir = (Z - A).GetSafeNormal(), Side(-Dir.Y, Dir.X);
		int32 N = 0;
		for (float L = 30.f; L < FVector2D::Distance(A, Z); L += Feet.FRandRange(38.f, 58.f)) { Prints.Add({ A + Dir * L + Side * ((++N % 2) ? 11.f : -11.f) + Side * Feet.FRandRange(-6.f, 6.f), Dir.GetRotated(Feet.FRandRange(-14.f, 14.f)) }); }
	};
	for (const FVector& Spot : D.Spots) { Trail(Out, FVector2D(Spot)); }
	Trail(Out, FVector2D(D.PlayerSpot));
	Trail(FVector2D(D.PlayerSpot), FVector2D(D.CarPos) + FVector2D(60, 90));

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
			float Near = FVector2D::Distance(P, FVector2D(D.PlayerSpot));
			for (const FVector& Spot : D.Spots) { Near = FMath::Min(Near, (float)FVector2D::Distance(P, FVector2D(Spot))); }
			Z = FMath::Lerp(1.2f, Z, FMath::SmoothStep(24.f, 80.f, Near));
			Z = FMath::Lerp(1.f, Z, FMath::SmoothStep(230.f, 330.f, (float)FVector2D::Distance(P, FVector2D(D.CarPos))));
			for (const FPrint& Pr : Prints)
			{
				const FVector2D To = P - Pr.At;
				if (To.SizeSquared() > 1600.0) { continue; }
				const float R = FMath::Sqrt(FMath::Square((float)(To | Pr.Dir) / 17.f) + FMath::Square((float)(To ^ Pr.Dir) / 9.f));
				Z += R < 1.f ? -4.5f * (1.f - R * R) : 1.5f * FMath::Max(0.f, 1.f - FMath::Abs(R - 1.35f) * 2.5f);
			}
			const float Edge = FMath::Min(FMath::Min(P.X - From.X, From.X + Size.X - P.X), FMath::Min(P.Y - From.Y, From.Y + Size.Y - P.Y));
			if (RealBus)
			{
				// what the bus pushed up in front of its roof as it slid down here, torn and lumpy; never where they climb out
				const FVector In = RealExit().InverseTransformPosition(Stages[TEXT("bus_wreck")].Origin + FVector(P, 0));
				const float Ragged = 1.f + 0.45f * FMath::PerlinNoise2D(P / 48.0 + FVector2D(2, 6)) + 0.35f * FMath::PerlinNoise2D(P / 19.0);
				const float Along = (1.f - FMath::SmoothStep(-170.f, -40.f, (float)In.X)) * FMath::SmoothStep(-1330.f, -1180.f, (float)In.X), Off = (float)In.Y - 205.f - 18.f * FMath::Sin((float)In.X / 95.f);
				Z += 58.f * Along * FMath::Max(0.f, Ragged) * FMath::Exp(-FMath::Square(Off / (Off < 0.f ? 62.f : 48.f)));
				// and the way it came, scraped down to the old snow, behind it
				const float Behind = (1.f - FMath::SmoothStep(-190.f, -130.f, (float)In.Y)) * FMath::SmoothStep(-1300.f, -1150.f, (float)In.X) * (1.f - FMath::SmoothStep(-60.f, 60.f, (float)In.X));
				Z = FMath::Lerp(Z, 0.6f + 2.5f * FMath::Max(0.f, FMath::PerlinNoise2D(FVector2D(In.X / 30.0, In.Y / 260.0))), 0.85f * Behind);
			}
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
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Snow, this);
	for (const TCHAR* Name : { TEXT("Tiling"), TEXT("UV Tiling"), TEXT("UVTiling"), TEXT("Tiling/Offset"), TEXT("Tile") }) { Mid->SetScalarParameterValue(Name, 1.f); }
	C->SetMaterial(0, Mid);
	C->RegisterComponent();
}

void AWRDirector::BuildRealStage()
{
	if (!bRealWreck) { return; }
	FWRStageDef& D = Stages[TEXT("bus_wreck")];
	RealStage = AddGroup(Root, D.Origin);
	USceneComponent* R = RealStage;

	// the road above, with the rail torn open where the bus went through
	const float RoadY = 1450.f;
	for (int32 i = -4; i <= 5; ++i) { AddRealRoadTile(R, 1500.f + i * WkTile, RoadY); }
	if (UStaticMesh* Rail = Cast<UStaticMesh>(ArtAsset(TEXT("guardrail"))))
	{
		const FVector Size = Rail->GetBoundingBox().GetSize();
		const float Step = FMath::Max(100.f, FMath::Max(Size.X, Size.Y) * (80.f / FMath::Max(1.f, Size.Z)));
		for (float X = -4500.f; X < 7000.f; X += Step)
		{
			if (X + Step > 350.f && X < 1850.f) { continue; }
			PlaceArtMesh(R, TEXT("guardrail"), FVector(X, RoadY - 440.f, 0), FRotator::ZeroRotator, 80.f, true);
		}
	}

	// the bus on its side, its broken windscreen to the clearing: a lit doorway in the dark, and the way out
	RealBus = AddRealVehicle(R, TEXT("bus"), FVector(1145, 590, 126), FRotator(0, 202, 86), true);
	if (RealBus)
	{
		RealHazard = AddPointLight(RealBus, FVector(592, -112, 96), FLinearColor(1.f, 0.42f, 0.04f), 5.f, 950.f, true);
		// a big soft source, and not much of it: a glow that breathes on the snow, without a hard edge
		RealHazard->SetSourceRadius(60.f);
		RealHazard->SetSoftSourceRadius(60.f);
		RealHazard->SetLightColor(FLinearColor(1.f, 0.50f, 0.13f));
		RealHazard->SetIntensity(2.6f);
		// the one strong light of the scene: low, warm, from inside the bus, cut by the window frame
		USpotLightComponent* Door = AddSpotLight(RealBus, FVector(455, -10, 175), FRotator(0, 0, 0), FLinearColor(1.f, 0.80f, 0.50f), 105.f, 2600.f, 50.f, true);
		RealDoor = Door; DoorHaze = Door->VolumetricScatteringIntensity;
		Door->SetSourceRadius(14.f);
		Door->SetVolumetricScatteringIntensity(0.8f);
		RealInside.Reset();
		RealInside.Add(AddPointLight(RealBus, FVector(330, -20, 180), FLinearColor(1.f, 0.80f, 0.52f), 4.f, 700.f));
		RealInside.Add(AddPointLight(RealBus, FVector(-100, -20, 200), FLinearColor(1.f, 0.78f, 0.52f), 3.f, 800.f));
		RealInside[0]->SetVolumetricScatteringIntensity(0.15f);
		RealInside[1]->SetVolumetricScatteringIntensity(0.15f);
	}
	RealRadio = nullptr; RealHandset = nullptr; RealRadioLamp = nullptr;
	if (RealBus && ArtAsset(TEXT("cb_radio")) && ArtAsset(TEXT("cb_handset")))
	{
		// the set on the dashboard, right of the driver; its handset has come off the hook and swings
		RealRadio = PlaceArtMesh(RealBus, TEXT("cb_radio"), WkRadio, FRotator::ZeroRotator, 0.f, false);
		RealRadioGlow = nullptr;
		if (RealRadio)
		{
			const int32 Lens = RealRadio->GetMaterialIndex(TEXT("lamp"));
			if (Lens != INDEX_NONE) { RealRadioGlow = RealRadio->CreateDynamicMaterialInstance(Lens); }
		}
		RealRadioLamp = AddPointLight(RealBus, WkRadio + FVector(-10, 6, 3), FLinearColor(1.f, 0.16f, 0.05f), 0.06f, 60.f);
		RealHandset = AddGroup(RealBus, WkRadio + FVector(-9, -7, 2));
		// it hangs from its origin, the upper end of the cord, and does not stand on its lowest point
		if (UStaticMeshComponent* Mic = PlaceArtMesh(RealHandset, TEXT("cb_handset"), FVector::ZeroVector, FRotator::ZeroRotator, 0.f, true)) { Mic->SetRelativeLocation(FVector::ZeroVector); }
	}
	RealGlow = AddSpotLight(R, FVector(2500, -540, 190), (FVector(420, 60, 70) - FVector(2500, -540, 190)).Rotation(), FLinearColor(1.f, 0.9f, 0.72f), 0.f, 4200.f, 24.f, true);
	RealGlow->SetSourceRadius(40.f);
	// the snow is ten times brighter than a dark coat. This weak cold fill reaches only people and vehicles (lighting
	// channel 1), so that the dark side of a face still reads and the night stays night
	RealFill = NewObject<UDirectionalLightComponent>(this);
	RealFill->SetMobility(EComponentMobility::Movable);
	RealFill->SetupAttachment(R);
	RealFill->SetRelativeRotation(FRotator(-26, 78, 0));
	RealFill->SetIntensity(1.7f);
	RealFill->SetLightColor(FLinearColor(0.55f, 0.72f, 1.f));
	RealFill->SetCastShadows(false);
	RealFill->LightingChannels.bChannel0 = false;
	RealFill->LightingChannels.bChannel1 = true;
	RealFill->RegisterComponent();
	// and a colder edge from over the bus, for the backs and shoulders nearest the camera
	RealRim = NewObject<UDirectionalLightComponent>(this);
	RealRim->SetMobility(EComponentMobility::Movable);
	RealRim->SetupAttachment(R);
	RealRim->SetRelativeRotation(FRotator(-38, 232, 0));
	RealRim->SetIntensity(1.5f);
	RealRim->SetLightColor(FLinearColor(0.45f, 0.66f, 1.f));
	RealRim->SetCastShadows(false);
	RealRim->LightingChannels.bChannel0 = false;
	RealRim->LightingChannels.bChannel1 = true;
	RealRim->RegisterComponent();
	// and one that goes with the camera while they climb out, off to its side, so that a face turned from the bus is not a black shape
	RealKey = AddPointLight(R, FVector::ZeroVector, FLinearColor(0.62f, 0.76f, 1.f), 0.f, 900.f);
	RealKey->SetSourceRadius(40.f);
	RealKey->SetVolumetricScatteringIntensity(0.f);
	RealKey->LightingChannels.bChannel0 = false;
	RealKey->LightingChannels.bChannel1 = true;
	RealKey->MarkRenderStateDirty();

	// a loose ring in front of the windscreen, everybody at a different depth; the camera is one more person in it
	D.Spots = { FVector(250, 170, 0), FVector(355, 262, 0), FVector(478, -138, 0), FVector(470, 165, 0), FVector(120, 60, 0), FVector(600, -62, 0), FVector(40, 200, 0), FVector(600, 120, 0) };
	D.PlayerSpot = FVector(268, -150, 0);

	// what burst out of the luggage racks
	FRandomStream Rng(11);
	const TArray<FString> Bags = WreckArt[TEXT("luggage")].Strings();
	for (int32 i = 0; i < 18 && Bags.Num(); ++i)
	{
		UStaticMesh* Mesh = WkLoad<UStaticMesh>(Bags[i % Bags.Num()]);
		if (!Mesh) { continue; }
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(R);
		C->SetStaticMesh(Mesh);
		const FRotator Lie(0, Rng.FRandRange(0.f, 360.f), 82.f);
		const FBox Box = Mesh->GetBoundingBox().TransformBy(FTransform(Lie));
		// never in the way of the people coming out, or where one of them ends up
		FVector At = FVector::ZeroVector;
		for (int32 Try = 0; Try < 60; ++Try)
		{
			At = FVector(Rng.FRandRange(150, 760), Rng.FRandRange(-60, 560), 0);
			const FVector Local = RealExit().InverseTransformPosition(D.Origin + At);
			if (FVector::Dist2D(At, FVector(523, 74, 0)) < 170.f) { continue; } // behind whoever helps the last one out
			bool bFree = !(Local.X > -80 && Local.X < 640 && Local.Y > -190 && Local.Y < 190);
			for (const FVector& Spot : D.Spots) { bFree = bFree && FVector::Dist2D(At, Spot) > 70.f; }
			if (bFree) { break; }
		}
		C->SetRelativeLocationAndRotation(At + FVector(0, 0, -Box.Min.Z - 2.f), Lie);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->RegisterComponent();
	}
	// glass from the windscreen, in front of the opening
	FRandomStream Glass(23);
	for (int32 i = 0; i < 90; ++i)
	{
		const float Far = 25.f + 260.f * FMath::Square(Glass.FRand()), Side = Glass.FRandRange(-150.f, 150.f);
		const FVector At = R->GetComponentTransform().InverseTransformPosition(RealExit().TransformPosition(FVector(Far, Side, 1.6f)));
		Box(R, At, FVector(Glass.FRandRange(0.8f, 3.6f), Glass.FRandRange(0.8f, 3.f), 0.4f), FLinearColor(0.32f, 0.42f, 0.46f), FRotator(Glass.FRandRange(-25.f, 25.f), Glass.FRandRange(0.f, 360.f), Glass.FRandRange(-25.f, 25.f)));
	}
	// lumps of broken snow and a piece of the bus along what it pushed up (when there are models of them)
	for (int32 i = 0; i < 26; ++i)
	{
		static const TCHAR* Lumps[] = { TEXT("snow_clod_a"), TEXT("snow_clod_b"), TEXT("snow_clod_a"), TEXT("snow_clod_b"), TEXT("snow_clod_a"), TEXT("bus_debris") };
		const FString Slot = Lumps[i % 6];
		if (!ArtAsset(Slot)) { continue; }
		const FVector At = R->GetComponentTransform().InverseTransformPosition(RealExit().TransformPosition(FVector(Glass.FRandRange(-1150.f, -70.f), Glass.FRandRange(240.f, 380.f), -1.5f)));
		PlaceArtMesh(R, Slot, At, FRotator(0, Glass.FRandRange(0.f, 360.f), 0), 0.f, false);
	}
	static const TCHAR* Rocks[] = { TEXT("rock_a"), TEXT("rock_b") };
	const FVector RockAt[] = { FVector(-560, 330, -8), FVector(1650, -260, -8), FVector(-1250, -420, -8), FVector(280, 900, -8), FVector(2050, 700, -8), FVector(-300, 1000, -8) };
	for (int32 i = 0; i < UE_ARRAY_COUNT(RockAt); ++i) { PlaceArtMesh(R, Rocks[i % 2], RockAt[i], FRotator(0, i * 67.f, 0), 170.f + 40.f * (i % 3), false); }

	// the forest: thick, but never in the clearing, on the road, or in the way of the last look back
	FRandomStream Wood(101);
	const FVector2D LookA(590, 100), LookB(-5200, -4320);
	TArray<FVector2D> Trunks;
	for (int32 Try = 0; Try < 1600 && Trunks.Num() < 125; ++Try)
	{
		const FVector2D P(Wood.FRandRange(-4600, 5600), Wood.FRandRange(-4600, 5200));
		if (P.X > -1350 && P.X < 1950 && P.Y > -1650 && P.Y < 1000) { continue; }
		if (FMath::Abs(P.Y - RoadY) < 800) { continue; }
		if (FVector2D::Distance(P, FMath::ClosestPointOnSegment2D(P, LookA, LookB)) < 620) { continue; }
		if (FVector2D::Distance(P, FMath::ClosestPointOnSegment2D(P, FVector2D(0, 0), FVector2D(4700, -960))) < 430) { continue; } // nor before the lights at the end of the opening
		bool bTight = false;
		for (const FVector2D& T : Trunks) { if (FVector2D::Distance(P, T) < 330) { bTight = true; break; } }
		if (bTight) { continue; }
		Trunks.Add(P);
		AddRealTree(R, FVector(P.X, P.Y, -6), Wood.FRandRange(0, 360), Wood.FRandRange(0.42f, 0.88f));
	}

	D.Shots = { { FVector(365, -440, 142), FVector(362, 150, 168), 62 }, { FVector(650, -350, 150), FVector(300, 190, 170), 50 }, { FVector(322, -490, 134), FVector(385, 150, 160), 62 }, { FVector(-640, -170, 165), FVector(420, 130, 135), 50 } };

	BuildRealSnow(R, D);
}

/** Waits until every shader, texture and head of hair is ready, so that nobody is seen bald or in a checked coat. Quick once the PC has done it before. */
void AWRDirector::ReadyRealWreck()
{
#if WITH_EDITOR
	if (!bRealWreck) { return; }
	const double From = FPlatformTime::Seconds();
	FAssetCompilingManager::Get().FinishAllCompilation();
	UE_LOG(LogWhiteout, Display, TEXT("Art: the realistic wreck was ready after %.1f s."), FPlatformTime::Seconds() - From);
#endif
}

// ------------------------------------------------------------------ switching between the two looks

void AWRDirector::UseLook()
{
	if (!bRealWreck) { return; }
	const bool bReal = bRealIntro || (bWalking ? bSiteReal : IsRealStage(CurStage));
	const FSceneLook* Look = bRealIntro ? nullptr : SceneLooks.Find(CurStage);
	if (Moon)
	{
		if (bReal) { if (MoonKept < 0.f) { MoonKept = Moon->Intensity; } Moon->SetIntensity(Look ? Look->Moon : 0.13f); }
		else if (MoonKept >= 0.f) { Moon->SetIntensity(MoonKept); MoonKept = -1.f; }
		const FSceneLook Plain;
		const FSceneLook& Air = bReal && Look && !bWalking ? *Look : Plain;
		Moon->SetWorldRotation(Air.MoonFrom);
		MoonTintNow = Air.MoonTint; // TickDay gives it to the moon
		AirHaze = Air.Haze;
		bOwnHaze = !Air.Haze.Equals(Plain.Haze);
	}
	bLookReal = bReal;
	if (SnowField) { SnowField->SetHiddenInGame(bReal && Look && Look->bNoField && !bWalking); }
	if (UCameraComponent* Cam = Camera ? Camera->GetCameraComponent() : nullptr) { Cam->PostProcessSettings.AutoExposureBias = bReal ? (Look ? Look->Exposure : 0.9f) : 0.1f; }
	if (RealStage) { RealStage->SetHiddenInGame(!(bRealIntro || CurStage == TEXT("bus_wreck")), true); }
	ShowRealScene(bReal && !bWalking);
	if (USceneComponent* Old = StageRoots.FindRef(TEXT("bus_wreck"))) { Old->SetHiddenInGame(true, true); }
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		USkeletalMeshComponent* Base = RealBase.FindRef(Fig.Key);
		if (!Base || !Fig.Value) { continue; }
		Fig.Value->SetHiddenInGame(false); // whoever hung at the wheel was hidden together with the bus, and would count as unseen for good
		for (USceneComponent* Child : Fig.Value->GetAttachChildren()) { Child->SetHiddenInGame((Child == Base) != bReal, true); }
		// the clothes, the head and the hair follow the body: when it is not on show, none of it needs to move
		TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
		for (USceneComponent* P : Parts) { P->SetComponentTickEnabled(bReal && Fig.Value->IsVisible()); }
	}
	if (CarRoot && RealCar)
	{
		for (USceneComponent* Child : CarRoot->GetAttachChildren())
		{
			bool bPerson = false;
			for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures) { bPerson = bPerson || Fig.Value == Child; }
			if (!bPerson) { Child->SetHiddenInGame((Child == RealCar) != bReal, true); }
		}
	}
	for (UStaticMeshComponent* F : SnowFlakes) { if (F) { F->SetRelativeScale3D(FVector(bReal ? 0.021f : 0.035f)); } }
}

/** Puts a real person where PlacePeople has just put their stand-in: sitting on a real seat, or on their feet. */
void AWRDirector::PlaceReal(const FString& Who, USceneComponent* Fig, int32 Seat)
{
	USkeletalMeshComponent* Base = RealBase.FindRef(Who);
	if (!Base || !Fig || !bRealWreck || !IsRealStage(CurStage)) { return; }
	Base->bPauseAnims = false;
	if (Seat != INDEX_NONE && RealSeats.Num() && Seat > RealSeats.Num()) { Fig->SetVisibility(false, true); return; } // one can be squeezed in, no more
	// until somebody pulls the driver free, the driver hangs behind the wheel of the bus
	const bool bPinned = CurStage == TEXT("bus_wreck") && Seat == INDEX_NONE && RealBus && Fig->IsVisible() && Game->IsPinned(Who);
	const bool bInCar = !bPinned && Seat != INDEX_NONE && RealSeats.Num() > 0;
	const bool bSit = bPinned || bInCar || (Seat == INDEX_NONE && (Staged.FindOrAdd(Who).bSeat || (!Staged[Who].bLie && SitAtSpot(Who, Fig, Base))));
	if (bPinned)
	{
		Fig->AttachToComponent(RealBus, FAttachmentTransformRules::KeepRelativeTransform);
		Fig->SetRelativeLocationAndRotation(WkVec(WreckArt[TEXT("vehicles")][TEXT("bus")][TEXT("seats")][0]) - FVector(0, 0, RealHips(Base)), FRotator::ZeroRotator);
	}
	else if (bInCar)
	{
		Fig->SetRelativeScale3D(FVector(1.0));
		Fig->SetRelativeLocationAndRotation(CarSeat(Seat) - FVector(0, 0, RealHips(Base)), FRotator::ZeroRotator);
		CabinSeat.Add(Who, Seat);
	}
	// hands on the wheel only while the car is going
	const bool bDrive = bPinned || Staged.FindOrAdd(Who).bSeat || (Seat == 0 && !(RealSets.Contains(CurStage) && (IsParked() || CurStage != TEXT("car_interior"))));
	const bool bOther = Seat == 0 && bSit && RealSitting.Contains(Who) && bDrive != bRealDriving;
	if (Seat == 0) { bRealDriving = bDrive; }
	if (bOther || bSit != RealSitting.Contains(Who))
	{
		if (bSit) { RealSitting.Add(Who); } else { RealSitting.Remove(Who); }
		PoseReal(Base, Who, bSit, bSit && bDrive, (float)(GetTypeHash(Who) % 97) * 0.31f);
	}
	// a night in the car: whoever is not on watch sleeps in their seat, unless there is something to wake up for
	if (UWRSitAnim* Sit = bInCar ? Cast<UWRSitAnim>(Base->GetAnimInstance()) : nullptr) { Sit->Rest(Game && !Hold.bAlarm && Hold.Drive == 0 && Game->IsAsleep(Who), FadeState != 0); Sit->SitLow(SeatsDown, LegsUp); }
	else if (UWRSitAnim* There = bSit ? Cast<UWRSitAnim>(Base->GetAnimInstance()) : nullptr) { There->SitLow(0.f, 0.f); } // from the car straight to a seat somewhere else
}

// ------------------------------------------------------------------ the bus crash, with the real bus

TSharedPtr<FWRSequence> AWRDirector::BuildRealCrash()
{
	ClearSeqProps();
	const FVector O = WkDrive;
	const FVector W = Stages[TEXT("bus_wreck")].Origin;
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.Name = TEXT("the wreck: bus crash");
	S.bTextShown = true;

	bCaptureSeq = true;
	RealScrollers.Reset();
	USceneComponent* Land = AddGroup(Root, O);
	FRandomStream Rng(202);
	// what stands close by the road and goes past: marker posts, banks of ploughed snow, the nearest pines
	struct FPost { TWeakObjectPtr<USceneComponent> C; FVector At; };
	TArray<FPost> Posts;
	struct FBankOf { TWeakObjectPtr<USceneComponent> C; bool bRight; };
	TArray<FBankOf> Banks;
	UMaterialInterface* SnowMat = Cast<UMaterialInterface>(ArtAsset(TEXT("snow_ground")));
	UStaticMesh* BankMesh = SnowMat ? WkBank(this, SnowMat, 46.f) : nullptr;
	for (int32 i = 0; i < WkTiles; ++i)
	{
		USceneComponent* G = AddGroup(Land, FVector(-WkTiles * WkTile * 0.42f + i * WkTile, 0, 0));
		AddRealRoadTile(G, 0, 0, 60.f); // snowed under: nobody can see where the road is
		for (int32 k = 0; k < 6; ++k)
		{
			const float Side = (k % 2) ? 1.f : -1.f;
			AddRealTree(G, FVector(-WkTile * (k / 2 + Rng.FRandRange(0.1f, 0.9f)) / 3.f, Side * (k < 4 ? Rng.FRandRange(950, 1500) : Rng.FRandRange(1700, 2700)), -6), Rng.FRandRange(0, 360), Rng.FRandRange(0.45f, 0.9f));
		}
		for (int32 Side = -1; Side <= 1; Side += 2)
		{
			AddRealTree(G, FVector(Rng.FRandRange(-700, 700), Side * Rng.FRandRange(680, 920), -6), Rng.FRandRange(0, 360), Rng.FRandRange(0.4f, 0.62f));
			for (int32 k = 0; k < 2; ++k)
			{
				USceneComponent* P = AddGroup(G, FVector(-385.f + 770.f * k, Side * 425.f, 0), FRotator(Rng.FRandRange(-2.5f, 2.5f), 0, Rng.FRandRange(-2.5f, 2.5f)));
				Box(P, FVector(0, 0, 70), FVector(7, 7, 150), FLinearColor(0.62f, 0.60f, 0.55f));
				Box(P, FVector(0, 0, 128), FVector(7.6f, 7.6f, 22), FLinearColor(0.02f, 0.02f, 0.02f));
				Box(P, FVector(-4.2f, 0, 128), FVector(1.f, 4.6f, 13), Side > 0 ? FLinearColor(2.6f, 1.0f, 0.16f) : FLinearColor(2.2f, 2.1f, 1.8f), FRotator::ZeroRotator, true); // the reflector, to whoever comes
				Posts.Add({ P, P->GetRelativeLocation() });
			}
			bool bOurs = false;
			for (int32 k = 0; k < 2; ++k)
			{
				UStaticMeshComponent* C = AddSnowPiece(G, k ? TEXT("snow_bank_b") : TEXT("snow_bank_a"), FVector(-385.f + 770.f * k, Side * 335.f, 0), Side > 0 ? 0.f : 180.f, FVector(1, 1, 0.8));
				if (C) { bOurs = true; Banks.Add({ C, Side > 0 }); }
			}
			if (BankMesh && !bOurs)
			{
				UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
				C->SetMobility(EComponentMobility::Movable);
				C->SetupAttachment(G);
				C->SetStaticMesh(BankMesh);
				C->bDisallowNanite = true;
				C->SetRelativeLocationAndRotation(FVector(0, Side * 335.f, 0), FRotator(0, Side > 0 ? 0.f : 180.f, 0));
				C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				C->RegisterComponent();
				SeqParts.Add(C);
				Banks.Add({ C, Side > 0 });
			}
		}
		RealScrollers.Add(G);
	}

	// the bus, whole, with the driver and the passengers in their seats
	USceneComponent* Bus = AddRealVehicle(Root, TEXT("bus"), O, FRotator::ZeroRotator);
	if (!Bus) { bCaptureSeq = false; return nullptr; }
	// each wheel gets a pivot in its own middle: in the model all parts share the middle of the bus
	struct FWheel { TWeakObjectPtr<USceneComponent> C; FVector At; float Radius; bool bFront; };
	TArray<FWheel> Wheels;
	{
		TArray<USceneComponent*> Parts; Bus->GetChildrenComponents(false, Parts);
		for (USceneComponent* P : Parts)
		{
			UStaticMeshComponent* C = Cast<UStaticMeshComponent>(P);
			const FString Name = C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
			if (!Name.StartsWith(TEXT("SM_Wheel_"))) { continue; }
			const FBox Size = C->GetStaticMesh()->GetBoundingBox();
			USceneComponent* Hub = AddGroup(Bus, Size.GetCenter());
			C->AttachToComponent(Hub, FAttachmentTransformRules::KeepRelativeTransform);
			C->SetRelativeLocation(-Size.GetCenter());
			Wheels.Add({ Hub, Size.GetCenter(), FMath::Max(20.f, (float)Size.GetExtent().Z), Name.Contains(TEXT("Front")) });
		}
	}
	AddRealLamps(Bus, TEXT("bus"), 120.f, 1.2f, 0.f);
	TArray<TWeakObjectPtr<USpotLightComponent>> Beams;
	{ TArray<USceneComponent*> Parts; Bus->GetChildrenComponents(false, Parts); for (USceneComponent* P : Parts) { if (USpotLightComponent* L = Cast<USpotLightComponent>(P)) { L->SetLightColor(FLinearColor(1.f, 0.82f, 0.70f)); Beams.Add(L); } /* on this snow the usual lamp turns green */ } }
	// the light that falls out of its windows: it is what shows the banks, the posts and the trunks going past
	for (int32 Side = -1; Side <= 1; Side += 2)
	{
		for (int32 i = -1; i <= 1; ++i)
		{
			USpotLightComponent* L = AddSpotLight(Bus, FVector(i * 330.f, Side * 146.f, 205), FRotator(-15, Side * 90.f, 0), FLinearColor(1.f, 0.70f, 0.50f), 40.f, 1500.f, 66.f);
			L->SetVolumetricScatteringIntensity(0.12f);
			L->SetSourceRadius(40.f);
		}
	}
	TArray<TWeakObjectPtr<UPointLightComponent>> Lamps;
	for (int32 i = -2; i <= 2; ++i) { Lamps.Add(AddPointLight(Bus, FVector(i * 200.f, 0, 205), FLinearColor(0.95f, 0.80f, 0.58f), 1.35f, 460.f)); }
	AddPointLight(Bus, FVector(505, -55, 128), FLinearColor(1.f, 0.72f, 0.45f), 0.14f, 220.f); // the dashboard
	// the glow on the lamps, for whoever looks into them
	TArray<TWeakObjectPtr<USceneComponent>> Glows;
	{
		const FVector Lamp = WkVec(WreckArt[TEXT("vehicles")][TEXT("bus")][TEXT("lamp")]);
		for (int32 sy = -1; sy <= 1; sy += 2) { Glows.Add(AddPuff(Bus, FVector(Lamp.X + 16, sy * Lamp.Y, Lamp.Z), 62.f, 62.f, FLinearColor(1.f, 0.9f, 0.7f), 0.5f)); Glows.Add(AddPuff(Bus, FVector(Lamp.X + 17, sy * Lamp.Y, Lamp.Z), 210.f, 210.f, FLinearColor(0.8f, 0.72f, 0.56f), 0.1f)); }
	}
	USpotLightComponent* SideKey = AddSpotLight(Root, O + FVector(1700, 1700, 620), FRotator(-14, -112, 0), FLinearColor(0.62f, 0.76f, 1.f), 0.f, 5000.f, 40.f);
	SideKey->SetVolumetricScatteringIntensity(0.f);
	// powder: thrown up by the wheels as it slides, and the white-out in front of the windscreen
	struct FPowder { TWeakObjectPtr<UStaticMeshComponent> C; float Born, Life, Size0, Size1, Opacity; FVector P, V; };
	TArray<FPowder> Spray, White, Trail, Lens;
	TArray<TWeakObjectPtr<USceneComponent>> Tracks;
	const float Aisle = 5.f, Seats2 = 8.f, Driver = 14.9f, Road = 17.9f, Wheel0 = 19.7f, Pull = 21.2f, Slide0 = 22.9f, HitCut = WkHit + 0.125f, Slide1 = HitCut; // Slide1: cuts inside slightly after impact so bodies are already moving in the first frame
	const float Early = 0.8f, Bump = Slide0 + 2.35f - Early, Tip = Bump + 0.25f; // Early: how much of the slide has passed when the picture comes. Bump: the wheels strike the bank, and everything starts from it: roll, snow, shake, sound
	/** What he does with the wheel: hard to one side, then far too much to the other. */
	const auto Steering = [Pull](float T) { return FMath::SmoothStep(Pull, Pull + 0.22f, T) - 1.8f * FMath::SmoothStep(Pull + 0.55f, Pull + 0.8f, T); };
	const auto SlideAt = [O, Slide0, Early](float T) -> FTransform
	{
		// it comes down the road at thirty kilometres an hour, the rear steps out, it goes on sideways, level, to the edge;
		// the right wheels strike the bank, which all but stops it, and that throws it over
		// the weight: the blow throws it up on two wheels, slower and slower to where it balances; then it falls, faster and faster, until its side is on the snow at 4.0
		const float U = T - Slide0 + Early, In = FMath::Max(0.f, U - 2.5f), Yaw = -40.f * FMath::SmoothStep(0.3f, 3.1f, U), Off = FMath::SmoothStep(2.35f, 2.75f, U);
		const FVector Nose = O + FVector(In > 0.f ? 1510.f + 1090.f * (1.f - FMath::Exp(-1.9f * In)) / 1.9f : -1290.f + 1150.f * U - 12.f * U * U, 270.f * FMath::SmoothStep(0.7f, 3.5f, U), 0);
		const float Up = FMath::Clamp((U - 2.35f) / 1.25f, 0.f, 1.f), Fall = FMath::Clamp((U - 3.3f) / 0.7f, 0.f, 1.f);
		const float Roll = 0.35f * FMath::Sin(U * 9.f) * (1.f - Up) + 36.f * (1.f - FMath::Square(1.f - Up)) + 52.f * Fall * Fall;
		const FTransform Flat(FRotator(0, Yaw, 0), Nose - FRotator(0, Yaw, 0).Vector() * 330.f + FVector(0, 0, 16.f * Off * (1.f - Off) * 4.f - 22.f * Off));
		return FTransform(FVector(0, -130, 0)) * FTransform(FRotator(0, 0, Roll)) * FTransform(FVector(0, 130, 0)) * Flat; // it goes over about its right wheels
	};
	// the bank it strikes: laid along its right side as it is at that moment, so that front and rear wheels go in together.
	// Three pieces: the middle one, which it goes through, is pressed flat; the outer two stay as they are
	TWeakObjectPtr<USceneComponent> Struck; TArray<TWeakObjectPtr<USceneComponent>> Edge;
	if (UStaticMesh* Mesh = SnowMat ? WkBank(this, SnowMat, 52.f, true) : nullptr)
	{
		FTransform Side = SlideAt(Bump); Side.SetRotation(FRotator(0, Side.Rotator().Yaw, 0).Quaternion());
		const FVector Pieces[] = { FVector(200, 1.5f, 0), FVector(-1445, 1.f, 0), FVector(1845, 1.f, 0) }; // where along the side; how long
		for (const FVector& P : Pieces)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetupAttachment(Land);
			C->SetStaticMesh(Mesh);
			C->bDisallowNanite = true;
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->RegisterComponent();
			FVector Where = Side.TransformPosition(FVector(P.X, 128, 0)); Where.Z = O.Z;
			C->SetWorldLocationAndRotation(Where, Side.GetRotation());
			C->SetWorldScale3D(FVector(P.Y, 1, 1));
			C->SetVisibility(false);
			SeqParts.Add(C);
			if (!Struck.IsValid()) { Struck = C; }
			Edge.Add(C);
		}
		// lower ragged ridge left behind after the main snowbank crushes under the wheels
		if (UStaticMesh* RaggedMesh = WkBank(this, SnowMat, 22.f, true))
		{
			UStaticMeshComponent* R = NewObject<UStaticMeshComponent>(this);
			R->SetMobility(EComponentMobility::Movable);
			R->SetupAttachment(Land);
			R->SetStaticMesh(RaggedMesh);
			R->bDisallowNanite = true;
			R->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			R->RegisterComponent();
			FVector Where = Side.TransformPosition(FVector(200, 146, 0)); Where.Z = O.Z;
			R->SetWorldLocationAndRotation(Where, Side.GetRotation());
			R->SetWorldScale3D(FVector(1.45f, 1.15f, 1.f));
			R->SetVisibility(false);
			SeqParts.Add(R);
			Edge.Add(R);
		}
	}
	// everything the bus sweeps over; what stands within four metres of it is taken away when the slide begins
	TArray<FTransform> Sweep;
	for (float T = Slide0; T <= Slide1 + 0.01f; T += 0.05f) { Sweep.Add(SlideAt(T)); }
	TArray<TWeakObjectPtr<USceneComponent>> Pines;
	for (const TWeakObjectPtr<USceneComponent>& G : RealScrollers)
	{
		TArray<USceneComponent*> Parts; if (G.IsValid()) { G->GetChildrenComponents(false, Parts); }
		for (USceneComponent* P : Parts) { if (P->IsA<USkeletalMeshComponent>() || P->ComponentHasTag(TEXT("Pine"))) { Pines.Add(P); } }
	}
	const TSharedRef<TSet<int32>> Felled = MakeShared<TSet<int32>>();
	{
		FRandomStream Fly(5);
		for (int32 i = 0; i < 50; ++i)
		{
			FPowder X; X.Born = Slide0 + 0.03f * i; X.Life = Fly.FRandRange(0.8f, 1.4f); X.Size0 = 40.f; X.Size1 = Fly.FRandRange(130, 270); X.Opacity = Fly.FRandRange(0.3f, 0.5f);
			const FTransform At = SlideAt(X.Born);
			X.P = At.TransformPosition(FVector(i % 4 ? Fly.FRandRange(-560, -250) : 300.f, 130.f, 22.f));
			X.V = FVector(Fly.FRandRange(250, 620), Fly.FRandRange(60, 330), Fly.FRandRange(60, 210));
			X.C = AddPuff(Root, X.P, 100.f, 100.f, FLinearColor(0.24f, 0.28f, 0.36f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Spray.Add(X); }
		}
		// the bank: a wall of snow where the wheels go in, most of it at once
		for (int32 i = 0; i < 72; ++i)
		{
			FPowder X; X.Born = Bump + 0.9f * FMath::Square(i / 72.f); X.Life = Fly.FRandRange(0.8f, 1.5f); X.Size0 = 60.f; X.Size1 = Fly.FRandRange(170, 380); X.Opacity = Fly.FRandRange(0.6f, 0.95f);
			X.P = SlideAt(X.Born).TransformPosition(FVector(Fly.FRandRange(-560, 560), Fly.FRandRange(130, 190), 20.f));
			X.V = FVector(Fly.FRandRange(200, 850), Fly.FRandRange(120, 560), Fly.FRandRange(60, 400));
			X.C = AddPuff(Root, X.P, 100.f, 100.f, FLinearColor(0.24f, 0.28f, 0.36f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Spray.Add(X); }
		}
		// dense immediate puffs right at the wheels in the first tenth of a second to cover the crushing bank
		for (int32 i = 0; i < 20; ++i)
		{
			FPowder X; X.Born = Bump + 0.10f * (i / 20.f); X.Life = Fly.FRandRange(0.65f, 1.15f); X.Size0 = 95.f; X.Size1 = Fly.FRandRange(220, 360); X.Opacity = Fly.FRandRange(0.78f, 0.98f);
			X.P = SlideAt(X.Born).TransformPosition(FVector(i % 2 ? Fly.FRandRange(210, 420) : Fly.FRandRange(-430, -210), Fly.FRandRange(125, 170), 18.f));
			X.V = FVector(Fly.FRandRange(140, 520), Fly.FRandRange(140, 420), Fly.FRandRange(80, 290));
			X.C = AddPuff(Root, X.P, 100.f, 100.f, FLinearColor(0.26f, 0.30f, 0.38f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Spray.Add(X); }
		}
		// what it drags behind it the whole way: snow off the wheels, and wisps off the roof. Each cloud comes round again
		for (int32 i = 0; i < 72; ++i)
		{
			const bool bRoof = i % 6 == 0;
			FPowder X; X.Born = i / 72.f; X.Life = bRoof ? 0.8f : Fly.FRandRange(1.15f, 1.5f); X.Size0 = bRoof ? 60.f : 80.f; X.Size1 = bRoof ? 190.f : Fly.FRandRange(300, 560); X.Opacity = bRoof ? 0.25f : Fly.FRandRange(0.35f, 0.62f);
			const float Side = i % 2 ? 1.f : -1.f;
			X.P = bRoof ? FVector(Fly.FRandRange(-560, 350), Side * Fly.FRandRange(20, 110), 312) : FVector(i % 5 == 1 ? 330.f : Fly.FRandRange(-430, -330), Side * Fly.FRandRange(90, 135), 24);
			X.V = bRoof ? FVector(500, Side * 40.f, 60) : FVector(Fly.FRandRange(350, 800), Side * Fly.FRandRange(20, 260), Fly.FRandRange(50, 190));
			X.C = AddPuff(Root, O, 100.f, 100.f, FLinearColor(0.3f, 0.34f, 0.42f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Trail.Add(X); }
		}
		// the cloud that takes the picture when it has gone by
		for (int32 i = 0; i < 5; ++i)
		{
			FPowder X; X.Born = 4.58f + 0.05f * i; X.Life = 1.f; X.Size0 = 520.f; X.Size1 = 620.f; X.Opacity = 0.8f; X.P = FVector(170.f + 14.f * i, -110.f + 55.f * i, -30.f + 25.f * (i % 3)); X.V = FVector::ZeroVector;
			X.C = AddPuff(Root, O, 100.f, 100.f, FLinearColor(0.3f, 0.34f, 0.42f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Lens.Add(X); }
		}
		for (int32 Side = -1; Side <= 1; Side += 2) { if (USceneComponent* C = Box(Root, O, FVector(100, 34, 1), FLinearColor(0.10f, 0.12f, 0.15f))) { C->SetVisibility(false); Tracks.Add(C); } }
		for (int32 i = 0; i < 26; ++i)
		{
			FPowder X; X.Born = i / 26.f; X.Life = 1.f; X.Size0 = Fly.FRandRange(420, 760); X.Size1 = X.Size0; X.Opacity = Fly.FRandRange(0.22f, 0.4f);
			X.P = O + FVector(0, Fly.FRandRange(-330, 330), Fly.FRandRange(60, 330)); X.V = FVector::ZeroVector;
			X.C = AddPuff(Root, X.P, 100.f, 100.f, FLinearColor(0.72f, 0.70f, 0.64f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); White.Add(X); }
		}
	}
	{
		USpotLightComponent* Key = AddSpotLight(Root, O + FVector(2300, -1300, 700), (O - (O + FVector(2300, -1300, 550))).Rotation(), FLinearColor(0.62f, 0.76f, 1.f), 500.f, 5000.f, 26.f);
		Key->LightingChannels.bChannel0 = false; Key->LightingChannels.bChannel1 = true; Key->MarkRenderStateDirty();
		Key->SetVolumetricScatteringIntensity(0.f);
	}
	// it turns faster and faster, hits, and goes over onto its right side: that is how it lies in the snow afterwards
	const float Hit = WkHit, Black = WkBlack;
	const auto TiltAt = [Slide1](float T) { return T < Slide1 ? 0.f : 84.f; };
	// clods out of the bank: small, uneven, each with its own way through the air
	struct FClod { TWeakObjectPtr<USceneComponent> C; FVector P, V; FRotator Spin; float Born; };
	TArray<FClod> Clods;
	{
		FRandomStream Fly(41);
		UStaticMesh* Lumps[] = { Cast<UStaticMesh>(ArtAsset(TEXT("snow_clod_a"))), Cast<UStaticMesh>(ArtAsset(TEXT("snow_clod_b"))) };
		for (int32 i = 0; i < 120; ++i)
		{
			FClod X; X.Born = Bump + 0.8f * FMath::Square(i / 120.f);
			X.P = SlideAt(X.Born).TransformPosition(FVector(i % 3 ? Fly.FRandRange(240, 420) : Fly.FRandRange(-440, -260), 142.f, 12.f));
			X.V = FVector(Fly.FRandRange(350, 1050), Fly.FRandRange(60, 560), Fly.FRandRange(120, 560));
			X.Spin = FRotator(Fly.FRandRange(-700, 700), Fly.FRandRange(-700, 700), Fly.FRandRange(-700, 700));
			const float Big = FMath::Pow(Fly.FRand(), 2.2f) * 15.f + 2.5f;
			UStaticMesh* Mesh = Lumps[i % 2];
			const FVector Uneven(1.f, Fly.FRandRange(0.45f, 1.f), Fly.FRandRange(0.35f, 0.8f));
			UStaticMeshComponent* C = AddShape(Root, Mesh ? Mesh : Sphere.Get(), X.P, FRotator::ZeroRotator, Mesh ? FVector(Big / FMath::Max(1.f, 2.f * (float)Mesh->GetBoundingBox().GetExtent().GetMax())) : Uneven * Big / 100.f, FLinearColor(0.13f, 0.155f, 0.20f), true); // snow lets light through: against the lamps it must not turn black
			if (C && Mesh) { C->EmptyOverrideMaterials(); }
			if (C) { C->SetVisibility(false); X.C = C; Clods.Add(X); }
		}
	}
	// straps on the rail, true to gravity while the bus is not; and what bursts in when it lands: glass and snow
	TArray<TWeakObjectPtr<USceneComponent>> Straps;
	for (int32 i = 0; i < 10; ++i)
	{
		USceneComponent* G = AddGroup(Bus, FVector(-170.f + 62.f * i, i % 2 ? 34.f : -34.f, 236.f));
		const FLinearColor Dark(0.03f, 0.03f, 0.035f);
		Box(G, FVector(0, 0, -11), FVector(3.2f, 0.7f, 22), Dark);
		Box(G, FVector(0, 0, -23), FVector(9, 1.6f, 1.6f), Dark); Box(G, FVector(0, 0, -34), FVector(12, 1.6f, 1.6f), Dark);
		Box(G, FVector(-5.2f, 0, -28.5f), FVector(1.6f, 1.6f, 11), Dark, FRotator(12, 0, 0)); Box(G, FVector(5.2f, 0, -28.5f), FVector(1.6f, 1.6f, 11), Dark, FRotator(-12, 0, 0));
		Straps.Add(G);
	}
	struct FShard { TWeakObjectPtr<USceneComponent> C; FVector P, V; FRotator Spin; float Late; };
	TArray<FShard> Shards;
	TArray<FPowder> Burst;
	{
		FRandomStream Fly(17);
		for (int32 i = 0; i < 130; ++i)
		{
			// two thirds come in from the side it lands on, the rest rain from the windows above
			const bool bLow = i % 3 != 0;
			FShard X; X.Late = Fly.FRandRange(0.f, 0.09f);
			X.P = FVector(Fly.FRandRange(-330, 520), bLow ? 122.f : -122.f, Fly.FRandRange(125, 225));
			X.V = FVector(Fly.FRandRange(-420, 120), bLow ? -Fly.FRandRange(250, 900) : Fly.FRandRange(150, 420), Fly.FRandRange(-160, 260));
			X.Spin = FRotator(Fly.FRandRange(-900, 900), Fly.FRandRange(-900, 900), Fly.FRandRange(-900, 900));
			USceneComponent* C = Box(Root, O + X.P, FVector(Fly.FRandRange(0.7f, 2.6f), Fly.FRandRange(0.7f, 3.f), 0.3f), FLinearColor(0.20f, 0.25f, 0.28f), FRotator::ZeroRotator, true);
			if (C) { C->SetVisibility(false); X.C = C; Shards.Add(X); }
		}
		for (int32 i = 0; i < 16; ++i)
		{
			FPowder X; X.Born = HitCut + 0.01f * (i % 6); X.Life = 0.9f; X.Size0 = 50.f; X.Size1 = Fly.FRandRange(240, 420); X.Opacity = Fly.FRandRange(0.6f, 0.9f);
			X.P = O + FVector(-300.f + 52.f * i, 125.f, Fly.FRandRange(120, 220)); X.V = FVector(Fly.FRandRange(-260, 60), -Fly.FRandRange(260, 620), Fly.FRandRange(-60, 120));
			X.C = AddPuff(Root, X.P, 100.f, 100.f, FLinearColor(0.7f, 0.74f, 0.8f), 0.f);
			if (X.C.IsValid()) { X.C->SetVisibility(false); Burst.Add(X); }
		}
	}
	const auto Throw = [&S, HitCut](USceneComponent* C, const FVector& From, const FRotator& RotFrom, const FVector& By, const FRotator& Turn, float Late, float Takes)
	{
		FWRSeqMove M; M.T0 = HitCut; M.From = HitCut - 0.25f + Late; M.T1 = M.From + Takes; M.Comp = C; // starts on the cut (no pop while bus still slides), already mid-throw on frame 1
		M.A = From; M.B = From + By; M.RA = RotFrom; M.RB = RotFrom + Turn;
		S.Moves.Add(M);
	};
	TArray<TWeakObjectPtr<USkeletalMeshComponent>> Bodies;
	SeatedReal.Reset();
	static const TCHAR* Riders[] = { TEXT("walt"), TEXT("irene"), TEXT("mara"), TEXT("dale"), TEXT("toby"), TEXT("rider1"), TEXT("rider2"), TEXT("rider3"), TEXT("rider4"), TEXT("vivian") };
	const FWRJ& Seats = WreckArt[TEXT("vehicles")][TEXT("bus")][TEXT("seats")];
	for (int32 i = 0; i < UE_ARRAY_COUNT(Riders) && i < Seats.Len(); ++i)
	{
		USceneComponent* G = AddGroup(Bus, FVector::ZeroVector);
		USkeletalMeshComponent* Base = AddRealPerson(G, Riders[i], 1.f + i * 2.3f);
		if (!Base) { continue; }
		G->SetRelativeLocation(WkVec(Seats[i]) - FVector(0, 0, RealHips(Base)));
		PoseReal(Base, Riders[i], true, i == 0, 1.f + i * 2.3f);
		Bodies.Add(Base); SeatedReal.Add(FString(TEXT("seat ")) + Riders[i], Base);
		// thrown across the aisle, or against the window; the driver hangs in the belt
		const float Room = i == 0 ? 0.f : FMath::Clamp(100.f - (float)G->GetRelativeLocation().Y, 4.f, 62.f);
		Throw(G, O + G->GetRelativeLocation(), FRotator::ZeroRotator, FVector(i == 0 ? 0.f : 14.f, Room, Room * 0.25f), FRotator(i == 0 ? -12.f : -16.f, 0, i == 0 ? 16.f : Room > 30.f ? 42.f : 17.f), 0.012f * (i % 4), 0.62f + 0.04f * (i % 3));
	}
	// bags on the empty seats: they fly
	{
		const TArray<FString> Bags = WreckArt[TEXT("luggage")].Strings();
		{ // the first to go: off its seat already when the picture comes
			FWRSeqMove M; M.T0 = M.T1 = HitCut; M.A = O + FVector(-92, 50, 78); M.B = O + FVector(-86, 108, 62); M.RB = FRotator(0, 40, 70); M.Comp = nullptr; S.Moves.Add(M);
		}
		const FVector BagAt[] = { FVector(-9, -53, 78), FVector(-92, 55, 78), FVector(-177, -53, 78), FVector(-252, -104, 78), FVector(75, -60, 78) };
		for (int32 i = 0; i < UE_ARRAY_COUNT(BagAt) && Bags.Num(); ++i)
		{
			UStaticMesh* Mesh = WkLoad<UStaticMesh>(Bags[i % Bags.Num()]);
			if (!Mesh) { continue; }
			USceneComponent* G = AddGroup(Bus, BagAt[i]);
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
			C->SetMobility(EComponentMobility::Movable);
			C->SetupAttachment(G);
			C->SetStaticMesh(Mesh);
			const FRotator Stand(0, 90.f + 25.f * i, 0);
			const FBox Box = Mesh->GetBoundingBox().TransformBy(FTransform(Stand));
			C->SetRelativeLocationAndRotation(FVector(-Box.GetCenter().X, -Box.GetCenter().Y, -Box.Min.Z), Stand);
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetLightingChannels(true, true, false);
			C->RegisterComponent();
			SeqParts.Add(C);
			if (i == 0)
			{
				FWRSeqMove& First = S.Moves[S.Moves.IndexOfByPredicate([](const FWRSeqMove& M) { return !M.Comp.IsValid(); })];
				First.Comp = G; First.A = O + BagAt[0]; First.B = O + BagAt[0] + FVector(10, 96, -14); First.RA = FRotator::ZeroRotator; First.RB = FRotator(-10, 30, 60);
				Throw(G, First.B, First.RB, FVector(90, 40, 60), FRotator(-70, 50, 95), 0.f, 0.4f);
				continue;
			}
			Throw(G, O + BagAt[i], FRotator::ZeroRotator, FVector(70.f + 25.f * i, 105.f - BagAt[i].Y, 45.f + 18.f * (i % 3)), FRotator(-70.f, 50.f, 95.f), 0.02f * i, 0.36f + 0.05f * (i % 3));
		}
	}
	bCaptureSeq = false;
	SeqNamed.Add(TEXT("bus"), Bus);
	SnowBus = Bus;

	// Everything that is said, and when. Nobody tells the story: it is only what the people on the bus say, and the radio
	Say(S, TEXT("wreck_4"), 1.f); // "remain calm", over the empty road
	{ // the boy sees it first, and there is no mountain on that side. His last words are over the grown-ups, who don't look
		const float A = Say(S, TEXT("talk_toby_mountain"), Aisle + 1.f), B = Say(S, TEXT("talk_dale_where"), A + 0.35f);
		const float C = Say(S, TEXT("talk_toby_behind_snow"), FMath::Max(Seats2 + 0.2f, B + 0.3f)); Say(S, TEXT("talk_dale_coast"), C + 0.5f);
	}
	Say(S, TEXT("talk_walt_road"), Road - 1.2f); // begins on his face; "where's the road" is on the road
	Say(S, TEXT("talk_walt_hold_on"), Pull - 0.85f); // starts around 20.35 s as he fights the wheel
	Say(S, TEXT("talk_mara_heads_down"), Bump - 0.75f); // she sees it coming; she has said it when the side comes down
	// everything here follows the length of the recordings, so that a new voice does not run into the next one
	{
		const float Hello = Say(S, TEXT("talk_toby_hello"), Black + 0.45f);
		const float E = Say(S, TEXT("talk_mara_feel_hands"), FMath::Max(WkBack + 0.75f, Hello + 0.25f)), F = Say(S, TEXT("talk_mara_unclip"), E + 0.55f);
		Say(S, TEXT("talk_dale_glass_out"), F + 0.3f);
	}
	Say(S, TEXT("wreck_2"), WkOut + 0.6f); // half a sentence, over him, the radio and the boy
	Say(S, TEXT("talk_dale_what"), WkOut + 7.2f);
	Say(S, TEXT("talk_vivian_case"), WkOut + 9.15f);
	// she looks from one to the next out here, and says nothing
	Say(S, TEXT("talk_toby_take_hand"), WkFilm(79.15f));
	{ const float E = Say(S, TEXT("talk_irene_driver"), WkFilm(82.6f)); const float F = Say(S, TEXT("talk_dale_wheel"), E + 0.8f); Say(S, TEXT("talk_mara_breathing"), F + 0.6f); }
	float Denied = 0.f; // when the boy says it was not him
	{ const float E = Say(S, TEXT("wreck_5"), WkFilm(92.2f)); const float F = Say(S, TEXT("talk_irene_turn_on"), E + 1.5f); Denied = F + 0.8f; Say(S, TEXT("talk_toby_didnt_touch"), Denied); }
	// she sees them first; the others turn one by one, and he says it after everybody has looked; then nobody says anything
	const float Wave = Say(S, TEXT("talk_vivian_lights"), WkFilm(WkLurch) + 3.1f) + 1.3f;
	S.Length = Say(S, TEXT("talk_dale_nobody_wave"), Wave) + 1.9f;
	S.Subs.Sort([](const FWRSeqSub& A, const FWRSeqSub& B) { return A.T0 < B.T0; });

	// headlights coming through the pines; down the aisle; the driver; the slide, from outside; the roll, from
	// inside; then the wreck, seen from the snow with the world on its side
	// the camera stands in the snow by the road, and the bus really drives: first far off through a long lens, then right past
	S.Cams.Add(WkCut(0.f, O + FVector(1900, -230, 105), O + FVector(1900, -230, 105), O + FVector(-3400, -40, 225), O + FVector(-3400, -40, 225), 15.f, 0.05f));
	S.Cams.Add(WkCut(2.9f, O + FVector(-830, -430, 96), O + FVector(-830, -430, 96), O + FVector(-2600, 0, 170), O + FVector(430, 0, 165), 62.f, 0.25f));
	S.Cams.Add(WkCut(Aisle, O + FVector(-420, 4, 200), O + FVector(-375, 4, 198), O + FVector(700, -10, 150), O + FVector(700, -10, 150), 68.f, 0.25f));
	// Toby close-up (Aisle + 1.4f) intentionally held back until his face passes a blind 13-16 age check; stay on the aisle shot.
	// from the front: who answers
	S.Cams.Add(WkCut(Seats2, O + FVector(120, 8, 168), O + FVector(108, 2, 166), O + FVector(-40, -86, 148), O + FVector(-46, -82, 148), 44.f, 0.3f));
	S.Cams.Add(WkCut(Driver, O + FVector(512, 12, 178), O + FVector(507, 6, 177), O + FVector(438, -88, 160), O + FVector(437, -88, 160), 62.f, 0.3f));
	// over his shoulder: nothing but white; then the wheel goes over
	S.Cams.Add(WkCut(Road, O + FVector(388, -22, 186), O + FVector(404, -28, 182), O + FVector(900, -60, 118), O + FVector(900, -60, 118), 70.f, 0.5f));
	S.Cams.Add(WkCut(Wheel0, O + FVector(538, 16, 170), O + FVector(531, 6, 168), O + FVector(462, -84, 146), O + FVector(462, -84, 146), 78.f, 1.85f, 0.f, -7.f));
	// locked, low, at the edge of the road
	// it goes with the bus, and stops when the bus does; it feels the wheels go in, and the side come down
	{
		const FVector Stand = O + FVector(3380, 60, 88), L0 = O + FVector(-500, 60, 190), L1 = O + FVector(1500, 260, 165), L2 = O + FVector(1840, 420, 150);
		S.Cams.Add(WkCut(Slide0, Stand, Stand, L0, L1, 44.f, 0.12f));
		S.Cams.Add(WkCut(Bump, Stand, Stand, L1, L2, 44.f, 0.12f)); S.Cams.Last().bSettle = true; S.Cams.Last().Jolt = 0.25f; S.Cams.Last().Calms = 8.f;
	}
	// the same blow, inside; cuts 2 frames after HitCut so Throw, Burst, and Shards are already in motion on the first interior frame
	S.Cams.Add(WkCut(HitCut + 0.085f, O + FVector(-372, 8, 196), O + FVector(-344, 34, 180), O + FVector(700, -58, 144), O + FVector(700, 68, 118), 74.f, 0.45f, -84.f, -90.f));
	S.Cams.Last().RollEase = 0;
	S.Cams.Last().bSettle = true;
	S.Cams.Last().Jolt = 0.35f; S.Cams.Last().Calms = 6.f;
	S.Cams.Add(WkCut(Black + 0.1f, O + FVector(-338, 40, 176), O + FVector(-338, 40, 176), O + FVector(700, 90, 110), O + FVector(700, 90, 110), 74.f, 0.f, -92.f, -92.f));

	bCaptureSeq = true;
	FarLights.Reset();
	bCarComes = true;
	bBusHome = false;
	for (int32 i = 0; i < 4; ++i)
	{
		UStaticMeshComponent* C = AddPuff(Root, WkLights(), 100.f, 100.f, i < 2 ? FLinearColor(6.f, 5.2f, 3.8f) : FLinearColor(0.5f, 0.45f, 0.36f), i < 2 ? 1.f : 0.5f);
		if (C) { C->SetVisibility(false); FarLights.Add(C); }
	}
	bCaptureSeq = false;

	// Everybody is in the wreck from the moment the picture comes back, and each movement is one piece from there to the snow:
	// nobody is ever switched on or moved while the camera looks. One clock and one pace for all, because the movements are
	// timed against each other (tools/anim/leave_bus.js). Walt stays behind the wheel
	RealLeavers.Reset();
	const float Wake = WkStart, Rate = WkRate;
	AddLeaver(TEXT("dale"), TEXT("dale_out"), Wake, Rate, false, 0.72f);
	AddLeaver(TEXT("toby"), TEXT("toby_out"), Wake, Rate, false, 0.8f);
	AddLeaver(TEXT("vivian"), TEXT("vivian_out"), Wake, Rate, true, 0.7f);
	AddLeaver(TEXT("mara"), TEXT("mara_out"), Wake, Rate, false, 0.7f);
	AddLeaver(TEXT("irene"), TEXT("irene_out"), Wake + 3.f, Rate, true, 0.6f);
	for (FRealLeaver& L : RealLeavers)
	{
		if (L.Who == TEXT("dale")) { L.Pause0 = 55.2f; L.Pause1 = 57.8f; } // stops at the radio's half a sentence
		if (L.Who == TEXT("mara")) { L.Pause0 = 75.1f; L.Pause1 = 77.7f; }
		if (L.Who == TEXT("toby")) { L.Spot = RealExit().TransformPosition(FVector(166, 100, 0)); } // near the way out, to help the last one
	}
	{
		// the ones who do not get up, in the half dark; and a little light for a face that leans in to you
		bCaptureSeq = true;
		const FTransform Exit = RealExit();
		static const TCHAR* Still[] = { TEXT("rider1"), TEXT("rider3"), TEXT("rider2"), TEXT("rider4") };
		const FVector StillAt[] = { FVector(-196, -96, 0), FVector(-470, -70, 0), FVector(-372, -18, 0), FVector(-560, 34, 0) };
		const float StillYaw[] = { 40.f, 160.f, -62.f, 205.f };
		for (int32 i = 0; i < 4; ++i)
		{
			USceneComponent* G = AddGroup(Root, Exit.TransformPosition(StillAt[i]), FRotator(0, Exit.Rotator().Yaw + StillYaw[i], 0));
			USkeletalMeshComponent* Base = AddRealPerson(G, Still[i], 3.f + i);
			if (!Base) { continue; }
			SetupMoveAnim(Base, Still[i]);
			FWRMoveState St; St.Move = RealMove(TEXT("still_lie")); St.MoveWeight = St.Move.IsValid() ? 1.f : 0.f; St.bMirror = i % 2 == 1; St.Clock = 0.4f;
			if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Set(St); }
			G->SetVisibility(false, true);
			WkCue(S, Black + 0.2f, [G = TWeakObjectPtr<USceneComponent>(G)]() { if (G.IsValid()) { G->SetVisibility(true, true); } });
		}
		UPointLightComponent* Near = AddPointLight(Root, Exit.TransformPosition(FVector(-345, 62, 172)), FLinearColor(1.f, 0.80f, 0.58f), 0.f, 260.f);
		Near->SetSourceRadius(18.f); Near->SetVolumetricScatteringIntensity(0.f);
		WkCue(S, Black + 0.2f, [Near = TWeakObjectPtr<UPointLightComponent>(Near)]() { if (Near.IsValid()) { Near->SetIntensity(0.42f); } });
		WkCue(S, WkOut, [Near = TWeakObjectPtr<UPointLightComponent>(Near)]() { if (Near.IsValid()) { Near->SetIntensity(0.f); } });
		bCaptureSeq = false;
	}
	const TSharedRef<TArray<float>> Turned = MakeShared<TArray<float>>(); Turned->SetNumZeroed(UE_ARRAY_COUNT(Riders));
	const TSharedRef<float> TurnedAt = MakeShared<float>(0.f);
	// the storm between you and everything: torn sheets of blown snow, the same in every shot out of doors
	TArray<TWeakObjectPtr<UStaticMeshComponent>> Haze;
	bCaptureSeq = true;
	for (int32 i = 0; i < 46; ++i) { if (UStaticMeshComponent* C = AddPuff(Root, O, 100.f, 100.f, FLinearColor(0.2f, 0.23f, 0.3f), 0.f)) { C->SetVisibility(false); Haze.Add(C); } }
	bCaptureSeq = false;
	// the bus comes back to its place before the people are moved, or it would take them along
	S.Before = [Bus, O, HitCut, Black](float T) { if (Bus && T >= HitCut && T < Black + 0.15f) { Bus->SetWorldTransform(FTransform(O)); } };
	S.Tick = [this, Struck, Edge, Sweep, Pines, Felled, Bump, Clods, Steering, Posts, Banks, Wheels, Beams, Trail, Lens, Tracks, Aisle, Haze, Lamps, Hit, HitCut, Bus, Bodies, Spray, White, Glows, SlideAt, Slide0, Slide1, Tip, O, SideKey, Straps, Shards, Burst, TiltAt, Turned, TurnedAt, Seats2, Driver, Pull, Road](float T)
	{
		const FVector Eye = Camera ? Camera->GetActorLocation() : FVector::ZeroVector;
		const auto Face = [&Eye](USceneComponent* C, float Turn)
		{
			const FVector To = Eye - C->GetComponentLocation(), Side = FVector::CrossProduct(FVector(0, 0, 1), To).GetSafeNormal(), Up = FVector::CrossProduct(To, Side).GetSafeNormal();
			C->SetWorldRotation(FRotationMatrix::MakeFromZX(To, Side * FMath::Cos(Turn) + Up * FMath::Sin(Turn)).Rotator());
		};
		const auto Thick = [](UStaticMeshComponent* C, const FLinearColor& Col, float A)
		{
			if (UMaterialInstanceDynamic* Mid = Cast<UMaterialInstanceDynamic>(C->GetMaterial(0))) { Mid->SetVectorParameterValue(TEXT("TintColorAndOpacity"), FLinearColor(Col.R, Col.G, Col.B, A)); }
		};
		const bool bSlide = T >= Slide0 && T < Slide1, bPass = T < Aisle; // bPass: it drives, and not the ground under it
		const float Way0 = O.X + (bPass ? WkSpeed * (T - Aisle) : 0.f);
		{
			const FTransform Way = RealExit();
			const bool bDrive = T < WkBlack, bScroll = bDrive && !bSlide && !bPass;
			const FVector Blow = bScroll ? FVector(-1500, 120, -40) : FVector(-560, -230, -40);
			for (int32 i = 0; i < Haze.Num(); ++i)
			{
				UStaticMeshComponent* C = Haze[i].Get();
				if (!C) { continue; }
				// each has its place in a box that goes with the camera and wraps round
				const auto Wrap = [](double X, double Half) { return FMath::Fmod(FMath::Fmod(X, Half * 2) + Half * 2, Half * 2) - Half; };
				const FVector Seed(FMath::Frac(i * 0.754877f) * 4000.f, FMath::Frac(i * 0.569840f) * 3200.f, FMath::Frac(i * 0.324717f) * 700.f);
				const FVector P = Eye + FVector(Wrap(Seed.X + Blow.X * T - Eye.X, 2000), Wrap(Seed.Y + Blow.Y * T - Eye.Y, 1600), Wrap(Seed.Z + Blow.Z * T, 350) + 120);
				const FVector To = P - Eye;
				const float Size = 320.f + 380.f * FMath::Frac(i * 0.41f), Far = To.Size();
				float A = (0.10f + 0.14f * FMath::Frac(i * 0.27f)) * (bPass ? 0.55f : 1.f) * FMath::SmoothStep(bDrive ? 260.f : 640.f, bDrive ? 700.f : 1050.f, Far) * (1.f - FMath::SmoothStep(1500.f, 1950.f, Far));
				if (bDrive && Bus) { const FVector In = Bus->GetComponentTransform().InverseTransformPosition(P); if (FMath::Abs(In.X) < 640.f && FMath::Abs(In.Y) < 210.f) { A = 0.f; } }
				if (!bDrive) { const FVector In = Way.InverseTransformPosition(P); const float Off = FVector2D(FMath::Max3(In.X - 60.0, -1250.0 - In.X, 0.0), FMath::Max(FMath::Abs(In.Y) - 150.0, 0.0)).Size(); A *= FMath::SmoothStep(Size * 0.55f, Size * 0.95f, Off); } // it must not cut through the wreck
				const bool bOn = A > 0.004f && P.Z > -40.f + (bDrive ? O.Z : Way.GetLocation().Z);
				if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
				if (!bOn) { continue; }
				C->SetWorldLocation(P); C->SetWorldScale3D(FVector(Size * 1.7f / 100.f, Size / 100.f, 1.f));
				Thick(C, FLinearColor(0.17f, 0.20f, 0.27f), A);
				// lying along the wind
				C->SetWorldRotation(FRotationMatrix::MakeFromZX(-To, Blow).Rotator());
			}
		}
		if (Bus && T < WkBlack + 0.15f)
		{
			// when he pulls the wheel over, the body leans the other way
			const float Hard = T < Slide0 ? Steering(T - 0.12f) : 0.f;
			const FTransform Level(FRotator(0, 1.2f * Hard, -2.4f * Hard), FVector(Way0, O.Y, O.Z)), Now = bSlide ? SlideAt(T) : T < Slide0 ? WkSway(T) * Level : FTransform(O);
			Bus->SetWorldTransform(Now);
			// the wheels turn with the way they have gone, and stay on the road while the body moves; locked and turned out while it skids
			const float Went = WkSpeed * FMath::Min(T, Slide0 + 0.25f);
			for (const FWheel& W : Wheels)
			{
				if (!W.C.IsValid()) { continue; }
				const float Steer = !W.bFront ? 0.f : bSlide ? 24.f * FMath::SmoothStep(0.f, 0.5f, T - Slide0) : 1.2f * FMath::Sin(T * 1.7f);
				const FTransform Rolled(FQuat(FVector::ZAxisVector, FMath::DegreesToRadians(Steer)) * FQuat(FVector::YAxisVector, FMath::Fmod(Went / W.Radius, 2.f * PI)), W.At);
				W.C->SetRelativeTransform(T < Slide0 ? (Rolled * Level).GetRelativeTransform(Now) : Rolled);
			}
		}
		// the road: it bends away while he drives straight on, and after the bend there is nothing by the road any more
		{
			const float Lost = Road - 0.6f, Bend = O.X + 2300.f - WkSpeed * (T - Lost);
			for (const FPost& P : Posts)
			{
				USceneComponent* C = P.C.Get();
				if (!C || !C->GetAttachParent()) { continue; }
				const float Past = T < Lost ? -1.f : C->GetAttachParent()->GetComponentLocation().X + P.At.X - Bend;
				const bool bOn = Past < 1900.f && T < Slide0;
				if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn, true); }
				if (bOn) { C->SetRelativeLocation(P.At + FVector(0, Past > 0.f ? 0.00007f * Past * Past : 0.f, 0)); }
			}
			for (const FBankOf& B : Banks)
			{
				USceneComponent* C = B.C.Get();
				if (!C) { continue; }
				const bool bOn = T >= Slide0 ? B.bRight && C->GetComponentLocation().X < O.X - 1900.f : T < Lost || C->GetComponentLocation().X < Bend + 300.f;
				if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			}
		}
		// where it leaves the road
		for (const TWeakObjectPtr<USceneComponent>& E : Edge) { if (E.IsValid() && E->GetVisibleFlag() != bSlide) { E->SetVisibility(bSlide); } }
		if (Struck.IsValid() && bSlide) { FVector Size = Struck->GetComponentScale(); Size.Z = FMath::Lerp(1.f, 0.08f, FMath::SmoothStep(0.f, 0.37f, T - Bump)); Struck->SetWorldScale3D(Size); }
		if (T >= Slide0 && T < Slide0 + 0.15f)
		{
			for (int32 i = 0; i < Pines.Num(); ++i)
			{
				USceneComponent* P = Pines[i].Get();
				if (!P || Felled->Contains(i)) { continue; }
				const FVector Foot = P->GetComponentLocation(); const float Clear = FMath::Max(400.f, (float)FMath::Max(P->Bounds.BoxExtent.X, P->Bounds.BoxExtent.Y) + 60.f);
				bool bNear = false;
				for (const FTransform& B : Sweep)
				{
					for (float Z = 0.f; Z <= 600.f && !bNear; Z += 150.f)
					{
						const FVector In = B.InverseTransformPosition(Foot + FVector(0, 0, Z));
						bNear = FVector(FMath::Max(FMath::Abs(In.X) - 620.0, 0.0), FMath::Max(FMath::Abs(In.Y) - 130.0, 0.0), FMath::Max(FMath::Abs(In.Z - 160.0) - 160.0, 0.0)).Size() < Clear;
					}
					if (bNear) { break; }
				}
				if (bNear) { Felled->Add(i); P->SetVisibility(false); }
			}
		}
		else if (T < Slide0 && Felled->Num()) { for (const int32 i : *Felled) { if (Pines[i].IsValid()) { Pines[i]->SetVisibility(true); } } Felled->Reset(); }
		// in the white-out the lamps reach thirty metres and no more
		for (const TWeakObjectPtr<USpotLightComponent>& L : Beams) { const float Far = T > Road && T < Slide0 ? 3000.f : 6500.f; if (L.IsValid() && L->AttenuationRadius != Far) { L->SetAttenuationRadius(Far); } }
		for (int32 i = 0; i < Trail.Num(); ++i)
		{
			const FPowder& X = Trail[i]; UStaticMeshComponent* C = X.C.Get();
			if (!C) { continue; }
			const float Round = 1.5f, Age = FMath::Frac(T / Round + X.Born) * Round, A = Age / X.Life;
			const bool bOn = bPass && A < 1.f;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			// it stays where it was thrown up; only the bus goes on
			const float Slow = (1.f - FMath::Exp(-2.2f * Age)) / 2.2f, Wide = FMath::Lerp(X.Size0, X.Size1, FMath::Sqrt(A));
			const FVector At = FVector(Way0 - WkSpeed * Age, O.Y, O.Z) + X.P + X.V * Slow + FVector(0, 0, -25.f * Age * Age);
			C->SetWorldLocation(At + (Eye - At).GetSafeNormal() * Wide * 0.6f); C->SetWorldScale3D(FVector(Wide / 100.f)); // in front of the body, which would cut it in a straight line
			Thick(C, FLinearColor(0.26f, 0.29f, 0.36f), (T < 2.9f ? 0.45f : 1.f) * X.Opacity * FMath::SmoothStep(0.f, 0.1f, A) * FMath::Square(1.f - A) * FMath::SmoothStep(60.f, 220.f, (float)FVector::Dist(At, Eye)));
			Face(C, i * 1.7f);
		}
		for (int32 i = 0; i < Lens.Num(); ++i)
		{
			const FPowder& X = Lens[i]; UStaticMeshComponent* C = X.C.Get();
			if (!C) { continue; }
			const bool bOn = bPass && T > X.Born && Camera;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			C->SetWorldLocation(Camera->GetActorTransform().TransformPosition(X.P + FVector(0, 260.f * FMath::Max(0.f, Aisle - 0.25f - T), 0))); C->SetWorldScale3D(FVector(X.Size0 / 100.f));
			Thick(C, FLinearColor(0.20f, 0.225f, 0.28f), X.Opacity * FMath::SmoothStep(X.Born, Aisle - 0.08f, T)); Face(C, i * 1.3f);
		}
		for (int32 i = 0; i < Tracks.Num(); ++i)
		{
			USceneComponent* C = Tracks[i].Get();
			if (!C) { continue; }
			if (C->GetVisibleFlag() != bPass) { C->SetVisibility(bPass); }
			if (bPass) { C->SetWorldLocation(FVector(Way0 - 360.f - 1500.f, O.Y + (i ? 98.f : -98.f), O.Z + 0.2f)); C->SetWorldScale3D(FVector(30.f, 0.34f, 0.01f)); }
		}
		if (SideKey) { SideKey->SetIntensity(bSlide ? 420.f : 0.f); }
		for (const TWeakObjectPtr<USceneComponent>& G : Glows)
		{
			if (!G.IsValid() || !Bus) { continue; }
			const float Seen = FVector::DotProduct((Eye - G->GetComponentLocation()).GetSafeNormal(), Bus->GetForwardVector());
			G->SetVisibility(T < HitCut && Seen > 0.1f && Bus->IsVisible());
			Face(G.Get(), 0.f);
		}
		for (int32 i = 0; i < Spray.Num(); ++i)
		{
			const FPowder& X = Spray[i];
			UStaticMeshComponent* C = X.C.Get();
			if (!C) { continue; }
			const float A = (T - X.Born) / X.Life;
			const bool bOn = bSlide && A > 0.f && A < 1.f;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			const float Age = T - X.Born, Slow = (1.f - FMath::Exp(-1.6f * Age)) / 1.6f;
			const FVector At = X.P + X.V * Slow + FVector(0, 0, -60.f * Age * Age);
			const float Wide = FMath::Lerp(X.Size0, X.Size1, FMath::Sqrt(A));
			C->SetWorldLocation(At + (Eye - At).GetSafeNormal() * Wide * 0.75f); // in front of the bus, or its side would cut the cloud in half
			C->SetWorldScale3D(FVector(Wide * (1.5f + 0.7f * FMath::Frac(i * 0.37f)), Wide * (0.55f + 0.3f * FMath::Frac(i * 0.71f)), 100.f) / 100.f); // torn sheets, not balls
			Thick(C, FLinearColor(0.29f, 0.335f, 0.43f), X.Opacity * FMath::SmoothStep(0.f, 0.12f, A) * FMath::Square(1.f - A));
			Face(C, 0.5f * FMath::Sin(i * 1.7f));
		}
		for (const FClod& X : Clods)
		{
			USceneComponent* C = X.C.Get();
			if (!C) { continue; }
			const float U = T - X.Born; const bool bOn = bSlide && U > 0.f;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			// until it is back on the snow: there it stays
			const float Drop = FMath::Max(0.f, (float)(X.P.Z - O.Z)), Falls = (X.V.Z + FMath::Sqrt(X.V.Z * X.V.Z + 2.f * 981.f * Drop)) / 981.f, V = FMath::Min(U, Falls);
			C->SetWorldLocationAndRotation(X.P + X.V * V - FVector(0, 0, 490.5f * V * V), X.Spin * V);
		}
		for (int32 i = 0; i < Straps.Num(); ++i)
		{
			const float Over = T > Hit ? 84.f + 40.f * FMath::Exp(-5.f * (T - Hit)) * FMath::Sin(26.f * (T - Hit)) : TiltAt(T);
			if (Straps[i].IsValid()) { Straps[i]->SetRelativeRotation(FRotator(5.f * FMath::Sin(T * 2.3f + i), 0, -Over + 4.f * FMath::Sin(T * 3.1f + i * 0.7f) + (T < Slide0 ? 7.f * (float)WkSway(FMath::Max(0.f, T - 0.1f)).Rotator().Roll + 20.f * Steering(T - 0.2f) : 0.f))); }
		}
		for (const FShard& X : Shards)
		{
			const float U = T - HitCut - X.Late;
			if (!X.C.IsValid()) { continue; }
			const bool bOn = U > 0.f && T < WkBlack;
			if (X.C->GetVisibleFlag() != bOn) { X.C->SetVisibility(bOn); }
			if (bOn) { X.C->SetWorldLocationAndRotation(O + X.P + X.V * U + FVector(0, 490.f * U * U, 0), X.Spin * U); }
		}
		for (int32 i = 0; i < Burst.Num(); ++i)
		{
			const FPowder& X = Burst[i]; UStaticMeshComponent* C = X.C.Get();
			if (!C) { continue; }
			const float A = (T - X.Born) / X.Life; const bool bOn = A > 0.f && T < WkBlack;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			C->SetWorldLocation(X.P + X.V * (T - X.Born)); C->SetWorldScale3D(FVector(FMath::Lerp(X.Size0, X.Size1, FMath::Sqrt(A)) / 100.f));
			Thick(C, FLinearColor(0.26f, 0.29f, 0.34f), 0.5f * X.Opacity * FMath::SmoothStep(0.f, 0.12f, A) * FMath::SmoothStep(90.f, 230.f, (float)FVector::Dist(C->GetComponentLocation(), Eye))); Face(C, i * 1.3f); // never so close that its edge shows
		}
		// banks of snow coming at the glass, faster and thicker
		const float Deep = FMath::SmoothStep(Driver - 1.f, Road + 1.6f, T);
		for (int32 i = 0; i < White.Num(); ++i)
		{
			const FPowder& X = White[i];
			UStaticMeshComponent* C = X.C.Get();
			if (!C) { continue; }
			const bool bOn = T > Driver && T < Slide0;
			if (C->GetVisibleFlag() != bOn) { C->SetVisibility(bOn); }
			if (!bOn) { continue; }
			const float A = FMath::Frac(X.Born + T * WkSpeed / 2900.f); // no slower than the ground
			C->SetWorldLocation(X.P + FVector(FMath::Lerp(3700.f, 800.f, A), 0, 0));
			C->SetWorldScale3D(FVector(X.Size0 / 100.f));
			Thick(C, FLinearColor(0.21f, 0.215f, 0.22f), Deep * 0.7f * X.Opacity * FMath::SmoothStep(0.f, 0.25f, A) * (1.f - FMath::SmoothStep(0.85f, 1.f, A)));
			Face(C, i * 2.1f);
		}
		for (int32 i = 0; i < Bodies.Num(); ++i)
		{
			UWRSitAnim* A = Bodies[i].IsValid() ? Cast<UWRSitAnim>(Bodies[i]->GetAnimInstance()) : nullptr;
			if (!A) { continue; }
			const float Late = Hit - 0.12f + 0.02f * (i % 4);
			const float Wheel = Steering(T);
			{
				// heads turn naturally toward whoever speaks and toward the front windshield when Dale warns he's going too fast
				static const float ToRight[] = { 0.f, 52.f, -44.f, 34.f, -46.f, 16.f, -18.f, 14.f, -14.f, -38.f };
				float Want = i == 4 ? 32.f : 0.f; // the boy looks out of his window
				if (i == 1 && T > 6.4f && T < 12.2f) { Want = T < 9.4f || T > 10.6f ? ToRight[1] : 24.f; }
				if (i == 1 && T >= 12.2f && T < 15.f) { Want = -12.f; } // Irene glances forward when Dale speaks
				if (i == 4 && T > 5.8f && T < 11.4f) { Want = ToRight[4]; }
				if (i == 2 && T > 9.8f && T < 13.8f) { Want = ToRight[2]; }
				if (i == 3 && T > 8.2f && T < 12.0f) { Want = ToRight[3]; }
				if (i == 3 && T >= 12.0f && T < 15.f) { Want = -14.f; } // Dale looks down the aisle toward Walt
				if (i == 9 && T > 12.8f && T < 15.f) { Want = ToRight[9]; }
				float& Is = (*Turned)[i];
				Is = FMath::FInterpTo(Is, Want, FMath::Clamp(T - *TurnedAt, 0.f, 0.1f), 2.6f + 0.3f * (i % 3));
				// everybody gives with the bus, a little later than it moves
				const float Ago = T - 0.13f - 0.04f * (i % 3); const FTransform Gave = WkSway(FMath::Max(0.f, Ago)); const float Riding = T < Slide0 ? 1.f : 0.f;
				A->LookAt(Is, 6.f * TalkLoud(Riders[i]) + Riding * FMath::Clamp(1.8f + 1.2f * (float)Gave.GetLocation().Z, 0.f, 6.f));
				const float Mine = 0.09f * ((i * 5) % 7), Over = FMath::SmoothStep(Tip - 0.2f + Mine, Tip + 1.f + Mine, T);
				A->Hang(Over * (i == 0 ? 0.7f : 1.f) + Riding * (0.16f * (float)Gave.Rotator().Roll - (i == 0 ? 0.12f : 0.3f) * Steering(Ago)), i == 0 ? 0.f : FMath::SmoothStep(Tip + 0.2f + Mine, Tip + 0.8f + Mine, T) * (i == 2 ? 0.35f : i % 4 == 3 ? 0.6f : 1.f) * (1.f - FMath::SmoothStep(Hit, Hit + 0.15f, T)));
			}
			if (i == 0 && Bus)
			{
				// the rim of the wheel in the model of the bus: its middle, its slope, its size; the wrists sit a hand behind it
				const auto Rim = [&](float Deg) { const float Q = FMath::DegreesToRadians(Deg); return Bodies[0]->GetComponentTransform().InverseTransformPosition(Bus->GetComponentTransform().TransformPosition(FVector(498, -78, 120) + FVector(0.45f, 0, 0.89f) * (17.f * FMath::Cos(Q)) + FVector(0, 19.f * FMath::Sin(Q), 0) + FVector(-8.f, 0, 1.f))); };
				A->HoldWheel(Rim(-68.f + 62.f * Wheel), Rim(68.f + 62.f * Wheel));
			}
			A->Act(i == 0 ? Wheel : 0.f, (i == 0 ? 0.6f : 1.f) * FMath::SmoothStep(Late, Late + 0.22f, T));
		}
		*TurnedAt = T;
		// the lamps dim and die smoothly after the crash cut (no violent single-frame flash across the cut)
		const float Since = T - HitCut, On = Since < 0.f ? 1.f : Since < 0.12f ? 0.78f : Since < 0.26f ? 0.45f : FMath::Max(0.f, 0.70f * (1.f - (Since - 0.26f) / 0.35f));
		for (const TWeakObjectPtr<UPointLightComponent>& L : Lamps) { if (L.IsValid()) { L->SetIntensity(1.35f * On); } }
		TickLeavers(T);
	};
	{
		const FTransform Exit = RealExit();
		const auto At = [&](float F, float Side, float Z) { return Exit.TransformPosition(FVector(F, Side, Z)); };
		// hanging in the belt: Mara leans in and speaks to you, the others in the light behind her, the way out behind them
		S.Cams.Add(WkCut(WkBack - 0.6f, At(-352, 6, 158), At(-342, 9, 154), At(-255, 18, 104), At(-250, 18, 100), 58.f, 0.25f, 17.f, 9.f));
		// one shot, begun later or ended sooner than it was made for: from A to B of its way
		const auto Part = [&](float T, float A, float B, const FVector& P0, const FVector& P1, const FVector& L0, const FVector& L1, float FOV) { S.Cams.Add(WkCut(T, FMath::Lerp(P0, P1, A), FMath::Lerp(P0, P1, B), FMath::Lerp(L0, L1, A), FMath::Lerp(L0, L1, B), FOV, 0.2f)); };
		const auto About = [&](const TCHAR* Who) { S.Cams.Last().Track = Who; S.Cams.Last().Stop = 5.6f; };
		// a hand out of the dark, and back with him as he drags himself out
		S.Cams.Add(WkCut(WkOut, At(128, -28, 34), At(120, -24, 36), At(-80, 38, 36), At(-80, 38, 50), 47.f, 0.2f)); About(TEXT("dale"));
		// what is talking: the set on the dashboard (while there is no model of it, we stay with him)
		if (RealRadio) { const FTransform B = RealBus->GetComponentTransform(); const FVector Eye = B.TransformPosition(WkRadio + FVector(-62, 16, 14)), Set = B.TransformPosition(WkRadio + FVector(0, 4, -4)); S.Cams.Add(WkCut(WkOut + 3.1f, Eye, Eye + (Set - Eye) * 0.06f, Set, Set, 34.f, 0.15f)); }
		else { Part(WkOut + 3.1f, 0.f, 0.22f, At(120, -24, 36), At(320, -34, 42), At(-80, 38, 50), At(95, 28, 60), 47.f); About(TEXT("dale")); }
		Part(WkOut + 4.35f, 0.04f, 0.545f, At(334, -190, 104), At(322, -180, 118), At(86, 20, 90), At(120, 36, 142), 46.f); About(TEXT("dale"));
		// he looks back at it, and we see his face: from beside the opening, past nobody
		S.Cams.Add(WkCut(WkOut + 6.85f, At(34, 112, 152), At(40, 111, 153), At(160, 88, 154), At(161, 89, 154), 42.f, 0.15f)); About(TEXT("dale"));
		// she is out already, with what matters to her; from inside the ring
		if (const FRealLeaver* Her = RealLeavers.FindByPredicate([](const FRealLeaver& L) { return L.Who == TEXT("vivian"); }))
		{
			const FVector In = (W + FVector(330, 60, 0) - Her->Spot).GetSafeNormal2D(), Mid = Her->Spot + FVector(0, 0, 128);
			S.Cams.Add(WkCut(WkOut + 8.85f, Mid + In * 180.f + FVector(0, 0, 8), Mid + In * 168.f + FVector(0, 0, 10), Mid, Mid + FVector(0, 0, 3), 56.f, 0.15f)); About(TEXT("vivian"));
		}
		// he listens, and looks at the bus
		Part(WkOut + 11.6f, 0.3f, 0.8f, At(208, 172, 156), At(214, 177, 156), At(286, 260, 158), At(286, 260, 158), 47.f); About(TEXT("dale"));
		// the nurse comes out; what she sees; she counts; then the number, looking at the bus
		S.Cams.Add(WkCut(WkOut + 13.35f, At(264, -62, 106), At(260, -60, 106), At(-4, 27, 122), At(62, 24, 128), 47.f, 0.25f)); About(TEXT("mara"));
		S.Cams.Add(WkCut(WkOut + 15.35f, At(22, 58, 138), At(28, 60, 140), At(180, 160, 128), At(182, 172, 128), 62.f, 0.3f));
		Part(WkOut + 17.35f, 0.25f, 1.f, At(252, -22, 90), At(262, -10, 134), At(116, 38, 82), At(130, 36, 144), 47.f); About(TEXT("mara"));
		S.Cams.Add(WkCut(WkFilm(74.6f), At(262, 44, 150), At(258, 34, 150), At(110, 29, 146), At(124, 14, 146), 38.f, 0.2f)); About(TEXT("mara"));
		// where the others are: nothing moves in there
		S.Cams.Add(WkCut(WkFilm(76.2f), At(-175, -5, 112), At(-183, -4, 110), At(-620, 10, 55), At(-620, 10, 53), 62.f, 0.15f));
		// the boy, from where the last one crawls; then his hand and hers
		S.Cams.Add(WkCut(WkFilm(79.f), At(72, -14, 108), At(77, -16, 110), At(173, 106, 137), At(173, 106, 138), 42.f, 0.2f)); About(TEXT("toby"));
		S.Cams.Add(WkCut(WkFilm(80.85f), At(290, -64, 128), At(282, -58, 132), At(120, 60, 118), At(130, 62, 130), 56.f, 0.25f)); About(TEXT("irene"));
		S.Cams.Add(WkCut(WkFilm(82.6f), At(330, -96, 148), At(318, -88, 148), At(124, 22, 149), At(160, 10, 150), 38.f, 0.2f)); About(TEXT("irene"));
		S.Cams.Add(WkCut(WkFilm(85.3f), At(342, 128, 154), At(336, 134, 154), At(288, 257, 158), At(288, 257, 158), 42.f, 0.2f)); About(TEXT("dale"));
		S.Cams.Add(WkCut(WkFilm(88.f), At(338, -22, 148), At(334, -30, 148), At(264, -130, 149), At(264, -130, 149), 42.f, 0.2f)); About(TEXT("mara"));
		// the one they are talking about
		{ const FTransform B = RealBus->GetComponentTransform(); const FVector Eye = B.TransformPosition(FVector(676, 18, 168)), Eye1 = B.TransformPosition(FVector(664, 12, 164)), Him = At(-142, 4, 214); S.Cams.Add(WkCut(WkFilm(90.7f), Eye, Eye1, Him, Him, 34.f, 0.2f)); }
		S.Cams.Add(WkCut(WkFilm(93.3f), W + FVector(-92, 56, 145), W + FVector(-74, 53, 145), W + FVector(430, 84, 122), W + FVector(430, 80, 122), 58.f, 0.06f));
		S.Cams.Last().Stop = 8.f; // everybody
		// the lamp on the set goes out: that is what she wants back on
		if (RealRadio) { const FTransform B = RealBus->GetComponentTransform(); const FVector Eye = B.TransformPosition(WkRadio + FVector(-48, 10, 10)), Set = B.TransformPosition(WkRadio + FVector(0, 2, -2)); S.Cams.Add(WkCut(WkFilm(95.1f), Eye, Eye, Set, Set, 30.f, 0.1f)); }
		S.Cams.Add(WkCut(WkFilm(96.6f), At(420, 40, 122), At(410, 42, 122), At(180, 54, 130), At(180, 54, 130), 53.f, 0.12f)); About(TEXT("irene")); S.Cams.Last().Stop = 8.f;
		S.Cams.Add(WkCut(Denied - 0.25f, At(250, 8, 136), At(246, 11, 136), At(168, 100, 141), At(168, 100, 141), 42.f, 0.2f));
		S.Cams.Last().Track = TEXT("toby"); S.Cams.Last().Stop = 5.6f;
		// held almost still: the only thing that moves is what comes
		S.Cams.Add(WkCut(WkFilm(100.7f), W + FVector(-64, 50, 145), W + FVector(-60, 49, 145), W + FVector(430, 78, 122), W + FVector(430, 76, 122), 58.f, 0.05f));
		S.Cams.Last().Stop = 8.f;
		S.Cams.Add(WkCut(WkFilm(WkLurch), W + FVector(-60, 49, 145), W + FVector(-44, 45, 145), W + FVector(430, 76, 122), W + FVector(430, 60, 122), 58.f, 0.05f));
		S.Cams.Last().Stop = 8.f; S.Cams.Last().Jolt = 0.22f;
		// him, from where the lights are, with as much room to the others as there is
		if (const FRealLeaver* Him = RealLeavers.FindByPredicate([](const FRealLeaver& L) { return L.Who == TEXT("dale"); }))
		{
			const FVector Head = Him->Spot + FVector(0, 0, 157), To = (WkLights() - Head).GetSafeNormal2D(), Ring = (W + FVector(330, 60, 0) - Him->Spot).GetSafeNormal2D();
			FVector Best = To; float Most = -1000.f;
			for (const float Turn : { 28.f, -28.f, 42.f, -42.f, 14.f, -14.f })
			{
				const FVector Dir = To.RotateAngleAxis(Turn, FVector::UpVector);
				float Room = 250.f;
				for (const FRealLeaver& L : RealLeavers) { if (&L != Him) { Room = FMath::Min(Room, (float)FMath::PointDistToSegment(L.Spot, Him->Spot + Dir * 60.f, Him->Spot + Dir * 175.f)); } }
				const float Score = FMath::Min(Room, 110.f) + 25.f * (float)FVector::DotProduct(-Dir, Ring); // the others behind him, if it can be had
				if (Score > Most) { Most = Score; Best = Dir; }
			}
			S.Cams.Add(WkCut(Wave - 0.35f, Head + Best * 172.f - FVector(0, 0, 5), Head + Best * 158.f - FVector(0, 0, 4), Head, Head, 34.f, 0.15f));
			S.Cams.Last().Track = TEXT("dale"); S.Cams.Last().Stop = 5.6f;
		}
	}
	// what is sharp: whoever the shot is about, or else what it looks at
	{
		for (FWRSeqCam& C : S.Cams)
		{
			C.Focus = FMath::Clamp((float)FVector::Dist(C.P0, C.L0), 60.f, 1500.f);
			if (FMath::IsNearlyEqual(C.T, WkBack - 0.6f, 0.01f)) { C.Track = TEXT("mara"); C.Stop = 5.6f; }
		}
	}

	// the first two are about something that comes from far away: sharp all the way
	for (FWRSeqCam& C : S.Cams) { if (C.T < Aisle - 0.01f) { C.Focus = C.T < 1.f ? 4000.f : 900.f; C.Stop = 11.f; } }

	WkFade(S, 0.f, 0.9f, 1.f, 0.f);
	WkFade(S, Black, Black + 0.01f, 0.f, 1.f); // on the blow, not after it
	WkFade(S, WkBack - 0.55f, WkBack + 0.6f, 1.f, 0.f);
	WkFade(S, S.Length - 0.8f, S.Length - 0.08f, 0.f, 1.f);
	WkCue(S, 0.f, [this]()
	{
		bSeqScroll = false; bRealStorm = true; SnowAmount = SnowTarget = 1.f; FogTarget = 0.016f;
		if (Audio) { Audio->SetVoiceRoom(TEXT("bus")); Audio->SetLoop(UWRAudio::Bed, TEXT("bus"), 1.1f); Audio->SetLoop(UWRAudio::Wind, TEXT("wind_car"), 1.f); Audio->SetLoop(UWRAudio::Music, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); }
	});
	WkCue(S, Aisle, [this]() { bSeqScroll = true; FogTarget = 0.030f; }); // from here the bus stands and the land goes by
	WkCue(S, Driver, [this]() { SnowTarget = 1.f; FogTarget = 0.048f; if (Audio) { Audio->SetLoop(UWRAudio::Wind, TEXT("wind_car"), 1.6f); } });
	WkCue(S, Slide0, [this]() { bSeqScroll = false; if (Audio) { Audio->PlayOnce(TEXT("skid"), 0.75f); } });
	WkCue(S, Bump, [this]() { if (Audio) { Audio->PlayOnce(TEXT("bank"), 0.95f); } }, true); // the snowbank
	WkCue(S, Pull, [this]() { if (Audio) { Audio->PlayOnce(TEXT("door"), 0.5f); } }, true);
	WkCue(S, Hit, [this, Bus]()
	{
		if (!Bus) { return; }
		TArray<USceneComponent*> Parts; Bus->GetChildrenComponents(true, Parts); // every window goes
		for (USceneComponent* P : Parts) { const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(P); if (C && C->GetStaticMesh() && C->GetStaticMesh()->GetName().Contains(TEXT("_Trans"))) { P->SetVisibility(false); } }
	});
	WkCue(S, Hit - 0.1f, [this]() { if (Audio) { Audio->StopOnce(); Audio->LiftDuck(); Audio->PlayOnce(TEXT("crash_bus"), 1.2f); } }, true); // the whole crash, from the hit to the last thing that falls
	WkCue(S, Hit, [this]() { bSeqScroll = false; if (Audio) { Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Wind, NAME_None, 0.f); } });
	WkCue(S, Black + 0.15f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("ring"), 0.9f); } }, true); // carries on into the picture
	WkCue(S, Black + 0.2f, [this, Bus, Land]() { Bus->SetVisibility(false, true); Land->SetVisibility(false, true); });
	// from here on it is quiet between the voices
	WkCue(S, WkBack, [this]() { SnowTarget = 1.f; FogTarget = 0.04f; if (Audio) { Audio->SetLoop(UWRAudio::Wind, TEXT("wind_car"), 0.6f); } });
	WkCue(S, Hit + 1.f, [this]() { SnowRun = FVector(-520, -260, 0); });
	WkCue(S, WkOut, [this]() { if (Audio) { Audio->SetVoiceRoom(TEXT("out")); Audio->SetLoop(UWRAudio::Wind, TEXT("wind2"), 0.6f); } });
	WkCue(S, WkOut + 0.3f, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Extra, TEXT("radio"), 0.35f); } });
	WkCue(S, WkFilm(95.4f), [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); } });
	// the wreck settles, and everybody hears it
	WkCue(S, WkFilm(WkLurch), [this]() { if (Audio) { Audio->PlayOnce(TEXT("settle"), 1.f); } }, true);
	// the engine, cooling
	int32 Creaks = 0;
	for (const float T : { 32.2f, 39.f, 45.2f, 52.4f, 60.4f, 74.2f }) // seldom, and never the same twice running
	{
		static const TCHAR* Metal[] = { TEXT("a_metal"), TEXT("a_metal2"), TEXT("a_metal3") };
		const FName Creak(Metal[Creaks++ % 3]);
		WkCue(S, T + WkOut - 41.4f, [this, Creak]() { if (Audio) { Audio->PlayOnce(Creak, 0.6f); } }, true);
	}
	// hands and feet in the snow, at the times of the movements
	for (const float T : { 30.2f, 31.2f, 34.6f, 37.4f, 38.9f, 41.8f, 43.2f, 44.f, 45.6f, 46.9f, 48.f, 48.9f, 50.6f, 51.9f, 53.1f, 54.4f, 55.3f, 57.4f, 58.6f, 60.1f, 61.4f, 64.f, 66.3f, 67.2f, 68.1f }) 
	{
		const float Story = WkStart + (T - 27.2f) * 1.06f / WkRate, N = Story < WkStoryOut ? Story - WkStoryOut + WkOut : WkFilm(Story);
		if (FMath::Abs(WkStory(N) - Story) > 0.02f) { continue; } // that step has been left out
		WkCue(S, N, [this, T]() { if (Audio) { Audio->PlayOnce(FMath::Frac(T * 5.f) < 0.5f ? TEXT("step1") : TEXT("step2"), 0.35f); } }, true);
	}
	return Out;
}

float AWRDirector::Say(FWRSequence& S, const FString& Id, float At)
{
	static FWRJ J;
	static bool bRead = false;
	if (!bRead) { bRead = true; FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("radio_lines.json")), J); }
	for (const TCHAR* Scene : { TEXT("wreck_talk"), TEXT("wreck") })
	{
		for (const FWRJ& L : J[TEXT("scenes")][Scene][TEXT("lines")].Arr)
		{
			if (L[TEXT("id")].S() != Id) { continue; }
			const bool bRadio = L[TEXT("who")].S().IsEmpty();
			FWRSeqSub Sub;
			Sub.Who = bRadio ? FString(TEXT("radio")) : L[TEXT("who")].S();
			Sub.Line.Text = (bRadio ? FString(TEXT("Radio")) : L[TEXT("label")].S()) + TEXT(": ") + L[TEXT("text")].S();
			Sub.File = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("Radio"), Id + TEXT(".wav"));
			TArray<uint8> Pcm; int32 SampleRate = 0, Channels = 0;
			const float Long = UWRAudio::LoadWav(Sub.File, Pcm, SampleRate, Channels) ? Pcm.Num() / (2.f * Channels * SampleRate) : 2.5f;
			Sub.T0 = At; Sub.T1 = At + Long;
			S.Subs.Add(Sub);
			if (bRadio) { WkCue(S, At - 0.45f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("static"), 0.6f); } }, true); }
			return Sub.T1;
		}
	}
	UE_LOG(LogWhiteout, Warning, TEXT("Wreck: no line '%s' in radio_lines.json."), *Id);
	return At;
}

// ------------------------------------------------------------------ getting out of the bus

FTransform AWRDirector::RealExit() const
{
	if (!RealBus) { return FTransform::Identity; }
	const FTransform Bus = RealBus->GetComponentTransform();
	const FVector Out = Bus.TransformPosition(FVector(600, 0, 150));
	return FTransform(FRotator(0, Bus.GetUnitAxis(EAxis::X).Rotation().Yaw, 0), FVector(Out.X, Out.Y, Stages[TEXT("bus_wreck")].Origin.Z));
}

TSharedPtr<FWRMove, ESPMode::ThreadSafe> AWRDirector::RealMove(const FString& Move)
{
	if (const TSharedPtr<FWRMove, ESPMode::ThreadSafe>* Have = RealMoves.Find(Move)) { return *Have; }
	FWRJ All;
	TSharedPtr<FWRMove, ESPMode::ThreadSafe> M = MakeShared<FWRMove, ESPMode::ThreadSafe>();
	bool bRead = false;
	for (const TCHAR* File : { TEXT("moves.json"), TEXT("moves_scenes.json"), TEXT("moves_checkpoint.json"), TEXT("moves_avalanche.json"), TEXT("moves_iceroad.json"), TEXT("moves_hospital.json"), TEXT("moves_funeral.json"), TEXT("moves_moments.json") })
	{
		bRead = bRead || (FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), File), All) && All.Has(*Move) && M->Read(All[Move]));
	}
	if (!bRead) { UE_LOG(LogWhiteout, Warning, TEXT("Art: no movement '%s' in moves*.json."), *Move); M.Reset(); }
	RealMoves.Add(Move, M); // a missing one is remembered too: said once, not every frame
	return M;
}

void AWRDirector::SetupMoveAnim(USkeletalMeshComponent* Base, const FString& Who)
{
	Base->SetAnimInstanceClass(UWRMoveAnim::StaticClass());
	if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Setup(WkLoad<UAnimSequence>(WreckPeople[Who][TEXT("walk")].S()), WkLoad<UAnimSequence>(WreckPeople[Who][TEXT("idle")].S())); }
}

void AWRDirector::HoldOf(const FString& Who, float Weight, FWRMoveState& St)
{
	const FWRJ& How = WreckPeople[Who][TEXT("stand")];
	if (!How.IsObj()) { return; }
	FString Move = How[TEXT("move")].S();
	// kneeling in the snow and holding the case belong to the wreck
	if (CurStage != TEXT("bus_wreck") && !bRealIntro && (Move == TEXT("hold_kneel") || Move == TEXT("hold_case"))) { Move = TEXT("hold_hug"); }
	St.Hold = RealMove(Move);
	St.HoldWeight = Weight * (How.Has(TEXT("weight")) ? How[TEXT("weight")].N() : 1.f); // less than one: the arms hang more
	St.HoldTime = (Clock + (GetTypeHash(Who) % 97)) * How[TEXT("rate")].N();
	St.bHoldMirror = How[TEXT("mirror")].B();
}

/** The case hangs straight down from its handle however the hand is turned, and leans over only as far as the ground makes it. */
void AWRDirector::TickCase()
{
	const USceneComponent* Base = IsValid(RealCase) ? RealCase->GetAttachParent() : nullptr;
	if (!Base || !RealCase->GetStaticMesh() || !RealCase->IsVisible()) { return; }
	const FTransform Hand = Base->GetSocketTransform(RealCase->GetAttachSocketName());
	const FVector Middle = RealCase->GetStaticMesh()->GetBounds().Origin;
	const FVector Up = Hand.GetRotation().RotateVector(-Middle.GetSafeNormal());
	const float Tall = Middle.Size() * 2.f, Room = Hand.GetLocation().Z - Base->GetComponentLocation().Z - 5.f;
	const float Lean = FMath::Acos(FMath::Clamp(Room / FMath::Max(1.f, Tall), 0.f, 1.f));
	FVector Axis = FVector::UpVector ^ Up;
	Axis = Axis.Size() > 0.05f ? Axis.GetSafeNormal() : Base->GetForwardVector();
	RealCase->SetUsingAbsoluteRotation(true);
	RealCase->SetWorldRotation(FQuat(Axis, Lean) * FQuat::FindBetweenNormals(Up, FVector::UpVector) * Hand.GetRotation());
	static bool bTold = false;
	if (!bTold && FParse::Param(FCommandLine::Get(), TEXT("WRPopCheck"))) { bTold = true; UE_LOG(LogWhiteout, Display, TEXT("PopCheck case: middle %s, tall %.0f"), *Middle.ToString(), Tall); }
}

void AWRDirector::TickHolds()
{
	TickCase();
	if (!bLookReal || !IsRealStage(CurStage) || bWalking || RealLeavers.Num()) { return; }
	for (const TPair<FString, TObjectPtr<USkeletalMeshComponent>>& P : RealBase)
	{
		const USceneComponent* Fig = Figures.FindRef(P.Key);
		if (!P.Value || !Fig || !Fig->IsVisible() || Fig->GetAttachParent() != Root || RealSitting.Contains(P.Key) || (FigDown.Contains(P.Key) && !Staged.Contains(P.Key)) || (!WreckPeople[P.Key].Has(TEXT("stand")) && Staged.FindOrAdd(P.Key).Move.IsEmpty())) { continue; }
		if (!Cast<UWRMoveAnim>(P.Value->GetAnimInstance())) { SetupMoveAnim(P.Value, P.Key); }
		FWRMoveState St;
		St.Clock = Clock + (GetTypeHash(P.Key) % 50);
		St.IdleTime = St.Clock * 0.9f;
		HoldOf(P.Key, 1.f, St);
		HoldStaged(P.Key, St);
		if (UWRMoveAnim* A = Cast<UWRMoveAnim>(P.Value->GetAnimInstance())) { A->Set(St); }
	}
	for (const FPosed& P : Posed)
	{
		UWRMoveAnim* A = P.Stage == CurStage && P.Base.IsValid() ? Cast<UWRMoveAnim>(P.Base->GetAnimInstance()) : nullptr;
		if (!A) { continue; }
		FWRMoveState St;
		St.Clock = Clock + P.Phase;
		St.IdleTime = St.Clock * 0.9f;
		St.Hold = RealMove(P.Move);
		St.HoldWeight = St.Hold.IsValid() ? 1.f : 0.f;
		St.HoldTime = P.At;
		St.bHoldMirror = P.bMirror;
		A->Set(St);
	}
}

void AWRDirector::AddLeaver(const FString& Who, const FString& Move, float T0, float Rate, bool bSwap, float Pace)
{
	USceneComponent* Fig = Figures.FindRef(Who);
	USkeletalMeshComponent* Base = RealBase.FindRef(Who);
	if (!Fig || !Base) { return; }
	if (!RealMove(Move).IsValid()) { return; }
	FRealLeaver L;
	L.Who = Who; L.Move = Move; L.T0 = T0; L.Rate = Rate; L.bMirror = bSwap;
	const FWRStageDef& D = Stages[TEXT("bus_wreck")];
	const int32 Index = Game->GetAllCompanionIds().IndexOfByKey(Who);
	L.Spot = D.Origin + (Index == INDEX_NONE ? D.PlayerSpot : D.Spots[Index % D.Spots.Num()]);
	const FString Path = WreckPeople[Who][TEXT("walk")].S();
	if (UAnimSequence* Walk = Path.IsEmpty() ? nullptr : WkLoad<UAnimSequence>(Path))
	{
		const float Speed = Walk->ExtractRootMotionFromRange(0.0, Walk->GetPlayLength(), FAnimExtractContext()).GetTranslation().Size2D() / Walk->GetPlayLength();
		if (Speed > 20.f) { L.ClipSpeed = Speed; }
	}
	L.WalkSpeed = L.ClipSpeed * Pace;
	RealLeavers.Add(L);
}

void AWRDirector::TickLeavers(float Film)
{
	const float Now = WkStory(Film);
	const FTransform Exit = RealExit();
	const FVector Ring = Stages[TEXT("bus_wreck")].Origin + FVector(330, 60, 0);
	// a cut to another time: heads and bodies are there at once, and so are the bones, or the first picture shows the old pose in the new place
	const bool bJump = FMath::Abs(Now - LeaverT) > 0.3f;
	const float Gap = bJump ? 10.f : FMath::Clamp(Now - LeaverT, 0.f, 0.1f); LeaverT = Now;
	if (RealRadio)
	{
		const bool bAlive = Now < 95.4f;
		// bright and restless while a voice comes out of it, a spark in between, dark once it has died
		const float Lit = !bAlive ? 0.f : TalkWho == TEXT("radio") ? 0.75f + 0.25f * FMath::Sin(Film * 23.f) * FMath::Sin(Film * 7.f) : 0.12f;
		if (RealRadioLamp) { RealRadioLamp->SetIntensity(0.06f * Lit); }
		if (RealRadioGlow) { RealRadioGlow->SetScalarParameterValue(TEXT("Glow"), 5.f * Lit); }
		if (RealHandset) { const float Swing = 16.f * FMath::Exp(-0.02f * FMath::Max(0.f, Now - WkStoryOut)) * FMath::Sin(Now * 5.1f); RealHandset->SetWorldRotation(FRotator(Swing, RealBus ? RealBus->GetComponentRotation().Yaw : 0.f, 0.35f * Swing)); }
	}
	if (USceneComponent* Me = Figures.FindRef(TEXT("player"))) { if (Me->IsVisible()) { Me->SetVisibility(false, true); } }
	for (FRealLeaver& L : RealLeavers)
	{
		USceneComponent* Fig = Figures.FindRef(L.Who);
		USkeletalMeshComponent* Base = RealBase.FindRef(L.Who);
		if (!Fig || !Base) { continue; }
		if (!L.bSet)
		{
			L.bSet = true;
			SetupMoveAnim(Base, L.Who);
			// the body leaves the place where the figure stands by two metres: without this it would be culled
			TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
			for (USceneComponent* C : Parts) { if (UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) { P->SetBoundsScale(8.f); } }
			Fig->AttachToComponent(Root, FAttachmentTransformRules::KeepWorldTransform);
		}
		// whoever has been shown outside stays outside: her time goes on from there while the others are still climbing
		const float Shown = Film - WkOut - 8.85f;
		const float T = L.Who == TEXT("vivian") && Shown >= 0.f && Film < WkOut + 17.35f ? 72.f + Shown : Now;
		float Time = (T - L.T0) * L.Rate;
		if (Film < WkBlack || (T < WkDaleOut && (L.Who == TEXT("vivian") || (L.Who == TEXT("mara") && Film >= WkOut)))) { if (Fig->IsVisible()) { Fig->SetVisibility(false, true); } continue; } // still on the road: the wreck is not on screen
		Time = FMath::Max(0.f, Time); // nobody moves off before their time; they only breathe
		const bool bNew = !Fig->IsVisible();
		if (bNew) { Fig->SetVisibility(true, true); } // in the black after the crash
		const FWRMove& Move = *RealMoves[L.Move];
		// where every movement ends (END and SIDE of tools/anim/leave_bus.js); they start further back, in the bus
		const FVector From = Exit.TransformPosition(FVector(104, 28, 0));
		const FVector Way = L.Spot - From;
		const float Dist = Way.Size2D(), Ease = 0.9f, Cruise = Dist / L.WalkSpeed; // speeds up and slows down over Ease seconds
		float Going = (Time - (Move.Length - 0.5f)) / L.Rate, Still = 0.f;
		if (L.Pause1 > L.Pause0)
		{
			// slows to a stop and sets off again, half a second each way
			const auto Ramp = [](float X) { return X <= 0.f ? 0.f : X < 0.5f ? X * X : X - 0.25f; };
			Going -= Ramp(T - L.Pause0) - Ramp(T - L.Pause1);
			Still = FMath::Clamp((T - L.Pause0) * 2.f, 0.f, 1.f) - FMath::Clamp((T - L.Pause1) * 2.f, 0.f, 1.f);
		}
		float Gone = 0.f, Speed = 0.f;
		if (Going > 0.f)
		{
			if (Going < Ease) { Speed = Going / Ease; Gone = 0.5f * Going * Speed; }
			else if (Going < Cruise) { Speed = 1.f; Gone = Going - 0.5f * Ease; }
			else if (Going < Cruise + Ease) { Speed = (Cruise + Ease - Going) / Ease; Gone = Cruise - 0.5f * (Cruise + Ease - Going) * Speed; }
			else { Gone = Cruise; }
			Gone = FMath::Min(Dist, Gone * L.WalkSpeed);
		}
		Speed *= 1.f - Still;
		const float YawOut = Exit.Rotator().Yaw, YawWay = Way.Rotation().Yaw, YawIn = (Ring - L.Spot).Rotation().Yaw;
		float Yaw = YawOut + FRotator::NormalizeAxis(YawWay - YawOut) * FMath::SmoothStep(-0.2f, 1.2f, Going);
		Yaw += FRotator::NormalizeAxis(YawIn - Yaw) * FMath::SmoothStep(Cruise - 0.2f, Cruise + 1.4f, Going);
		Fig->SetWorldLocationAndRotation(From + Way.GetSafeNormal2D() * Gone, FRotator(0, Yaw, 0));

		FWRMoveState St;
		St.Move = RealMoves[L.Move];
		St.MoveTime = Time;
		St.bMirror = L.bMirror;
		St.MoveWeight = 1.f - FMath::SmoothStep(Move.Length - 0.8f, Move.Length + 0.2f, Time);
		St.WalkTime = Gone / L.ClipSpeed;
		St.WalkWeight = FMath::SmoothStep(0.f, 0.8f, Speed);
		St.Clock = T + (GetTypeHash(L.Who) % 50);
		St.IdleTime = St.Clock * 0.9f;
		St.Unsteady = 1.f - 0.6f * FMath::SmoothStep(Cruise, Cruise + 4.f, Going);
		HoldOf(L.Who, FMath::SmoothStep(Cruise + 0.5f, Cruise + 3.f, Going) * (L.Who == TEXT("toby") ? FMath::SmoothStep(83.5f, 86.f, T) : 1.f), St);
		if (L.Who == TEXT("mara") && Film < WkOut)
		{
			// already crouched leaning in as the fade-in from black opens (avoids rising straight up like a puppet)
			Fig->SetWorldLocationAndRotation(Exit.TransformPosition(FVector(-262, 22, 0)), FRotator(0, YawOut + 180.f, 0));
			if (const TSharedPtr<FWRMove, ESPMode::ThreadSafe> With = RealMove(TEXT("mara_talk"))) { St.Move = With; St.MoveTime = FMath::Max(0.f, Film - WkBack + 1.85f); St.bMirror = false; }
		}
		else
		{
			// the bus moves: everybody flinches and looks round, nobody at the same moment; then two of them see the lights
			const float Late = WkLurch + 0.1f + 0.07f * (GetTypeHash(L.Who) % 5), Flinch = FMath::SmoothStep(Late, Late + 0.22f, T);
			const auto Toward = [&](const FVector& P) { return FMath::FindDeltaAngleDegrees(Yaw, (float)(P - Fig->GetComponentLocation()).Rotation().Yaw); };
			// who looks where, and from when to when. Otherwise whoever is up looks at the one who speaks
			struct FGlance { const TCHAR* Who; float T0, T1; const TCHAR* At; };
			static const FGlance Glances[] = {
				{ TEXT("dale"), 55.2f, 58.f, TEXT("bus") }, { TEXT("toby"), 61.8f, 65.4f, TEXT("vivian") },
				{ TEXT("mara"), 70.8f, 71.7f, TEXT("dale") }, { TEXT("mara"), 71.7f, 72.7f, TEXT("vivian") }, { TEXT("mara"), 72.7f, 74.3f, TEXT("toby") }, { TEXT("mara"), 77.f, 78.2f, TEXT("bus") }, { TEXT("dale"), 61.6f, 65.6f, TEXT("bus") },
				{ TEXT("toby"), 77.6f, 82.4f, TEXT("irene") }, { TEXT("irene"), 82.2f, 84.6f, TEXT("vivian") }, { TEXT("irene"), 84.9f, 88.2f, TEXT("dale") }, { TEXT("dale"), 82.6f, 87.8f, TEXT("irene") },
				{ TEXT("mara"), 87.6f, 91.f, TEXT("bus") }, { TEXT("irene"), 92.4f, 95.6f, TEXT("bus") }, { TEXT("dale"), 92.8f, 95.8f, TEXT("bus") }, { TEXT("irene"), 96.3f, 99.4f, TEXT("toby") }, { TEXT("toby"), 97.4f, 101.4f, TEXT("irene") },
				{ TEXT("vivian"), WkLurch + 1.9f, 999.f, TEXT("lights") }, { TEXT("dale"), WkLurch + 3.6f, 999.f, TEXT("lights") }, { TEXT("irene"), WkLurch + 4.5f, 999.f, TEXT("lights") }, { TEXT("mara"), WkLurch + 4.0f, 999.f, TEXT("lights") }, { TEXT("toby"), WkLurch + 5.1f, 999.f, TEXT("lights") } };
			const auto HeadOf = [this](const FString& Of) { const USkeletalMeshComponent* B = RealBase.FindRef(Of); return B ? B->GetBoneLocation(TEXT("head")) : FVector::ZeroVector; };
			float Want = 0.f; bool bTold = false;
			for (const FGlance& G : Glances)
			{
				if (L.Who != G.Who || T < G.T0 || T >= G.T1) { continue; }
				const FString To = G.At; bTold = true;
				Want = Toward(To == TEXT("bus") ? Exit.TransformPosition(FVector(-60, 30, 0)) : To == TEXT("lights") ? WkLights() : HeadOf(To));
			}
			if (!bTold && Going > 0.5f && !TalkWho.IsEmpty() && TalkWho != L.Who && RealBase.Contains(TalkWho) && T < WkLurch) { Want = 0.8f * Toward(HeadOf(TalkWho)); }
			// a neck does not go round for ever, or the chin sinks into the collar: whoever stands turns the body for the rest
			const float Neck = 52.f, Turn = (L.Who != TEXT("toby") || T > 84.f) && (Going > Cruise || Still > 0.5f) ? FMath::Clamp(Want - FMath::Clamp(Want, -Neck, Neck), -110.f, 110.f) : 0.f;
			// nobody turns at the same speed as the next
			L.BodyNow = FMath::FInterpTo(L.BodyNow, Turn, Gap, 1.7f + 0.3f * (GetTypeHash(L.Who) % 4));
			if (FMath::Abs(L.BodyNow) > 0.1f) { Fig->SetWorldRotation(FRotator(0, Yaw + L.BodyNow, 0)); }
			L.LookNow = FMath::FInterpTo(L.LookNow, FMath::Clamp(Want - L.BodyNow, -Neck, Neck), Gap, 2.8f + 0.35f * (GetTypeHash(L.Who) % 5));
			St.LookYaw = L.LookNow + (FMath::Clamp(Toward(Exit.TransformPosition(FVector(-60, 30, 0))) - L.BodyNow, -70.f, 70.f) - L.LookNow) * 0.8f * Flinch * (1.f - FMath::SmoothStep(WkLurch + 1.3f, WkLurch + 2.f, T));
			// their ways of standing look at the ground: when they answer somebody, they lift their faces
			const auto During = [T](float A, float B) { return FMath::SmoothStep(A, A + 0.8f, T) * (1.f - FMath::SmoothStep(B, B + 0.8f, T)); };
			const float Up = L.Who == TEXT("dale") ? FMath::Max(During(83.6f, 90.8f), During(WkLurch + 3.6f, 999.f)) : L.Who == TEXT("mara") ? During(86.4f, 91.f) : L.Who == TEXT("toby") ? FMath::Max(1.1f * During(98.2f, WkLurch), During(WkLurch + 5.f, 999.f)) : 0.f;
			St.Nod = 6.f * TalkLoud(L.Who) - 16.f * Up;
			if (L.Who == TEXT("toby") || L.Who == TEXT("irene"))
			{
				// "here, take my hand": each reaches for the middle between them
				const bool bHe = L.Who == TEXT("toby");
				St.ReachWeight = FMath::SmoothStep(bHe ? 78.6f : 80.3f, bHe ? 79.5f : 81.2f, T) * (1.f - FMath::SmoothStep(82.3f, 83.4f, T));
				const USkeletalMeshComponent* Other = RealBase.FindRef(bHe ? TEXT("irene") : TEXT("toby"));
				if (St.ReachWeight > 0.f && Other)
				{
					const FVector Mine = Base->GetBoneLocation(TEXT("upperarm_r")), Theirs = Other->GetBoneLocation(TEXT("upperarm_r"));
					const FVector Mid = (Mine + Theirs) * 0.5f - FVector(0, 0, 14);
					St.Reach = Base->GetComponentTransform().InverseTransformPosition(Mine + (Mid - Mine).GetClampedToMaxSize(bHe ? 54.f : 60.f));
					St.Unsteady *= 0.4f;
				}
			}
			St.Startle = Flinch * (1.f - 0.6f * FMath::SmoothStep(Late + 0.5f, Late + 1.3f, T));
		}
		if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Set(St); }
		if (bJump || bNew) { Base->TickAnimation(0.f, false); Base->RefreshBoneTransforms(); }
	}
	if (RealBus)
	{
		// it settles: a drop, a roll, a shudder
		if (!bBusHome) { BusHome = RealBus->GetComponentTransform(); bBusHome = true; }
		const float U = Now - WkLurch;
		if (U > 0.f)
		{
			const float Roll = 4.f * (1.f - FMath::Exp(-7.f * U)) + 1.3f * FMath::Exp(-4.f * U) * FMath::Sin(23.f * U);
			RealBus->SetWorldTransform(FTransform(FRotator(0, 0, Roll)) * BusHome * FTransform(FVector(0, 0, -9.f * (1.f - FMath::Exp(-9.f * U)))));
		}
	}
	for (int32 i = 0; i < FarLights.Num(); ++i)
	{
		// a car, a long way off, coming this way
		UStaticMeshComponent* C = FarLights[i];
		if (!C || !Camera) { continue; }
		const float U = Now - WkLurch - 0.9f, Out = FMath::SmoothStep(0.f, 2.6f, U);
		C->SetVisibility(U > 0.f);
		if (U <= 0.f) { continue; }
		// it comes on, straight at whoever looks: it stays in the gap between two people
		const FVector Seen = Stages[TEXT("bus_wreck")].Origin + FVector(-40, 45, 120);
		C->SetWorldLocation(FMath::Lerp(WkLights(), Seen, 0.05f * U) + FVector(0, (i % 2 ? 62.f : -62.f) - 520.f * (1.f - Out), 6.f * FMath::Sin(U * 5.f)));
		const float Size = (i < 2 ? 0.7f : 2.4f) * Out * (1.f + 0.05f * U); // it comes out from behind the trunks, and only ever grows
		C->SetWorldScale3D(FVector(FMath::Max(0.01f, Size)));
		const FVector To = Camera->GetActorLocation() - C->GetComponentLocation();
		C->SetWorldRotation(FRotationMatrix::MakeFromZX(To, FVector::CrossProduct(FVector(0, 0, 1), To).GetSafeNormal()).Rotator());
	}
	static const bool bCheck = FParse::Param(FCommandLine::Get(), TEXT("WRPopCheck"));
	if (bCheck) { CheckPops(Film); }
}

FVector AWRDirector::WkLights() const { return Stages[TEXT("bus_wreck")].Origin + FVector(4300, -880, 120); }

void AWRDirector::AimRealKey()
{
	if (RealKey)
	{
		const float Film = Seq.IsValid() && RealLeavers.Num() ? SeqTime : 0.f, T = Film > 0.f ? WkStory(Film) : 0.f;
		const FTransform Exit = RealExit();
		// on the side away from the bus
		const FTransform Eye = Camera->GetActorTransform();
		const float Side = FVector::DotProduct(Exit.GetLocation() - Eye.GetLocation(), Eye.GetUnitAxis(EAxis::Y)) > 0.f ? -1.f : 1.f;
		RealKey->SetWorldLocation(Eye.TransformPosition(FVector(60.f, 170.f * Side, 60.f)));
		RealKey->SetIntensity(Film >= WkOut && (T < 90.7f || T >= 93.3f) ? (T >= 55.5f && T < 58.f ? 0.5f : T >= 61.9f && T < 65.3f ? 0.7f : T >= 99.f && T < 100.7f ? 3.f : T > 65.f && T < 90.7f ? 2.8f : 1.5f) : 0.f);
		if (RealGlow)
		{
			if (!Seq.IsValid() && (Game->GetPhase() != TEXT("opening") || CurStage != TEXT("bus_wreck"))) { bCarComes = false; }
			RealGlow->SetIntensity(!bCarComes ? 0.f : 420.f * (Seq.IsValid() ? FMath::SmoothStep(WkLurch + 0.8f, WkLurch + 5.f, WkStory(SeqTime)) : 1.f));
		}
		// the lamps are close to the first face you see, and to the man who stops right in the way out
		if (RealDoor) { RealDoor->SetIntensity(T >= 55.5f && T < 58.f ? 38.f : Film > 0.f && Film < WkOut ? 14.f : T >= 79.f && T < 80.85f ? 24.f : 105.f); }
		// thick air glows round the lamp: from close by it would lie over the faces like milk
		if (RealDoor) { RealDoor->SetVolumetricScatteringIntensity(DoorHaze * (T >= 90.7f && T < 93.3f ? 0.04f : T >= 65.3f && T < 90.7f ? 0.2f : T > 0.f ? 0.5f : 1.f)); }
		for (int32 i = 0; i < RealInside.Num(); ++i) { if (RealInside[i]) { RealInside[i]->SetIntensity((i ? 3.f : 4.f) * (Film > 0.f && Film < WkOut ? 0.3f : 1.f)); } }
	}
}

/** -WRPopCheck: says so in the log when somebody appears, vanishes or jumps while the camera looks at them, or walks into somebody. */
void AWRDirector::CheckPops(float T)
{
	struct FSeen { bool bShown = false; TArray<FVector> At; };
	static TMap<FString, FSeen> Last;
	static FTransform LastCam;
	static float LastT = 0.f, Biggest = 0.f;
	static int32 Frames = 0, Faults = 0;
	static TSet<FString> Watched; // who was really in the picture since the last report: no faults with nobody watched means nothing
	static const FName Bones[] = { TEXT("pelvis"), TEXT("head"), TEXT("hand_l"), TEXT("hand_r"), TEXT("foot_l"), TEXT("foot_r") };
	const FTransform Cam = Camera->GetActorTransform();
	const float Dt = T - LastT;
	bool bCut = FVector::Dist(Cam.GetLocation(), LastCam.GetLocation()) > 60.f || Cam.GetRotation().AngularDistance(LastCam.GetRotation()) > 0.15f;
	if (Seq.IsValid())
	{
		// the camera moves after this, so its own jump is seen one picture late: the list of cuts knows better, and the picture after a cut is checked against it
		bCut = false;
		for (int32 i = 1; i < Seq->Cams.Num(); ++i) { const FWRSeqCam& A = Seq->Cams[i - 1]; const FWRSeqCam& B = Seq->Cams[i]; bCut = bCut || (B.T > LastT && B.T <= T && (FVector::Dist(A.P1, B.P0) > 5.f || FVector::Dist(A.L1, B.L0) > 5.f)); }
	}
	const float HalfFov = FMath::DegreesToRadians(Camera->GetCameraComponent()->FieldOfView * 0.5f) + 0.1f;
	const bool bBlack = SeqFade > 0.98f;
	TMap<FString, FVector> Hips;
	struct FOne { FString Key; const USkeletalMeshComponent* Body; const USceneComponent* Fig; const USceneComponent* Ride; };
	TArray<FOne> All;
	for (const TPair<FString, TObjectPtr<USkeletalMeshComponent>>& P : RealBase) { if (const USceneComponent* Fig = Figures.FindRef(P.Key); Fig && P.Value) { All.Add({ P.Key, P.Value, Fig, nullptr }); } }
	for (const TPair<FString, TWeakObjectPtr<USkeletalMeshComponent>>& P : SeatedReal) { if (const USkeletalMeshComponent* C = P.Value.Get(); C && C->GetAttachParent()) { All.Add({ P.Key, C, C->GetAttachParent(), C->GetAttachParent()->GetAttachParent() }); } }
	for (const FOne& P : All)
	{
		FSeen Now; Now.bShown = P.Fig->IsVisible() && P.Body->IsVisible();
		// whoever rides is measured inside the bus, which itself moves at the speed of the road
		const FTransform Ride = P.Ride ? P.Ride->GetComponentTransform() : FTransform::Identity;
		for (const FName B : Bones) { Now.At.Add(Ride.InverseTransformPosition(P.Body->GetBoneLocation(B))); }
		if (const FSeen* Old = Last.Find(P.Key))
		{
			const FVector To = Ride.TransformPosition(Now.At[0]) - Cam.GetLocation();
			const bool bInView = !bBlack && To.Size() < 3000.f && FMath::Acos(FVector::DotProduct(To.GetSafeNormal(), Cam.GetRotation().GetForwardVector())) < HalfFov;
			if (bInView && !bCut && Old->bShown != Now.bShown) { ++Faults; UE_LOG(LogWhiteout, Display, TEXT("PopCheck FAIL %.2f s: %s %s"), T, *P.Key, Now.bShown ? TEXT("appears") : TEXT("vanishes")); }
			if (bInView && !bCut && Now.bShown && Old->bShown && Dt > 0.f && Dt < 0.06f)
			{
				Watched.Add(P.Key);
				for (int32 i = 0; i < Now.At.Num(); ++i)
				{
					const float Step = FVector::Dist(Now.At[i], Old->At[i]);
					Biggest = FMath::Max(Biggest, Step);
					if (Step > 25.f) { ++Faults; UE_LOG(LogWhiteout, Display, TEXT("PopCheck FAIL %.2f s: %s moves the %s %.0f cm in one frame"), T, *P.Key, *Bones[i].ToString(), Step); }
				}
			}
		}
		if (Now.bShown && !P.Ride) { Hips.Add(P.Key, Now.At[0]); } // people thrown about in the bus do fall on each other
		Last.Add(P.Key, Now);
	}
	static TSet<FString> Told;
	for (const TPair<FString, FVector>& A : Hips) { for (const TPair<FString, FVector>& B : Hips) { if (A.Key < B.Key && !bBlack && FVector::Dist(A.Value, B.Value) < 38.f && !Told.Contains(A.Key + B.Key + FString::FromInt(FMath::FloorToInt32(T)))) { Told.Add(A.Key + B.Key + FString::FromInt(FMath::FloorToInt32(T))); UE_LOG(LogWhiteout, Display, TEXT("PopCheck close %.1f s: %s and %s, %.0f cm"), T, *A.Key, *B.Key, FVector::Dist(A.Value, B.Value)); } } }
	++Frames;
	if (FMath::FloorToInt32(T * 2.f) != FMath::FloorToInt32(LastT * 2.f))
	{
		// where everybody is, seen from the hole, to place the cameras by
		FString Line; const FTransform Exit = RealExit();
		for (const TPair<FString, FSeen>& P : Last) { if (P.Value.bShown && !P.Key.StartsWith(TEXT("seat "))) { const FVector A = Exit.InverseTransformPosition(P.Value.At[0]), H = Exit.InverseTransformPosition(P.Value.At[1]); Line += FString::Printf(TEXT(" %s %.0f %.0f %.0f %.0f %.0f %.0f"), *P.Key, A.X, A.Y, A.Z, H.X, H.Y, H.Z); } }
		UE_LOG(LogWhiteout, Display, TEXT("PopWhere %.1f%s"), T, *Line);
	}
	if (FMath::FloorToInt32(T / 2.f) != FMath::FloorToInt32(LastT / 2.f)) { UE_LOG(LogWhiteout, Display, TEXT("PopCheck %.0f s: %d frames, %d faults, biggest step %.1f cm, %d people watched"), T, Frames, Faults, Biggest, Watched.Num()); Watched.Reset(); }
	LastCam = Cam; LastT = T;
}

void AWRDirector::EndLeavers()
{
	if (bBusHome && RealBus) { RealBus->SetWorldTransform(BusHome); }
	bBusHome = false;
	FarLights.Reset();
	for (const FRealLeaver& L : RealLeavers)
	{
		if (USkeletalMeshComponent* Base = RealBase.FindRef(L.Who))
		{
			TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
			for (USceneComponent* C : Parts) { if (UPrimitiveComponent* P = Cast<UPrimitiveComponent>(C)) { P->SetBoundsScale(WRPersonBounds); } }
			PoseReal(Base, L.Who, false, false, (float)(GetTypeHash(L.Who) % 97) * 0.31f);
			RealSitting.Remove(L.Who);
		}
	}
	RealLeavers.Reset(); // the next PlacePeople puts everybody where the rules say they are
}

void AWRDirector::ScrollReal(float Dt)
{
	const float Span = WkTiles * WkTile, Back = -Span * 0.42f - WkTile;
	for (USceneComponent* G : RealScrollers)
	{
		if (!G) { continue; }
		FVector P = G->GetRelativeLocation();
		P.X -= WkSpeed * Dt;
		if (P.X < Back) { P.X += Span; }
		G->SetRelativeLocation(P);
	}
}
