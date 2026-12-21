#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "WRGame.h"
#include "WRDirector.generated.h"

class UStaticMesh;
class UMaterialInterface;
class UMaterialInstanceDynamic;
class UStaticMeshComponent;
class UInstancedStaticMeshComponent;
class UPointLightComponent;
class USpotLightComponent;
class UDirectionalLightComponent;
class UExponentialHeightFogComponent;
class ACameraActor;
class SWRHud;

/** One camera set-up on a stage, relative to the stage origin. The camera pushes slowly from Pos towards Look. */
struct FWRShot
{
	FVector Pos = FVector::ZeroVector;
	FVector Look = FVector::ZeroVector;
	float FOV = 60.f;
};

/** Where things stand on one stage. */
struct FWRStageDef
{
	FVector Origin = FVector::ZeroVector;
	FVector CarPos = FVector::ZeroVector;
	float CarYaw = 0.f;
	/** True: everyone sits in the car. False: they stand at Spots. */
	bool bSeated = false;
	FVector PlayerSpot = FVector::ZeroVector;
	TArray<FVector> Spots;
	TArray<FWRShot> Shots;
};

/**
 * Owns the run, builds the whole world out of basic shapes at runtime (no map or asset authoring),
 * moves the camera from shot to shot and hosts the HUD.
 */
UCLASS()
class WHITEOUTROAD_API AWRDirector : public AActor
{
	GENERATED_BODY()

public:
	AWRDirector();
	virtual void BeginPlay() override;
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	virtual void Tick(float DeltaSeconds) override;

	UWRGame* GetGame() const { return Game; }

	// Inputs from the HUD.
	void Choose(const FString& Id);
	void PickPeople(const TArray<FString>& Ids);
	void GiveRations(const TMap<FString, FString>& Levels);
	void NewRun();

	/** 0 = clear, 1 = black. Read by the HUD every frame. */
	float GetFadeAlpha() const { return FMath::Clamp(FMath::Max(CutFade, DeathFade), 0.f, 1.f); }

private:
	UPROPERTY(Transient) TObjectPtr<UWRGame> Game;
	TSharedPtr<const FWRData> Data;
	TSharedPtr<SWRHud> Hud;

	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cube;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Sphere;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cylinder;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Cone;
	UPROPERTY(Transient) TObjectPtr<UStaticMesh> Plane;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> BasicMat;
	UPROPERTY(Transient) TObjectPtr<UMaterialInterface> EmissiveMat;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<UMaterialInstanceDynamic>> Mids;

	UPROPERTY(Transient) TObjectPtr<USceneComponent> Root;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> StageRoots;
	UPROPERTY(Transient) TObjectPtr<USceneComponent> CarRoot;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> CarParts;
	UPROPERTY(Transient) TMap<FString, TObjectPtr<USceneComponent>> Figures;
	UPROPERTY(Transient) TArray<TObjectPtr<USceneComponent>> Scrollers;
	UPROPERTY(Transient) TArray<TObjectPtr<UPointLightComponent>> FlickerLights;
	UPROPERTY(Transient) TObjectPtr<UPointLightComponent> HazardLight;
	UPROPERTY(Transient) TArray<TObjectPtr<UStaticMeshComponent>> SnowFlakes;
	UPROPERTY(Transient) TObjectPtr<UExponentialHeightFogComponent> Fog;
	UPROPERTY(Transient) TObjectPtr<UDirectionalLightComponent> Moon;
	UPROPERTY(Transient) TObjectPtr<ACameraActor> Camera;

	TMap<FString, FWRStageDef> Stages;
	TArray<float> FlickerBase;
	TArray<FVector> CarSeats;
	FString BuiltCarId;

	struct FFlake { FVector Offset; float Speed; };
	TArray<FFlake> Flakes;
	float SnowAmount = 1.f, SnowTarget = 1.f;
	int32 LastActive = -1;
	bool bInputSet = false;
	bool bEndingLayout = false;
	float FogDensity = 0.02f, FogTarget = 0.02f;

	// camera state
	FString CurStage, CurCine;
	int32 CurShot = 0;
	float ShotTime = 0.f;
	FVector BlendFromPos = FVector::ZeroVector;
	FRotator BlendFromRot = FRotator::ZeroRotator;
	float BlendFromFOV = 60.f;
	float BlendT = 1.f;
	FString PendingStage, PendingCine;
	int32 PendingShot = 0;
	int32 FadeState = 0; // 0 none, 1 fading out, 2 fading in
	float CutFade = 1.f;
	float DeathFade = 0.f;
	bool bDeath = false;
	float Clock = 0.f;

	// automation
	int32 AutoSteps = 0;
	float AutoShotAt = -1.f, AutoQuitAt = -1.f;
	FString AutoShotName;
	bool bAutoStepped = false, bAutoShot = false;
	uint32 AutoPolicy = 0;

	UStaticMeshComponent* AddShape(USceneComponent* Parent, UStaticMesh* Mesh, const FVector& Loc, const FRotator& Rot, const FVector& Scale, const FLinearColor& Color, bool bEmissive = false, bool bShadow = true);
	UStaticMeshComponent* Box(USceneComponent* Parent, const FVector& Center, const FVector& Size, const FLinearColor& Color, const FRotator& Rot = FRotator::ZeroRotator, bool bEmissive = false);
	USceneComponent* AddGroup(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot = FRotator::ZeroRotator);
	UPointLightComponent* AddPointLight(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Color, float Candelas, float Radius, bool bShadow = false);
	USpotLightComponent* AddSpotLight(USceneComponent* Parent, const FVector& Loc, const FRotator& Rot, const FLinearColor& Color, float Candelas, float Radius, float Cone, bool bShadow = false);
	UMaterialInstanceDynamic* GetMid(const FLinearColor& Color, bool bEmissive);
	void AddTree(USceneComponent* Parent, const FVector& Loc, float Scale);
	void AddTrees(USceneComponent* Parent, int32 Count, const FBox2D& Area, const FBox2D& Keep, int32 SeedValue);
	USceneComponent* AddFigure(USceneComponent* Parent, const FVector& Loc, const FLinearColor& Coat, float Scale = 1.f);
	void AddRoad(USceneComponent* Parent, float Length, float Width, const FVector& Center);
	void AddFire(USceneComponent* Parent, const FVector& Loc, float Candelas);

	void BuildWorld();
	void BuildStages();
	void BuildFigures();
	void BuildCar(const FString& CarId);
	void BuildSnow();

	void OnScreenChanged(bool bImmediate);
	void ApplyStage();
	void PlacePeople();
	void UpdateCamera(float Dt);
	void UpdateSnow(float Dt);
	void GetShotView(float Time, FVector& OutPos, FRotator& OutRot, float& OutFOV) const;
};

UCLASS()
class WHITEOUTROAD_API AWRPlayerController : public APlayerController
{
	GENERATED_BODY()
public:
	AWRPlayerController();
	virtual void BeginPlay() override;
};

/** Spawns the director. Everything else happens there. */
UCLASS()
class WHITEOUTROAD_API AWRGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AWRGameMode();
	virtual void StartPlay() override;
};
