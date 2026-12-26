// Art slots: data/art.json names a real asset for each stand-in (a MetaHuman for Walt, a Megascans pine for the
// trees ...). A slot that is empty, or whose asset is not on this machine, keeps its basic-shape stand-in, so the
// game always runs. Art is local only: it is not in the repository.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRPoseAnim.h"
#include "Animation/SkeletalMeshActor.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

void AWRDirector::LoadArt()
{
	bArtLoaded = true;
	FWRJ Json;
	const FString Path = FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("art.json"));
	if (!FWRJ::Load(Path, Json)) { UE_LOG(LogWhiteout, Display, TEXT("Art: no art.json, every slot uses its stand-in.")); return; }
	for (const TCHAR* Group : { TEXT("characters"), TEXT("environment") })
	{
		const FWRJ& G = Json[Group];
		for (int32 i = 0; i < G.Keys.Num(); ++i) { ArtPaths.Add(G.Keys[i], G.Vals[i].S().TrimStartAndEnd()); }
	}
	// our own small things (data/props.json, made by tools/props) fill the slots that art.json leaves empty
	FWRJ Own;
	if (!FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("props.json")), Own)) { return; }
	const FWRJ& Slots = Own[TEXT("slots")];
	for (int32 i = 0; i < Slots.Keys.Num(); ++i)
	{
		const FString* Was = ArtPaths.Find(Slots.Keys[i]);
		if (!Was || Was->IsEmpty()) { ArtPaths.Add(Slots.Keys[i], Slots.Vals[i].S()); OwnSlots.Add(Slots.Keys[i]); }
	}
}

bool AWRDirector::IsOwnProp(const FString& Slot)
{
	return Cast<UStaticMesh>(ArtAsset(Slot)) != nullptr && OwnSlots.Contains(Slot);
}

UObject* AWRDirector::ArtAsset(const FString& Slot)
{
	if (!bArtLoaded) { LoadArt(); }
	if (TObjectPtr<UObject>* Cached = ArtCache.Find(Slot)) { return Cached->Get(); }
	UObject* Asset = nullptr;
	const FString* Path = ArtPaths.Find(Slot);
	if (Path && !Path->IsEmpty())
	{
		// "/Game/Folder/Name" or "/Game/Folder/Name.Name"; a Blueprint is loaded as the class it makes
		const FString Package = FPackageName::ObjectPathToPackageName(*Path);
		const FString Name = FPackageName::GetShortName(Package);
		if (FPackageName::DoesPackageExist(Package))
		{
			Asset = LoadClass<AActor>(nullptr, *(Package + TEXT(".") + Name + TEXT("_C")), nullptr, LOAD_NoWarn | LOAD_Quiet);
			if (!Asset) { Asset = LoadObject<UObject>(nullptr, *(Package + TEXT(".") + Name), nullptr, LOAD_NoWarn | LOAD_Quiet); }
		}
		if (Asset) { ++ArtUsed; UE_LOG(LogWhiteout, Display, TEXT("Art: slot '%s' uses %s (%s)."), *Slot, **Path, *Asset->GetClass()->GetName()); }
		else { ArtMissing.Add(Slot); UE_LOG(LogWhiteout, Warning, TEXT("Art: slot '%s' points at %s, which is not on this machine. Using the stand-in."), *Slot, **Path); }
	}
	ArtCache.Add(Slot, Asset);
	return Asset;
}

void AWRDirector::ReportArt()
{
	if (!bArtLoaded) { LoadArt(); }
	int32 Filled = 0;
	for (const TPair<FString, FString>& P : ArtPaths) { if (!P.Value.IsEmpty()) { ++Filled; } }
	UE_LOG(LogWhiteout, Display, TEXT("Art: %d slots, %d filled in art.json, %d loaded, %d missing. Everything else is a basic-shape stand-in."),
		ArtPaths.Num(), Filled, ArtUsed, ArtMissing.Num());
}

