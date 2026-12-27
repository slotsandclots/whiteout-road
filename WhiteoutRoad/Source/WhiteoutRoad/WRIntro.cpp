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
#include "Materials/MaterialInstanceDynamic.h"
#include "Engine/SkeletalMesh.h"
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

	/** Where each shot starts, where its talk ends, where everything in it has been said, where it ends, and from when to when each line with an id is spoken. */
	struct FInShot { float Start = 0.f, Said = 0.f, Quiet = 0.f, End = 0.f; TMap<FString, FVector2D> Lines; };
	struct FInClock
	{
		TMap<FString, FInShot> Shots;
		/** A plain number of seconds, or "shot", "shot+1.5", "shot.said-0.4", "shot.quiet", "shot.end", "shot.line", "shot.line.said". */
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
			if (!Mark.IsEmpty() && Mark != TEXT("said") && Mark != TEXT("quiet") && Mark != TEXT("end"))
			{
				const bool bEnd = Mark.RemoveFromEnd(TEXT(".said"));
				const FVector2D* Line = Shot->Lines.Find(Mark);
				if (!Line) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no line '%s' in shot '%s' (in '%s')."), *Mark, *Name, *S); return Default; }
				return (float)(bEnd ? Line->Y : Line->X) + Off;
			}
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
	/** Something that moves by keys, or swings. Relative to what it hangs on. */
	struct FInPose { float T = 0.f; FVector At = FVector::ZeroVector; FRotator Rot = FRotator::ZeroRotator; FVector Scale = FVector(1.0); int32 Ease = 0; };
	struct FInMover { TWeakObjectPtr<USceneComponent> C; FInPose Rest; TArray<FInPose> Keys; FRotator Swing = FRotator::ZeroRotator; float Every = 0.f, Phase = 0.f; };
	/** A lamp, or a glowing shape, that flickers or is dimmed. */
	struct FInLamp { TWeakObjectPtr<ULightComponent> Light; TWeakObjectPtr<UMaterialInstanceDynamic> Glow; FLinearColor Color; float Full = 0.f, Flicker = 0.f, Phase = 0.f; TArray<FVector2D> Levels; };
	/** Shown from On to Off, and only while what it is in is shown. Kept in the order they were made: holders first. */
	struct FInSwitch { TWeakObjectPtr<USceneComponent> C; float On = -1.e6f, Off = 1.e6f; int32 Shown = -1; };
	struct FInDry { FBox Room; float From = -1.e6f, Until = 1.e6f; };
	/** A camera that travels with a car or a prop. */
	struct FInCarried { TWeakObjectPtr<USceneComponent> By; int32 Cam = 0; float Time = 0.f; FVector P0, P1, L0, L1; float Roll0 = 0.f, Roll1 = 0.f; };
	/** Something loose that moves in the wind: cloth, a hanging lamp. Turns round the point it hangs from. */
	struct FInSway { TWeakObjectPtr<USceneComponent> Part; FRotator Rest, By; };
	/** Powder: a soft spot that faces the camera. */
	struct FInPuff { TWeakObjectPtr<USceneComponent> C; float Turn = 0.f; };
	struct FInScene { FVector O; TArray<FInActor> Actors; TArray<FInRide> Rides; TArray<FInMover> Movers; TArray<FInLamp> Lamps; TArray<FInSwitch> Switches; TArray<FInDry> Dry; TArray<FInCarried> Carried; TArray<FInSway> Sways; TArray<FInPuff> Puffs; };

	void InMoverAt(const FInMover& M, float T, FInPose& Out)
	{
		Out = M.Rest;
		if (M.Keys.Num())
		{
			Out = M.Keys[0];
			for (int32 i = 1; i < M.Keys.Num() && T > M.Keys[i - 1].T; ++i)
			{
				const FInPose& A = M.Keys[i - 1]; const FInPose& B = M.Keys[i];
				float K = FMath::Clamp((T - A.T) / FMath::Max(0.001f, B.T - A.T), 0.f, 1.f);
				K = B.Ease == 1 ? K : B.Ease == 2 ? K * K : InEase(K); // linear, falling, smooth
				Out.At = A.At + (B.At - A.At) * K;
				Out.Scale = A.Scale + (B.Scale - A.Scale) * K;
				Out.Rot = FRotator(A.Rot.Pitch + (B.Rot.Pitch - A.Rot.Pitch) * K, A.Rot.Yaw + (B.Rot.Yaw - A.Rot.Yaw) * K, A.Rot.Roll + (B.Rot.Roll - A.Rot.Roll) * K);
			}
		}
		if (M.Every > 0.f)
		{
			const float W = FMath::Sin(2.f * PI * T / M.Every + M.Phase);
			Out.Rot = FRotator(Out.Rot.Pitch + M.Swing.Pitch * W, Out.Rot.Yaw + M.Swing.Yaw * W, Out.Rot.Roll + M.Swing.Roll * W);
		}
	}
	float InLevelAt(const FInLamp& L, float T)
	{
		float V = 1.f;
		if (L.Levels.Num())
		{
			V = (float)L.Levels[0].Y;
			for (int32 i = 1; i < L.Levels.Num() && T > L.Levels[i - 1].X; ++i)
			{
				V = FMath::Lerp((float)L.Levels[i - 1].Y, (float)L.Levels[i].Y, FMath::Clamp((T - (float)L.Levels[i - 1].X) / FMath::Max(0.001f, (float)(L.Levels[i].X - L.Levels[i - 1].X)), 0.f, 1.f));
			}
		}
		const float P = L.Phase, N = 0.5f + 0.23f * FMath::Sin(T * 9.1f + P) + 0.17f * FMath::Sin(T * 23.3f + P * 2.4f) + 0.10f * FMath::Sin(T * 41.f + P * 0.6f);
		return FMath::Max(0.f, V * (1.f - L.Flicker * N));
	}

	/** Everything about a person at time T, worked out from the start, so that skipping and jumping need nothing special. */
	void InActorAt(const FInActor& A, float T, FVector2D& Pos, float& Yaw, FWRMoveState& St)
	{
		Pos = A.At; Yaw = A.Yaw;
		float Gone = 0.f, Pace = 0.f;
		const FInKey* Act = nullptr; const FInKey* Was = nullptr; // what they do, and what they did before that
		float ActEnd = 0.f, WasEnd = 0.f;
		for (int32 k = 0; k < A.Keys.Num(); ++k)
		{
			const FInKey& K = A.Keys[k];
			const float G = T - K.T;
			if (G < 0.f)
			{
				if (K.Kind == FInKey::Act && T >= K.Ready) { Was = Act; WasEnd = ActEnd; Act = &K; ActEnd = 1.e6f; }
				break;
			}
			if (K.Kind == FInKey::Place) { Pos = K.Path[0]; Yaw = K.Yaw; Pace = 0.f; Act = Was = nullptr; }
			else if (K.Kind == FInKey::Face) { Yaw += FRotator::NormalizeAxis(K.Yaw - Yaw) * InEase(G / FMath::Max(0.05f, K.Over)); }
			else if (K.Kind == FInKey::Act) { Was = Act; WasEnd = ActEnd; Act = &K; ActEnd = (K.bHold || K.bLoop) ? 1.e6f : K.T + K.Move->Length / K.Rate; }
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
			// into it over "in" seconds: out of the movement before, or else out of standing
			const float Since = T - FMath::Min(Act->T, Act->Ready), Into = Act->In > 0.f && (Was || Act->Ready > Act->T) ? InEase(Since / Act->In) : 1.f;
			St.MoveWeight = Into * (1.f - InEase((T - ActEnd + 0.6f) / 0.6f));
			if (Was && Into < 1.f)
			{
				const float W = (T - Was->T) * Was->Rate;
				St.Hold = Was->Move; St.bHoldMirror = Was->bMirror; St.bHoldOnce = true;
				St.HoldTime = Was->bLoop ? FMath::Fmod(FMath::Max(0.f, W), Was->Move->Length) : W;
				St.HoldWeight = 1.f - InEase((T - WasEnd + 0.6f) / 0.6f);
			}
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
 * Sounds described in the intro's own file, "make": {"name": {"len", "loop", "peak", "layers": [...]}}. A layer is a tone
 * ("hz", a number or [start, end]; "harm", how many overtones) or noise ("noise", its seed), filtered ("low", "high"), and
 * shaped: "at" its delay, "len", "in" its attack, "fade" how fast it dies per second, "beat": [times a second, depth], "vol".
 */
static void InMake(UWRAudio* Audio, const FWRJ& All)
{
	if (!Audio) { return; }
	for (int32 s = 0; s < All.Keys.Num(); ++s)
	{
		const FWRJ& J = All.Vals[s];
		const FName Name(*All.Keys[s]);
		if (Audio->HasSound(Name)) { continue; }
		const float Len = FMath::Clamp(InNum(J, TEXT("len"), 1.f), 0.05f, 30.f);
		// a loop is made a little too long, and what is too much is laid over its beginning, so that it closes
		const int32 Num = FMath::RoundToInt32(Len * InRate), Over = J[TEXT("loop")].B() ? FMath::Min(Num / 2, InRate / 3) : 0;
		TArray<float> Mix; Mix.SetNumZeroed(Num + Over);
		for (const FWRJ& L : J[TEXT("layers")].Arr)
		{
			const int32 First = FMath::Clamp(FMath::RoundToInt32(InNum(L, TEXT("at"), 0.f) * InRate), 0, Mix.Num());
			const int32 Count = FMath::Min(Mix.Num() - First, FMath::RoundToInt32(InNum(L, TEXT("len"), 60.f) * InRate));
			if (Count <= 0) { continue; }
			TArray<float> B; B.SetNumUninitialized(Count);
			const bool bNoise = L.Has(TEXT("noise"));
			FInNoise Noise{ (uint32)(L[TEXT("noise")].I() + 7) * 7919u };
			const FWRJ& Hz = L[TEXT("hz")];
			const float Hz0 = Hz.IsArr() ? (float)Hz[0].N() : (float)Hz.N(), Hz1 = Hz.IsArr() ? (float)Hz[1].N() : Hz0;
			const int32 Harm = FMath::Max(1, FMath::RoundToInt32(InNum(L, TEXT("harm"), 1.f)));
			const float KLow = 1.f - FMath::Exp(-2.f * PI * InNum(L, TEXT("low"), 9000.f) / InRate), KHigh = L.Has(TEXT("high")) ? 1.f - FMath::Exp(-2.f * PI * InNum(L, TEXT("high"), 20.f) / InRate) : 0.f;
			float Turn = 0.f, Y1 = 0.f, Y2 = 0.f, YH = 0.f, Peak = 0.0001f;
			for (int32 i = 0; i < Count; ++i)
			{
				float V = 0.f;
				if (bNoise) { V = Noise(); }
				else
				{
					Turn = FMath::Fmod(Turn + (Hz0 + (Hz1 - Hz0) * i / Count) / InRate, 1.f);
					for (int32 h = 1; h <= Harm; ++h) { V += FMath::Sin(2.f * PI * h * Turn) / h; }
				}
				if (bNoise || L.Has(TEXT("low"))) { Y1 += KLow * (V - Y1); Y2 += KLow * (Y1 - Y2); V = Y2; }
				if (KHigh > 0.f) { YH += KHigh * (V - YH); V -= YH; }
				B[i] = V; Peak = FMath::Max(Peak, FMath::Abs(V));
			}
			const float Vol = InNum(L, TEXT("vol"), 1.f) / Peak, In = FMath::Max(0.002f, InNum(L, TEXT("in"), 0.004f)), Fade = InNum(L, TEXT("fade"), 0.f);
			const float BeatHz = (float)L[TEXT("beat")][0].N(), Depth = (float)L[TEXT("beat")][1].N();
			const bool bCut = First + Count < Mix.Num(); // it stops before the sound does: not with a click
			for (int32 i = 0; i < Count; ++i)
			{
				const float T = (float)i / InRate, Left = (float)(Count - i) / InRate;
				float E = FMath::Min(1.f, T / In) * FMath::Exp(-T * Fade) * (1.f - Depth * (0.5f + 0.5f * FMath::Cos(2.f * PI * BeatHz * T)));
				if (bCut) { E *= FMath::Min(1.f, Left / 0.03f); }
				Mix[First + i] += B[i] * Vol * E;
			}
		}
		TArray<float> Out; Out.SetNumUninitialized(Num);
		for (int32 i = 0; i < Num; ++i) { const float K = i < Over ? (float)i / Over : 1.f; Out[i] = Mix[i] * K + (i < Over ? Mix[Num + i] * (1.f - K) : 0.f); }
		Audio->Add(Name, Out, InNum(J, TEXT("peak"), 0.5f));
	}
}

/** What a prop, a light or a person is "in", or the ground. */
static USceneComponent* InHolder(const TMap<FString, USceneComponent*>& Named, const FWRJ& E, USceneComponent* Ground)
{
	if (!E.Has(TEXT("in"))) { return Ground; }
	USceneComponent* const* Found = Named.Find(E[TEXT("in")].S());
	if (!Found) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: nothing is called '%s' before it is used in 'in'."), *E[TEXT("in")].S()); return Ground; }
	return *Found;
}

/**
 * The roads, rails, trees, vehicles, props and lights of a set written as data, under Land, whose place is the origin of
 * every position in J. Touches nothing else, so a stage can be built with it too. Named gets the vehicles by their ids.
 * Hooks may be there in part: a place in the game has only Mover and Dim, for what swings and flickers (WRScenes.cpp).
 * Without Hooks nothing is timed: everything in J is there and lit, so leave out what should not be seen.
 */
void AWRDirector::BuildSet(const FWRJ& J, USceneComponent* Land, bool bReal, TMap<FString, USceneComponent*>& Named, const FWRSetHooks* Hooks)
{
	const auto Switch = [Hooks](USceneComponent* C, const FWRJ& E) { if (Hooks && Hooks->Switch) { Hooks->Switch(C, E); } };
	const auto Mover = [Hooks](USceneComponent* C, const FWRJ& E, const FVector& At, const FRotator& Rot, const FVector& Scale, const FVector& Off) { if (Hooks) { Hooks->Mover(C, E, At, Rot, Scale, Off); } };
	const auto Dim = [Hooks](ULightComponent* Light, UStaticMeshComponent* Shape, const FLinearColor& Color, float Full, const FWRJ& E) { if (Hooks) { Hooks->Dim(Light, Shape, Color, Full, E); } };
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
		else if (Kind == TEXT("snowplow") || Kind == TEXT("truck") || Kind == TEXT("armytruck") || Kind == TEXT("bus"))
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
			if (AddRoofCap(G, Cap, Top)) {}
			else if (UStaticMesh* Lying = InLoad<UStaticMesh>(TEXT("/Game/Vehicles/Checkpoint/SM_Snow_Roof")))
			{
				UStaticMeshComponent* S1 = NewObject<UStaticMeshComponent>(this); // two metres square, with its middle on the roof
				S1->SetMobility(EComponentMobility::Movable);
				S1->SetupAttachment(G);
				S1->SetStaticMesh(Lying);
				S1->SetRelativeLocation(FVector(Cap[0].N(), 0, Top - 3.f));
				S1->SetRelativeScale3D(FVector(Cap[1].N() / 100.0, Cap[2].N() / 100.0, 1.0));
				S1->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				S1->RegisterComponent();
				if (bCaptureSeq) { SeqParts.Add(S1); }
				ApplyArtSurface(S1, TEXT("snow_ground"), 2.f);
			}
			else { ApplyArtSurface(AddShape(G, Sphere, FVector(Cap[0].N(), 0, Top - 5.f), FRotator::ZeroRotator, FVector(Cap[1].N() / 50.0, Cap[2].N() / 50.0, 0.30), InSnow), TEXT("snow_ground"), 2.f); }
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
				const FLinearColor Beam(1.f, 0.88f, 0.68f);
				USpotLightComponent* Spot = AddSpotLight(Set, FVector(Lamp.X + 10, sy * Lamp.Y, Lamp.Z), FRotator(InNum(L, TEXT("pitch"), -4.f), sy * 2.f, 0), Beam, Head, 6500.f, 34.f, sy < 0);
				Spot->SetVolumetricScatteringIntensity(1.5f);
				Dim(Spot, nullptr, Beam, Head, L);
				Dim(AddPointLight(Set, FVector(Lamp.X + 14, sy * Lamp.Y, Lamp.Z), Beam, 9.f, 75.f), nullptr, Beam, 9.f, L);
			}
			if (Tail > 0.f) { Dim(AddPointLight(Set, FVector(Back - 45, 0, Lamp.Z + 10), FLinearColor(1.f, 0.05f, 0.03f), Tail, 900.f), nullptr, FLinearColor::White, Tail, L); }
			if (Cabin > 0.f) { Dim(AddPointLight(Set, FVector(bReal ? V[TEXT("seats")][0][0].N() + 25 : 0, 0, bReal ? V[TEXT("seats")][0][2].N() + 62 - SeatDrop(C[TEXT("v")].S()) : 140), FLinearColor(1.f, 0.74f, 0.48f), Cabin, 420.f), nullptr, FLinearColor::White, Cabin, L); }
			Switch(Set, L);
		}
		if (C.Has(TEXT("keys"))) { Mover(G, C, At, FRotator(0, Yaw, 0), FVector(1.0), FVector::ZeroVector); }
		else if (Hooks && Hooks->Ride && C.Has(TEXT("ride")))
		{
			Hooks->Ride(G, C[TEXT("ride")], At, Yaw);
		}
	}

	// ---------- simple props and lights
	const auto Parent = [&](const FWRJ& E) { return InHolder(Named, E, Land); };
	FRandomStream Shades(4711);
	// one prop, or a "kit" of props that is used more than once, or a row of them ("repeat")
	TFunction<void(const FWRJ&, USceneComponent*, int32)> AddProp = [&](const FWRJ& P, USceneComponent* On, int32 Depth)
	{
		const FWRJ& Again = P[TEXT("repeat")]; // [how many, [step], how many rows, [step]]
		const int32 Many = Again.Len() ? FMath::Max(1, Again[0].I()) : 1, Rows = Again.Len() > 2 ? FMath::Max(1, Again[2].I()) : 1;
		const FString Shape = P[TEXT("shape")].S();
		for (int32 n = 0; n < Many * Rows; ++n)
		{
			const FVector Off = InVec(Again[1]) * (double)(n % Many) + InVec(Again[3]) * (double)(n / Many);
			FVector At = InVec(P[TEXT("at")]) + Off; FRotator Rot = InRot(P[TEXT("rot")]);
			USceneComponent* HangOn = On;
			if (P.Has(TEXT("sway")))
			{
				HangOn = AddGroup(On, At, Rot);
				if (Hooks && Hooks->Sway) { Hooks->Sway(HangOn, Rot, InRot(P[TEXT("sway")])); }
				At = InVec(P[TEXT("hang")]); Rot = FRotator::ZeroRotator;
			}
			// planks and tiles are never all the same: five shades around the colour
			const float Shade = P.Has(TEXT("shade")) ? 1.f + InNum(P, TEXT("shade"), 0.f) * (FMath::RoundToInt32(Shades.FRandRange(-2.f, 2.f)) * 0.5f) : 1.f;
			const FLinearColor Plain = InColor(P[TEXT("color")], FLinearColor(0.02f, 0.02f, 0.025f)) * Shade;
			USceneComponent* C = nullptr;
			FVector Scale(1.0), Pivot(0.0);
			if (P.Has(TEXT("kit")) || Shape == TEXT("group"))
			{
				C = AddGroup(HangOn, At, Rot);
				Switch(C, P); // before its parts, so that they are switched after it
				if (P.Has(TEXT("kit")))
				{
					const FWRJ& Kit = J[TEXT("kits")][P[TEXT("kit")].S()];
					if (!Kit.Len() || Depth > 3) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no kit '%s'."), *P[TEXT("kit")].S()); }
					else { for (const FWRJ& Part : Kit.Arr) { AddProp(Part, C, Depth + 1); } }
				}
			}
			else if (Shape == TEXT("art"))
			{
				// a scanned thing from art.json, "high" centimetres high; nothing if it is not on this machine
				C = PlaceArtMesh(HangOn, P[TEXT("slot")].S(), At, Rot, InNum(P, TEXT("high"), 80.f), true);
				if (!C) { continue; }
				Scale = C->GetRelativeScale3D();
				// its pivot may be anywhere: whatever moves it has to keep it standing where it stands now
				Pivot = C->GetRelativeLocation() - At;
				Switch(C, P);
			}
			else if (Shape == TEXT("model"))
			{
				// one of our own models (tools/rooms): it brings its surfaces with it and is as big as it was made
				UStaticMesh* Mesh = InLoad<UStaticMesh>(P[TEXT("mesh")].S());
				if (!Mesh) { UE_LOG(LogWhiteout, Warning, TEXT("Art: no model '%s'."), *P[TEXT("mesh")].S()); continue; }
				UStaticMeshComponent* S1 = NewObject<UStaticMeshComponent>(this);
				S1->SetMobility(EComponentMobility::Movable);
				S1->SetupAttachment(HangOn);
				S1->SetStaticMesh(Mesh);
				S1->SetRelativeLocationAndRotation(At, Rot);
				S1->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				S1->RegisterComponent();
				if (bCaptureSeq) { SeqParts.Add(S1); }
				if (P.Has(TEXT("surface"))) { ApplyArtSurface(S1, P[TEXT("surface")].S(), InNum(P, TEXT("tile"), 1.f)); } // snow like the snow around it
				C = S1;
				Switch(C, P);
			}
			else if (Shape == TEXT("puff"))
			{
				// powder in the air. It has to be turned to the camera all the time, so a set without a timeline goes without
				const FWRJ& Size = P[TEXT("size")];
				C = Hooks && Hooks->Face ? AddPuff(HangOn, At, (float)Size[0].N(), (float)Size[1].N(), Plain, InNum(P, TEXT("opacity"), 0.5f)) : nullptr;
				if (!C) { continue; }
				Scale = C->GetRelativeScale3D();
				Switch(C, P);
				Hooks->Face(C, Shades.FRandRange(0.f, 360.f) * (Size[0].N() == Size[1].N() ? 1.f : 0.f));
			}
			else if (Shape == TEXT("strokes"))
			{
				// drawn lines on a flat surface that faces the prop's x: every line is a row of [right, up] points as seen by the reader
				C = AddGroup(HangOn, At, Rot);
				Switch(C, P);
				const float Wide = InNum(P, TEXT("wide"), 1.2f), Thick = InNum(P, TEXT("thick"), 0.4f);
				float Whole = 0.f, Done = 0.f;
				for (const FWRJ& Line : P[TEXT("lines")].Arr) { for (int32 i = 1; i < Line.Len(); ++i) { Whole += (float)FVector2D::Distance(InFlat(Line[i - 1]), InFlat(Line[i])); } }
				for (const FWRJ& Line : P[TEXT("lines")].Arr)
				{
					for (int32 i = 1; i < Line.Len(); ++i)
					{
						const FVector2D A = InFlat(Line[i - 1]), B = InFlat(Line[i]);
						const float L = (float)FVector2D::Distance(A, B);
						UStaticMeshComponent* Seg = Box(C, FVector(0, -(A.X + B.X) * 0.5, (A.Y + B.Y) * 0.5), FVector(Thick, L + Wide * 0.8f, Wide), Plain, FRotator(0, 0, FMath::RadiansToDegrees(FMath::Atan2((float)(B.Y - A.Y), (float)(B.X - A.X)))));
						if (Hooks && Hooks->Grow && P.Has(TEXT("grow"))) { Hooks->Grow(Seg, P[TEXT("grow")], Done / FMath::Max(1.f, Whole)); }
						Done += L;
					}
				}
			}
			else
			{
				if (Shape != TEXT("box") && Shape != TEXT("sphere") && Shape != TEXT("cylinder")) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: a prop has the shape '%s', which is not known. It becomes a box."), *Shape); }
				UStaticMesh* Mesh = Shape == TEXT("cylinder") ? Cylinder.Get() : Shape == TEXT("sphere") ? Sphere.Get() : Cube.Get();
				const float Glow = InNum(P, TEXT("glow"), 0.f);
				Scale = InVec(P[TEXT("size")]) / 100.0;
				const FLinearColor Color = Plain * (Glow > 0.f ? Glow : 1.f);
				UStaticMeshComponent* S1 = AddShape(HangOn, Mesh, At, Rot, Scale, Color, Glow > 0.f);
				if (Glow > 0.f) { S1->ComponentTags.Add(TEXT("lamp")); Dim(nullptr, S1, Color, 1.f, P); }
				else if (P.Has(TEXT("surface"))) { ApplyArtSurface(S1, P[TEXT("surface")].S(), InNum(P, TEXT("tile"), 1.f)); }
				SetFinish(S1, P[TEXT("finish")].S());
				C = S1;
				Switch(C, P);
			}
			Mover(C, P, At + Pivot, Rot, Scale, Off + Pivot);
			if (P.Has(TEXT("id")) && n == 0) { Named.Add(P[TEXT("id")].S(), C); }
		}
	};
	for (const FWRJ& P : J[TEXT("props")].Arr) { AddProp(P, Parent(P), 0); }
	for (const FWRJ& L : J[TEXT("lights")].Arr)
	{
		const FVector At = InVec(L[TEXT("at")]);
		const FLinearColor Color = InColor(L[TEXT("color")], FLinearColor(0.72f, 0.84f, 1.f));
		const float Radius = InNum(L, TEXT("radius"), 3000.f);
		USceneComponent* G = AddGroup(Parent(L), At);
		if (L.Has(TEXT("to")))
		{
			const FRotator Aim = (InVec(L[TEXT("to")]) - At).Rotation();
			USpotLightComponent* Spot = AddSpotLight(G, FVector::ZeroVector, Aim, Color, InNum(L, TEXT("cd"), 100.f), Radius, InNum(L, TEXT("cone"), 40.f), L[TEXT("shadow")].B());
			Spot->SetVolumetricScatteringIntensity(InNum(L, TEXT("haze"), 1.f));
			Dim(Spot, nullptr, Color, InNum(L, TEXT("cd"), 100.f), L);
			// the lamps themselves: a two by two panel that goes dark with the light
			if (L[TEXT("panel")].B()) { for (int32 i = 0; i < 4; ++i) { Dim(nullptr, Box(G, Aim.RotateVector(FVector(-14, (i % 2) ? 34 : -34, (i / 2) ? 24 : -24)), FVector(8, 52, 34), Color * 9.f, Aim, true), Color * 9.f, 1.f, L); } }
		}
		else
		{
			UPointLightComponent* Point = AddPointLight(G, FVector::ZeroVector, Color, InNum(L, TEXT("cd"), 5.f), Radius, L[TEXT("shadow")].B());
			Point->SetVolumetricScatteringIntensity(InNum(L, TEXT("haze"), 0.3f));
			Dim(Point, nullptr, Color, InNum(L, TEXT("cd"), 5.f), L);
		}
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
	InMake(Audio, J[TEXT("make")]);

	// ---------- a set of our own models ("own", see tools/rooms) stands in for the plain "props" once all of it is on this machine
	{
		const int32 At = J.Keys.IndexOfByKey(TEXT("own"));
		if (At != INDEX_NONE)
		{
			const FWRJ Ours = J.Vals[At];
			J.Keys.RemoveAt(At); J.Vals.RemoveAt(At);
			TSet<FString> Models;
			InPaths(Ours, Models);
			int32 Gone = 0;
			for (const FString& P : Models) { Gone += FPackageName::DoesPackageExist(P) ? 0 : 1; }
			if (bRealWreck && Gone == 0) { InPut(J, TEXT("props"), Ours[TEXT("props")]); }
			UE_LOG(LogWhiteout, Display, TEXT("Intro '%s': %s set, %d of our own models are not on this machine."), *OpeningId, bRealWreck && Gone == 0 ? TEXT("our own") : TEXT("the plain"), Gone);
		}
	}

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
			// somebody of the crew may have a recipe of their own by now ("crew"): then they look the same here as in the game
			if (People.Vals[i][TEXT("crew")].B() && WreckPeople.Has(*People.Keys[i])) { continue; }
			// "like" somebody of the wreck, with some of the clothes in another colour
			FWRJ Copy = People.Vals[i].Has(TEXT("like")) ? WreckPeople[People.Vals[i][TEXT("like")].S()] : People.Vals[i];
			const FWRJ& Tint = People.Vals[i][TEXT("tint")];
			for (int32 k = 0; k < Copy.Keys.Num(); ++k)
			{
				if (Copy.Keys[k] != TEXT("parts")) { continue; }
				for (FWRJ& Part : Copy.Vals[k].Arr) { if (Tint.Has(*Part[TEXT("part")].S())) { InTint(Part, Tint[Part[TEXT("part")].S()]); } }
			}
			if (People.Vals[i].Has(TEXT("hold"))) { InPut(Copy, TEXT("hold"), People.Vals[i][TEXT("hold")]); }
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
				for (const FString& P : Game->Speak(Paras[Shot[TEXT("say")].I()]))
				{
					for (const FWRLine& L : WRLines::Split(P, Game->FindTemplate(P), NameToId)) { FWRSeqSub Sub; Sub.Line = L; Say(Sub, At); }
				}
			}
			const auto Speak = [&](const FWRJ& E)
			{
				FWRSeqSub Sub;
				FString Label;
				if (E.Has(TEXT("line")))
				{
					// a radio, a loudspeaker, a voice through glass: a line of data/radio_lines.json, with a sound file of its own
					const FWRJ& Radio = RadioLines[TEXT("scenes")][OpeningId][TEXT("lines")].FindId(E[TEXT("line")].S());
					if (!Radio.IsObj()) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: no line '%s' in radio_lines.json."), *E[TEXT("line")].S()); return; }
					Label = Radio[TEXT("label")].S(); Sub.Line.Text = Radio[TEXT("text")].S();
					Sub.File = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("Radio"), Radio[TEXT("id")].S() + TEXT(".wav"));
				}
				else
				{
					// somebody in the scene, in their own voice. The id is that of quoted speech, so tools/voice_lines.js and the generator treat it like any other line
					const FString Text = E[TEXT("text")].S(), Quoted = TEXT("\"") + Text + TEXT("\"");
					Label = E.Has(TEXT("label")) ? E[TEXT("label")].S() : GetSpeakerLabel(E[TEXT("who")].S());
					Sub.Line.Text = Text; Sub.Line.Source = Quoted; Sub.Line.bDialogue = true;
					Sub.Line.Speaker = E.Has(TEXT("voice")) ? E[TEXT("voice")].S() : E[TEXT("who")].S();
					Sub.Line.Id = WRLines::Hash(TEXT("D|") + Quoted);
				}
				if (!Label.IsEmpty()) { Sub.Line.Text = Label + TEXT(": ") + Sub.Line.Text; }
				At += InNum(E, TEXT("gap"), 0.4f);
				const float From = At;
				Say(Sub, At);
				if (E.Has(TEXT("id"))) { X.Lines.Add(E[TEXT("id")].S(), FVector2D(From, S.Subs.Last().T1)); }
			};
			for (const FWRJ& E : Shot[TEXT("talk")].Arr) { Speak(E); }
			X.Said = At;
			for (const FWRJ& E : Shot[TEXT("then")].Arr) { Speak(E); }
			X.Quiet = At;
			X.End = T = FMath::Max(X.Quiet + InNum(Shot, TEXT("tail"), 0.6f), X.Start + InNum(Shot, TEXT("min"), 2.f));
			Clk.Shots.Add(Shot[TEXT("id")].S(), X);
			UE_LOG(LogWhiteout, Display, TEXT("Intro: shot '%s' %.1f to %.1f s, talk ends %.1f, quiet from %.1f."), *Shot[TEXT("id")].S(), X.Start, X.End, X.Said, X.Quiet);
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
		if (!E.Has(TEXT("on")) && !E.Has(TEXT("off"))) { return; }
		FInSwitch X; X.C = C;
		if (E.Has(TEXT("on"))) { X.On = Clk.At(E[TEXT("on")]); }
		if (E.Has(TEXT("off"))) { X.Off = Clk.At(E[TEXT("off")], 1.e6f); }
		Scene->Switches.Add(X);
	};
	/** "keys" and "swing" of a prop or a car. Off: how far this copy of it is from the first. */
	const auto Mover = [&](USceneComponent* C, const FWRJ& E, const FVector& At, const FRotator& Rot, const FVector& Scale, const FVector& Off)
	{
		if (!E.Has(TEXT("keys")) && !E.Has(TEXT("swing"))) { return; }
		FInMover M; M.C = C; M.Rest.At = At; M.Rest.Rot = Rot; M.Rest.Scale = Scale;
		FInPose P = M.Rest;
		for (const FWRJ& K : E[TEXT("keys")].Arr)
		{
			const float T = Clk.At(K[TEXT("t")]);
			if (M.Keys.Num() && T < P.T - 0.001f) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: a key of '%s' (%s) is at %.2f s, before the one written above it at %.2f s. A shot is shorter than it was thought to be."), *E[TEXT("id")].S(), *E[TEXT("shape")].S(), T, P.T); }
			P.T = T;
			if (K.Has(TEXT("at"))) { P.At = InVec(K[TEXT("at")]) + Off; }
			if (K.Has(TEXT("rot"))) { P.Rot = InRot(K[TEXT("rot")]); }
			if (K.Has(TEXT("scale"))) { const FVector By = InVec(K[TEXT("scale")]); P.Scale = FVector(Scale.X * By.X, Scale.Y * By.Y, Scale.Z * By.Z); }
			P.Ease = K[TEXT("ease")].S() == TEXT("linear") ? 1 : K[TEXT("ease")].S() == TEXT("fall") ? 2 : 0;
			M.Keys.Add(P);
		}
		M.Keys.StableSort([](const FInPose& X, const FInPose& Y) { return X.T < Y.T; });
		if (E.Has(TEXT("swing"))) { M.Swing = InRot(E[TEXT("swing")][TEXT("rot")]); M.Every = InNum(E[TEXT("swing")], TEXT("every"), 3.f); M.Phase = InNum(E[TEXT("swing")], TEXT("phase"), 0.f); }
		Scene->Movers.Add(M);
	};
	/** "flicker" and "levels" of a lamp or of a shape that glows. */
	const auto Dim = [&](ULightComponent* Light, UStaticMeshComponent* Shape, const FLinearColor& Color, float Full, const FWRJ& E)
	{
		if (!E.Has(TEXT("flicker")) && !E.Has(TEXT("levels"))) { return; }
		FInLamp L; L.Light = Light; L.Color = Color; L.Full = Full; L.Flicker = InNum(E, TEXT("flicker"), 0.f); L.Phase = InNum(E, TEXT("phase"), Scene->Lamps.Num() * 1.7f);
		if (Shape)
		{
			UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(EmissiveMat, this);
			Mid->SetVectorParameterValue(TEXT("Color"), Color);
			Shape->SetMaterial(0, Mid);
			L.Glow = Mid;
		}
		for (const FWRJ& K : E[TEXT("levels")].Arr) { L.Levels.Add(FVector2D(Clk.At(K[0]), K[1].N())); }
		L.Levels.StableSort([](const FVector2D& X, const FVector2D& Y) { return X.X < Y.X; });
		Scene->Lamps.Add(L);
	};

	bCaptureSeq = true;
	USceneComponent* Land = AddGroup(Root, O);
	TMap<FString, USceneComponent*> Named;

	FWRSetHooks Hooks;
	Hooks.Switch = Switch; Hooks.Mover = Mover; Hooks.Dim = Dim;
	Hooks.Grow = [&](USceneComponent* C, const FWRJ& Between, float Done) { FInSwitch X; X.C = C; X.On = FMath::Lerp(Clk.At(Between[0]), Clk.At(Between[1]), Done); Scene->Switches.Add(X); };
	Hooks.Ride = [&](USceneComponent* Car, const FWRJ& R, const FVector& At, float Yaw)
	{
		FInRide X; X.Car = Car; X.A = O + At; X.B = O + FVector(R[TEXT("to")][0].N(), R[TEXT("to")][1].N(), 0); X.Rot = FRotator(0, Yaw, 0);
		X.T0 = Clk.At(R[TEXT("t")]); X.T1 = X.T0 + (float)FVector::Dist(X.A, X.B) / FMath::Max(1.f, InNum(R, TEXT("speed"), 400.f));
		Scene->Rides.Add(X);
	};
	Hooks.Face = [&](USceneComponent* C, float Turn) { Scene->Puffs.Add({ C, FMath::DegreesToRadians(Turn) }); };
	Hooks.Sway = [&](USceneComponent* Part, const FRotator& Rest, const FRotator& By) { Scene->Sways.Add({ Part, Rest, By }); };
	BuildSet(J, Land, bReal, Named, &Hooks);

	// ---------- people
	const FWRJ& Vehicles = WreckArt[TEXT("vehicles")];
	const auto Parent = [&](const FWRJ& E) { return InHolder(Named, E, Land); };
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
			if (Base) { G->SetRelativeLocation(InVec(Seat) - FVector(0, 0, RealHips(Base) + SeatDrop(Kind))); PoseReal(Base, Who, true, false, A.Phase); if (UWRSitAnim* Sit = Cast<UWRSitAnim>(Base->GetAnimInstance())) { Sit->SitLow(SeatDrop(Kind), SeatLegs(Kind)); } }
			else { G->SetRelativeLocation(FVector(0, 40, 40)); G->SetRelativeScale3D(FVector(0.9, 0.9, 0.75)); }
			A.Base = nullptr;
		}
		else if (P.Has(TEXT("sit")))
		{
			// sitting on something that is not a car seat: "sit" is how high the hips are
			if (Base) { G->SetRelativeLocation(FVector(A.At.X, A.At.Y, A.Z + InNum(P, TEXT("sit"), 48.f) - RealHips(Base))); PoseReal(Base, Who, true, false, A.Phase); }
			else { G->SetRelativeScale3D(FVector(0.9, 0.9, 0.75)); }
			A.Base = nullptr; A.bRides = true;
		}
		else if (Base)
		{
			UAnimSequence* Walk = InLoad<UAnimSequence>(WreckPeople[Who][TEXT("walk")].S());
			UAnimSequence* Idle = InLoad<UAnimSequence>(WreckPeople[Who][TEXT("idle")].S());
			Base->SetAnimInstanceClass(UWRMoveAnim::StaticClass());
			if (UWRMoveAnim* Anim = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { Anim->Setup(Walk, Idle); }
			Base->AddTickPrerequisiteActor(this); // the pose of this frame, not of the last one
			if (Walk && Walk->GetPlayLength() > 0.f)
			{
				const float Speed = (float)Walk->ExtractRootMotionFromRange(0.0, Walk->GetPlayLength(), FAnimExtractContext()).GetTranslation().Size2D() / Walk->GetPlayLength();
				if (Speed > 20.f) { A.ClipSpeed = Speed; }
			}
			// a movement may carry the body away from where the figure stands: without this it would be culled
			TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
			for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(WRPersonBounds); } }
			// a helmet, a wristband: small shapes that follow a bone
			for (const FWRJ& W : P[TEXT("wears")].Arr)
			{
				if (W[TEXT("shape")].S() == TEXT("model"))
				{
					// one of our own models, made with the bone at its origin, x the way they face and z up. "at" is measured the same way
					UStaticMesh* Mesh = InLoad<UStaticMesh>(W[TEXT("mesh")].S());
					const FReferenceSkeleton& Rest = Base->GetSkeletalMeshAsset()->GetRefSkeleton();
					const FName Bone(*W[TEXT("bone")].S());
					int32 At = Rest.FindBoneIndex(Bone);
					if (!Mesh || At == INDEX_NONE) { UE_LOG(LogWhiteout, Warning, TEXT("Art: %s cannot wear %s."), *Who, *W[TEXT("mesh")].S()); continue; }
					FTransform BoneAt = FTransform::Identity; // where the unposed body has it: that body faces y
					for (; At != INDEX_NONE; At = Rest.GetParentIndex(At)) { BoneAt = BoneAt * Rest.GetRefBonePose()[At]; }
					const FRotator Faces(0, 90, 0);
					const FTransform Item(Faces, BoneAt.GetLocation() + Faces.RotateVector(InVec(W[TEXT("at")])));
					UStaticMeshComponent* Worn = NewObject<UStaticMeshComponent>(this);
					Worn->SetMobility(EComponentMobility::Movable);
					Worn->SetStaticMesh(Mesh);
					Worn->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					Worn->SetupAttachment(Base, Bone);
					Worn->SetRelativeTransform(Item.GetRelativeTransform(BoneAt));
					Worn->SetLightingChannels(true, true, false);
					Worn->RegisterComponent();
					if (bCaptureSeq) { SeqParts.Add(Worn); }
					continue;
				}
				UStaticMeshComponent* C = AddShape(Base, W[TEXT("shape")].S() == TEXT("cylinder") ? Cylinder.Get() : W[TEXT("shape")].S() == TEXT("box") ? Cube.Get() : Sphere.Get(), InVec(W[TEXT("at")]), InRot(W[TEXT("rot")]), InVec(W[TEXT("size")]) / 100.0, InColor(W[TEXT("color")], FLinearColor(0.03f, 0.035f, 0.03f)));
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
			if (C.Has(TEXT("in")) && !Named.Contains(C[TEXT("in")].S())) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: a camera is in '%s', which is not there."), *C[TEXT("in")].S()); }
			X.P0 = O + InVec(C[TEXT("from")][0]); X.P1 = O + InVec(C[TEXT("from")][C[TEXT("from")].Len() - 1]);
			X.L0 = O + InVec(C[TEXT("look")][0]); X.L1 = O + InVec(C[TEXT("look")][C[TEXT("look")].Len() - 1]);
			X.Roll0 = (float)C[TEXT("roll")][0].N(); X.Roll1 = (float)C[TEXT("roll")][C[TEXT("roll")].Len() - 1].N();
			if (USceneComponent* By = C.Has(TEXT("in")) ? Named.FindRef(C[TEXT("in")].S()) : nullptr)
			{
				// it rides along: worked out again every frame
				FInCarried R; R.By = By; R.Time = X.T; R.P0 = X.P0 - O; R.P1 = X.P1 - O; R.L0 = X.L0 - O; R.L1 = X.L1 - O; R.Roll0 = X.Roll0; R.Roll1 = X.Roll1;
				Scene->Carried.Add(R);
			}
			X.FOV0 = X.FOV1 = Fov(C); X.Shake = InNum(C, TEXT("shake"), 0.f);
			if (InNum(C, TEXT("mmTo"), 0.f) > 0.f) { X.FOV1 = FMath::RadiansToDegrees(2.f * FMath::Atan(18.f / (float)C[TEXT("mmTo")].N())); }
			X.Focus = InNum(C, TEXT("focus"), 1500.f); X.Focus1 = InNum(C, TEXT("focusTo"), 0.f); X.FocusAt = InNum(C, TEXT("focusAt"), 0.f);
			X.Stop = InNum(C, TEXT("stop"), 4.f); X.Wait = InNum(C, TEXT("wait"), 0.f);
			S.Cams.Add(X);
		}
	}
	S.Cams.StableSort([](const FWRSeqCam& X, const FWRSeqCam& Y) { return X.T < Y.T; });
	for (FInCarried& R : Scene->Carried) { for (int32 i = 0; i < S.Cams.Num(); ++i) { if (S.Cams[i].T == R.Time) { R.Cam = i; } } }
	for (const FWRJ& F : J[TEXT("fades")].Arr) { FWRSeqFade X; X.T0 = Clk.At(F[0]); X.T1 = Clk.At(F[1]); X.A0 = F[2].N(); X.A1 = F[3].N(); S.Fades.Add(X); }

	// ---------- sound and weather
	for (const FWRJ& E : J[TEXT("sounds")].Arr)
	{
		const float Vol = InNum(E, TEXT("vol"), 1.f), T = Clk.At(E[TEXT("t")]);
		const FString& Wanted = E.Has(TEXT("once")) ? E[TEXT("once")].S() : E[TEXT("sound")].S();
		if (Audio && !Wanted.IsEmpty() && !Audio->HasSound(FName(*Wanted))) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: there is no sound '%s'."), *Wanted); }
		if (E.Has(TEXT("once"))) { const FName Name(*E[TEXT("once")].S()); Cue(T, [this, Name, Vol]() { if (Audio) { Audio->PlayOnce(Name, Vol); } }, true); continue; }
		static const TCHAR* Channels[] = { TEXT("wind"), TEXT("bed"), TEXT("extra"), TEXT("music") };
		int32 Channel = INDEX_NONE;
		for (int32 i = 0; i < 4; ++i) { if (E[TEXT("loop")].S() == Channels[i]) { Channel = i; } }
		if (Channel == INDEX_NONE) { UE_LOG(LogWhiteout, Warning, TEXT("Intro: there is no sound channel '%s'."), *E[TEXT("loop")].S()); continue; }
		const FName Name = E[TEXT("sound")].S().IsEmpty() ? FName(NAME_None) : FName(*E[TEXT("sound")].S());
		Cue(T, [this, Channel, Name, Vol]() { if (Audio) { Audio->SetLoop(Channel, Name, Vol); } });
	}
	AfterSound = J[TEXT("after")][TEXT("sound")].S(); AfterVolume = InNum(J[TEXT("after")], TEXT("vol"), 0.5f);
	for (const FWRJ& E : J[TEXT("weather")].Arr)
	{
		const float Snow = (float)E[TEXT("snow")].N(), Haze = (float)E[TEXT("fog")].N();
		Cue(Clk.At(E[TEXT("t")]), [this, Snow, Haze]() { SnowTarget = Snow; FogTarget = Haze; });
		if (E.Has(TEXT("haze"))) // the colour of the air from here on: lighter than the sky, it reads as blown snow
		{
			const FLinearColor Tone((float)E[TEXT("haze")][0].N(), (float)E[TEXT("haze")][1].N(), (float)E[TEXT("haze")][2].N());
			Cue(Clk.At(E[TEXT("t")]), [this, Tone]() { AirHaze = Tone; bOwnHaze = true; });
		}
	}
	// no snow falls inside the car the camera sits in
	for (const FWRJ& E : J[TEXT("dry")].Arr)
	{
		if (E.Has(TEXT("box")))
		{
			// or inside a room
			const FWRJ& B = E[TEXT("box")];
			FInDry X; X.Room = FBox(O + FVector(B[0].N(), B[1].N(), B[2].N()), O + FVector(B[3].N(), B[4].N(), B[5].N()));
			if (E.Has(TEXT("from"))) { X.From = Clk.At(E[TEXT("from")]); }
			if (E.Has(TEXT("until"))) { X.Until = Clk.At(E[TEXT("until")], 1.e6f); }
			Scene->Dry.Add(X);
			continue;
		}
		TWeakObjectPtr<USceneComponent> Car = Named.FindRef(E[TEXT("car")].S());
		Cue(Clk.At(E[TEXT("from")]), [this, Car]() { SnowBus = Car; });
		Cue(Clk.At(E[TEXT("until")]), [this]() { SnowBus = nullptr; });
	}
	S.Cues.StableSort([](const FWRSeqCue& X, const FWRSeqCue& Y) { return X.T < Y.T; });

	// ---------- every frame
	FWRSequence* Playing = Out.Get(); // it owns the function below, so it outlives it
	int32 LastBy = INDEX_NONE; float LastT = 0.f; FVector LastAt = FVector::ZeroVector;
	S.Tick = [this, Scene, Playing, LastBy, LastT, LastAt](float T) mutable
	{
		bool bSwitched = false;
		for (FInSwitch& X : Scene->Switches) { const int32 Now = T >= X.On && T < X.Off ? 1 : 0; bSwitched = bSwitched || Now != X.Shown; X.Shown = Now; }
		if (bSwitched)
		{
			for (FInSwitch& X : Scene->Switches)
			{
				USceneComponent* C = X.C.Get();
				if (C) { C->SetVisibility(X.Shown == 1 && (!C->GetAttachParent() || C->GetAttachParent()->GetVisibleFlag()), true); }
			}
			for (FInActor& A : Scene->Actors) { A.Shown = -1; } // whoever is in one of them was switched with it
		}
		for (FInMover& M : Scene->Movers)
		{
			if (USceneComponent* C = M.C.Get()) { FInPose P; InMoverAt(M, T, P); C->SetRelativeLocationAndRotation(P.At, P.Rot); C->SetRelativeScale3D(P.Scale); }
		}
		for (FInLamp& L : Scene->Lamps)
		{
			const float V = InLevelAt(L, T);
			if (ULightComponent* Light = L.Light.Get()) { Light->SetIntensity(L.Full * V); }
			if (UMaterialInstanceDynamic* Glow = L.Glow.Get()) { Glow->SetVectorParameterValue(TEXT("Color"), L.Color * V); }
		}
		SnowDry.Reset();
		for (const FInDry& X : Scene->Dry) { if (T >= X.From && T < X.Until) { SnowDry.Add(X.Room); } }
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
			const bool bShow = T >= A.From && T < A.Until && (!Fig->GetAttachParent() || Fig->GetAttachParent()->GetVisibleFlag());
			if (A.Shown != (bShow ? 1 : 0)) { A.Shown = bShow ? 1 : 0; Fig->SetVisibility(bShow, true); }
			if (!bShow && T >= A.Until) { continue; }
			// whoever is still to come already stands where they will be, in the pose they will have: no frame of anything else
			FVector2D Pos; float Yaw; FWRMoveState St;
			InActorAt(A, FMath::Max(T, A.From), Pos, Yaw, St);
			if (!A.bRides) { Fig->SetWorldLocationAndRotation(Scene->O + FVector(Pos.X, Pos.Y, A.Z), FRotator(0, Yaw, 0)); }
			if (USkeletalMeshComponent* Base = A.Base.Get()) { if (UWRMoveAnim* Anim = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { Anim->Set(St); } }
		}
		SnowRun = FVector::ZeroVector;
		int32 By0 = INDEX_NONE;
		for (const FInCarried& R : Scene->Carried)
		{
			const USceneComponent* By = R.By.Get();
			if (!By || !Playing->Cams.IsValidIndex(R.Cam)) { continue; }
			const FTransform X = By->GetComponentTransform();
			FWRSeqCam& C = Playing->Cams[R.Cam];
			C.P0 = X.TransformPosition(R.P0); C.P1 = X.TransformPosition(R.P1); C.L0 = X.TransformPosition(R.L0); C.L1 = X.TransformPosition(R.L1);
			// how far the carrier leans, as seen along the view
			const auto Lean = [&X](const FVector& From, const FVector& To)
			{
				const FRotator View = (To - From).Rotation();
				const FVector Up = X.TransformPosition(FVector(0, 0, 1)) - X.TransformPosition(FVector::ZeroVector), Side = View.RotateVector(FVector(0, 1, 0)), Over = View.RotateVector(FVector(0, 0, 1));
				return FMath::RadiansToDegrees(FMath::Atan2((float)(Up.X * Side.X + Up.Y * Side.Y + Up.Z * Side.Z), (float)(Up.X * Over.X + Up.Y * Over.Y + Up.Z * Over.Z)));
			};
			C.Roll0 = R.Roll0 + Lean(C.P0, C.L0); C.Roll1 = R.Roll1 + Lean(C.P1, C.L1);
			// the snow goes past whoever looks out of something that drives
			if (T >= C.T && (!Playing->Cams.IsValidIndex(R.Cam + 1) || T < Playing->Cams[R.Cam + 1].T))
			{
				By0 = R.Cam;
				const float Dt = T - LastT;
				if (LastBy == R.Cam && Dt > 0.001f && Dt < 0.25f) { SnowRun = ((LastAt - C.P0) / Dt).GetClampedToMaxSize(3000.0); }
				LastAt = C.P0;
			}
		}
		LastBy = By0; LastT = T;
		if (Scene->Puffs.Num() && Playing->Cams.Num())
		{
			int32 Now = 0;
			while (Playing->Cams.IsValidIndex(Now + 1) && T >= Playing->Cams[Now + 1].T) { ++Now; }
			const FWRSeqCam& C = Playing->Cams[Now];
			const float End = Playing->Cams.IsValidIndex(Now + 1) ? Playing->Cams[Now + 1].T : Playing->Length;
			const FVector Eye = C.P0 + (C.P1 - C.P0) * FMath::Clamp((T - C.T) / FMath::Max(0.01f, End - C.T), 0.f, 1.f);
			for (const FInPuff& X : Scene->Puffs)
			{
				USceneComponent* P = X.C.Get();
				if (!P || !P->GetVisibleFlag()) { continue; }
				const FVector To = Eye - P->GetComponentTransform().GetTranslation();
				const FVector Side = FVector::CrossProduct(FVector(0, 0, 1), To).GetSafeNormal(), Over = FVector::CrossProduct(To, Side).GetSafeNormal();
				P->SetWorldRotation(FRotationMatrix::MakeFromZX(To, Side * FMath::Cos(X.Turn) + Over * FMath::Sin(X.Turn)).Rotator());
			}
		}
	};
	S.Tick(0.f);
	return Out;
}
