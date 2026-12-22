// Acted intros that are described in data/intro_<opening>.json instead of in code: the set, the lights, who is there
// and what they do, the shots, the sounds. The first one is the Checkpoint. The format is explained in docs/intro-format.md.
//
// Shots are as long as what is said in them. The length of every voice file is read before anything is placed, and all
// times in the file are given relative to a shot ("dark+1.6") or to the end of its narration ("window.said+0.2"), so
// new voice files never push the acting out of step.
//
// With the packs on this machine the intro uses the realistic people and vehicles of the wreck; without them (or with
// -WRLowPoly) everything is made of basic shapes. The two are never mixed.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "Animation/AnimSequence.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

namespace
{
	const FLinearColor InSnow(0.80f, 0.84f, 0.92f);
	const int32 InRate = 22050;

	template <class T> T* InLoad(const FString& Path)
	{
		return Path.IsEmpty() ? nullptr : LoadObject<T>(nullptr, *(Path + TEXT(".") + FPackageName::GetShortName(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	float InNum(const FWRJ& J, const TCHAR* Key, float Default) { return J.Has(Key) ? (float)J[Key].N() : Default; }
	FVector InVec(const FWRJ& J) { return FVector(J[0].N(), J[1].N(), J[2].N()); }
	FVector2D InFlat(const FWRJ& J) { return FVector2D(J[0].N(), J[1].N()); }
	FLinearColor InColor(const FWRJ& J, const FLinearColor& Default) { return J.Len() >= 3 ? FLinearColor(J[0].N(), J[1].N(), J[2].N()) : Default; }
	/** [pitch, yaw, roll] */
	FRotator InRot(const FWRJ& J) { return FRotator(J[0].N(), J[1].N(), J[2].N()); }
	float InEase(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }

	void InPut(FWRJ& Obj, const FString& Key, const FWRJ& Value)
	{
		const int32 i = Obj.Keys.IndexOfByKey(Key);
		if (i != INDEX_NONE) { Obj.Vals[i] = Value; return; }
		Obj.Type = FWRJ::EType::Obj;
		Obj.Keys.Add(Key); Obj.Vals.Add(Value);
	}
	/** Gives every cloth colour in a piece of a person's recipe the same new value. */
	void InTint(FWRJ& J, const FWRJ& Color)
	{
		for (int32 i = 0; i < J.Keys.Num(); ++i)
		{
			if (J.Keys[i] == TEXT("A_CrowdColor_main")) { const FWRJ Alpha = J.Vals[i][3]; J.Vals[i] = Color; J.Vals[i].Arr.Add(Alpha); }
			else { InTint(J.Vals[i], Color); }
		}
		for (FWRJ& A : J.Arr) { InTint(A, Color); }
	}
	void InPaths(const FWRJ& J, TSet<FString>& Out)
	{
		if (J.Type == FWRJ::EType::Str && J.S().StartsWith(TEXT("/"))) { Out.Add(J.S()); }
		for (const FWRJ& A : J.Arr) { InPaths(A, Out); }
		for (const FWRJ& V : J.Vals) { InPaths(V, Out); }
	}

	/** How long a voice file plays, from its header alone. 0 if it is not there. */
	float InWavSeconds(const FString& Path)
	{
		TArray<uint8> F;
		if (Path.IsEmpty() || !FFileHelper::LoadFileToArray(F, *Path) || F.Num() < 44) { return 0.f; }
		int32 Format = 0, Channels = 1, Hz = 0, Bits = 16, Block = 0, Samples = 0;
		for (int32 At = 12; At + 8 <= F.Num();)
		{
			const uint32 Size = *(const uint32*)&F[At + 4];
			if (FMemory::Memcmp(&F[At], "fmt ", 4) == 0 && At + 24 <= F.Num())
			{
				Format = *(const uint16*)&F[At + 8]; Channels = *(const uint16*)&F[At + 10]; Hz = *(const int32*)&F[At + 12];
				Block = *(const uint16*)&F[At + 20]; Bits = *(const uint16*)&F[At + 22];
			}
			else if (FMemory::Memcmp(&F[At], "fact", 4) == 0 && At + 12 <= F.Num()) { Samples = *(const int32*)&F[At + 8]; }
			else if (FMemory::Memcmp(&F[At], "data", 4) == 0)
			{
				if (Hz <= 0) { return 0.f; }
				const int64 Len = FMath::Min<int64>(Size, F.Num() - At - 8);
				if (Format == 0x11) { return (float)(Samples > 0 ? Samples : (Block > 4 ? Len / Block * ((Block - 4) * 2 + 1) : 0)) / Hz; }
				return (float)Len / FMath::Max(1, Hz * Channels * Bits / 8);
			}
			if (Size > (uint32)(F.Num() - At)) { return 0.f; } // damaged file: the next step would run past the end, or back round to the start
			At += 8 + Size + (Size & 1);
		}
		return 0.f;
	}
	/** As long as its voice, or as long as it takes to read. */
	float InLineSeconds(const FWRSeqSub& Sub)
	{
		const float Voice = InWavSeconds(Sub.File.IsEmpty() ? WRLines::FindVoiceFile(Sub.Line) : Sub.File);
		return Voice > 0.f ? Voice + 0.3f : 0.7f + Sub.Line.Text.Len() * 0.062f;
	}

	/** Where each shot starts, where its narration ends, where everything in it has been said, and where it ends. */
	struct FInShot { float Start = 0.f, Said = 0.f, Quiet = 0.f, End = 0.f; };
	struct FInClock
	{
		TMap<FString, FInShot> Shots;
		/** A plain number of seconds, or "shot", "shot+1.5", "shot.said-0.4", "shot.quiet", "shot.end". */
		float At(const FWRJ& J, float Default = 0.f) const
		{
			if (J.Type == FWRJ::EType::Num) { return (float)J.N(); }
			if (J.Type != FWRJ::EType::Str) { return Default; }
			const FString& S = J.S();
			int32 CutAt = S.Len();
			for (int32 i = 1; i < S.Len(); ++i) { if (S[i] == TEXT('+') || S[i] == TEXT('-')) { CutAt = i; break; } }
			FString Name = S.Left(CutAt), Mark;
			const float Off = CutAt < S.Len() ? FCString::Atof(*S.Mid(CutAt)) : 0.f;
			int32 Dot = INDEX_NONE;
			if (Name.FindChar(TEXT('.'), Dot)) { Mark = Name.Mid(Dot + 1); Name = Name.Left(Dot); }
			const FInShot* Shot = Shots.Find(Name);
			if (!Shot) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: there is no shot '%s' (in '%s')."), *Name, *S); return Default; }
			return (Mark == TEXT("said") ? Shot->Said : Mark == TEXT("quiet") ? Shot->Quiet : Mark == TEXT("end") ? Shot->End : Shot->Start) + Off;
		}
	};

	typedef TSharedPtr<FWRMove, ESPMode::ThreadSafe> FInMove;

	/** One thing somebody does. Exactly one of the kinds. */
	struct FInKey
	{
		enum EKind { Place, Go, Face, Act, Stop } Kind = Place;
		float T = 0.f;
		TArray<FVector2D> Path; // Go: the points after the place where they are. Place: one point
		float Speed = 110.f;    // Go, centimetres a second
		float Yaw = 0.f, Over = 1.f;
		FInMove Move;
		float Rate = 1.f, In = 0.35f;
		float Ready = 1.e6f;    // Act: from this time on they wait in its first pose, such as sitting in a car
		bool bMirror = false, bHold = false, bLoop = false;
	};
	struct FInActor
	{
		TWeakObjectPtr<USceneComponent> Fig;
		TWeakObjectPtr<USkeletalMeshComponent> Base;
		TArray<FInKey> Keys;
		FVector2D At = FVector2D::ZeroVector;
		float Z = 0.f, Yaw = 0.f, ClipSpeed = 130.f, Phase = 0.f, Unsteady = 0.f, From = 0.f, Until = 1.e6f;
		bool bRides = false; // stands or sits in a vehicle: placed once, only its body moves
		int32 Shown = -1;
	};
	struct FInRide { TWeakObjectPtr<USceneComponent> Car; FVector A, B; FRotator Rot; float T0 = 0.f, T1 = 1.f; };
	/** Something loose that moves in the wind: cloth, a hanging lamp. Turns round the point it hangs from. */
	struct FInSway { TWeakObjectPtr<USceneComponent> Part; FRotator Rest, By; };
	struct FInScene { FVector O; TArray<FInActor> Actors; TArray<FInRide> Rides; TArray<FInSway> Sways; };

	/** Everything about a person at time T, worked out from the start, so that skipping and jumping need nothing special. */
	void InActorAt(const FInActor& A, float T, FVector2D& Pos, float& Yaw, FWRMoveState& St)
	{
		Pos = A.At; Yaw = A.Yaw;
		float Gone = 0.f, Pace = 0.f;
		const FInKey* Act = nullptr;
		float ActEnd = 0.f;
		for (int32 k = 0; k < A.Keys.Num(); ++k)
		{
			const FInKey& K = A.Keys[k];
			const float G = T - K.T;
			if (G < 0.f)
			{
				if (K.Kind == FInKey::Act && T >= K.Ready) { Act = &K; ActEnd = 1.e6f; }
				break;
			}
			if (K.Kind == FInKey::Place) { Pos = K.Path[0]; Yaw = K.Yaw; Pace = 0.f; Act = nullptr; }
			else if (K.Kind == FInKey::Face) { Yaw += FRotator::NormalizeAxis(K.Yaw - Yaw) * InEase(G / FMath::Max(0.05f, K.Over)); }
			else if (K.Kind == FInKey::Act) { Act = &K; ActEnd = (K.bHold || K.bLoop) ? 1.e6f : K.T + K.Move->Length / K.Rate; }
			else if (K.Kind == FInKey::Stop) { ActEnd = FMath::Min(ActEnd, K.T + 0.6f); }
			else
			{
				float Len = 0.f; FVector2D From = Pos;
				for (const FVector2D& P : K.Path) { Len += (float)FVector2D::Distance(From, P); From = P; }
				// speeds up and slows down over half a second each
				const float Ease = 0.5f, Cruise = Len / K.Speed;
				float Done;
				if (G < Ease) { Pace = G / Ease; Done = 0.5f * G * Pace; }
				else if (G < Cruise) { Pace = 1.f; Done = G - 0.5f * Ease; }
				else if (G < Cruise + Ease) { Pace = (Cruise + Ease - G) / Ease; Done = Cruise - 0.5f * (Cruise + Ease - G) * Pace; }
				else { Pace = 0.f; Done = Cruise; }
				float Left = FMath::Clamp(Done * K.Speed, 0.f, Len);
				Gone += Left;
				const float Before = Yaw;
				From = Pos;
				for (int32 i = 0; i < K.Path.Num(); ++i)
				{
					const FVector2D Way = K.Path[i] - From;
					const float L = FMath::Max(0.01f, (float)Way.Size()), Used = FMath::Min(Left, L);
					const float Along = FMath::RadiansToDegrees(FMath::Atan2((float)Way.Y, (float)Way.X));
					// into the new direction over the first 60 cm of each leg
					if (Used > 0.f || i == 0) { Yaw += FRotator::NormalizeAxis(Along - Yaw) * InEase(Used / 60.f); }
					Pos = From + Way * (Used / L);
					Left -= Used; From = K.Path[i];
					if (Left <= 0.f) { break; }
				}
				if (Len < 1.f) { Yaw = Before; }
			}
		}
		St.WalkTime = Gone / A.ClipSpeed;
		St.WalkWeight = FMath::SmoothStep(0.f, 0.8f, Pace);
		St.Clock = T + A.Phase;
		St.IdleTime = St.Clock * (0.88f + 0.02f * FMath::Fmod(A.Phase, 5.f));
		St.Unsteady = A.Unsteady;
		if (Act)
		{
			// waiting is not quite still: they shift a little around the first pose
			const bool bWaiting = T < Act->T;
			const float M = bWaiting ? 0.05f * (1.f - FMath::Cos((Act->T - T) * 1.7f)) : (T - Act->T) * Act->Rate;
			St.Move = Act->Move;
			St.MoveTime = Act->bLoop ? FMath::Fmod(M, Act->Move->Length) : M;
			St.bMirror = Act->bMirror;
			St.MoveWeight = (Act->In > 0.f && !bWaiting && Act->Ready > Act->T ? InEase((T - Act->T) / Act->In) : 1.f) * (1.f - InEase((T - ActEnd + 0.6f) / 0.6f));
		}
	}

	// ---------- the few sounds the game does not have yet, made when an intro is first built

	struct FInNoise { uint32 S; float operator()() { S = S * 1664525u + 1013904223u; return ((S >> 8) & 0xFFFF) / 32768.f - 1.f; } };
	void InSounds(UWRAudio* Audio)
	{
		if (!Audio || Audio->HasSound(TEXT("in_breaker"))) { return; }
		const auto MakeBuf = [](float Seconds, TFunctionRef<float(float)> Fn) { TArray<float> B; B.SetNumUninitialized(FMath::RoundToInt32(Seconds * InRate)); for (int32 i = 0; i < B.Num(); ++i) { B[i] = Fn((float)i / InRate); } return B; };
		const auto Low = [](float& Y, float X, float Hz) { Y += (1.f - FMath::Exp(-2.f * PI * Hz / InRate)) * (X - Y); return Y; };
		const auto Sin = [](float Hz, float T) { return FMath::Sin(2.f * PI * Hz * T); };
		{
			// a big switch thrown a long way off: a clack, then the thud
			FInNoise N{ 71 }; float Y = 0.f;
			TArray<float> B = MakeBuf(1.1f, [&](float T) { return Low(Y, N(), 900.f) * 2.f * FMath::Exp(-T * 45.f) + 0.9f * Sin(58.f - 14.f * T, T) * FMath::Exp(-T * 6.f) * FMath::Min(1.f, T / 0.004f); });
			Audio->Add(TEXT("in_breaker"), B, 0.8f);
		}
		{
			// a glove on a car roof, heard from inside
			FInNoise N{ 72 }; float Y = 0.f;
			TArray<float> B = MakeBuf(0.35f, [&](float T) { return Low(Y, N(), 500.f) * 1.5f * FMath::Exp(-T * 60.f) + (Sin(112.f, T) + 0.5f * Sin(173.f, T)) * FMath::Exp(-T * 22.f) * FMath::Min(1.f, T / 0.002f); });
			Audio->Add(TEXT("in_tap"), B, 0.75f);
		}
		{
			// heavy diesels, several, out of step. Whole numbers of turns in 8 seconds, so it loops
			FInNoise N{ 73 }; float Y = 0.f;
			TArray<float> B = MakeBuf(8.f, [&](float T)
			{
				float V = 0.f;
				for (int32 h = 1; h <= 5; ++h) { V += (Sin(24.f * h, T) + 0.8f * Sin(27.25f * h, T + 0.3f) + 0.6f * Sin(21.5f * h, T + 0.7f)) / h; }
				return V * (0.8f + 0.2f * Sin(12.f, T)) + Low(Y, N(), 160.f) * 3.f * (0.8f + 0.2f * Sin(0.25f, T));
			});
			// the noise does not close by itself: the last half second leans into the first sample
			for (int32 i = 0; i < InRate / 100; ++i) { const float K = (float)i / (InRate / 100); B[i] *= K; B[B.Num() - 1 - i] *= K; }
			Audio->Add(TEXT("in_diesel"), B, 0.7f);
		}
		{
			// somebody leaning on a car horn: two notes, a little sour, far down the line. 420 and 503 turns a second: it loops
			float Y = 0.f;
			TArray<float> B = MakeBuf(4.f, [&](float T)
			{
				float V = 0.f;
				for (int32 h = 1; h <= 7; ++h) { V += (Sin(420.f * h, T) + 0.9f * Sin(503.f * h, T)) / (h * 0.8f + 0.2f); }
				return Low(Y, FMath::Clamp(V * 0.6f, -1.2f, 1.2f), 1500.f);
			});
			Audio->Add(TEXT("in_horn"), B, 0.4f);
		}
	}
}

/**
 * The roads, rails, trees, vehicles, props and lights of a set written as data, under Land, whose place is the origin of
 * every position in J. Touches nothing else, so a stage can be built with it too. Named gets the vehicles by their ids.
 * Without Hooks nothing is timed: everything in J is there and lit, so leave out what should not be seen.
 */
void AWRDirector::BuildSet(const FWRJ& J, USceneComponent* Land, bool bReal, TMap<FString, USceneComponent*>& Named, const FWRSetHooks* Hooks)
{
	const auto Switch = [Hooks](USceneComponent* C, const FWRJ& E) { if (Hooks) { Hooks->Switch(C, E); } };
	FWRJ Vehicles = WreckArt[TEXT("vehicles")];
	for (const FWRJ& C : J[TEXT("cars")].Arr)
	{
		if (C[TEXT("paint")].Len() != 3) { continue; }
		FWRJ V = Vehicles[C[TEXT("v")].S()];
		InPut(V, TEXT("paint"), C[TEXT("paint")]);
		InPut(Vehicles, TEXT("intro_") + C[TEXT("id")].S(), V);
	}
	if (bReal) { InPut(WreckArt, TEXT("vehicles"), Vehicles); }

	// ---------- the place
	for (const FWRJ& R : J[TEXT("roads")].Arr)
	{
		const FVector2D A = InFlat(R[TEXT("from")]), B = InFlat(R[TEXT("to")]);
		const float Len = (float)FVector2D::Distance(A, B), Tile = 1540.f;
		USceneComponent* G = AddGroup(Land, FVector(A.X, A.Y, 0), FRotator(0, FMath::RadiansToDegrees(FMath::Atan2((float)(B.Y - A.Y), (float)(B.X - A.X))), 0));
		if (bReal) { for (float X = 0.f; X <= Len; X += Tile) { AddRealRoadTile(G, X, 0.f); } }
		else { Box(G, FVector(Len * 0.5f, 0, 1), FVector(Len, 820, 2), FLinearColor(0.10f, 0.11f, 0.13f)); }
	}
	if (UStaticMesh* Rail = Cast<UStaticMesh>(ArtAsset(TEXT("guardrail"))))
	{
		const FVector Size = Rail->GetBoundingBox().GetSize();
		const float Step = FMath::Max(100.f, FMath::Max(Size.X, Size.Y) * (80.f / FMath::Max(1.f, Size.Z)));
		for (const FWRJ& R : J[TEXT("rails")].Arr)
		{
			const FVector2D A = InFlat(R[TEXT("from")]), B = InFlat(R[TEXT("to")]);
			const float Len = (float)FVector2D::Distance(A, B);
			USceneComponent* G = AddGroup(Land, FVector(A.X, A.Y, 0), FRotator(0, FMath::RadiansToDegrees(FMath::Atan2((float)(B.Y - A.Y), (float)(B.X - A.X))), 0));
			for (float X = 0.f; X < Len; X += Step) { PlaceArtMesh(G, TEXT("guardrail"), FVector(X, 0, 0), FRotator::ZeroRotator, 80.f, true); }
		}
	}
	{
		const FWRJ& Wood = J[TEXT("trees")];
		FRandomStream Rng(Wood[TEXT("seed")].I());
		const FWRJ& Area = Wood[TEXT("area")];
		TArray<FVector2D> Trunks;
		const int32 Want = Wood[TEXT("count")].I();
		for (int32 Try = 0; Try < Want * 14 && Trunks.Num() < Want; ++Try)
		{
			const FVector2D P(Rng.FRandRange((float)Area[0].N(), (float)Area[2].N()), Rng.FRandRange((float)Area[1].N(), (float)Area[3].N()));
			const float Yaw = Rng.FRandRange(0.f, 360.f), Size = Rng.FRandRange(0.42f, 0.88f);
			bool bNo = false;
			for (const FWRJ& K : Wood[TEXT("keep")].Arr) { bNo = bNo || (P.X > K[0].N() && P.Y > K[1].N() && P.X < K[2].N() && P.Y < K[3].N()); }
			for (const FVector2D& T : Trunks) { bNo = bNo || FVector2D::Distance(P, T) < 330.0; }
			if (bNo) { continue; }
			Trunks.Add(P);
			if (bReal) { AddRealTree(Land, FVector(P.X, P.Y, -6), Yaw, Size); } else { AddTree(Land, FVector(P.X, P.Y, 0), Size * 1.5f); }
		}
	}

	// ---------- vehicles
	for (const FWRJ& C : J[TEXT("cars")].Arr)
	{
		const FString Id = C[TEXT("id")].S(), Kind = C[TEXT("v")].S();
		const FString Key = C[TEXT("paint")].Len() == 3 ? TEXT("intro_") + Id : Kind;
		const FVector At(C[TEXT("at")][0].N(), C[TEXT("at")][1].N(), 0);
		const float Yaw = InNum(C, TEXT("yaw"), 0.f);
		const FLinearColor Paint = InColor(C[TEXT("paint")], FLinearColor(0.04f, 0.05f, 0.07f));
		USceneComponent* G = nullptr;
		if (bReal) { G = AddRealVehicle(Land, Key, At, FRotator(0, Yaw, 0)); }
		else if (Kind == TEXT("snowplow") || Kind == TEXT("bus"))
		{
			G = AddGroup(Land, At, FRotator(0, Yaw, 0));
			Box(G, FVector(-120, 0, 190), FVector(800, 240, 240), Paint);
			Box(G, FVector(400, 0, 155), FVector(230, 236, 200), Paint * 0.7f);
			Box(G, FVector(0, 0, 55), FVector(1040, 200, 50), FLinearColor(0.02f, 0.02f, 0.025f));
		}
		else { G = AddVehicle(Land, At, Yaw, Paint, 0.f); }
		if (!G) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no vehicle '%s'."), *Kind); continue; }
		Named.Add(Id, G);

		if (bReal && C.Has(TEXT("snow")))
		{
			// nine hours of snow on the roof, as high as this vehicle really is
			UStaticMesh* Body = InLoad<UStaticMesh>(Vehicles[Key][TEXT("parts")][0].S());
			const FWRJ& Cap = C[TEXT("snow")]; // where its middle is, half its length, half its width
			const float Top = Body ? (float)Body->GetBoundingBox().Max.Z : 170.f;
			ApplyArtSurface(AddShape(G, Sphere, FVector(Cap[0].N(), 0, Top - 5.f), FRotator::ZeroRotator, FVector(Cap[1].N() / 50.0, Cap[2].N() / 50.0, 0.30), InSnow), TEXT("snow_ground"), 2.f);
		}
		const FWRJ& V = Vehicles[Kind];
		const FVector Lamp = bReal && V.Has(TEXT("lamp")) ? InVec(V[TEXT("lamp")]) : FVector(232, 66, 74);
		const float Back = bReal && V.Has(TEXT("tail")) ? (float)V[TEXT("tail")].N() : -222.f;
		for (const FWRJ& L : C[TEXT("lamps")].Arr)
		{
			USceneComponent* Set = AddGroup(G, FVector::ZeroVector);
			const float Head = InNum(L, TEXT("head"), 0.f), Tail = InNum(L, TEXT("tail"), 0.f), Cabin = InNum(L, TEXT("cabin"), 0.f);
			for (int32 sy = -1; Head > 0.f && sy <= 1; sy += 2)
			{
				AddSpotLight(Set, FVector(Lamp.X + 10, sy * Lamp.Y, Lamp.Z), FRotator(InNum(L, TEXT("pitch"), -4.f), sy * 2.f, 0), FLinearColor(1.f, 0.88f, 0.68f), Head, 6500.f, 34.f, sy < 0)->SetVolumetricScatteringIntensity(1.5f);
				AddPointLight(Set, FVector(Lamp.X + 14, sy * Lamp.Y, Lamp.Z), FLinearColor(1.f, 0.88f, 0.68f), 9.f, 75.f);
			}
			if (Tail > 0.f) { AddPointLight(Set, FVector(Back - 45, 0, Lamp.Z + 10), FLinearColor(1.f, 0.05f, 0.03f), Tail, 900.f); }
			if (Cabin > 0.f) { AddPointLight(Set, FVector(bReal ? V[TEXT("seats")][0][0].N() + 25 : 0, 0, bReal ? V[TEXT("seats")][0][2].N() + 62 : 140), FLinearColor(1.f, 0.74f, 0.48f), Cabin, 420.f); }
			Switch(Set, L);
		}
		if (Hooks && C.Has(TEXT("ride")))
		{
			Hooks->Ride(G, C[TEXT("ride")], At, Yaw);
		}
	}

	// ---------- simple props and lights
	const auto Parent = [&](const FWRJ& E) { USceneComponent** P = E.Has(TEXT("in")) ? Named.Find(E[TEXT("in")].S()) : nullptr; return P ? *P : Land; };
	for (const FWRJ& P : J[TEXT("props")].Arr)
	{
		const FString Shape = P[TEXT("shape")].S();
		UStaticMesh* Mesh = Shape == TEXT("cylinder") ? Cylinder.Get() : Shape == TEXT("sphere") ? Sphere.Get() : Cube.Get();
		const float Glow = InNum(P, TEXT("glow"), 0.f);
		USceneComponent* Hold = Parent(P);
		FVector At = InVec(P[TEXT("at")]); FRotator Rot = InRot(P[TEXT("rot")]);
		if (P.Has(TEXT("sway")))
		{
			Hold = AddGroup(Hold, At, Rot);
			if (Hooks) { Hooks->Sway(Hold, Rot, InRot(P[TEXT("sway")])); }
			At = InVec(P[TEXT("hang")]); Rot = FRotator::ZeroRotator;
		}
		UStaticMeshComponent* C = AddShape(Hold, Mesh, At, Rot, InVec(P[TEXT("size")]) / 100.0, InColor(P[TEXT("color")], FLinearColor(0.02f, 0.02f, 0.025f)) * (Glow > 0.f ? Glow : 1.f), Glow > 0.f);
		Switch(C, P);
	}
	for (const FWRJ& L : J[TEXT("lights")].Arr)
	{
		const FVector At = InVec(L[TEXT("at")]);
		const FLinearColor Color = InColor(L[TEXT("color")], FLinearColor(0.72f, 0.84f, 1.f));
		const float Radius = InNum(L, TEXT("radius"), 3000.f);
		USceneComponent* G = AddGroup(Parent(L), At);
		if (L.Has(TEXT("to")))
		{
			const FRotator Aim = (InVec(L[TEXT("to")]) - At).Rotation();
			AddSpotLight(G, FVector::ZeroVector, Aim, Color, InNum(L, TEXT("cd"), 100.f), Radius, InNum(L, TEXT("cone"), 40.f), L[TEXT("shadow")].B())->SetVolumetricScatteringIntensity(InNum(L, TEXT("haze"), 1.f));
			// the lamps themselves: a two by two panel that goes dark with the light
			if (L[TEXT("panel")].B()) { for (int32 i = 0; i < 4; ++i) { Box(G, Aim.RotateVector(FVector(-14, (i % 2) ? 34 : -34, (i / 2) ? 24 : -24)), FVector(8, 52, 34), Color * 9.f, Aim, true); } }
		}
		else { AddPointLight(G, FVector::ZeroVector, Color, InNum(L, TEXT("cd"), 5.f), Radius, L[TEXT("shadow")].B())->SetVolumetricScatteringIntensity(InNum(L, TEXT("haze"), 0.3f)); }
		Switch(G, L);
		// a mast stays when its lamps go out
		if (L[TEXT("mast")].B()) { AddShape(Land, Cylinder, FVector(At.X, At.Y, At.Z * 0.5 - 10.0), FRotator::ZeroRotator, FVector(0.14, 0.14, At.Z / 100.0), FLinearColor(0.02f, 0.02f, 0.025f)); }
	}
}

TSharedPtr<FWRSequence> AWRDirector::BuildIntro(const FString& OpeningId)
{
	FWRJ J;
	const FString File = FPaths::Combine(UWRGame::DefaultDataDir(), FString::Printf(TEXT("intro_%s.json"), *OpeningId));
	if (!FPaths::FileExists(File)) { return nullptr; } // this opening has no acted intro: it starts on its first screen
	if (!FWRJ::Load(File, J)) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: %s could not be read."), *File); return nullptr; }
	ClearSeqProps();
	InSounds(Audio);

	// ---------- which look
	bool bReal = bRealWreck;
	if (bReal)
	{
		TSet<FString> Paths;
		InPaths(J, Paths);
		for (const FString& P : Paths) { if (!FPackageName::DoesPackageExist(P)) { bReal = false; UE_LOG(LogWhiteout, Warning, TEXT("Art: the intro needs %s, which is not on this machine."), *P); } }
	}
	UE_LOG(LogWhiteout, Display, TEXT("Intro '%s': %s look."), *OpeningId, bReal ? TEXT("realistic") : TEXT("low-poly"));
	bRealIntro = bReal;
	SnowBus = nullptr;
	// the file's own people and vehicles join those of the wreck
	if (bReal)
	{
		const FWRJ& People = J[TEXT("people")];
		for (int32 i = 0; i < People.Keys.Num(); ++i)
		{
			// "like" somebody of the wreck, with some of the clothes in another colour
			FWRJ Copy = People.Vals[i].Has(TEXT("like")) ? WreckPeople[People.Vals[i][TEXT("like")].S()] : People.Vals[i];
			const FWRJ& Tint = People.Vals[i][TEXT("tint")];
			for (int32 k = 0; k < Copy.Keys.Num(); ++k)
			{
				if (Copy.Keys[k] != TEXT("parts")) { continue; }
				for (FWRJ& Part : Copy.Vals[k].Arr) { if (Tint.Has(*Part[TEXT("part")].S())) { InTint(Part, Tint[Part[TEXT("part")].S()]); } }
			}
			InPut(WreckPeople, People.Keys[i], Copy);
		}
	}
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.Name = J[TEXT("name")].S();
	S.bTextShown = true;

	// ---------- the clock: every shot is as long as what is said in it
	FInClock Clk;
	{
		FWRJ RadioLines;
		FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("radio_lines.json")), RadioLines);
		const TArray<FWRJ>& Paras = Game->GetOpening()[TEXT("cinematic")].Arr;
		float T = 0.f;
		const auto Say = [&](FWRSeqSub Sub, float& At)
		{
			Sub.T0 = At; Sub.T1 = At + InLineSeconds(Sub);
			S.Subs.Add(Sub);
			At = Sub.T1 + 0.12f;
		};
		for (const FWRJ& Shot : J[TEXT("shots")].Arr)
		{
			FInShot X; X.Start = T;
			float At = T + InNum(Shot, TEXT("lead"), 0.4f);
			if (Shot.Has(TEXT("say")) && Paras.IsValidIndex(Shot[TEXT("say")].I()))
			{
				for (const FWRLine& L : WRLines::Split(Paras[Shot[TEXT("say")].I()].S(), FString(), NameToId)) { FWRSeqSub Sub; Sub.Line = L; Say(Sub, At); }
			}
			X.Said = At;
			for (const FWRJ& E : Shot[TEXT("then")].Arr)
			{
				// words that are not the narrator's: a line of data/radio_lines.json, with a sound file of its own
				const FWRJ& Radio = RadioLines[TEXT("scenes")][OpeningId][TEXT("lines")].FindId(E[TEXT("line")].S());
				if (!Radio.IsObj()) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no line '%s' in radio_lines.json."), *E[TEXT("line")].S()); continue; }
				FWRSeqSub Sub; Sub.Line.Text = (Radio.Has(TEXT("label")) ? Radio[TEXT("label")].S() + TEXT(": ") : FString()) + Radio[TEXT("text")].S();
				Sub.File = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("Radio"), Radio[TEXT("id")].S() + TEXT(".wav"));
				At += InNum(E, TEXT("gap"), 0.4f);
				Say(Sub, At);
			}
			X.Quiet = At;
			X.End = T = FMath::Max(X.Quiet + InNum(Shot, TEXT("tail"), 0.6f), X.Start + InNum(Shot, TEXT("min"), 2.f));
			Clk.Shots.Add(Shot[TEXT("id")].S(), X);
			UE_LOG(LogWhiteout, Display, TEXT("Intro: shot '%s' %.1f to %.1f s, narration ends %.1f, quiet from %.1f."), *Shot[TEXT("id")].S(), X.Start, X.End, X.Said, X.Quiet);
		}
		S.Length = T;
	}

	TSharedPtr<FInScene> Scene = MakeShared<FInScene>();
	const FVector O = InVec(J[TEXT("origin")]);
	Scene->O = O;
	const auto Cue = [&S](float T, TFunction<void()> Fn, bool bSound = false) { FWRSeqCue C; C.T = T; C.Fn = MoveTemp(Fn); C.bSound = bSound; S.Cues.Add(MoveTemp(C)); };
	/** Shows a part from "on" to "off". */
	const auto Switch = [&](USceneComponent* C, const FWRJ& E)
	{
		TWeakObjectPtr<USceneComponent> W = C;
		if (E.Has(TEXT("on"))) { C->SetVisibility(false, true); Cue(Clk.At(E[TEXT("on")]), [W]() { if (W.IsValid()) { W->SetVisibility(true, true); } }); }
		if (E.Has(TEXT("off"))) { Cue(Clk.At(E[TEXT("off")]), [W]() { if (W.IsValid()) { W->SetVisibility(false, true); } }); }
	};

	bCaptureSeq = true;
	USceneComponent* Land = AddGroup(Root, O);
	TMap<FString, USceneComponent*> Named;

	FWRSetHooks Hooks;
	Hooks.Switch = Switch;
	Hooks.Ride = [&](USceneComponent* Car, const FWRJ& R, const FVector& At, float Yaw)
	{
		FInRide X; X.Car = Car; X.A = O + At; X.B = O + FVector(R[TEXT("to")][0].N(), R[TEXT("to")][1].N(), 0); X.Rot = FRotator(0, Yaw, 0);
		X.T0 = Clk.At(R[TEXT("t")]); X.T1 = X.T0 + (float)FVector::Dist(X.A, X.B) / FMath::Max(1.f, InNum(R, TEXT("speed"), 400.f));
		Scene->Rides.Add(X);
	};
	Hooks.Sway = [&](USceneComponent* Part, const FRotator& Rest, const FRotator& By) { Scene->Sways.Add({ Part, Rest, By }); };
	BuildSet(J, Land, bReal, Named, &Hooks);

	// ---------- people
	const FWRJ& Vehicles = WreckArt[TEXT("vehicles")];
	const auto Parent = [&](const FWRJ& E) { USceneComponent** P = E.Has(TEXT("in")) ? Named.Find(E[TEXT("in")].S()) : nullptr; return P ? *P : Land; };
	FWRJ Moves;
	TMap<FString, FInMove> Known;
	if (bReal) { FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), J[TEXT("moves")].S()), Moves); }
	const auto MoveOf = [&](const FString& Name) -> FInMove
	{
		if (const FInMove* Found = Known.Find(Name)) { return *Found; }
		FInMove M = MakeShared<FWRMove, ESPMode::ThreadSafe>();
		if (!M->Read(Moves[Name])) { M.Reset(); if (bReal) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no movement '%s'."), *Name); } }
		Known.Add(Name, M);
		return M;
	};
	int32 Index = 0;
	for (const FWRJ& P : J[TEXT("cast")].Arr)
	{
		++Index;
		if (P[TEXT("real")].B() && !bReal) { continue; } // somebody the basic shapes cannot show, such as a man lying down
		const FString Who = P[TEXT("who")].S();
		FInActor A;
		A.Phase = 1.f + Index * 2.3f;
		A.At = InFlat(P[TEXT("at")]); A.Z = (float)P[TEXT("at")][2].N(); A.Yaw = InNum(P, TEXT("yaw"), 0.f);
		A.Unsteady = InNum(P, TEXT("unsteady"), 0.f);
		if (P.Has(TEXT("from"))) { A.From = Clk.At(P[TEXT("from")]); }
		if (P.Has(TEXT("until"))) { A.Until = Clk.At(P[TEXT("until")], 1.e6f); }
		A.bRides = P.Has(TEXT("in"));
		USceneComponent* G = AddGroup(Parent(P), FVector(A.At.X, A.At.Y, A.Z), FRotator(0, A.Yaw, 0));
		G->SetRelativeScale3D(FVector(InNum(P, TEXT("scale"), 1.f)));
		A.Fig = G;
		USkeletalMeshComponent* Base = nullptr;
		if (bReal)
		{
			Base = AddRealPerson(G, Who, A.Phase);
			if (!Base) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no realistic person '%s'."), *Who); continue; }
		}
		else { AddFigure(G, FVector::ZeroVector, InColor(P[TEXT("coat")], FLinearColor(0.08f, 0.09f, 0.11f))); }
		A.Base = Base;

		if (P.Has(TEXT("seat")) && A.bRides)
		{
			// sitting in a car: placed by the hips on one of that vehicle's seats, and left to breathe
			FString Kind;
			for (const FWRJ& C : J[TEXT("cars")].Arr) { if (C[TEXT("id")].S() == P[TEXT("in")].S()) { Kind = C[TEXT("v")].S(); } }
			const FWRJ& Seat = Vehicles[Kind][TEXT("seats")][P[TEXT("seat")].I()];
			if (Base) { G->SetRelativeLocation(InVec(Seat) - FVector(0, 0, RealHips(Base))); PoseReal(Base, Who, true, false, A.Phase); }
			else { G->SetRelativeLocation(FVector(0, 40, 40)); G->SetRelativeScale3D(FVector(0.9, 0.9, 0.75)); }
			A.Base = nullptr;
		}
		else if (Base)
		{
			UAnimSequence* Walk = InLoad<UAnimSequence>(WreckPeople[Who][TEXT("walk")].S());
			UAnimSequence* Idle = InLoad<UAnimSequence>(WreckPeople[Who][TEXT("idle")].S());
			Base->SetAnimInstanceClass(UWRMoveAnim::StaticClass());
			if (UWRMoveAnim* Anim = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { Anim->Setup(Walk, Idle); }
			if (Walk && Walk->GetPlayLength() > 0.f)
			{
				const float Speed = (float)Walk->ExtractRootMotionFromRange(0.0, Walk->GetPlayLength(), FAnimExtractContext()).GetTranslation().Size2D() / Walk->GetPlayLength();
				if (Speed > 20.f) { A.ClipSpeed = Speed; }
			}
			// a movement may carry the body away from where the figure stands: without this it would be culled
			TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
			for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(3.f); } }
			// a helmet, a wristband: small shapes that follow a bone
			for (const FWRJ& W : P[TEXT("wears")].Arr)
			{
				UStaticMeshComponent* C = AddShape(Base, W[TEXT("shape")].S() == TEXT("cylinder") ? Cylinder.Get() : Sphere.Get(), InVec(W[TEXT("at")]), InRot(W[TEXT("rot")]), InVec(W[TEXT("size")]) / 100.0, InColor(W[TEXT("color")], FLinearColor(0.03f, 0.035f, 0.03f)));
				C->AttachToComponent(Base, FAttachmentTransformRules::KeepRelativeTransform, FName(*W[TEXT("bone")].S()));
				C->SetLightingChannels(true, true, false);
			}
		}
		if (P.Has(TEXT("torch")))
		{
			const FWRJ& L = P[TEXT("torch")];
			AddSpotLight(G, FVector(38, 22, 112), FRotator(InNum(L, TEXT("pitch"), -20.f), InNum(L, TEXT("yaw"), 0.f), 0), FLinearColor(1.f, 0.95f, 0.85f), InNum(L, TEXT("cd"), 60.f), 2600.f, 15.f)->SetVolumetricScatteringIntensity(3.f);
		}

		for (const FWRJ& E : P[TEXT("does")].Arr)
		{
			FInKey K; K.T = Clk.At(E[TEXT("t")]);
			if (E.Has(TEXT("place"))) { K.Kind = FInKey::Place; K.Path.Add(InFlat(E[TEXT("place")])); K.Yaw = InNum(E, TEXT("yaw"), 0.f); }
			else if (E.Has(TEXT("go")))
			{
				K.Kind = FInKey::Go; K.Speed = FMath::Max(20.f, InNum(E, TEXT("speed"), 110.f));
				for (const FWRJ& Pt : E[TEXT("go")].Arr) { K.Path.Add(InFlat(Pt)); }
			}
			else if (E.Has(TEXT("face"))) { K.Kind = FInKey::Face; K.Yaw = (float)E[TEXT("face")].N(); K.Over = InNum(E, TEXT("over"), 1.2f); }
			else if (E.Has(TEXT("stop"))) { K.Kind = FInKey::Stop; }
			else if (E.Has(TEXT("move")))
			{
				const FString Name = E[TEXT("move")].S();
				K.Kind = FInKey::Act; K.Move = MoveOf(Name);
				if (!K.Move.IsValid()) { continue; }
				K.Rate = FMath::Max(0.1f, InNum(E, TEXT("rate"), 1.f)); K.In = InNum(E, TEXT("in"), 0.35f);
				if (E.Has(TEXT("ready"))) { K.Ready = Clk.At(E[TEXT("ready")]); }
				K.bMirror = E[TEXT("mirror")].B(); K.bHold = E[TEXT("hold")].B(); K.bLoop = Moves[Name][TEXT("loop")].B();
			}
			else { UE_LOG(LogWhiteout, Warning, TEXT("Intro: '%s' has an action that is not known."), *Who); continue; }
			A.Keys.Add(K);
		}
		A.Keys.StableSort([](const FInKey& X, const FInKey& Y) { return X.T < Y.T; });
		Scene->Actors.Add(MoveTemp(A));
	}
	bCaptureSeq = false;

	// ---------- the camera
	const auto Fov = [](const FWRJ& C) { return C.Has(TEXT("mm")) ? FMath::RadiansToDegrees(2.f * FMath::Atan(18.f / (float)C[TEXT("mm")].N())) : InNum(C, TEXT("fov"), 50.f); };
	for (const FWRJ& Shot : J[TEXT("shots")].Arr)
	{
		for (const FWRJ& C : Shot[TEXT("cams")].Arr)
		{
			FWRSeqCam X; X.T = C.Has(TEXT("t")) ? Clk.At(C[TEXT("t")]) : Clk.Shots[Shot[TEXT("id")].S()].Start;
			X.P0 = O + InVec(C[TEXT("from")][0]); X.P1 = O + InVec(C[TEXT("from")][C[TEXT("from")].Len() - 1]);
			X.L0 = O + InVec(C[TEXT("look")][0]); X.L1 = O + InVec(C[TEXT("look")][C[TEXT("look")].Len() - 1]);
			X.FOV0 = X.FOV1 = Fov(C); X.Shake = InNum(C, TEXT("shake"), 0.f); X.Focus = InNum(C, TEXT("focus"), 1500.f);
			S.Cams.Add(X);
		}
	}
	S.Cams.StableSort([](const FWRSeqCam& X, const FWRSeqCam& Y) { return X.T < Y.T; });
	for (const FWRJ& F : J[TEXT("fades")].Arr) { FWRSeqFade X; X.T0 = Clk.At(F[0]); X.T1 = Clk.At(F[1]); X.A0 = F[2].N(); X.A1 = F[3].N(); S.Fades.Add(X); }

	// ---------- sound and weather
	for (const FWRJ& E : J[TEXT("sounds")].Arr)
	{
		const float Vol = InNum(E, TEXT("vol"), 1.f), T = Clk.At(E[TEXT("t")]);
		if (E.Has(TEXT("once"))) { const FName Name(*E[TEXT("once")].S()); Cue(T, [this, Name, Vol]() { if (Audio) { Audio->PlayOnce(Name, Vol); } }, true); continue; }
		static const TCHAR* Channels[] = { TEXT("wind"), TEXT("bed"), TEXT("extra"), TEXT("music") };
		int32 Channel = INDEX_NONE;
		for (int32 i = 0; i < 4; ++i) { if (E[TEXT("loop")].S() == Channels[i]) { Channel = i; } }
		if (Channel == INDEX_NONE) { continue; }
		const FName Name = E[TEXT("sound")].S().IsEmpty() ? FName(NAME_None) : FName(*E[TEXT("sound")].S());
		Cue(T, [this, Channel, Name, Vol]() { if (Audio) { Audio->SetLoop(Channel, Name, Vol); } });
	}
	AfterSound = J[TEXT("after")][TEXT("sound")].S(); AfterVolume = InNum(J[TEXT("after")], TEXT("vol"), 0.5f);
	for (const FWRJ& E : J[TEXT("weather")].Arr)
	{
		const float Snow = (float)E[TEXT("snow")].N(), Haze = (float)E[TEXT("fog")].N();
		Cue(Clk.At(E[TEXT("t")]), [this, Snow, Haze]() { SnowTarget = Snow; FogTarget = Haze; });
	}
	// no snow falls inside the car the camera sits in
	for (const FWRJ& E : J[TEXT("dry")].Arr)
	{
		TWeakObjectPtr<USceneComponent> Car = Named.FindRef(E[TEXT("car")].S());
		Cue(Clk.At(E[TEXT("from")]), [this, Car]() { SnowBus = Car; });
		Cue(Clk.At(E[TEXT("until")]), [this]() { SnowBus = nullptr; });
	}
	S.Cues.StableSort([](const FWRSeqCue& X, const FWRSeqCue& Y) { return X.T < Y.T; });

	// ---------- every frame
	S.Tick = [Scene](float T)
	{
		for (FInRide& R : Scene->Rides)
		{
			if (USceneComponent* C = R.Car.Get()) { C->SetWorldLocationAndRotation(FMath::Lerp(R.A, R.B, (double)FMath::Clamp((T - R.T0) / FMath::Max(0.01f, R.T1 - R.T0), 0.f, 1.f)), R.Rot); }
		}
		for (FInSway& W : Scene->Sways)
		{
			const float K = 0.6f * FMath::Sin(T * 5.1f) + 0.4f * FMath::Sin(T * 8.3f + 1.f);
			if (USceneComponent* C = W.Part.Get()) { C->SetRelativeRotation(FRotator(W.Rest.Pitch + W.By.Pitch * K, W.Rest.Yaw + W.By.Yaw * K, W.Rest.Roll + W.By.Roll * K)); }
		}
		for (FInActor& A : Scene->Actors)
		{
			USceneComponent* Fig = A.Fig.Get();
			if (!Fig) { continue; }
			const bool bShow = T >= A.From && T < A.Until;
			if (A.Shown != (bShow ? 1 : 0)) { A.Shown = bShow ? 1 : 0; Fig->SetVisibility(bShow, true); }
			if (!bShow) { continue; }
			FVector2D Pos; float Yaw; FWRMoveState St;
			InActorAt(A, T, Pos, Yaw, St);
			if (!A.bRides) { Fig->SetWorldLocationAndRotation(Scene->O + FVector(Pos.X, Pos.Y, A.Z), FRotator(0, Yaw, 0)); }
			if (USkeletalMeshComponent* Base = A.Base.Get()) { if (UWRMoveAnim* Anim = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { Anim->Set(St); } }
		}
	};
	S.Tick(0.f);
	return Out;
}