UStaticMeshComponent* AWRDirector::PlaceArtMesh(USceneComponent* Parent, const FString& Slot, const FVector& Loc, const FRotator& Rot, float TargetSize, bool bByHeight)
{
	UStaticMesh* Mesh = Cast<UStaticMesh>(ArtAsset(Slot));
	if (!Mesh) { return nullptr; }
	const FBox Box = Mesh->GetBoundingBox();
	const FVector Size = Box.GetSize();
	const float Have = bByHeight ? Size.Z : FMath::Max(Size.X, Size.Y);
	// our own things are as big as they were made, and stand or hang from their own zero
	const bool bOwn = OwnSlots.Contains(Slot), bKeep = bOwn && ArtPaths[Slot].StartsWith(TEXT("/Game/Props/"));
	const float Scale = (!bOwn && TargetSize > 0.f && Have > 1.f) ? TargetSize / Have : 1.f;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent ? Parent : Root.Get());
	C->SetStaticMesh(Mesh);
	C->bDisallowNanite = true; // these materials were made without it and would turn into plain grey
	// stand on the ground whatever the pivot of the asset is
	C->SetRelativeLocationAndRotation(Loc - FVector(0, 0, bKeep ? 0.0 : Box.Min.Z * Scale), Rot);
	C->SetRelativeScale3D(FVector(Scale));
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->RegisterComponent();
	if (bCaptureParts) { WalkParts.Add(C); }
	if (bCaptureSeq) { SeqParts.Add(C); }
	return C;
}

bool AWRDirector::DressFigure(USceneComponent* Figure, const FString& Slot)
{
	UObject* Asset = ArtAsset(Slot);
	if (!Asset || !Figure) { return false; }
	USceneComponent* Body = nullptr;
	if (UClass* Class = Cast<UClass>(Asset))
	{
		// a MetaHuman (or any character Blueprint): spawn it and hang it on the figure, so everything that moves
		// the stand-in moves the real character
		FActorSpawnParameters Params;
		Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		AActor* Actor = GetWorld()->SpawnActor<AActor>(Class, FTransform::Identity, Params);
		if (!Actor || !Actor->GetRootComponent()) { return false; }
		Actor->SetActorEnableCollision(false);
		Actor->GetRootComponent()->SetMobility(EComponentMobility::Movable);
		Actor->AttachToComponent(Figure, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		Actor->SetActorRelativeRotation(FRotator(0, -90, 0)); // characters are authored facing +Y, the stand-ins face +X
		// no animation ships with the character, so hold it in a relaxed standing pose instead of arms-out
		TArray<USkeletalMeshComponent*> Skels;
		Actor->GetComponents(Skels);
		for (USkeletalMeshComponent* S : Skels)
		{
			if (S->GetName() == TEXT("Body")) { S->SetAnimInstanceClass(UWRPoseAnim::StaticClass()); }
		}
		ArtActors.Add(Actor);
		Body = Actor->GetRootComponent();
	}
	else if (USkeletalMesh* Skel = Cast<USkeletalMesh>(Asset))
	{
		USkeletalMeshComponent* C = NewObject<USkeletalMeshComponent>(this);
		C->SetupAttachment(Figure);
		C->SetSkeletalMesh(Skel);
		C->SetRelativeRotation(FRotator(0, -90, 0));
		C->RegisterComponent();
		Body = C;
	}
	else if (Cast<UStaticMesh>(Asset)) { Body = PlaceArtMesh(Figure, Slot, FVector::ZeroVector, FRotator::ZeroRotator, 178.f, true); }
	if (!Body) { return false; }
	// take the stand-in's shapes away; the group itself stays, it is what the game moves
	TArray<USceneComponent*> Kids = Figure->GetAttachChildren();
	for (USceneComponent* Child : Kids)
	{
		if (Child != Body && Child->GetOwner() == this && Child->IsA<UStaticMeshComponent>() && !Cast<UStaticMeshComponent>(Child)->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Game/")))
		{
			Child->DestroyComponent();
		}
	}
	return true;
}

void AWRDirector::ApplyArtSurface(UStaticMeshComponent* Comp, const FString& Slot, float Tiling)
{
	UMaterialInterface* Mat = Cast<UMaterialInterface>(ArtAsset(Slot));
	if (!Mat || !Comp) { return; }
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Mat, this);
	// scanned surfaces are a couple of metres across; the names of the tiling control differ from pack to pack
	for (const TCHAR* Name : { TEXT("Tiling"), TEXT("UV Tiling"), TEXT("UVTiling"), TEXT("Tiling/Offset"), TEXT("Tile") }) { Mid->SetScalarParameterValue(Name, Tiling); }
	Comp->bDisallowNanite = true; // the scans were made without it: on a Nanite mesh they turn into the default material
	Comp->SetMaterial(0, Mid);
	Comp->MarkRenderStateDirty();
}
