// Just enough of Unreal and of AWRDirector to run WRStopSets.cpp without either: tools/stopsets/check.sh
#pragma once
#include "CoreMinimal.h"
#include "WRJson.h"
#include <set>
#include <iostream>
struct FVector { double X = 0, Y = 0, Z = 0; static const FVector ZeroVector; FVector() {} FVector(double A, double B, double C) : X(A), Y(B), Z(C) {}
	FVector operator+(const FVector& O) const { return { X + O.X, Y + O.Y, Z + O.Z }; } FVector operator*(double S) const { return { X * S, Y * S, Z * S }; } double Size() const { return sqrt(X * X + Y * Y + Z * Z); } };
inline const FVector FVector::ZeroVector;
struct USceneComponent { FVector At; FVector GetRelativeLocation() const { return At; } void SetRelativeLocation(const FVector& V) { At = V; } };
template <class T> struct TWeakObjectPtr { T* P = nullptr; TWeakObjectPtr() {} TWeakObjectPtr(T* Q) : P(Q) {} T* Get() const { return P; } };
template <class T> using TObjectPtr = T*;
struct FPlatformTime { static double Seconds() { return 0; } };
extern std::set<std::wstring> GHave; extern bool GHaveAll;
struct FPackageName { static bool DoesPackageExist(const FString& P) { return GHaveAll || GHave.count(P.s); } };
struct FWRStageDef { FVector Origin; };
struct FWRScreen { FString Title; };
struct UWRGame { FWRScreen Screen; TArray<FString> Seen; FWRJ Ev; const TArray<FString>& GetSeenEvents() const { return Seen; } const FWRScreen& GetScreen() const { return Screen; } const FWRJ& FindEvent(const FString&) const { return Ev; }
	static FString DefaultDataDir() { return GData; } inline static FString GData; };
struct AWRDirector
{
	UWRGame* Game = nullptr; bool bRealWreck = true, bLeading = false; FString CurStage; FWRJ ScenesData, WreckArt, Slots;
	TMap<FString, USceneComponent*> RealSets; TMap<FString, FWRStageDef> Stages; TMap<FString, FWRJ> Built; std::list<USceneComponent> Parts;
	bool IsLeading() const { return bLeading; } void ReadyRealWreck() {} void ApplyTuning() {} float Tune(const TCHAR*, float D) const { return D; }
	const FWRJ* ArtAsset(const FString& Slot) { return Slots[Slot].IsNull() ? nullptr : &Slots[Slot]; }
	void BuildRealScene(const FString& Stage, const FWRJ& J) { RealSets.Add(Stage, nullptr); Built.Add(Stage, J); }
	USceneComponent* ScenePart(const FString& Stage, const FString& Id) { for (const FWRJ& P : Built[Stage][TEXT("set")][TEXT("props")].Arr) { if (P[TEXT("id")].S() == Id) { Parts.push_back({ FVector(P[TEXT("at")][0].N(), P[TEXT("at")][1].N(), P[TEXT("at")][2].N()) }); return &Parts.back(); } } return nullptr; }
#include "members.inl"
};
