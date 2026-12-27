// The acted moments of the road and the night: the raid, the wolves, the men around the car, the man in the long coat
// and so on. BuildEventIntro acts out how an event begins, BuildEventOutcome what came of the choice. Both are built AFTER
// the rules have decided, only show it, and can be skipped at any time.
//
// Everybody in a moment is a player with a short list of things to do: go there, turn, make a movement of
// data/moves_moments.json. Where they are and what they do is worked out from the time alone, so skipping needs nothing
// special, and they stay where they ended while the text is read. Companions and the player are borrowed from the set for
// it and given back when the moment is over. What the party does meanwhile, and where the camera waits, is in FWRHold.
//
// Rules for a new one: nobody appears or disappears while the camera looks (use a cut, or the dark); everybody has
// something to look at; the camera is at eye level; what is left on the set agrees with the text.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRLines.h"
#include "WRAudio.h"
#include "WRPoseAnim.h"
#include "Animation/AnimSequence.h"
#include "Components/PointLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"

typedef TSharedPtr<FWRMove, ESPMode::ThreadSafe> FMoMove;

/** One thing somebody does. */
struct FMoKey
{
	enum EKind { Place, Go, Face, Act, Stop } Kind = Place;
	float T = 0.f;
	TArray<FVector2D> Path; // Go: the points to pass. Place: one point
	float Speed = 105.f, Yaw = 0.f, Over = 1.f;
	bool bRun = false;
	FMoMove Move;
	FString Name;
	float Rate = 1.f, In = 0.35f;
	bool bMirror = false, bHold = false, bLoop = false;
};

/** Something in somebody's hands, until they let go of it. */
struct FMoProp
{
	enum EKind { Rifle, Can, Flare, Bag, Bar, Pot, Coats, Coat, SootCoat, PieBox, Fork, Bundle, Page, Glove, Shovel, Crate, Jar } Kind = Rifle;
	TWeakObjectPtr<USceneComponent> G;
	float From = -1.e6f, DropT = 1.e6f;
	FVector DropAt = FVector::ZeroVector;
	float DropYaw = 0.f;
	int32 Shown = -1;
};

/** For Until: see IsGone. */
constexpr float MoLast = 1.e5f;

struct FMoWay;

struct FMoPlayer
{
	FString Name;
	/** The companion this is, or "player". Empty for strangers. */
	FString Who;
	TWeakObjectPtr<USceneComponent> Fig;
	TWeakObjectPtr<USkeletalMeshComponent> Base;
	TArray<FMoKey> Keys;
	TArray<FMoProp> Props;
	FVector2D At = FVector2D::ZeroVector;
	float Z = 0.f, Yaw = 0.f, ClipSpeed = 130.f, Phase = 0.f, Gone = 0.f;
	/** A walk of their own instead of the pack's, played by distance, and how far it takes them each time round. */
	FMoMove Gait;
	float Stride = 100.f;
	/** How far one stride of the pack's walk takes them, and how many strides there are in it before it begins again. */
	float ClipStride = 140.f;
	int32 ClipStrides = 1;
	/** What makes their walk hard (docs/big-scenes.md, "Walks"). Snow: how deep a foot goes in, cm. Tired, Cold: 0 to 1. Hurt: which leg, -1 the left one to 1 the right one, and how badly. */
	float Snow = 0.f, Tired = 0.f, Cold = 0.f, Hurt = 0.f;
	/** How deep the snow of the place is: their steps are planned for that. Snow is what they stand in now, 0 on a floor, a roof or a seat; SnowAt: when that was worked out. */
	float Lies = 0.f, SnowAt = -1.f;
	/** Their steps, worked out from the keys when they are first needed (WRSteps.inl). */
	mutable TSharedPtr<FMoWay> Way;
	/** Where their feet were when the clock last began again: they go on from there. */
	bool bStood = false;
	FVector2D StoodAt[2] = { FVector2D::ZeroVector, FVector2D::ZeroVector };
	float StoodYaw[2] = { 0.f, 0.f };
	/** On show from, and until. Somebody of the party goes back to where the rules have them. */
	float From = -1.e6f, Until = 1.e6f;
	/** Until MoLast: they stay for as long as the scene lasts, however long its words take, and are gone after it. */
	bool IsGone(float T, bool bOver) const { return T >= Until || (bOver && Until == MoLast); }
	int32 Shown = -1;
	/** At, Z and Yaw are measured from the party's car. */
	bool bOnCar = false;
	bool bGivenBack = false;
	/** Until then they sit in the party's car, at this place in it, wherever the keys have them. */
	float InCar = -1.e6f;
	FVector Sits = FVector::ZeroVector;
	/** How high the ground is under them, where it is not level or not still: at a time, at a place in the world. */
	TFunction<float(float, const FVector2D&)> Lift;
};

/** A pair of eyes in the dark. */
struct FMoEyes { TWeakObjectPtr<USceneComponent> G; FVector Home; float Phase = 0.f, Leave = 1.e6f, Pace = 0.f, Away = 0.f, Shut = 1.e6f; };

struct FWRMoment
{
	TArray<TSharedPtr<FMoPlayer>> Players;
	TArray<FMoEyes> Eyes;
	FVector Middle = FVector::ZeroVector;
	float T = 0.f;
	FWRJ Moves;
	TMap<FString, FMoMove> Known;
	/** Who was hurt before it began, to tell a new wound from an old one. */
	TArray<FString> WasHurt;

	FMoMove Find(const FString& Name)
	{
		if (const FMoMove* Found = Known.Find(Name)) { return *Found; }
		FMoMove M = MakeShared<FWRMove, ESPMode::ThreadSafe>();
		if (!M->Read(Moves[Name])) { M.Reset(); UE_LOG(LogWhiteout, Warning, TEXT("Moments: no movement '%s'."), *Name); }
		Known.Add(Name, M);
		return M;
	}
	FMoPlayer* Player(const FString& Name) const
	{
		for (const TSharedPtr<FMoPlayer>& P : Players) { if (P->Name == Name) { return P.Get(); } }
		return nullptr;
	}
};

namespace
{
	const FLinearColor MoDark(0.012f, 0.012f, 0.016f);
	const FLinearColor MoWarm(1.f, 0.62f, 0.32f);
	const int32 MoRate = 22050;
	const float MoRunStride = 230.f;

	template <class T> T* MoLoad(const FString& Path)
	{
		return Path.IsEmpty() ? nullptr : LoadObject<T>(nullptr, *(Path + TEXT(".") + FPackageName::GetShortName(Path)), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	float MoEase(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	FVector2D MoFlat(const FVector& V) { return FVector2D(V.X, V.Y); }
	float MoYaw(const FVector2D& From, const FVector2D& To) { return FMath::RadiansToDegrees(FMath::Atan2((float)(To.Y - From.Y), (float)(To.X - From.X))); }

	// ---------- the sequence

	/** The picture behind the text. A little further back than the last cut: the view is tilted down to make room for the text, and heads must stay in it. */
	void MoHoldShot(FWRHold& H, const FVector& Pos, const FVector& Look, float FOV)
	{
		H.bShot = true;
		H.Shot.Pos = Look + (Pos - Look) * 1.35f;
		H.Shot.Look = Look;
		H.Shot.FOV = FOV;
	}

	FWRSeqCam& MoCut(FWRSequence& S, float T, const FVector& P0, const FVector& P1, const FVector& L0, const FVector& L1, float FOV, float Shake = 0.15f, bool bOnCar = false)
	{
		FWRSeqCam C; C.T = T; C.P0 = P0; C.P1 = P1; C.L0 = L0; C.L1 = L1; C.FOV0 = C.FOV1 = FOV; C.Shake = Shake; C.bOnCar = bOnCar;
		C.Focus = FMath::Max(120.f, (float)FVector::Dist(P0, L0));
		return S.Cams[S.Cams.Add(C)];
	}
	/** Stands still, with everything sharp from front to back: what matters may be small and far behind. */
	FWRSeqCam& MoStill(FWRSeqCam& C) { C.P1 = C.P0; C.L1 = C.L0; C.Shake = 0.f; C.Stop = 11.f; return C; }
	/** Stands still, and after Wait seconds the lens slowly closes in. The camera itself does not move. */
	FWRSeqCam& MoZoom(FWRSeqCam& C, float Wait, float FOV) { MoStill(C); C.Wait = Wait; C.FOV1 = FOV; return C; }
	void MoSlide(FWRSequence& S, USceneComponent* Comp, float T0, float T1, const FVector& A, const FVector& B, const FRotator& RA, const FRotator& RB)
	{
		FWRSeqMove M; M.T0 = T0; M.T1 = T1; M.Comp = Comp; M.A = A; M.B = B; M.RA = RA; M.RB = RB;
		S.Moves.Add(M);
	}
	void MoCue(FWRSequence& S, float T, TFunction<void()> Fn, bool bSound = false)
	{
		FWRSeqCue C; C.T = T; C.Fn = MoveTemp(Fn); C.bSound = bSound;
		S.Cues.Add(MoveTemp(C));
	}
	void MoFade(FWRSequence& S, float T0, float T1, float A0, float A1) { FWRSeqFade F; F.T0 = T0; F.T1 = T1; F.A0 = A0; F.A1 = A1; S.Fades.Add(F); }
	/** A place on the curve of four points that MoDrive takes, A from 0 to 1. */
	FVector MoBend(const TArray<FVector>& P, double A) { const double B = 1. - A; return P[0] * (B * B * B) + P[1] * (3. * B * B * A) + P[2] * (3. * B * A * A) + P[3] * (A * A * A); }
	/**
	 * Something that drives a curve: it gets under way over the first part. If the scene ends with it, it is still rolling, otherwise it brakes and stands.
	 * The nose, or in reverse the tail, points along the road. bRocks: it dips, leans and slides as it goes; the party's own car does that by itself (TickCabin). bRolls: it does not stop where it ends, it drives out of sight there.
	 */
	void MoDrive(FWRSequence& S, USceneComponent* Comp, float T0, float T1, const TArray<FVector>& Curve, bool bReverse = false, bool bRocks = false, bool bRolls = false)
	{
		if (!Comp || Curve.Num() < 4) { return; }
		TArray<FVector> Way; // four points make a curve, any more are straight on from there
		for (int32 i = 0; i <= 40; ++i)
		{
			Way.Add(MoBend(Curve, i / 40.));
		}
		for (int32 i = 4; i < Curve.Num(); ++i) { Way.Add(Curve[i]); }
		float Long = 0.f;
		for (int32 i = 1; i < Way.Num(); ++i) { Long += (float)FVector::Dist(Way[i - 1], Way[i]); }
		const FVector First = Curve[1] - Curve[0];
		const float Begin = (float)(First.Size2D() > 1. ? First : Way[1] - Way[0]).Rotation().Yaw;
		TWeakObjectPtr<USceneComponent> W = Comp;
		const TFunction<void(float)> Before = S.Tick;
		const bool bOn = bRolls || T1 >= S.Length - 0.1f; // words may keep the last picture longer than it was made for: it does not stop in the road then
		const auto Place = [Way, Begin, Long, T0, T1, bReverse, bOn](float T, FVector& At, float& Yaw)
		{
			const float U = FMath::Clamp((T - T0) / (T1 - T0), 0.f, bOn ? 9.f : 1.f), Up = 0.45f, Stops = bOn ? 0.f : 0.3f; // these parts of the time to get up to speed, and to brake
			float Left = Long * (U < Up ? U * U / (2.f * Up) : U - Up * 0.5f - (U > 1.f - Stops && !bOn ? FMath::Square(U - 1.f + Stops) / (2.f * Stops) : 0.f)) / (1.f - Up * 0.5f - Stops * 0.5f);
			int32 i = 1;
			for (; i < Way.Num() - 1; ++i) { const float L = (float)FVector::Dist(Way[i - 1], Way[i]); if (Left <= L) { break; } Left -= L; }
			const FVector Leg = Way[i] - Way[i - 1];
			const double L = FMath::Max(0.01, Leg.Size());
			// the nose comes round evenly: at every point of the curve it is half way between the piece before and the piece after
			const auto Turned = [&Way, Begin](int32 k) { const float A = (float)(Way[FMath::Max(1, k)] - Way[FMath::Max(1, k) - 1]).Rotation().Yaw; return k < 1 ? Begin : k + 1 >= Way.Num() ? A : A + FRotator::NormalizeAxis((float)(Way[k + 1] - Way[k]).Rotation().Yaw - A) * 0.5f; };
			const float Y0 = Turned(i - 1), Y1 = Turned(i), K = FMath::Clamp((float)(Left / L), 0.f, 1.f), Far = bOn && i == Way.Num() - 1 ? FMath::Max(K, (float)(Left / L)) : K;
			At = Way[i - 1] + Leg * (double)Far; Yaw = Y0 + FRotator::NormalizeAxis(Y1 - Y0) * K + (bReverse ? 180.f : 0.f);
		};
		// on its springs: the whole drive is gone through beforehand, so that a scene that is skipped ends as one that is watched
		TArray<FWRSprings> Rides;
		if (bRocks)
		{
			FWRSprings Q; FVector At; float Yaw;
			for (int32 i = 0; i <= FMath::Min(3600, FMath::CeilToInt32((T1 - T0 + 2.5f) * 60.f)); ++i) { Place(T0 + i / 60.f, At, Yaw); Q.Tick(MoFlat(At), Yaw, 1.f / 60.f); Rides.Add(Q); }
		}
		const TFunction<void(float)> Drive = [W, Place, Rides, T0](float T)
		{
			USceneComponent* C = W.Get();
			if (!C || T < T0) { return; }
			FVector At; float Yaw;
			Place(T, At, Yaw);
			const float R = (T - T0) * 60.f; const int32 i = FMath::Clamp((int32)R, 0, FMath::Max(0, Rides.Num() - 2));
			if (Rides.Num() < 2) { C->SetWorldLocationAndRotation(At, FRotator(0, Yaw, 0)); return; }
			const FWRSprings& Q0 = Rides[i]; const FWRSprings& Q1 = Rides[i + 1];
			const float K = FMath::Clamp(R - i, 0.f, 1.f), Pitch = FMath::Lerp(Q0.Pitch, Q1.Pitch, K), Roll = FMath::Lerp(Q0.Roll, Q1.Roll, K);
			C->SetWorldLocationAndRotation(At, FRotator(Pitch, Yaw + FMath::Lerp(Q0.Slip, Q1.Slip, K), Roll));
			AWRDirector::TurnWheels(C, FTransform(FRotator(Pitch, 0, Roll), FVector::ZeroVector), FTransform::Identity, FMath::Lerp(Q0.Rolled, Q1.Rolled, K), FMath::Lerp(Q0.Steer, Q1.Steer, K));
		};
		S.Tick = [Before, Drive](float T) { if (Before) { Before(T); } Drive(T); };
		MoCue(S, FMath::Min(T1, S.Length - 0.001f), [Drive, T1]() { Drive(T1); }); // where it ends, also when it is skipped
	}
	void MoOpenAndClose(FWRSequence& S, float Out = 0.6f) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); MoFade(S, S.Length - Out, S.Length, 0.f, 1.f); }

	// ---------- the raid: where the five of them get out, how they get round their cars, where they wait, and where they stand when they have come closer

	const float MoDoor[5][2] = { { 800, 70 }, { 960, -130 }, { 690, 345 }, { 965, -395 }, { 830, 345 } };
	const float MoNose[5][2] = { { 540, 70 }, { 690, -130 }, { 500, 345 }, { 690, -395 }, { 520, 345 } };
	const float MoWait[5][2] = { { 605, 50 }, { 700, -125 }, { 505, 205 }, { 690, -400 }, { 615, 385 } };
	const float MoNear[5][2] = { { 405, 30 }, { 500, -95 }, { 520, 150 }, { 575, -215 }, { 490, 285 } };

	/** They slept in the car and have got out of it: beside it, on the side of the road. The player first. */
	void MoGetOut(FWRHold& H)
	{
		H.bOut = true;
		H.Spots = { FVector(360, -250, 0), FVector(490, -84, 0), FVector(612, -224, 0), FVector(338, -34, 0), FVector(720, -88, 0), FVector(498, 22, 0), FVector(813, -186, 0), FVector(250, 60, 0) };
	}

	/** Which way a stranger comes to where they sleep: where there is a way in, and nothing stands in it. */
	FVector MoWayIn(const FString& Stage)
	{
		return (Stage == TEXT("night_car") ? FVector(0.82f, -0.57f, 0) : (Stage == TEXT("town_street") ? FVector(0.98f, -0.2f, 0) : (Stage == TEXT("cabin") ? FVector(-0.35f, -0.94f, 0) : FVector(0.3f, 0.95f, 0)))).GetSafeNormal();
	}

	// ---------- what the players do

	FMoKey& MoAdd(FMoPlayer& P, FMoKey::EKind Kind, float T) { FMoKey K; K.Kind = Kind; K.T = T; return P.Keys[P.Keys.Add(K)]; }
	void MoPlace(FMoPlayer& P, float T, const FVector2D& At, float Yaw) { FMoKey& K = MoAdd(P, FMoKey::Place, T); K.Path.Add(At); K.Yaw = Yaw; }
	void MoGo(FMoPlayer& P, float T, const TArray<FVector2D>& Path, float Speed = 105.f, bool bRun = false) { FMoKey& K = MoAdd(P, FMoKey::Go, T); K.Path = Path; K.Speed = Speed; K.bRun = bRun; }
	void MoFace(FMoPlayer& P, float T, float Yaw, float Over = 0.9f) { FMoKey& K = MoAdd(P, FMoKey::Face, T); K.Yaw = Yaw; K.Over = Over; }
	void MoStop(FMoPlayer& P, float T) { MoAdd(P, FMoKey::Stop, T); }
	void MoAct(FWRMoment& M, FMoPlayer& P, float T, const TCHAR* Name, bool bHold = false, float In = 0.35f, float Rate = 1.f, bool bMirror = false)
	{
		const FMoMove Move = M.Find(Name);
		if (!Move.IsValid()) { return; }
		FMoKey& K = MoAdd(P, FMoKey::Act, T);
		K.Move = Move; K.Name = Name; K.bHold = bHold; K.In = In; K.Rate = Rate; K.bMirror = bMirror; K.bLoop = M.Moves[Name][TEXT("loop")].B();
	}
	/** All keys in order. Whatever they do on being put somewhere begins with it: a frame between the two shows them on their feet. */
	void MoSettle(FMoPlayer& P)
	{
		P.Keys.StableSort([](const FMoKey& X, const FMoKey& Y) { return X.T < Y.T; });
		float Put = -1.e6f;
		for (FMoKey& K : P.Keys)
		{
			if (K.Kind == FMoKey::Place) { Put = K.T; }
			else if (K.Kind == FMoKey::Act && K.T - Put < 0.03f) { K.T = Put; }
		}
	}
	/** When somebody who sets off at T with this speed gets there. */
	float MoArrive(float T, const FVector2D& From, const TArray<FVector2D>& Path, float Speed)
	{
		float Len = 0.f; FVector2D At = From;
		for (const FVector2D& P : Path) { Len += (float)FVector2D::Distance(At, P); At = P; }
		return T + Len / Speed + 0.5f;
	}

}

#include "WRSteps.inl"

namespace
{
	/** Along a way of straight pieces with its corners cut a little, by how far they have come. Heading: which way it goes there. */
	FVector2D MoAlong(const FVector2D& From, const TArray<FVector2D>& Path, float Done, float& Heading)
	{
		FVector2D A = From, Start = From;
		for (int32 i = 0; i < Path.Num(); ++i)
		{
			const FVector2D B = Path[i], Way = B - A;
			const float L = FMath::Max(0.01f, (float)Way.Size());
			const bool bNext = i + 1 < Path.Num();
			const float After = bNext ? (float)FVector2D::Distance(B, Path[i + 1]) : 0.f, Before = (float)FVector2D::Distance(Start, B);
			const float Cut = bNext ? FMath::Min(45.f, 0.45f * FMath::Min(Before, After)) : 0.f; // from here before the corner to here behind it on a bow
			if (bNext && Cut > 1.f && Done > L - Cut && Done < L + Cut)
			{
				const FVector2D P0 = B - Way * (double)(Cut / L), P2 = B + (Path[i + 1] - B) * (double)(Cut / FMath::Max(0.01f, After));
				const double U = (Done - L + Cut) / (2.f * Cut);
				const FVector2D On = (B - P0) * (1. - U) + (P2 - B) * U;
				Heading = MoYaw(FVector2D::ZeroVector, On);
				return P0 * ((1. - U) * (1. - U)) + B * (2. * U * (1. - U)) + P2 * (U * U);
			}
			if (Done <= L || !bNext) { if (Way.Size() > 0.01) { Heading = MoYaw(A, B); } return A + Way * (double)(FMath::Min(Done, L) / L); }
			Done -= L; Start = A = B;
		}
		return From;
	}

	/** What the keys say about somebody at a time: where, which way round, how fast, and the movements. */
	struct FMoAt { FVector2D Pos; float Yaw = 0.f, Gone = 0.f, Pace = 0.f, ActEnd = 0.f, WasEnd = 0.f, Set = 0.f; bool bRun = false; const FMoKey* Act = nullptr; /** The movement before this one, and when it ends. */ const FMoKey* Was = nullptr; };
	FMoAt MoReadKeys(const FMoPlayer& P, float T)
	{
		FMoAt R; R.Pos = P.At; R.Yaw = P.Yaw; R.Gone = P.Gone;
		for (const FMoKey& K : P.Keys)
		{
			const float G = T - K.T;
			if (G < 0.f) { break; }
			if (K.Kind == FMoKey::Place) { R.Pos = K.Path[0]; R.Yaw = K.Yaw; R.Pace = 0.f; R.Act = R.Was = nullptr; }
			else if (K.Kind == FMoKey::Face)
			{
				// they step round, they do not spin on their heels: not faster than feet can follow
				const float By = FRotator::NormalizeAxis(K.Yaw - R.Yaw), Over = FMath::Max(K.Over, FMath::Abs(By) / 140.f);
				R.Yaw += By * MoEase(G / FMath::Max(0.05f, Over));
			}
			else if (K.Kind == FMoKey::Act) { R.Was = R.Act; R.WasEnd = R.ActEnd; R.Act = &K; R.ActEnd = (K.bHold || K.bLoop) ? 1.e6f : K.T + K.Move->Length / K.Rate; }
			else if (K.Kind == FMoKey::Stop) { R.ActEnd = FMath::Min(R.ActEnd, K.T + 0.6f); }
			else
			{
				if (R.Act) { R.ActEnd = FMath::Min(R.ActEnd, K.T + 0.5f); } // nobody slides along in the middle of a movement
				float Len = 0.f; FVector2D From = R.Pos;
				for (const FVector2D& Pt : K.Path) { Len += (float)FVector2D::Distance(From, Pt); From = Pt; }
				float Heading = R.Yaw;
				MoAlong(R.Pos, K.Path, 0.f, Heading);
				const float By = FRotator::NormalizeAxis(Heading - R.Yaw) * MoEase(Len / 60.f); // a step to the side is made without turning all the way
				// speeds up and slows down over half a second each. Whoever has to turn first gets going more slowly, walks a little faster for it and is there at the same time
				const float Cruise = Len / K.Speed, Slow = FMath::Min(0.5f, Cruise), All = Cruise + Slow;
				const float Round = FMath::Max(K.bRun ? 0.25f : 0.45f, FMath::Abs(By) / (K.bRun ? 260.f : 120.f));
				const float Up = K.bRun ? Slow : FMath::Clamp(FMath::Min(Round, 2.f * (All - Cruise / 1.25f) - Slow), Slow, FMath::Max(Slow, All - Slow));
				const float Top = Len / FMath::Max(0.01f, All - 0.5f * (Up + Slow));
				float Done;
				if (G < Up) { R.Pace = G / FMath::Max(0.01f, Up); Done = 0.5f * G * R.Pace; }
				else if (G < All - Slow) { R.Pace = 1.f; Done = G - 0.5f * Up; }
				else if (G < All) { R.Pace = (All - G) / FMath::Max(0.01f, Slow); Done = All - 0.5f * (Up + Slow) - 0.5f * (All - G) * R.Pace; }
				else { R.Pace = 0.f; Done = All - 0.5f * (Up + Slow); }
				R.bRun = K.bRun; R.Set = K.T;
				const float Far = FMath::Clamp(Done * Top, 0.f, Len);
				R.Gone += Far;
				if (Len > 1.f)
				{
					const float First = Heading;
					R.Pos = MoAlong(R.Pos, K.Path, Far, Heading);
					R.Yaw += By * MoEase(G / Round) + FRotator::NormalizeAxis(Heading - First);
				}
				else { R.Pos = From; }
			}
		}
		return R;
	}

	/** The whole way of somebody, made anew when the keys have changed. Everything in it is measured from Zero, so that a boat can carry it along. */
	const FMoWay& MoWayOf(const FMoPlayer& P, FVector2D& Zero)
	{
		Zero = P.At;
		for (const FMoKey& K : P.Keys) { if (K.Kind == FMoKey::Place) { Zero = K.Path[0]; break; } if (K.Kind == FMoKey::Go) { break; } }
		uint32 Key = 2166136261u;
		const auto Add = [&Key](double V) { Key = (Key ^ (uint32)FMath::RoundToInt32(V * 8.)) * 16777619u; };
		Add(P.Yaw); Add(P.At.X - Zero.X); Add(P.At.Y - Zero.Y); Add(P.Gait.IsValid() ? P.Stride : P.ClipStride); Add(P.Lies); Add(P.Tired * 16.); Add(P.Hurt * 16.);
		if (P.bStood) { for (int32 f = 0; f < 2; ++f) { Add(P.StoodAt[f].X - Zero.X); Add(P.StoodAt[f].Y - Zero.Y); Add(P.StoodYaw[f]); } }
		float T0 = P.bStood ? 0.f : 1.e6f, T1 = P.bStood ? 1.f : -1.e6f;
		FVector2D Was = P.At;
		for (const FMoKey& K : P.Keys)
		{
			Add(K.Kind); Add(K.T * 16.); Add(K.Speed); Add(K.Yaw); Add(K.Over * 16.);
			for (const FVector2D& Pt : K.Path) { Add(Pt.X - Zero.X); Add(Pt.Y - Zero.Y); }
			if (K.Kind == FMoKey::Act || K.Kind == FMoKey::Stop) { continue; }
			T0 = FMath::Min(T0, K.T);
			float Len = 0.f;
			if (K.Kind == FMoKey::Place) { Was = K.Path[0]; }
			else { for (const FVector2D& Pt : K.Path) { Len += (float)FVector2D::Distance(Was, Pt); Was = Pt; } }
			T1 = FMath::Max(T1, K.T + FMath::Max(K.Over, 2.5f) + (K.Kind == FMoKey::Go ? (Len + 100.f) / FMath::Max(10.f, K.Speed) : 0.f));
		}
		if (P.Way.IsValid() && P.Way->Key == Key) { return *P.Way; }
		P.Way = MakeShared<FMoWay>();
		FMoWay& W = *P.Way;
		W.Key = Key;
		if (T1 < T0) { return W; } // they never move
		W.T0 = T0 = FMath::Max(T0, -30.f) - 0.5f;
		const int32 N = FMath::Clamp((int32)((T1 + 1.f - T0) * MoStepRate) + 2, 2, 9000);
		W.Pos.SetNum(N); W.Yaw.SetNum(N); W.Speed.SetNum(N); W.Phase.SetNum(N);
		TArray<uint8> Runs;
		TArray<int32> Puts; Puts.Add(0);
		TArray<float> When; When.Add(-1.e6f);
		for (int32 i = 0; i < N; ++i)
		{
			const FMoAt R = MoReadKeys(P, T0 + i / MoStepRate + 0.0002f); // a hair later, so that a sample on a key is after it
			W.Pos[i] = R.Pos - Zero; W.Yaw[i] = i ? W.Yaw[i - 1] + FRotator::NormalizeAxis(R.Yaw - W.Yaw[i - 1]) : R.Yaw; Runs.Add(R.bRun && R.Pace > 0.f ? 1 : 0);
		}
		for (const FMoKey& K : P.Keys) { if (K.Kind == FMoKey::Place) { const int32 i = FMath::CeilToInt32((K.T - T0) * MoStepRate - 0.003f); if (i > Puts.Last() && i < N) { Puts.Add(i); When.Add(K.T); } } }
		Puts.Add(N);
		for (int32 s = 0; s + 1 < Puts.Num(); ++s)
		{
			const int32 A = Puts[s], B = Puts[s + 1];
			for (int32 i = A; i < B; ++i)
			{
				const int32 X = FMath::Max(A, i - 1), Y = FMath::Min(B - 1, i + 1);
				W.Speed[i] = Y > X ? (float)FVector2D::Distance(W.Pos[X], W.Pos[Y]) * MoStepRate / (Y - X) : 0.f;
			}
			// nobody turns faster than their feet can follow, or walks on sideways once they look elsewhere: that turn waits until they are nearly there
			for (int32 i = A + 1; i < B; ++i)
			{
				const float YawWas = W.Yaw[i - 1], Most = (Runs[i] ? 330.f : 160.f) / MoStepRate;
				float To = W.Yaw[i];
				if (W.Speed[i] > 30.f)
				{
					const float Way = MoYaw(W.Pos[i - 1], W.Pos[i]), Off = FRotator::NormalizeAxis(To - Way);
					if (FMath::Abs(FRotator::NormalizeAxis(YawWas - Way)) < 40.f && FMath::Abs(Off) > 35.f) { To -= Off - FMath::Clamp(Off, -35.f, 35.f); }
				}
				W.Yaw[i] = YawWas + FMath::Clamp(To - YawWas, -Most, Most);
			}
			MoEven(W.Yaw, A, B, 4); MoEven(W.Yaw, A, B, 3); // a turn starts and ends softly, also where one runs into the next
			FMoStretch& S = W.Stretches.AddDefaulted_GetRef();
			S.First = A; S.From = When[s];
			MoPutSteps(W, S, B, P, P.bStood && s == 0 ? &P : nullptr, Zero, P.Gait.IsValid() ? FMath::Max(20.f, P.Stride) : P.ClipStride, P.Gait.IsValid() ? FMath::Max(20.f, P.Stride) / FMath::Max(0.1f, P.Gait->Length) : P.ClipSpeed);
			W.bMoves |= P.bStood;
			for (int32 i = A + 1; i < B && !W.bMoves; ++i) { W.bMoves = W.Speed[i] > 1.f || FMath::Abs(W.Yaw[i] - W.Yaw[A]) > 1.f; }
		}
		return W;
	}

	/** Whether a movement leaves somebody standing on their own feet at that moment, 1 or 0 or on the way between: then the feet stay where they have put them. */
	float MoOnFeet(const FWRMove& M, float T)
	{
		const FVector L = M.At(FWRMove::FootL, T), R = M.At(FWRMove::FootR, T), H = M.At(FWRMove::Hips, T);
		const float Off = FMath::Max3((float)FVector::Dist(L, FVector(12, 2, 9)), (float)FVector::Dist(R, FVector(-13, -3, 9)), (float)FMath::Abs(H.Y) * 0.8f + FMath::Max(0.f, 88.f - (float)H.Z));
		return 1.f - FMath::SmoothStep(5.f, 14.f, Off);
	}

	/** Everything about somebody at time T, worked out from the start. */
	const FMoKey* MoStateAt(const FMoPlayer& P, float T, const FMoMove& Run, FVector2D& Pos, float& Yaw, float& Gone, FWRMoveState& St)
	{
		const FMoAt R = MoReadKeys(P, T);
		Pos = R.Pos; Yaw = R.Yaw; Gone = R.Gone;
		const float Pace = R.Pace, ActEnd = R.ActEnd, WasEnd = R.WasEnd, Set = R.Set; // Set: when they set off
		const bool bRun = R.bRun;
		const FMoKey* Act = R.Act;
		const FMoKey* Was = R.Was;
		float Phase = 0.f, Walks = FMath::SmoothStep(0.f, 0.8f, Pace), Arms = 1.f, LimpIn = 0.f;
		FVector2D Zero;
		const FMoWay& W = MoWayOf(P, Zero);
		if (W.bMoves)
		{
			const int32 N = W.Pos.Num();
			const float At = FMath::Clamp((T - W.T0) * MoStepRate, 0.f, N - 1.001f);
			int32 s = W.Stretches.Num() - 1;
			while (s > 0 && W.Stretches[s].From > T) { --s; }
			const FMoStretch& S = W.Stretches[s];
			const int32 A = S.First, B = (s + 1 < W.Stretches.Num() ? W.Stretches[s + 1].First : N) - 1;
			const auto Of = [A, B](const TArray<float>& V, float I) { I = FMath::Clamp(I, (float)A, (float)B); const int32 i = FMath::Min((int32)I, FMath::Max(A, B - 1)); return i >= B ? V[B] : FMath::Lerp(V[i], V[i + 1], I - i); };
			Yaw = Of(W.Yaw, At); Phase = Of(W.Phase, At);
			const float Speed = Of(W.Speed, At);
			Walks = FMath::SmoothStep(4.f, 48.f, Of(W.Speed, At + 2.f));
			float Air[2], Feet = 0.f;
			const FVector2D Here = Pos - Zero, Ahead = MoAhead(Yaw), Left = MoLeft(Yaw);
			for (int32 f = 0; f < 2; ++f)
			{
				FVector2D Foot; float FootYaw, High, Heel;
				MoFoot(S, f, FMath::Max(At, (float)A) / MoStepRate, Foot, FootYaw, High, Heel, Air[f], Here, P);
				const FVector2D D = Foot - Here;
				St.Foot[f] = FVector(D | Left, D | Ahead, High);
				St.FootYaw[f] = FootYaw - Yaw; St.FootHeel[f] = Heel;
				Feet += 0.5f * (FootYaw - Yaw);
			}
			St.Feet = T < P.InCar ? 0.f : 1.f;
			// the eyes are there first, then the shoulders; the hips wait for the feet. Somebody asleep on their feet looks at nothing
			const float Eyes = P.Gait.IsValid() ? 0.35f : 1.f;
			St.TurnHead = FMath::Clamp((Of(W.Yaw, At + 0.42f * MoStepRate) - Yaw) * Eyes, -55.f, 55.f);
			St.TurnChest = FMath::Clamp((Of(W.Yaw, At + 0.2f * MoStepRate) - Yaw) * 0.6f * Eyes, -22.f, 22.f);
			St.TurnHips = FMath::Clamp(Feet * 0.55f, -24.f, 24.f);
			St.Sway = FVector(2.6f * (Air[1] - Air[0]), 0, -1.2f * FMath::Max(Air[0], Air[1])) * (1.f - Walks);
			// short steps carry the hips higher than the long ones of the walk that is played
			const float Full = P.Gait.IsValid() ? P.Stride : P.ClipStride, Usual = P.Gait.IsValid() ? P.Stride / FMath::Max(0.1f, P.Gait->Length) : P.ClipSpeed;
			const auto Low = [](float Stride) { const float Reach = FMath::Min(60.f, 0.5f * MoOnGround * Stride); return 88.f - FMath::Sqrt(88.f * 88.f - Reach * Reach); };
			St.Sway.Z += 0.65f * Walks * (Low(Full) - Low(MoStrideAt(Speed, Full, Usual)));
			if (Walks > 0.f)
			{
				// what weighs on them: the body goes over the foot that stands, wider in deep snow; it falls onto a leg that hurts and is quickly off it again
				const float Deep = MoDeep(P), Bad = FMath::Abs(P.Hurt), Way = P.Hurt < 0.f ? 1.f : -1.f, On = P.Hurt == 0.f ? 0.f : Air[P.Hurt < 0.f ? 1 : 0];
				St.Sway += FVector((1.6f * Deep + 1.f * P.Tired) * (Air[1] - Air[0]) + 3.2f * Bad * Way * On, 0, -2.6f * Bad * On) * Walks;
				LimpIn = -Way * 5.f * Bad * On * Walks;
			}
			Arms = P.Gait.IsValid() ? 1.f : FMath::Clamp(0.45f + 0.6f * Speed / Usual, 0.6f, 1.f); // whoever goes slowly swings them less
			St.LeanOn = FMath::Clamp((Of(W.Speed, At + 5.f) - Of(W.Speed, At - 5.f)) * 3.f / 65.f, -5.f, 6.f);
			St.LeanIn = FMath::Clamp(Speed * (Of(W.Yaw, At + 4.f) - Of(W.Yaw, At - 4.f)) * (MoStepRate / 8.f) / 2300.f, -7.f, 7.f) + LimpIn;
		}
		St.WalkTime = Phase; St.Strides = P.ClipStrides;
		St.WalkWeight = Walks * Arms * (1.f - 0.25f * P.Tired);
		St.Cold = P.Gait.IsValid() ? 0.f : P.Cold; // asleep they do not feel it
		St.Droop = FMath::Clamp(0.45f * MoDeep(P) * Walks + 0.8f * P.Tired + 0.35f * FMath::Abs(P.Hurt), 0.f, 1.f) * (P.Gait.IsValid() ? 0.3f : 1.f);
		St.Clock = T + P.Phase;
		St.IdleTime = St.Clock * (0.88f + 0.02f * FMath::Fmod(P.Phase, 5.f));
		const FMoKey* Doing = nullptr;
		if (Act)
		{
			const float M = (T - Act->T) * Act->Rate;
			St.Move = Act->Move;
			St.MoveTime = Act->bLoop ? FMath::Fmod(M, Act->Move->Length) : FMath::Min(M, Act->Move->Length);
			St.bMirror = Act->bMirror;
			St.MoveWeight = (Act->In > 0.f ? MoEase((T - Act->T) / Act->In) : 1.f) * (1.f - MoEase((T - ActEnd + 0.6f) / 0.6f));
			if (St.MoveWeight > 0.f) { Doing = Act; }
			// from one movement into the next, not by way of standing up straight: whoever sits stays seated
			if (Was && T < Act->T + Act->In)
			{
				const float Q = (T - Was->T) * Was->Rate;
				St.Hold = Was->Move; St.bHoldMirror = Was->bMirror; St.bHoldOnce = true;
				St.HoldTime = Was->bLoop ? FMath::Fmod(Q, Was->Move->Length) : FMath::Min(Q, Was->Move->Length);
				St.HoldWeight = 1.f - MoEase((T - WasEnd + 0.6f) / 0.6f);
			}
		}
		const FMoMove& Own = P.Gait.IsValid() ? P.Gait : Run;
		bool bOwn = false;
		if (Own.IsValid() && (bRun ? Pace > 0.f : P.Gait.IsValid() && Walks > 0.f))
		{
			const float Long = P.Gait.IsValid() ? FMath::Max(1.f, P.Stride) : MoRunStride;
			const float Stride = (P.Gait.IsValid() && !bRun ? Phase - FMath::FloorToFloat(Phase) : FMath::Fmod(Gone, Long) / Long) * Own->Length, Much = P.Gait.IsValid() && !bRun ? Walks : FMath::SmoothStep(0.f, 0.6f, Pace);
			if (bRun) { St.Feet *= 1.f - Much; St.Sway = St.Sway * (1.f - Much); }
			if (Act && Act->T > Set && St.MoveWeight > 0.f) { St.Hold = Own; St.bHoldMirror = false; St.bHoldOnce = false; St.HoldTime = Stride; St.HoldWeight = Much; } // it begins while they still run: out of the run, not after it
			else { bOwn = true; if (Act && St.MoveWeight > 0.f) { St.Hold = St.Move; St.HoldTime = St.MoveTime; St.HoldWeight = St.MoveWeight; St.bHoldMirror = St.bMirror; St.bHoldOnce = !Act->bLoop; } St.Move = Own; St.bMirror = false; St.MoveTime = Stride; St.MoveWeight = Much; Doing = nullptr; }
		}
		// a movement that kneels, sits or lies down has its own places for the feet
		if (St.Feet > 0.f || P.Snow > 0.f)
		{
			if (St.Hold.IsValid() && St.Hold.Get() != Own.Get() && St.Hold.Get() != Run.Get()) { St.Stands *= FMath::Lerp(1.f, MoOnFeet(*St.Hold, St.HoldTime), St.HoldWeight * (1.f - St.MoveWeight)); }
			if (St.Move.IsValid() && !bOwn) { St.Stands *= FMath::Lerp(1.f, MoOnFeet(*St.Move, St.MoveTime), St.MoveWeight); const float Busy = 1.f - 0.6f * St.MoveWeight; St.TurnHead *= Busy; }
			St.Feet *= St.Stands;
		}
		return Doing;
	}

	/** Where a hand is: the bone, or for a figure of basic shapes about where a hand would be. */
	FVector MoHand(const FMoPlayer& P, bool bLeft, bool bRaised)
	{
		if (const USkeletalMeshComponent* Base = P.Base.Get()) { return Base->GetBoneLocation(bLeft ? TEXT("hand_l") : TEXT("hand_r")); }
		return P.Fig->GetComponentTransform().TransformPosition(FVector(bRaised ? 30 : 12, bLeft ? -6 : 30, bRaised ? 168 : 80));
	}

	void MoSounds(UWRAudio* Audio)
	{
		if (!Audio || Audio->HasSound(TEXT("mo_horn"))) { return; }
		const auto Make = [](float Seconds, TFunctionRef<float(float)> Fn) { TArray<float> B; B.SetNumUninitialized(FMath::RoundToInt32(Seconds * MoRate)); for (int32 i = 0; i < B.Num(); ++i) { B[i] = Fn((float)i / MoRate); } return B; };
		const auto Low = [](float& Y, float X, float Hz) { Y += (1.f - FMath::Exp(-2.f * PI * Hz / MoRate)) * (X - Y); return Y; };
		const auto Sin = [](float Hz, float T) { return FMath::Sin(2.f * PI * Hz * T); };
		uint32 Seed = 91;
		const auto Noise = [&Seed]() { Seed = Seed * 1664525u + 1013904223u; return ((Seed >> 8) & 0xFFFF) / 32768.f - 1.f; };
		{
			// our own horn, from inside the car: two notes, held for three seconds, and what comes back from the hills
			float Y = 0.f;
			const auto Note = [&](float T) { float V = 0.f; if (T < 0.f || T > 3.f) { return 0.f; } for (int32 h = 1; h <= 7; ++h) { V += (Sin(412.f * h, T) + 0.9f * Sin(508.f * h, T)) / (0.6f * h + 0.4f); } return V * FMath::Min(1.f, FMath::Min(T / 0.02f, (3.f - T) / 0.05f)); };
			TArray<float> B = Make(7.f, [&](float T) { return Low(Y, FMath::Clamp(Note(T) * 0.6f, -1.3f, 1.3f) + 0.16f * Note(T - 1.1f) + 0.09f * Note(T - 2.3f) + 0.05f * Note(T - 3.7f), 2200.f); });
			Audio->Add(TEXT("mo_horn"), B, 0.85f);
		}
		{
			// tyres turning on ice: a whine that climbs and falls and does not bite
			float Y = 0.f, Z = 0.f;
			TArray<float> B = Make(4.f, [&](float T)
			{
				const float Up = FMath::Min(1.f, T / 0.5f) * FMath::Min(1.f, (4.f - T) / 0.4f), Hz = 150.f + 60.f * FMath::Sin(T * 2.6f) + 25.f * FMath::Sin(T * 7.1f);
				Z += Hz / MoRate;
				return Up * (0.5f * FMath::Sin(2.f * PI * Z) + 0.3f * FMath::Sin(4.f * PI * Z) + 1.6f * Low(Y, Noise(), 900.f));
			});
			Audio->Add(TEXT("mo_spin"), B, 0.6f);
		}
		{
			// a bare hand on a car roof, heard from inside
			float Y = 0.f;
			TArray<float> B = Make(0.4f, [&](float T) { return Low(Y, Noise(), 420.f) * 1.4f * FMath::Exp(-T * 55.f) + (Sin(98.f, T) + 0.5f * Sin(161.f, T)) * FMath::Exp(-T * 18.f) * FMath::Min(1.f, T / 0.002f); });
			Audio->Add(TEXT("mo_pat"), B, 0.75f);
		}
		{
			// knuckles on the outside of a wooden wall
			float Y = 0.f;
			TArray<float> B = Make(0.5f, [&](float T) { return Low(Y, Noise(), 700.f) * 1.6f * FMath::Exp(-T * 70.f) + (Sin(142.f, T) + 0.6f * Sin(233.f, T) + 0.25f * Sin(410.f, T)) * FMath::Exp(-T * 24.f); });
			Audio->Add(TEXT("mo_knock"), B, 0.7f);
		}
		{
			// a match: the scrape, the flare, and then hardly anything
			float Y = 0.f;
			TArray<float> B = Make(1.4f, [&](float T) { const float N = Noise(); return (N - Low(Y, N, 1600.f)) * (T < 0.16f ? 0.35f : 0.9f * FMath::Exp(-(T - 0.16f) * 5.f) + 0.03f); });
			Audio->Add(TEXT("mo_match"), B, 0.5f);
		}
		{
			// a steel nib on heavy paper: down, and up
			float Y = 0.f;
			TArray<float> B = Make(0.7f, [&](float T) { const float N = Noise(), E = T < 0.14f ? 0.5f : (T > 0.22f && T < 0.5f ? 1.f - (T - 0.22f) * 2.f : 0.f); return (N - Low(Y, N, 2600.f)) * E; });
			Audio->Add(TEXT("mo_scratch"), B, 0.35f);
		}
	}
}

// ------------------------------------------------------------------ the players

/** Somebody who is not of the party. Real if the scene is; otherwise a figure of basic shapes. */
FMoPlayer* AWRDirector::AddPlayer(bool bReal, const FString& Name, const TCHAR* RealId, const TCHAR* Slot, const FVector& Loc, float Yaw, const FLinearColor& Coat, float Scale)
{
	TSharedPtr<FMoPlayer> P = MakeShared<FMoPlayer>();
	P->Name = Name;
	P->At = MoFlat(Loc); P->Z = (float)Loc.Z; P->Yaw = Yaw;
	P->Phase = 1.f + Moment->Players.Num() * 2.3f;
	if (bReal && WreckPeople[RealId].IsObj())
	{
		USceneComponent* G = AddGroup(Root, Loc, FRotator(0, Yaw, 0));
		G->SetRelativeScale3D(FVector(Scale));
		P->Fig = G;
		P->Base = AddRealPerson(G, RealId, P->Phase);
		ReadyPlayer(*P, RealId);
	}
	else
	{
		USceneComponent* F = AddFigure(Root, Loc, Coat, Scale);
		F->SetWorldRotation(FRotator(0, Yaw, 0));
		DressFigure(F, Slot);
		P->Fig = F;
	}
	Moment->Players.Add(P);
	return P.Get();
}

/** What makes somebody's walk hard: the snow of the place, and for the party what the rules say about them. */
void AWRDirector::WeighOn(FMoPlayer& P)
{
	// only where everything under them is snow; on ice, planks and floors nobody goes in
	const FString& At = MomentStage;
	const float Deep = At == TEXT("campfire") || At == TEXT("roadside") || At == TEXT("night_car") ? 6.f : At == TEXT("gas_stop") ? 4.f : At == TEXT("town_street") || At == TEXT("church_steps") ? 3.f : 0.f;
	P.Snow = P.Lies = Deep * FMath::Clamp(Tune(TEXT("move.snow"), 1.f), 0.f, 2.f);
	const float Much = FMath::Clamp(Tune(TEXT("move.worn"), 1.f), 0.f, 1.f);
	const FWRPerson* X = P.Who.IsEmpty() || !Game ? nullptr : Game->DebugPerson(P.Who);
	P.Cold = (P.Snow > 0.f ? 0.6f : 0.25f) * Much;
	if (!X) { return; }
	const bool bSick = X->Kind == TEXT("sick");
	P.Tired = Much * FMath::Clamp((X->bTired ? 0.6f : 0.f) + (X->Hunger >= 3 ? 0.25f : 0.f) + (bSick ? 0.4f * X->Health : 0.f), 0.f, 1.f);
	P.Hurt = X->Health && !bSick ? Much * (X->Health >= 2 ? 1.f : 0.6f) * (GetTypeHash(P.Who) % 2 ? 1.f : -1.f) : 0.f; // always the same leg
}

/** Puts the body of a real person under the control of the moment. */
void AWRDirector::ReadyPlayer(FMoPlayer& P, const FString& RealId)
{
	USkeletalMeshComponent* Base = P.Base.Get();
	if (!Base) { return; }
	UAnimSequence* Walk = MoLoad<UAnimSequence>(WreckPeople[RealId][TEXT("walk")].S());
	UAnimSequence* Idle = MoLoad<UAnimSequence>(WreckPeople[RealId][TEXT("idle")].S());
	if (Walk && Walk->GetPlayLength() > 0.f)
	{
		const float Speed = (float)Walk->ExtractRootMotionFromRange(0.0, Walk->GetPlayLength(), FAnimExtractContext()).GetTranslation().Size2D() / Walk->GetPlayLength();
		if (Speed > 20.f) { P.ClipSpeed = Speed; P.ClipStrides = FMath::Max(1, FMath::RoundToInt32(Speed * Walk->GetPlayLength() / 140.f)); P.ClipStride = Speed * Walk->GetPlayLength() / P.ClipStrides; const float Big = FMath::Max(0.1f, (float)Base->GetComponentScale().Z); P.ClipSpeed *= Big; P.ClipStride *= Big; }
	}
	WeighOn(P);
	Base->bPauseAnims = false;
	Base->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; // posed while hidden, so the first frame on screen is right
	Base->SetAnimInstanceClass(UWRMoveAnim::StaticClass());
	if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Setup(Walk, Idle); }
	// a movement may carry the body away from where the figure stands: without this it would be culled
	TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
	for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(WRPersonBounds); } }
}

/** Somebody of the party, from where they stand now. Null if they are not on their feet on the set. */
FMoPlayer* AWRDirector::BorrowPlayer(const FString& Who)
{
	if (!Moment.IsValid()) { return nullptr; }
	if (FMoPlayer* Known = Moment->Player(Who)) { return Known->bGivenBack ? nullptr : Known; }
	USceneComponent* Fig = Figures.FindRef(Who);
	if (!Fig) { return nullptr; }
	TSharedPtr<FMoPlayer> P = MakeShared<FMoPlayer>();
	P->Name = P->Who = Who;
	P->Fig = Fig;
	Fig->AttachToComponent(Root, FAttachmentTransformRules::KeepWorldTransform);
	Fig->SetWorldScale3D(FVector(1.0));
	Fig->SetVisibility(true, true);
	const FVector Now = Fig->GetComponentLocation();
	P->At = MoFlat(Now); P->Z = (float)Root->GetComponentLocation().Z; P->Yaw = (float)Fig->GetComponentRotation().Yaw;
	P->Phase = 1.f + (float)(GetTypeHash(Who) % 97) * 0.31f;
	if (bRealWreck && IsRealStage(MomentStage))
	{
		P->Base = RealBase.FindRef(Who).Get();
		RealSitting.Remove(Who);
		ReadyPlayer(*P, Who);
		if (Moment->T > 0.1f) { P->Snow = 0.f; P->SnowAt = Moment->T; } // they were standing there already, on top of it: they sink in as they begin to move
	}
	Moment->Players.Add(P);
	return P.Get();
}

TArray<FVector> AWRDirector::PartyPlaces(const FString& Stage, bool bGotOut)
{
	const FWRStageDef& D = Stages[Stage];
	const FSceneLook* Look = IsRealStage(Stage) ? SceneLooks.Find(Stage) : nullptr;
	const TArray<FString> Present = Game->GetPresentCompanions();
	FWRHold Outside;
	if (bGotOut) { MoGetOut(Outside); }
	TArray<FVector> Out;
	Out.Add(D.Origin + (bGotOut ? Outside.Spots[0] : D.PlayerSpot));
	for (int32 i = 0; i < Present.Num(); ++i)
	{
		// where they are put when the moment begins, which may not be where they are now
		if (bGotOut) { Out.Add(D.Origin + Outside.Spots[1 + i % (Outside.Spots.Num() - 1)]); continue; }
		const int32 k = CurStage == Stage ? SpotOf(Present[i]) : i;
		if (!D.Spots.IsValidIndex(k)) { Out.Add(D.Origin + D.PlayerSpot + FVector(0, 150, 0)); continue; }
		FVector P = D.Origin + D.Spots[k];
		if (const FVector2D* Sit = Look ? Look->Sits.Find(k) : nullptr) { P += FRotator(0, Sit->Y, 0).RotateVector(FVector(62, 0, 0)); }
		Out.Add(P);
	}
	return Out;
}

FMoPlayer* AWRDirector::NextTo(const FVector& Place)
{
	if (CurStage != MomentStage) { return nullptr; }
	const TArray<FString> Present = Game->GetPresentCompanions();
	const TArray<FVector> Places = PartyPlaces(MomentStage, Stages[MomentStage].bSeated);
	FString Best; FVector At = FVector::ZeroVector; double Near = 1.e9;
	for (int32 i = 0; i < Present.Num(); ++i)
	{
		const double Far = FVector::Dist2D(Places[i + 1], Place);
		if (Far < Near) { Near = Far; Best = Present[i]; At = Places[i + 1]; }
	}
	FMoPlayer* P = Best.IsEmpty() ? nullptr : BorrowPlayer(Best);
	if (P && P->Keys.Num() == 0) { P->At = MoFlat(At); }
	return P;
}

FWRShot AWRDirector::PickView(const FString& Stage, bool bGotOut, const TArray<TPair<FVector, FVector>>& Views, float FOV)
{
	const TArray<FVector> Places = PartyPlaces(Stage, bGotOut);
	const bool bCar = CarRoot && Game->HasCar();
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(IsRealStage(Stage), Front, Back, Seat, bTall);
	const FTransform Car = CarPlace(Stage);
	FWRShot Best; float BestFree = -1.f;
	for (const TPair<FVector, FVector>& V : Views)
	{
		const FVector Eye = V.Key, Way = (V.Value - V.Key).GetSafeNormal2D();
		const float Long = (float)FVector::Dist2D(V.Key, V.Value);
		float Free = 1.f;
		for (const FVector& P : Places)
		{
			// somebody near the camera, in the middle of what it sees
			const FVector To = P - Eye;
			const float Ahead = (float)(To.X * Way.X + To.Y * Way.Y), Aside = FMath::Abs((float)(To.X * -Way.Y + To.Y * Way.X));
			if (Ahead > -30.f && Ahead < 260.f) { Free = FMath::Min(Free, Aside / (55.f + 0.28f * FMath::Max(0.f, Ahead))); }
		}
		for (float D = 0.f; bCar && D < Long * 0.85f; D += 30.f)
		{
			const FVector P = Car.InverseTransformPosition(Eye + Way * D);
			if (P.X > Back - 40.f && P.X < Front + 40.f && FMath::Abs(P.Y) < (D < 60.f ? 170.f : 105.f)) { Free = FMath::Min(Free, 0.1f * D / Long); }
		}
		if (Free > BestFree) { BestFree = Free; Best.Pos = V.Key; Best.Look = V.Value; Best.FOV = FOV; }
		if (Free >= 1.f) { break; }
	}
	return Best;
}

USceneComponent* AWRDirector::AddPrint(const FVector& At, float Yaw, bool bLeft)
{
	USceneComponent* Print = AddGroup(Root, At, FRotator(0, Yaw, 0));
	const FLinearColor Rime(0.5f, 0.58f, 0.66f);
	const float X = bLeft ? -1.f : 1.f;
	AddShape(Print, Sphere, FVector(0, 0, -3), FRotator::ZeroRotator, FVector(0.085f, 0.004f, 0.09f), Rime, false, false);
	for (int32 i = 0; i < 4; ++i) { AddShape(Print, Sphere, FVector(X * (-3.3f + 2.2f * i), 0, 5.8f - 0.5f * FMath::Abs(i - 1.4f)), FRotator(X * 6.f * (i - 1.5f), 0, 0), FVector(0.017f, 0.004f, 0.085f), Rime, false, false); }
	AddShape(Print, Sphere, FVector(X * -5.4f, 0, -1.f), FRotator(X * -42, 0, 0), FVector(0.017f, 0.004f, 0.065f), Rime, false, false);
	Print->SetVisibility(false, true);
	return Print;
}

void AWRDirector::GiveBack(FMoPlayer& P)
{
	if (P.Who.IsEmpty() || P.bGivenBack) { return; }
	P.bGivenBack = true;
	BareFeet(P, false);
	if (USkeletalMeshComponent* Base = P.Base.Get())
	{
		TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
		for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(WRPersonBounds); } }
		PoseReal(Base, P.Who, false, false, (float)(GetTypeHash(P.Who) % 97) * 0.31f);
		RealSitting.Remove(P.Who);
	}
	if (USceneComponent* Fig = P.Fig.Get()) { Fig->SetWorldRotation(FRotator(0, Fig->GetComponentRotation().Yaw, 0)); }
}

bool AWRDirector::IsActing(const FString& Who) const
{
	const FMoPlayer* P = Moment.IsValid() ? Moment->Player(Who) : nullptr;
	return P && !P->Who.IsEmpty() && !P->bGivenBack;
}

void AWRDirector::StartMoment(const FString& EventId, const FString& Stage)
{
	ClearSeqProps();
	Moment = MakeShared<FWRMoment>();
	FWRJ::Load(FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("moves_moments.json")), Moment->Moves);
	MoSounds(Audio);
	PropsEvent = EventId;
	MomentStage = Stage;
	for (const FWRPersonStatus& P : Game->GetPeopleStatus()) { if (P.Condition.Contains(TEXT("hurt"))) { Moment->WasHurt.Add(P.Id); } }
	FitToCar(Stage);
}

/** Everybody back to the party, everything the moment built is taken away by ClearSeqProps. */
void AWRDirector::EndMoment()
{
	bMomentOver = false;
	EndEnding();
	DouseFire(false);
	if (!DousedStage.IsEmpty()) { DouseLamps(DousedStage, false); }
	if (!Moment.IsValid()) { return; }
	for (const TSharedPtr<FMoPlayer>& P : Moment->Players) { GiveBack(*P); }
	Moment.Reset();
}

/** The clock starts again for the outcome. Everybody goes on from where the intro left them, also when it was skipped. */
void AWRDirector::SettleMoment()
{
	if (!Moment.IsValid()) { return; }
	const float T = Moment->T;
	const FMoMove Run = Moment->Find(TEXT("run"));
	for (const TSharedPtr<FMoPlayer>& Player : Moment->Players)
	{
		FMoPlayer& P = *Player;
		FVector2D Pos; float Yaw, Gone; FWRMoveState St;
		const FMoKey* Doing = MoStateAt(P, T, Run, Pos, Yaw, Gone, St);
		TArray<FMoKey> Kept;
		if (Doing && (Doing->bHold || Doing->bLoop)) { FMoKey K = *Doing; K.T = -St.MoveTime / K.Rate; K.In = 0.f; if (K.bHold && !K.bLoop) { K.T -= 100.f; } Kept.Add(K); }
		P.Keys = Kept;
		P.bStood = St.Feet > 0.5f && T < P.Until;
		for (int32 f = 0; f < 2 && P.bStood; ++f) { P.StoodAt[f] = Pos + MoLeft(Yaw) * St.Foot[f].X + MoAhead(Yaw) * St.Foot[f].Y; P.StoodYaw[f] = Yaw + St.FootYaw[f]; }
		P.At = Pos; P.Yaw = Yaw; P.Gone = Gone; P.Phase += T;
		if (T < P.From || P.IsGone(T, true)) { P.From = P.Until = -1.e6f; } else { P.From = -1.e6f; P.Until = 1.e6f; }
		for (FMoProp& H : P.Props) { H.From = T >= H.From ? -1.e6f : H.From - T; H.DropT = T >= H.DropT ? -1.e6f : 1.e6f; }
	}
	for (FMoEyes& E : Moment->Eyes) { E.Phase += T; }
	Moment->T = 0.f;
}

/** Something for their hands. Its origin is where it is held. */
void AWRDirector::HoldProp(FMoPlayer* P, int32 Kind, float From, float DropT, const FVector& DropAt, float DropYaw)
{
	if (!P) { return; }
	FMoProp H; H.Kind = (FMoProp::EKind)Kind; H.From = From; H.DropT = DropT; H.DropAt = DropAt; H.DropYaw = DropYaw;
	const bool bWas = bCaptureSeq;
	bCaptureSeq = true;
	USceneComponent* G = AddGroup(Root, FVector(P->At.X, P->At.Y, P->Z + 90.f));
	H.G = G;
	const FLinearColor Steel(0.02f, 0.021f, 0.024f), Wood(0.055f, 0.026f, 0.012f), Red(0.32f, 0.022f, 0.012f);
	if (Kind == FMoProp::Rifle) // the barrel along +X
	{
		Box(G, FVector(6, 0, 2), FVector(30, 3.4f, 6), Steel);
		Box(G, FVector(30, 0, 1), FVector(26, 4, 5), Wood);
		AddShape(G, Cylinder, FVector(56, 0, 3), FRotator(90, 0, 0), FVector(0.02f, 0.02f, 0.5f), Steel);
		Box(G, FVector(-20, 0, -4), FVector(30, 3.6f, 9), Wood, FRotator(12, 0, 0));
		AddShape(G, Cylinder, FVector(8, 0, 8.5f), FRotator(90, 0, 0), FVector(0.035f, 0.035f, 0.2f), Steel);
	}
	else if (Kind == FMoProp::Can)
	{
		Box(G, FVector(0, 0, -23), FVector(33, 15, 34), Red);
		Box(G, FVector(0, 0, -1), FVector(22, 2.4f, 2.4f), Red);
		Box(G, FVector(-10, 0, -4), FVector(2.4f, 2.4f, 6), Red);
		Box(G, FVector(10, 0, -4), FVector(2.4f, 2.4f, 6), Red);
		AddShape(G, Cylinder, FVector(14, 0, -4), FRotator(-35, 0, 0), FVector(0.05f, 0.05f, 0.05f), Steel);
	}
	else if (Kind == FMoProp::Flare)
	{
		AddShape(G, Cylinder, FVector(0, 0, 8), FRotator::ZeroRotator, FVector(0.028f, 0.028f, 0.24f), FLinearColor(0.35f, 0.03f, 0.02f));
		AddShape(G, Sphere, FVector(0, 0, 22), FRotator::ZeroRotator, FVector(0.055f), FLinearColor(1.f, 0.1f, 0.05f) * 40.f, true, false);
		AddPointLight(G, FVector(0, 0, 27), FLinearColor(1.f, 0.1f, 0.05f), 30.f, 2600.f, true)->SetVolumetricScatteringIntensity(2.f);
	}
	else if (Kind == FMoProp::Bag)
	{
		UStaticMesh* Mesh = P->Base.IsValid() ? MoLoad<UStaticMesh>(TEXT("/Game/CitySampleCrowd/Character/Accessories/backpackA")) : nullptr;
		if (Mesh)
		{
			// hung by its top, wherever the pack put its origin
			const FBox B = Mesh->GetBoundingBox();
			UStaticMeshComponent* C = AddShape(G, Mesh, FVector(-(B.Min.X + B.Max.X) * 0.5, -(B.Min.Y + B.Max.Y) * 0.5, -B.Max.Z), FRotator::ZeroRotator, FVector(1.0), MoDark);
			for (int32 i = 0; i < Mesh->GetStaticMaterials().Num(); ++i) { C->SetMaterial(i, Mesh->GetMaterial(i)); } // its own colours
		}
		else { Box(G, FVector(0, 0, -20), FVector(30, 20, 40), FLinearColor(0.05f, 0.07f, 0.05f)); }
	}
	else if (Kind == FMoProp::Pot && DinerModel(G, TEXT("Coffee"), FVector(12.6f, 0, -9.5f), 180.f)) {} // held by the handle, the spout ahead
	else if (Kind == FMoProp::Pot)
	{
		AddShape(G, Sphere, FVector(12, 0, -3), FRotator::ZeroRotator, FVector(0.16f, 0.16f, 0.15f), FLinearColor(0.03f, 0.014f, 0.007f));
		AddShape(G, Cylinder, FVector(12, 0, 5), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.05f), Steel);
		Box(G, FVector(1, 0, 0), FVector(2.4f, 2.4f, 12), Steel);
	}
	else if (Kind == FMoProp::Coats) // over both arms
	{
		const FLinearColor Cloth[3] = { FLinearColor(0.1f, 0.12f, 0.07f), FLinearColor(0.2f, 0.05f, 0.03f), FLinearColor(0.05f, 0.07f, 0.12f) };
		for (int32 i = 0; i < 3; ++i) { Box(G, FVector(-4 + 5 * i, 2 * i - 2, 4 + 4 * i), FVector(26, 46 - 4 * i, 5), Cloth[i], FRotator(3 * i - 3, 4 * i, 0)); Box(G, FVector(8 + 3 * i, 3 * i - 3, -14), FVector(4, 40 - 5 * i, 34), Cloth[i], FRotator(4, 3 * i, 0)); }
	}
	else if (Kind == FMoProp::Coat || Kind == FMoProp::SootCoat) // held up by its shoulders
	{
		const FLinearColor Cloth = Kind == FMoProp::Coat ? FLinearColor(0.09f, 0.075f, 0.055f) : FLinearColor(0.006f, 0.006f, 0.007f);
		AddShape(G, Cylinder, FVector(0, 0, -3), FRotator(0, 0, 90), FVector(0.13f, 0.13f, 0.44f), Cloth);
		Box(G, FVector(0, 0, -44), FVector(9, 45, 82), Cloth); Box(G, FVector(0, 0, -84), FVector(11, 50, 8), Cloth * 0.8f);
		for (const float Y : { -25.f, 25.f }) { Box(G, FVector(1, Y, -34), FVector(10, 11, 62), Cloth * 0.9f, FRotator(0, 0, Y > 0 ? -5.f : 5.f)); }
	}
	else if (Kind == FMoProp::Fork)
	{
		const FLinearColor Bright(0.55f, 0.56f, 0.58f);
		Box(G, FVector(3, 0, 0), FVector(13, 1.f, 0.5f), Bright, FRotator(-24, 0, 0)); Box(G, FVector(12, 0, -4), FVector(6, 2.6f, 0.5f), Bright, FRotator(-24, 0, 0));
	}
	else if (Kind == FMoProp::Bundle) // somebody very small, in what used to be a coat, along the arms
	{
		const FLinearColor Cloth(0.3f, 0.12f, 0.05f);
		AddShape(G, Sphere, FVector(-2, 0, 6), FRotator::ZeroRotator, FVector(0.24f, 0.5f, 0.2f), Cloth); AddShape(G, Sphere, FVector(-3, 17, 8), FRotator(0, 0, 14), FVector(0.21f, 0.24f, 0.21f), Cloth * 0.8f);
		Box(G, FVector(4, -4, -5), FVector(3, 26, 22), Cloth * 0.9f, FRotator(8, 4, 0));
	}
	else if (Kind == FMoProp::Shovel) // the grip in the right hand, the blade along +X
	{
		AddShape(G, Cylinder, FVector(46, 0, 0), FRotator(90, 0, 0), FVector(0.034f, 0.034f, 1.f), FLinearColor(0.2f, 0.12f, 0.06f));
		Box(G, FVector(-4, 0, 0), FVector(4, 13, 3), FLinearColor(0.2f, 0.12f, 0.06f));
		Box(G, FVector(106, 0, 0), FVector(27, 20, 1.6f), Steel * 3.f, FRotator(-5, 0, 0));
	}
	else if (Kind == FMoProp::Crate) // between both hands, full
	{
		Box(G, FVector(10, 0, 2), FVector(32, 38, 22), FLinearColor(0.13f, 0.08f, 0.04f));
		for (int32 i = 0; i < 6; ++i) { AddShape(G, Cylinder, FVector(1 + 9 * (i / 3) + 5, -12 + 12 * (i % 3), 15), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.13f), i % 2 ? FLinearColor(0.34f, 0.05f, 0.03f) : FLinearColor(0.4f, 0.39f, 0.35f)); }
	}
	else if (Kind == FMoProp::Jar)
	{
		AddShape(G, Cylinder, FVector(3, 0, -5), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.14f), FLinearColor(0.42f, 0.1f, 0.02f)); AddShape(G, Cylinder, FVector(3, 0, 3), FRotator::ZeroRotator, FVector(0.085f, 0.085f, 0.02f), Steel);
	}
	else if (Kind == FMoProp::Page) // a clipboard, tipped toward whoever reads it
	{
		Box(G, FVector(4, 0, 3), FVector(30, 22, 0.8f), Wood, FRotator(28, 0, 0)); Box(G, FVector(3.6f, 0, 3.7f), FVector(27, 20, 0.4f), FLinearColor(0.55f, 0.52f, 0.43f), FRotator(28, 0, 0));
	}
	else if (Kind == FMoProp::Glove) { AddShape(G, Sphere, FVector(1, 0, -5), FRotator::ZeroRotator, FVector(0.09f, 0.05f, 0.15f), Red); AddShape(G, Sphere, FVector(1, 5, -2), FRotator(0, 0, 30), FVector(0.045f, 0.035f, 0.09f), Red); }
	else if (Kind == FMoProp::PieBox) { AddPieBox(G, FVector(4, 0, 2), 180.f, 2); }
	else { AddShape(G, Cylinder, FVector(0, 0, 22), FRotator::ZeroRotator, FVector(0.022f, 0.022f, 0.62f), Steel); }
	bCaptureSeq = bWas;
	TArray<USceneComponent*> Parts; G->GetChildrenComponents(true, Parts);
	for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetLightingChannels(true, true, false); } }
	P->Props.Add(H);
}

void AWRDirector::TickMoment(float Dt)
{
	if (!Moment.IsValid()) { return; }
	if (Seq.IsValid()) { Moment->T = SeqTime + SeqOver; } else { Moment->T += Dt; }
	const float T = Moment->T;
	const bool bOver = !Seq.IsValid() || SeqTime >= Seq->Length;
	const FMoMove Run = Moment->Find(TEXT("run"));
	bool bBack = false;
	for (const TSharedPtr<FMoPlayer>& Player : Moment->Players)
	{
		FMoPlayer& P = *Player;
		USceneComponent* Fig = P.Fig.Get();
		if (!Fig || P.bGivenBack) { continue; }
		const bool bShow = T >= P.From && !P.IsGone(T, bOver);
		if (!P.Who.IsEmpty() && !bShow) { GiveBack(P); bBack = true; continue; }
		if (P.Shown != (bShow ? 1 : 0) || Fig->IsVisible() != bShow) { P.Shown = bShow ? 1 : 0; Fig->SetVisibility(bShow, true); }
		FVector2D Pos; float Yaw, Gone; FWRMoveState St;
		const FWRStageDef* Under = Stages.Find(MomentStage);
		const float Sinks = !P.Lift && !P.bOnCar && T >= P.InCar && Under && FMath::Abs(P.Z - (float)Under->Origin.Z) < 1.5f ? P.Lies : 0.f;
		P.Snow = P.SnowAt < 0.f || T < P.SnowAt ? Sinks : P.Snow + FMath::Clamp(Sinks - P.Snow, -18.f * (T - P.SnowAt), 18.f * (T - P.SnowAt)); P.SnowAt = T; // over a doorstep, not from one picture to the next
		const FMoKey* Doing = MoStateAt(P, T, Run, Pos, Yaw, Gone, St);
		if (P.bOnCar || T < P.InCar) { St.Droop = St.Cold = 0.f; }
		if (LegsUp > 0.f && CarRoot && !P.Lift)
		{
			// in one of the seats, whichever way the scene has put them there
			const FVector In = T < P.InCar ? P.Sits : P.bOnCar ? FVector(Pos.X, Pos.Y, P.Z) : CarRoot->GetComponentTransform().InverseTransformPosition(FVector(Pos.X, Pos.Y, P.Z));
			for (const FVector& Seat : RealSeats) { if (FMath::Abs(In.X - Seat.X) < 36.f && FMath::Abs(In.Y - Seat.Y) < 16.f && FMath::Abs(In.Z + 56.f - Seat.Z) < 16.f) { St.LegsUp = LegsUp; } }
		}
		USkeletalMeshComponent* Base = P.Base.Get();
		if (Base) { const double Big = FMath::Max(0.01, (double)Base->GetComponentScale().Z); for (FVector& Foot : St.Foot) { Foot = Foot / Big; } St.LegsUp /= Big; } // Toby is smaller than his skeleton: places on the ground in its measure
		St.Feet *= FMath::Clamp(Tune(TEXT("move.steps"), 1.f), 0.f, 1.f);
		{ const float Lead = Tune(TEXT("move.lead"), 1.f); St.TurnHead *= Lead; St.TurnChest *= Lead; }
		St.ArmsOut = T < P.InCar ? 0.f : FMath::Clamp(Tune(TEXT("move.arms"), 1.f), 0.f, 1.f);
		if (Doing && (Doing->Name == TEXT("fall") || Doing->Name == TEXT("cashier_apron"))) { St.ArmsOut *= 1.f - FMath::Clamp(St.MoveWeight, 0.f, 1.f); } // their hands go fast right across the body
		const float High = (P.Lift ? P.Lift(T, Pos) : 0.f) - (Base ? P.Snow * St.Stands : 0.f); // they stand in the snow, not on it; whoever sits, kneels or lies has it under them
		const bool bSits = T < P.InCar;
		if ((P.bOnCar || bSits) && CarRoot)
		{
			const FTransform Seat = FTransform(FRotator(0, bSits ? 0.f : Yaw, 0), bSits ? P.Sits : FVector(Pos.X, Pos.Y, P.Z)) * CarRide * CarRoot->GetComponentTransform();
			Fig->SetWorldLocationAndRotation(Seat.GetLocation(), Seat.Rotator()); // tips with it
			if (UWRMoveAnim* A = Base ? Cast<UWRMoveAnim>(Base->GetAnimInstance()) : nullptr) { A->Set(St); }
		}
		else if (Base)
		{
			Fig->SetWorldLocationAndRotation(FVector(Pos.X, Pos.Y, P.Z + High), FRotator(0, Yaw, 0));
			if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Set(St); }
		}
		else
		{
			// basic shapes cannot bend: they bob as they walk, lean into what they do, and fall over
			const float Fall = Doing && Doing->Name == TEXT("fall") ? MoEase(St.MoveTime / 1.1f) : 0.f;
			const float Lean = Doing && !Fall && !Doing->bLoop ? -7.f * St.MoveWeight : 0.f;
			Fig->SetWorldLocationAndRotation(FVector(Pos.X, Pos.Y, P.Z + 22.f * Fall + 3.f * FMath::Abs(FMath::Sin(Gone / 22.f)) * St.WalkWeight), FRotator(86.f * Fall + Lean, Yaw, 2.f * FMath::Sin(St.Clock * 0.9f)));
		}
		const bool bRaised = Doing && (Doing->Name == TEXT("flare_wave") || Doing->Name == TEXT("wave") || Doing->Name == TEXT("swing"));
		for (FMoProp& H : P.Props)
		{
			USceneComponent* G = H.G.Get();
			if (!G) { continue; }
			const bool bProp = T >= H.From && (bShow || T >= H.DropT);
			if (H.Shown != (bProp ? 1 : 0)) { H.Shown = bProp ? 1 : 0; G->SetVisibility(bProp, true); }
			if (T >= H.DropT) { G->SetWorldLocationAndRotation(H.DropAt, FRotator(0, H.DropYaw, 0)); continue; }
			const FVector R = MoHand(P, false, bRaised), L = MoHand(P, true, bRaised);
			const FVector Ahead = FRotator(0, Yaw, 0).RotateVector(FVector(1, 0, 0));
			if (H.Kind == FMoProp::Rifle)
			{
				const bool bBoth = Base && Doing && Doing->Name.StartsWith(TEXT("rifle"));
				const FVector Hang = (Ahead * 0.35f - FVector(0, 0, 1)).GetSafeNormal(), Low = (Ahead + FVector(0, 0, Doing ? 0.05f : -0.6f)).GetSafeNormal();
				G->SetWorldLocationAndRotation(R, (bBoth ? L - R : (Base ? Hang : Low)).Rotation());
			}
			else if (H.Kind == FMoProp::Shovel)
			{
				// along both hands. When they lie on top of each other, or one lets go, it stands on its blade
				const bool bStands = !Base || (Doing && (Doing->Name == TEXT("lean_shovel") || Doing->Name == TEXT("point_out")));
				G->SetWorldLocationAndRotation(bStands ? L : R, bStands ? FRotator(-84, Yaw, 0) : (L - R).Rotation());
			}
			else if (H.Kind == FMoProp::PieBox) { G->SetWorldLocationAndRotation(L, FRotator(0, Yaw, 0)); }
			else if (H.Kind == FMoProp::Page || H.Kind == FMoProp::Bundle || H.Kind == FMoProp::Crate || H.Kind == FMoProp::Coats || H.Kind == FMoProp::Coat || H.Kind == FMoProp::SootCoat || (H.Kind == FMoProp::Bag && Doing && Doing->Name == TEXT("pick_up"))) { G->SetWorldLocationAndRotation((R + L) * 0.5f, FRotator(0, Yaw, 0)); }
			else if (H.Kind == FMoProp::Bar && Base) { G->SetWorldLocationAndRotation(R, FRotationMatrix::MakeFromZ(R - Base->GetBoneLocation(TEXT("lowerarm_r")) + FVector(0, 0, 14)).Rotator()); }
			else { G->SetWorldLocationAndRotation(R, FRotator(0, Yaw, 0)); }
		}
	}
	for (const FMoEyes& E : Moment->Eyes)
	{
		USceneComponent* G = E.G.Get();
		if (!G) { continue; }
		// never still: along the edge of the light and back, head up, head down, a blink now and then
		const FVector Out = (E.Home - Moment->Middle).GetSafeNormal2D(), Along(-Out.Y, Out.X, 0);
		const float C = T + E.Phase, Off = E.Away * MoEase((T - E.Leave) / FMath::Max(0.1f, E.Pace));
		const float Swing = 95.f * FMath::Sin(C * 0.31f + E.Phase) + 40.f * FMath::Sin(C * 0.83f + 2.f * E.Phase);
		const FVector At = E.Home + Along * Swing + Out * (Off + 45.f * FMath::Sin(C * 0.23f)) + FVector(0, 0, 7.f * FMath::Sin(C * 1.3f) - 9.f * FMath::Max(0.f, FMath::Sin(C * 0.37f + 1.f)));
		const bool bFlee = T > E.Leave && Off < E.Away * 0.98f;
		G->SetWorldLocationAndRotation(At, FRotator(0, (Moment->Middle - At).Rotation().Yaw + (bFlee ? 150.f : 14.f * FMath::Sin(C * 0.7f)), 0));
		const float Blink = FMath::Fmod(C, 3.1f + 0.4f * FMath::Fmod(E.Phase, 3.f));
		G->SetRelativeScale3D(T >= E.Shut ? FVector(0.001f) : FVector(1.f, 1.f, Blink < 0.13f ? 0.05f : 1.f));
	}
	if (bBack) { PlacePeople(); }
}

// ------------------------------------------------------------------ things several moments need

float AWRDirector::CarFront() const
{
	const FWRJ& V = WreckArt[TEXT("vehicles")][RealCarId];
	return (float)(V.Has(TEXT("front")) ? V[TEXT("front")] : V[TEXT("lamp")][0]).N();
}

/** Where the party's car stands on that stage. A real one longer than a van stands further back. */
FTransform AWRDirector::CarPlace(const FString& Stage) const
{
	const FWRStageDef& D = Stages[Stage];
	FVector At = D.Origin + D.CarPos;
	if (IsRealStage(Stage) && !D.bSeated && RealCar) { At = At - FRotator(0, D.CarYaw, 0).RotateVector(FVector(FMath::Max(0.f, CarFront() - 240.f), 0, 0)); }
	return FTransform(FRotator(0, D.CarYaw, 0), At);
}

/** The party's car, measured: the front, the back, the middle of the front row's hips, and whether somebody outside can look in at its windows. */
void AWRDirector::MeasureCar(bool bReal, float& Front, float& Back, FVector& Driver, bool& bTall) const
{
	Front = 225.f; Back = -222.f; Driver = FVector(15, -42, 88); bTall = false;
	if (!bReal || !RealCar) { return; }
	const FWRJ& V = WreckArt[TEXT("vehicles")][RealCarId];
	Front = CarFront() + 12.f; Back = (float)V[TEXT("tail")].N();
	if (RealSeats.Num()) { Driver = RealSeats[0]; }
	bTall = Driver.Z > 150.f;
}

/** Where somebody sits in the party's car, by number: 0 is you. One more than there are seats still fits in the back row. */
FVector AWRDirector::CarSeat(int32 Seat) const
{
	const TArray<FVector>& All = IsRealStage(CurStage) && RealSeats.Num() ? RealSeats : CarSeats;
	if (!All.Num()) { return FVector(-87, 0, 88); }
	if (Seat < All.Num()) { return All[FMath::Max(0, Seat)]; }
	const FVector Last = All.Last();
	int32 Row = 0; double Low = Last.Y, High = Last.Y;
	for (const FVector& V : All) { if (FMath::Abs(V.X - Last.X) < 20.) { ++Row; Low = FMath::Min(Low, V.Y); High = FMath::Max(High, V.Y); } }
	if (Row == 1) { return Last + FVector(0, 48, 0); }
	if (Row == 2) { return FVector(Last.X, (Low + High) * 0.5, Last.Z); }
	return FVector(Last.X + 32., High * 0.5, Last.Z - 12.); // on the edge between two of them, bent low
}

/** A car that came nose first backs away the way it came. One of the two swings round further out, and its lights with it. Along: the way it came. */
void AWRDirector::DriveAway(FWRSequence& S, USceneComponent* Car, float T, const FVector& From, const FVector& Along, bool bTurn)
{
	if (!Car) { return; }
	const FVector Side(-Along.Y, Along.X, 0);
	if (bTurn)
	{
		const FVector A = From + Along * 800, B = From + Along * 1500 + Side * 420, C = B - Side * 560 + Along * 620;
		MoDrive(S, Car, T, T + 3.6f, { From, From + Along * 500, A + Along * 250, B }, true, true);
		const FVector Nose = -((B - A - Along * 250).GetSafeNormal2D()); // the way it points when it stops
		MoDrive(S, Car, T + 4.5f, T + 8.4f, { B, B + Nose * 330, C - Along * 330, C, C + Along * 3200 }, false, true, true); // once it has stopped rocking
	}
	else { MoDrive(S, Car, T, T + 7.5f, { From, From + Along * 1000, From + Along * 2000, From + Along * 3000, From + Along * 4600 }, true, true, true); }
	TWeakObjectPtr<USceneComponent> W = Car;
	MoCue(S, FMath::Min(T + (bTurn ? 8.4f : 7.5f), S.Length - 0.001f), [W]() { if (W.IsValid()) { W->SetVisibility(false, true); } });
}

TArray<FString> AWRDirector::PartyOnFeet() const
{
	TArray<FString> Out;
	const TArray<FString> Present = Game->GetPresentCompanions();
	for (const TPair<FString, TObjectPtr<USceneComponent>>& Fig : Figures)
	{
		if (Fig.Value && Fig.Value->IsVisible() && Fig.Value->GetAttachParent() == Root && (Fig.Key == TEXT("player") || Present.Contains(Fig.Key))) { Out.Add(Fig.Key); }
	}
	return Out;
}

/** Whoever was standing on the set a moment ago and is not of the party any more. */
FString AWRDirector::WhoFell() const
{
	const TArray<FString> Present = Game->GetPresentCompanions();
	for (const FString& Id : Game->GetAllCompanionIds())
	{
		USceneComponent* Fig = Figures.FindRef(Id);
		if (Fig && Fig->IsVisible() && Fig->GetAttachParent() == Root && !Present.Contains(Id)) { return Id; }
	}
	return FString();
}

// ------------------------------------------------------------------ the diner
//
// The model for an event that is one place: an opening picture, the picture of the choice, and one to three shots for
// each outcome. Coordinates are those of the set: x along the room from the door end, y from the window wall.

namespace
{
	const FVector2D DiDoor(137, -70), DiInside(137, 112);
	const float DiStool[2] = { 454.f, 640.f };

	/** The seats at the tables, in the order they fill up: where the hips are, and which way they face. After the ninth there are no more. */
	FVector DiSeat(int32 i)
	{
		static const FVector Seats[9] = { { 576, 108, 0 }, { 704, 108, 180 }, { 704, 44, 180 }, { 576, 44, 0 }, { 746, 108, 0 }, { 874, 108, 180 }, { 874, 44, 180 }, { 746, 44, 0 }, { 534, 108, 180 } };
		return Seats[FMath::Clamp(i, 0, 8)];
	}
	/** One place at the party's own table stays empty: on the aisle, across from the player. Whoever would have sat there has to take the next booth. */
	const int32 DiExtra = 1;
	/** The seat of the first, second, third of the party; the player is the first. */
	int32 DiSeatOf(int32 k) { return k ? FMath::Min(k + 1, 8) : 0; }
	/** The picture behind the text, where the last shot stood. That view is tilted down to make room for the text; looking a little higher keeps the heads in it. */
	void DiHold(FWRHold& H, const FVector& Pos, const FVector& Look, float FOV, float Lift = 0.07f) { H.bShot = true; H.Shot.Pos = Pos; H.Shot.Look = Look + FVector(0, 0, FVector::Dist2D(Pos, Look) * FMath::Tan(FMath::DegreesToRadians(FOV * Lift))); H.Shot.FOV = FOV; }
}

/** The lamps of a realistic set, and everything in it that glows, off or on again. */
void AWRDirector::DouseLamps(const FString& Stage, bool bOut)
{
	USceneComponent* Set = RealSets.FindRef(Stage);
	if (!Set) { return; }
	DousedStage = bOut ? Stage : FString();
	TArray<USceneComponent*> Parts; Set->GetChildrenComponents(true, Parts);
	for (USceneComponent* C : Parts) { if (Cast<ULightComponent>(C) || C->ComponentHasTag(TEXT("lamp"))) { C->SetVisibility(!bOut); } }
	for (USceneComponent* C : Parts) { if (UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(C)) { Mesh->SetScalarParameterValueOnMaterials(TEXT("Power"), bOut ? 0.f : 1.f); } } // the bulbs and neon in our own models
}

/** One of our own models (tools/rooms) in its own colours. False when it is not on this machine. */
bool AWRDirector::OwnModel(USceneComponent* On, const FString& Path, const FVector& At, float Yaw)
{
	UStaticMesh* Mesh = MoLoad<UStaticMesh>(TEXT("/Game/Own/") + Path);
	if (!Mesh) { return false; }
	UStaticMeshComponent* C = AddShape(On, Mesh, At, FRotator(0, Yaw, 0), FVector(1.0), FLinearColor::White);
	for (int32 i = 0; i < Mesh->GetStaticMaterials().Num(); ++i) { C->SetMaterial(i, Mesh->GetMaterial(i)); }
	return true;
}
bool AWRDirector::DinerModel(USceneComponent* On, const TCHAR* Name, const FVector& At, float Yaw) { return OwnModel(On, FString(TEXT("Diner/SM_Diner_")) + Name, At, Yaw); }

/** A plate, a cup, a fork on a napkin, in front of a seat. Once laid it stays. */
USceneComponent* AWRDirector::LayPlace(int32 i)
{
	const FString Name = FString::Printf(TEXT("place%d"), i);
	if (USceneComponent* Laid = SeqNamed.FindRef(Name).Get()) { return Laid; }
	const FVector Seat = DiSeat(i);
	USceneComponent* G = AddGroup(Root, Stages[MomentStage].Origin + FVector(Seat.X, Seat.Y, 75.5) + FRotator(0, Seat.Z, 0).RotateVector(FVector(44, 0, 0)), FRotator(0, Seat.Z, 0));
	SeqNamed.Add(Name, G);
	if (DinerModel(G, TEXT("Plate"), FVector(4, -9, -0.5f)))
	{
		DinerModel(G, TEXT("Pie"), FVector(4, -9, 0.1f), 40.f + 70.f * i);
		DinerModel(G, TEXT("Mug"), FVector(-6, 4, -0.5f), 50.f * i);
		DinerModel(G, TEXT("Fork"), FVector(2, 13, -0.5f));
		return G;
	}
	const FLinearColor White(0.62f, 0.6f, 0.55f);
	AddShape(G, Cylinder, FVector(4, -9, 0.8f), FRotator::ZeroRotator, FVector(0.23f, 0.23f, 0.016f), White);
	AddShape(G, Sphere, FVector(4, -9, 2.4f), FRotator::ZeroRotator, FVector(0.13f, 0.1f, 0.04f), FLinearColor(0.32f, 0.15f, 0.05f));
	AddShape(G, Cylinder, FVector(-6, 0, 4.5f), FRotator::ZeroRotator, FVector(0.08f, 0.08f, 0.09f), White);
	AddShape(G, Cylinder, FVector(-6, 0, 8.7f), FRotator::ZeroRotator, FVector(0.068f, 0.068f, 0.006f), FLinearColor(0.03f, 0.014f, 0.006f));
	Box(G, FVector(2, 9, 0.4f), FVector(18, 7, 0.6f), FLinearColor(0.55f, 0.52f, 0.48f));
	Box(G, FVector(2, 9, 1.f), FVector(17, 1.4f, 0.4f), FLinearColor(0.4f, 0.41f, 0.43f));
	return G;
}

/** The door of the diner opens into the room and falls shut again. */
void AWRDirector::SwingDoor(FWRSequence& S, float Open, float Shut)
{
	USceneComponent* Door = SeqNamed.FindRef(TEXT("door")).Get();
	if (!Door) { return; }
	const FVector At = Door->GetComponentLocation();
	MoSlide(S, Door, Open, Open + 0.7f, At, At, FRotator::ZeroRotator, FRotator(0, 84, 0));
	MoSlide(S, Door, Shut, Shut + 1.1f, At, At, FRotator(0, 84, 0), FRotator::ZeroRotator);
}

/** The door is the moment's own, because it opens. */
void AWRDirector::DinerDoor()
{
	const FLinearColor Frame(0.3f, 0.31f, 0.33f);
	USceneComponent* Door = AddGroup(Root, Stages[TEXT("diner")].Origin + FVector(91, 0, 0));
	SeqNamed.Add(TEXT("door"), Door);
	if (!DinerModel(Door, TEXT("Door"), FVector::ZeroVector))
	{
		Box(Door, FVector(4, 0, 107), FVector(8, 5, 214), Frame); Box(Door, FVector(90, 0, 107), FVector(8, 5, 214), Frame);
		Box(Door, FVector(47, 0, 210), FVector(94, 5, 8), Frame); Box(Door, FVector(47, 0, 14), FVector(94, 5, 28), Frame);
		Box(Door, FVector(47, 0, 100), FVector(94, 7, 5), Frame);
	}
}

void AWRDirector::DinerIntro(FWRSequence& S)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin;
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	S.Name = TEXT("the Lamplight");
	const bool bKid = Game->GetScreen().See.Contains(TEXT("snowsuit hung over")); // left on the road, and here before you
	const float Bell = 9.f, Over = 13.8f, Kid = 17.4f, Table = bKid ? Kid + 6.6f : Kid;
	S.Length = Table + 1.9f;

	DinerDoor();
	SwingDoor(S, Bell - 0.3f, Bell + 3.4f);

	// the table is laid already, for one more than they are
	for (int32 i = 0; i < FMath::Min(Game->GetPresentCompanions().Num() + 2, 9); ++i) { LayPlace(i); }

	// whoever lives here
	const auto Local = [&](const TCHAR* Name, double X, double Y, float Yaw, const TCHAR* Doing, float Scale = 1.f, float Z = 0.f)
	{
		FMoPlayer* P = AddPlayer(true, Name, Name, TEXT("stranger_male"), O + FVector(X, Y, Z), Yaw, MoDark, Scale);
		MoAct(M, *P, -2.f * M.Players.Num(), Doing, false, 0.f);
		return P;
	};
	FMoPlayer* Stool1 = Local(TEXT("regular"), DiStool[0], 350, 90.f, TEXT("stool_eat"));
	FMoPlayer* Stool2 = Local(TEXT("local2"), DiStool[1], 350, 90.f, TEXT("stool_eat"));
	FMoPlayer* Alone = Local(TEXT("local3"), 236, 76, 0.f, TEXT("sit_cup"));
	AddPlayer(true, TEXT("cook"), TEXT("cook"), TEXT("stranger_male"), O + FVector(600, 688, 0), -90.f, MoDark, 1.f);
	if (bKid)
	{
		FMoPlayer* Girl = Local(TEXT("kiddiner"), 408, 56, 0.f, TEXT("sit_cup"), 0.72f, 16.f);
		MoAct(M, *Girl, Kid - 1.f, TEXT("sit_stare"), true, 0.f, 0.5f);
		MoAct(M, *Girl, Kid + 1.6f, TEXT("sit_look"), true, 0.9f, 1.f); // she has seen you
		// her snowsuit, over the back of the seat across the table to dry
		USceneComponent* Suit = AddGroup(Root, O + FVector(385, 108, 0));
		const FLinearColor Purple(0.17f, 0.035f, 0.3f);
		UStaticMesh* Quilted = bRealWreck && IsRealStage(MomentStage) ? MoLoad<UStaticMesh>(TEXT("/Game/Own/Diner/SM_Diner_CoatD")) : nullptr;
		if (Quilted) { AddShape(Suit, Quilted, FVector(3, 0, 114), FRotator(0, 0, 3), FVector(0.8f, 0.74f, 0.74f), FLinearColor(0.085f, 0.022f, 0.15f)); }
		else
		{
			Box(Suit, FVector(0, 0, 113), FVector(17, 34, 5), Purple); Box(Suit, FVector(9, 0, 97), FVector(4, 32, 32), Purple);
			Box(Suit, FVector(10, -20, 98), FVector(4, 8, 26), Purple); Box(Suit, FVector(10, 20, 100), FVector(4, 8, 22), Purple);
		}
		USceneComponent* Plate = AddGroup(Root, O + FVector(450, 50, 75.5f));
		AddShape(Plate, Cylinder, FVector(0, 0, 0.8f), FRotator::ZeroRotator, FVector(0.24f, 0.24f, 0.016f), FLinearColor(0.62f, 0.6f, 0.55f));
		for (int32 i = 0; i < 3; ++i) { AddShape(Plate, Cylinder, FVector(0.6f * i, -0.5f * i, 2.3f + 1.5f * i), FRotator::ZeroRotator, FVector(0.15f, 0.15f, 0.014f), FLinearColor(0.42f, 0.2f, 0.06f)); }
	}
	FMoPlayer* Waitress = AddPlayer(true, TEXT("waitress"), TEXT("waitress"), TEXT("stranger_female"), O + FVector(660, 490, 0), -90.f, MoDark, 0.97f);
	HoldProp(Waitress, FMoProp::Pot);
	MoAct(M, *Waitress, 0.f, TEXT("pot_stand"), false, 0.f);
	// round the end of the counter; she is on her way before the bell
	const TArray<FVector2D> Round = { At(912, 480), At(908, 262), At(590, 250) };
	MoGo(*Waitress, 7.f, Round, 128.f);
	const float There = MoArrive(7.f, Waitress->At, Round, 128.f);
	MoFace(*Waitress, There, 194.f, 0.4f);
	MoAct(M, *Waitress, There, TEXT("pot_stand"), false, 0.5f);

	// the bell: all of them, at the same moment
	MoAct(M, *Stool1, Bell + 0.35f, TEXT("stool_turn"), true, 0.25f);
	MoAct(M, *Stool2, Bell + 0.35f, TEXT("stool_turn"), true, 0.25f);
	MoAct(M, *Alone, Bell + 0.35f, TEXT("sit_turn"), true, 0.25f);

	// the party comes in one after the other
	TArray<FString> Party = Game->GetPresentCompanions();
	Party.Insert(TEXT("player"), 0);
	const FWRStageDef& D = Stages[MomentStage];
	for (int32 i = 0; i < Party.Num(); ++i)
	{
		FMoPlayer* P = BorrowPlayer(Party[i]);
		if (!P) { continue; }
		const FVector Spot = i ? D.Spots[(i - 1) % FMath::Max(1, D.Spots.Num())] : D.PlayerSpot;
		const float T = Bell + 0.1f + 0.75f * i;
		P->At = At(137, -80 - 70 * i); P->Yaw = 90.f;
		// the last ones are let in on the cut, not chased through the door
		if (T > Bell + 2.9f) { MoPlace(*P, Over, MoFlat(O + Spot), 0.f); }
		else { MoGo(*P, T, { MoFlat(O) + DiDoor, MoFlat(O) + DiInside, MoFlat(O + Spot) }, 118.f); }
		MoFace(*P, FMath::Max(Over, MoArrive(T, P->At, { MoFlat(O) + DiDoor, MoFlat(O) + DiInside, MoFlat(O + Spot) }, 118.f)), MoYaw(MoFlat(O + Spot), At(590, 250)), 0.6f);
	}

	MoStill(MoCut(S, 0.f, O + FVector(1050, -820, 150), FVector::ZeroVector, O + FVector(560, 180, 120), FVector::ZeroVector, 40.f, 0.f));
	// the clock over the hatch: ten past. It will say so again
	MoStill(MoCut(S, 5.2f, O + FVector(600, 306, 140), FVector::ZeroVector, O + FVector(596, 609, 228), FVector::ZeroVector, 46.f, 0.f));
	MoStill(MoCut(S, 7.8f, O + FVector(76, 412, 150), FVector::ZeroVector, O + FVector(470, 236, 116), FVector::ZeroVector, 62.f, 0.f));
	MoCut(S, Over, O + FVector(414, 206, 150), O + FVector(414, 206, 150), O + FVector(600, 244, 143), O + FVector(600, 244, 143), 46.f, 0.f);
	// the choice: everybody it concerns, and the table that is already laid
	if (bKid)
	{
		// slowly past them to the window booth; and then whoever left her there
		const FVector Mark = D.PlayerSpot;
		MoCut(S, Kid, O + FVector(640, 214, 140), O + FVector(516, 122, 124), O + FVector(420, 74, 104), O + FVector(410, 62, 102), 40.f, 0.f);
		MoStill(MoCut(S, Kid + 4.2f, O + FVector(Mark.X + 42, Mark.Y - 122, 152), FVector::ZeroVector, O + Mark + FVector(0, 0, 160), FVector::ZeroVector, 32.f, 0.f));
		if (FMoPlayer* You = M.Player(TEXT("player"))) { MoFace(*You, Kid + 0.4f, MoYaw(MoFlat(O + Mark), At(408, 56)), 0.7f); MoFace(*You, Table - 0.01f, MoYaw(MoFlat(O + Mark), At(590, 250)), 0.f); }
	}
	MoStill(MoCut(S, Table, O + FVector(748, 146, 150), FVector::ZeroVector, O + FVector(350, 196, 116), FVector::ZeroVector, 58.f, 0.f));
	DiHold(S.After, FVector(748, 146, 150), FVector(350, 196, 116), 58.f);
	Sound(Bell, TEXT("diner_bell"), 0.7f); Sound(Bell - 0.2f, TEXT("door"), 0.35f); Sound(Bell + 0.4f, TEXT("turn"), 0.9f);
	// from the road only the storm, and a little of the tune. It stops when they turn round, and goes on when she speaks to you
	const auto Inside = [this](float Wind, float Room, float Tune1) { if (Audio) { Audio->SetLoop(UWRAudio::Wind, Wind > 0.5f ? TEXT("wind2") : TEXT("wind_car"), Wind); Audio->SetLoop(UWRAudio::Bed, TEXT("diner"), Room); Audio->SetLoop(UWRAudio::Extra, Tune1 > 0.f ? FName(TEXT("diner_tune")) : FName(NAME_None), Tune1); } };
	MoCue(S, 0.f, [Inside]() { Inside(0.9f, 0.f, 0.15f); });
	MoCue(S, 5.2f, [Inside]() { Inside(0.35f, 1.f, 1.f); });
	MoCue(S, Bell + 0.4f, [Inside]() { Inside(0.35f, 1.f, 0.f); });
	MoCue(S, Over + 1.f, [Inside]() { Inside(0.35f, 1.f, 1.f); });
	MoFade(S, 0.f, 1.6f, 1.f, 0.f);
	MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
}

void AWRDirector::DinerOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin;
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	const auto W = [&](double X, double Y, double Z) { return O + FVector(X, Y, Z); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	/** A picture that stands still, and is also the one behind the text. */
	const auto Keep = [&](float T, const FVector& Pos, const FVector& Look, float FOV) -> FWRSeqCam&
	{
		DiHold(S.After, Pos, Look, FOV);
		return MoStill(MoCut(S, T, O + Pos, O + Pos, O + Look, O + Look, FOV, 0.f));
	};
	const auto Still = [&](float T, const FVector& Pos, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, O + Pos, O + Pos, O + Look, O + Look, FOV, 0.f)); };

	FMoPlayer* Waitress = M.Player(TEXT("waitress"));
	FMoPlayer* Regular = M.Player(TEXT("regular"));
	FMoPlayer* Local2 = M.Player(TEXT("local2"));
	FMoPlayer* Local3 = M.Player(TEXT("local3"));
	if (!Waitress || !Regular || !Local2 || !Local3) { return; }
	TArray<FMoPlayer*> Party; // the player first; also somebody who is not of the party any more
	for (const TSharedPtr<FMoPlayer>& P : M.Players) { if (!P->Who.IsEmpty()) { Party.Add(P.Get()); } }
	const TArray<FString> Here = Game->GetPresentCompanions();

	const auto Clear = [](FMoPlayer& P, const FVector2D& Spot, float Yaw) { P.Keys.Reset(); P.At = Spot; P.Yaw = Yaw; };
	const auto SitAt = [&](FMoPlayer& P, int32 i, const TCHAR* Doing = TEXT("sit_cup"))
	{
		const FVector Seat = DiSeat(i);
		Clear(P, At(Seat.X, Seat.Y), (float)Seat.Z);
		MoAct(M, P, -3.1f * (i + 1), Doing, true, 0.f); // nobody lifts a cup in step with somebody else
	};
	const auto Lay = [this](int32 i) { return LayPlace(i); };
	/** Somebody at the table turns to X, Y. */
	const auto TurnTo = [&](FMoPlayer& P, int32 i, float T, double X, double Y)
	{
		const FVector Seat = DiSeat(i);
		const float By = FRotator::NormalizeAxis(MoYaw(FVector2D(Seat.X, Seat.Y), FVector2D(X, Y)) - (float)Seat.Z);
		if (FMath::Abs(By) < 20.f) { MoAct(M, P, T, TEXT("sit_stare"), true, 0.5f); } else { MoAct(M, P, T, TEXT("sit_look"), true, 0.5f, 1.f, By < 0.f); }
	};
	/** They have gone back to their plates. */
	const auto Eating = [&]()
	{
		int32 k = 0;
		for (FMoPlayer* P : { Regular, Local2, Local3 }) { P->Keys.Reset(); MoAct(M, *P, -2.7f * ++k, P == Local3 ? TEXT("sit_cup") : TEXT("stool_eat"), false, 0.f); }
	};
	const int32 Extra = DiExtra;

	if (ChoiceId == TEXT("coat"))
	{
		// she slips it off your shoulders, and hangs it on the last peg. From the road: the lit window, with all of you in it
		S.Length = 13.f;
		const float Peg = 4.6f, Out = 8.8f;
		Eating();
		for (int32 i = 1; i < Party.Num(); ++i) { SitAt(*Party[i], DiSeatOf(i)); Lay(DiSeatOf(i)); }
		FMoPlayer& You = *Party[0];
		Lay(0);
		Clear(You, At(206, 214), 0.f);
		MoPlace(You, Out, At(DiSeat(0).X, DiSeat(0).Y), 0.f);
		MoAct(M, You, Out + 0.01f, TEXT("sit_cup"), true, 0.f);
		for (FMoProp& H : Waitress->Props) { H.DropT = 0.f; H.DropAt = O - FVector(0, 0, 400); } // the pot is on the counter; hands free
		Clear(*Waitress, At(166, 214), 0.f);
		MoAct(M, *Waitress, 0.f, TEXT("coat_off"), true, 0.f);
		// the walk over is behind the cut: her arms would swing, with a coat in them
		MoPlace(*Waitress, Peg, At(56, 297), 180.f);
		const float There = Peg + 0.3f;
		MoAct(M, *Waitress, Peg + 0.01f, TEXT("coats"), true, 0.f);
		MoAct(M, *Waitress, There, TEXT("coat_hang"), true, 0.4f);
		HoldProp(Waitress, FMoProp::Coat, 1.5f, There + 1.7f, W(12, 297, 166), 180.f); // behind your back until then
		Still(0.f, FVector(318, 356, 158), FVector(186, 214, 144), 40.f);
		Still(Peg, FVector(262, 404, 150), FVector(28, 270, 126), 56.f);
		MoPlace(*Waitress, Out, At(700, 190), -90.f);
		MoAct(M, *Waitress, Out + 0.01f, TEXT("pot_stand"), false, 0.f);
		HoldProp(Waitress, FMoProp::Pot, Out);
		Keep(Out, FVector(690, -640, 146), FVector(690, 60, 124), 50.f);
	}
	else if (ChoiceId == TEXT("count") && !Text.Contains(TEXT("dome light")))
	{
		// everybody is at the table, she lays the last place; then along the hands and cups, one after the other, to where there are no hands
		S.Length = 15.f;
		Eating();
		for (int32 i = 0; i < Party.Num(); ++i) { SitAt(*Party[i], DiSeatOf(i)); Lay(DiSeatOf(i)); }
		USceneComponent* One = Lay(Extra);
		const FVector Seat = DiSeat(Extra);
		Clear(*Waitress, At(654, 182), -90.f);
		MoAct(M, *Waitress, -1.f, TEXT("lay_place"), false, 0.f);
		MoStop(*Waitress, 3.4f);
		MoGo(*Waitress, 4.f, { At(700, 226), At(912, 262), At(912, 480) }, 118.f);
		MoFace(*Waitress, 12.f, -90.f);
		Still(0.f, FVector(300, 330, 150), FVector(660, 90, 100), 58.f);
		FWRSeqCam& Along = MoCut(S, 5.2f, W(596, 236, 156), W(660, 236, 156), W(596, 102, 80), W(660, 102, 80), 42.f, 0.f);
		Along.Stop = 8.f;
		// over the empty seat. You have seen it; so has whoever sits next to it, and you look at each other
		const float Cut = 8.8f;
		TurnTo(*Party[0], 0, Cut - 0.6f, Seat.X, Seat.Y);
		for (int32 i = 1; i < FMath::Min(Party.Num(), 3); ++i) { TurnTo(*Party[i], DiSeatOf(i), Cut + 0.7f * i, 664, 112); }
		if (Party.Num() > 1) { TurnTo(*Party[0], 0, Cut + 2.8f, 704, 20); TurnTo(*Party[1], 2, Cut + 3.4f, 576, 108); }
		Still(Cut, FVector(772, 236, 152), FVector(634, 92, 96), 54.f);
		DiHold(S.After, FVector(772, 236, 152), FVector(634, 92, 112), 54.f);
		// steam, over a full cup
		const FVector Cup = One->GetComponentTransform().TransformPosition(FVector(-6, 0, 10));
		TArray<TWeakObjectPtr<USceneComponent>> Steam;
		for (int32 k = 0; k < 3; ++k) { if (USceneComponent* P = AddPuff(Root, Cup, 7.f, 12.f, FLinearColor(0.5f, 0.47f, 0.42f), 0.22f)) { P->SetWorldRotation(FRotator(0, 0, 90)); Steam.Add(P); } }
		S.Tick = [Steam, Cup](float T)
		{
			for (int32 k = 0; k < Steam.Num(); ++k)
			{
				if (USceneComponent* P = Steam[k].Get())
				{
					const float U = FMath::Fmod(T * 0.4f + k / 3.f, 1.f), Size = FMath::Sin(U * PI);
					P->SetWorldLocationAndRotation(Cup + FVector(1.5f * FMath::Sin(T + 2.f * k), 0, 17.f * U), FRotator(0, 0, 90));
					P->SetRelativeScale3D(FVector(0.07f * Size + 0.001f, 0.13f * Size + 0.001f, 1.f));
				}
			}
		};
	}
	else if (ChoiceId == TEXT("count"))
	{
		// she looks past them. Through the window: the car, and the dome light on in it. Then it is off
		S.Length = 13.5f;
		Eating();
		for (int32 i = 0; i < Party.Num(); ++i) { SitAt(*Party[i], DiSeatOf(i)); Lay(DiSeatOf(i)); TurnTo(*Party[i], DiSeatOf(i), 4.4f + 0.13f * i, 330, -480); }
		Clear(*Waitress, At(652, 190), -90.f);
		MoAct(M, *Waitress, -1.f, TEXT("lay_place"), false, 0.f);
		MoAct(M, *Waitress, 2.2f, TEXT("look_past"), true, 0.5f);
		const FTransform Car = CarPlace(MomentStage);
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(true, Front, Back, Seat, bTall);
		TWeakObjectPtr<UPointLightComponent> Dome = AddPointLight(Root, Car.TransformPosition(FVector(Seat.X - 40, 0, Seat.Z + 50)), FLinearColor(1.f, 0.86f, 0.62f), 6.f, 420.f, true);
		MoCue(S, 9.6f, [Dome]() { if (Dome.IsValid()) { Dome->SetIntensity(0.f); } });
		Still(0.f, FVector(470, 262, 146), FVector(668, 110, 118), 54.f);
		Keep(5.6f, FVector(642, 66, 144), FVector(330, -480, 100), 46.f);
	}
	else if (ChoiceId == TEXT("lie"))
	{
		// one take from the far end. The door opens; nobody turns round this time, until he sits down
		Eating();
		for (int32 i = 0; i < Party.Num(); ++i) { SitAt(*Party[i], DiSeatOf(i)); Lay(DiSeatOf(i)); }
		Lay(Extra);
		Clear(*Waitress, At(800, 490), -90.f);
		MoAct(M, *Waitress, 0.f, TEXT("pot_stand"), false, 0.f);
		const FVector Seat = DiSeat(Extra);
		const FVector2D Side = At(Seat.X, Seat.Y + 58); // that seat is on the aisle: he has nobody to climb over
		FMoPlayer* Late = AddPlayer(true, TEXT("latecomer"), TEXT("latecomer"), TEXT("stranger_male"), W(137, -190, 0), 90.f, MoDark, 1.02f);
		const float In = 3.f;
		const TArray<FVector2D> Way = { MoFlat(O) + DiDoor, MoFlat(O) + DiInside, At(250, 206), At(Seat.X - 90, 214), Side };
		SwingDoor(S, In + 0.4f, In + 3.f);
		MoGo(*Late, In - 0.6f, Way, 96.f);
		const float There = MoArrive(In - 0.6f, Late->At, Way, 96.f);
		MoFace(*Late, There - 0.1f, (float)Seat.Z, 0.7f);
		MoPlace(*Late, There + 0.8f, At(Seat.X, Seat.Y), (float)Seat.Z);
		MoAct(M, *Late, There + 0.8f, TEXT("bench_in"), true, 0.f, 1.f, Seat.Z == 0.f);
		const float Down = There + 0.8f + 3.f;
		MoAct(M, *Late, Down + 0.6f, TEXT("sit_fork"), true, 0.3f);
		HoldProp(Late, FMoProp::Fork, Down + 0.9f); // off the table, as the hand comes to it
		for (int32 i = 0; i < Party.Num(); ++i) { TurnTo(*Party[i], DiSeatOf(i), Down - 0.5f + 0.17f * i, Seat.X, Seat.Y); }
		S.Length = Down + 5.6f;
		Still(0.f, FVector(1060, 235, 135), FVector(140, 120, 115), 58.f);
		// from beside you: his face, and the fork that was laid for him
		Still(Down + 0.2f, FVector(504, 168, 146), FVector(690, 98, 104), 46.f);
		DiHold(S.After, FVector(504, 168, 146), FVector(690, 98, 116), 46.f);
		Sound(In + 0.5f, TEXT("diner_bell"), 0.45f);
	}
	else if (ChoiceId == TEXT("warm") && Text.Contains(TEXT("clock")))
	{
		// she fills the cups again; then from outside, through the window: faces at the table, and behind them, sharp all of a sudden, the clock
		S.Length = 15.5f;
		Eating();
		for (int32 i = 0; i < Party.Num(); ++i) { SitAt(*Party[i], DiSeatOf(i)); Lay(DiSeatOf(i)); }
		Clear(*Waitress, At(640, 178), -90.f);
		MoAct(M, *Waitress, -0.4f, TEXT("pot_pour"), false, 0.f);
		MoAct(M, *Waitress, 4.1f, TEXT("pot_stand"), false, 0.6f);
		MoGo(*Waitress, 5.4f, { At(912, 262), At(912, 480), At(800, 490) }, 112.f);
		Still(0.f, FVector(462, 240, 142), FVector(668, 88, 106), 58.f);
		// somebody looks up. Then what they look at: ten past, as it was when you came in
		const int32 Up = Party.Num() > 1 ? 1 : 0;
		const FVector Seat = DiSeat(DiSeatOf(Up));
		TurnTo(*Party[Up], DiSeatOf(Up), 7.f, 590, 609);
		if (Up) { Still(6.8f, FVector(612, 208, 146), FVector(Seat.X, Seat.Y, 116), 36.f); }
		else { Still(6.8f, FVector(676, 190, 142), FVector(Seat.X, Seat.Y, 116), 40.f); }
		Still(10.2f, FVector(600, 306, 140), FVector(596, 609, 228), 46.f);
		DiHold(S.After, FVector(600, 306, 140), FVector(596, 609, 250), 46.f);
	}
	else if (ChoiceId == TEXT("warm") && Text.Contains(TEXT("coats")))
	{
		// standing at the end of the table with everybody's coats; and a cup that is full
		S.Length = 11.5f;
		Eating();
		FMoPlayer* Up = Party[0];
		for (FMoPlayer* P : Party) { for (const FWRPersonStatus& N : Game->GetPeopleStatus()) { if (P != Party[0] && N.Id == P->Who && !N.Name.IsEmpty() && Text.Contains(*N.Name)) { Up = P; } } }
		int32 k = 0;
		for (FMoPlayer* P : Party) { if (P == Up && P != Party[0]) { continue; } SitAt(*P, DiSeatOf(k)); Lay(DiSeatOf(k)); TurnTo(*P, DiSeatOf(k), 0.6f + 0.2f * k, 640, 196); ++k; }
		if (Up != Party[0])
		{
			Clear(*Up, At(640, 196), -90.f);
			MoAct(M, *Up, -4.f, TEXT("coats"), true, 0.f);
			HoldProp(Up, FMoProp::Coats);
		}
		Clear(*Waitress, At(800, 490), -90.f);
		MoAct(M, *Waitress, 0.f, TEXT("pot_stand"), false, 0.f);
		Still(0.f, FVector(300, 330, 150), FVector(650, 110, 108), 54.f);
		// the cup in front of you, from above: full to the rim
		Still(4.6f, FVector(642, 58, 142), FVector(615, 110, 82), 30.f);
		Still(7.2f, FVector(676, 18, 128), FVector(630, 184, 142), 62.f);
		DiHold(S.After, FVector(676, 18, 128), FVector(630, 184, 156), 62.f);
	}
	else if (ChoiceId == TEXT("warm"))
	{
		// everybody is on their feet but one. They go, past the camera; and from outside, through the glass, they see who has moved up
		S.Length = 21.f;
		Eating();
		FMoPlayer* Sits = nullptr;
		for (FMoPlayer* P : Party) { if (P != Party[0] && !Here.Contains(P->Who)) { Sits = P; } }
		if (!Sits) { return; }
		SitAt(*Sits, 3); Lay(3); Lay(1);
		const FVector2D Stand[8] = { At(652, 186), At(540, 214), At(420, 226), At(478, 170), At(612, 276), At(410, 220), At(520, 288), At(350, 180) };
		const FVector2D Look[8] = { At(502, -196), At(708, -214), At(448, -232), At(420, -160), At(812, -262), At(476, -278), At(850, -200), At(390, -250) };
		const float Cut = 11.5f;
		SwingDoor(S, 4.4f, Cut + 0.2f);
		int32 k = 0;
		for (FMoPlayer* P : Party)
		{
			if (P == Sits) { continue; }
			const FVector2D S0 = Stand[k % 8], Out = Look[k % 8];
			Clear(*P, S0, MoYaw(S0, At(576, 44)));
			int32 Ahead = 0; // the nearest to the door first, and you last
			for (int32 i = 1; i < Party.Num() - 1; ++i) { if (Stand[i % 8].X < S0.X) { ++Ahead; } }
			const float T = k ? 3.1f + 0.75f * Ahead : FMath::Max(7.6f, 3.6f + 0.75f * (Party.Num() - 2));
			MoGo(*P, T, { At(FMath::Min(480., S0.X - O.X - 40), 214), MoFlat(O) + DiInside, MoFlat(O) + DiDoor, At(150, -260) }, 128.f);
			MoPlace(*P, Cut, Out, MoYaw(Out, At(600, 40)));
			++k;
		}
		Clear(*Waitress, At(800, 490), -90.f);
		MoAct(M, *Waitress, 0.f, TEXT("pot_stand"), false, 0.f);
		MoPlace(*Waitress, Cut, At(650, 184), -90.f);
		MoAct(M, *Waitress, Cut + 0.01f, TEXT("pot_pour"), false, 0.f, 0.8f);
		MoAct(M, *Waitress, Cut + 5.6f, TEXT("pot_stand"), false, 0.6f);
		// on the cut the others have sat down with them
		for (int32 i = 0; i < 2; ++i)
		{
			const FVector Seat = DiSeat(i ? 2 : 1);
			FMoPlayer* P = i ? Local2 : Regular;
			MoPlace(*P, Cut, At(Seat.X, Seat.Y), (float)Seat.Z);
			MoAct(M, *P, Cut, TEXT("sit_cup"), false, 0.f, 0.8f + 0.2f * i);
		}
		MoAct(M, *Sits, Cut, TEXT("sit_look"), true, 0.f, 1.f, true); // out at the snow, quite happy
		FWRSeqCam& Low = MoCut(S, 0.f, W(772, 236, 104), W(716, 176, 106), W(586, 62, 102), W(580, 50, 106), 48.f, 0.f);
		Low.Wait = 2.f;
		Keep(Cut, FVector(566, -470, 146), FVector(634, 40, 116), 44.f);
		Sound(4.4f, TEXT("diner_bell"), 0.4f);
	}
	else if (ChoiceId == TEXT("ask"))
	{
		// it is a nice laugh. All of them stop on the same breath, and the room stops with them
		S.Length = 22.6f;
		const float Start = 7.2f, Stop = Start + 4.7f, Goes = Stop + 7.f; // they laugh at what she says
		for (FMoPlayer* P : { Regular, Local2 }) { MoAct(M, *P, Start, TEXT("stool_laugh"), true, 0.3f, 1.f, P == Local2); }
		MoAct(M, *Local3, Start, TEXT("sit_laugh"), true, 0.3f);
		MoAct(M, *Waitress, Start, TEXT("stand_laugh"), true, 0.3f);
		Sound(Start, TEXT("di_laugh"), 0.8f);
		MoCue(S, Stop, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Wind, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Bed, NAME_None, 0.f); Audio->SetLoop(UWRAudio::Extra, TEXT("air"), 0.7f); Audio->SetLoop(UWRAudio::Music, NAME_None, 0.f); } });
		// wide, for all of them
		MoStill(MoCut(S, 0.f, W(1040, 208, 142), W(1040, 208, 142), W(236, 96, 112), W(236, 96, 112), 58.f, 0.f));
		// one of them from near by, still laughing. Then that face, with nothing in it, for as long as it takes
		Still(Stop - 1.3f, FVector(376, 124, 130), FVector(236, 76, 121), 34.f);
		MoCue(S, Stop, [this]() { SetMood(TEXT("local3"), TEXT("Crowd_Stare"), false); }); // the head comes down on the same breath
		MoStill(MoCut(S, Stop + 3.4f, W(1040, 208, 142), W(1040, 208, 142), W(236, 96, 112), W(236, 96, 112), 58.f, 0.f));
		// the can by the door, and the man at the counter who does not turn round
		MoAct(M, *Regular, Goes + 0.6f, TEXT("stool_nod"), true, 0.4f);
		MoAct(M, *Waitress, Goes, TEXT("pot_stand"), false, 0.6f);
		const FVector2D Going[8] = { At(122, 178), At(178, 132), At(222, 176), At(122, 112), At(290, 190), At(172, 206), At(70, 130), At(270, 160) };
		for (int32 i = 0; i < Party.Num(); ++i) { MoPlace(*Party[i], Goes, Going[i % 8], MoYaw(Going[i % 8], At(44, 232))); }
		Keep(Goes, FVector(566, 326, 148), FVector(120, 236, 92), 56.f);
	}
	else if (ChoiceId == TEXT("decline"))
	{
		// she does not mind. From the car: the check is dry. Behind it every lamp in the place goes out
		S.Length = 17.f;
		const float Cut = 6.6f;
		Eating();
		SwingDoor(S, 1.5f, Cut + 0.3f);
		// whoever is nearest to the door goes first, and the others come round by the aisle: nobody walks through anybody
		TArray<FMoPlayer*> Line;
		for (FMoPlayer* P : Party)
		{
			int32 n = 0;
			while (n < Line.Num() && FVector2D::Distance(Line[n]->At, MoFlat(O) + DiInside) <= FVector2D::Distance(P->At, MoFlat(O) + DiInside)) { ++n; }
			Line.Insert(P, n);
		}
		for (int32 i = 0; i < Line.Num(); ++i)
		{
			FMoPlayer& P = *Line[i];
			TArray<FVector2D> Way = { MoFlat(O) + DiInside, MoFlat(O) + DiDoor, At(150, -300) };
			if (P.At.X > O.X + 340) { Way.Insert(At(300, 200), 0); }
			MoGo(P, 1.1f + 0.75f * i, Way, 128.f);
			P.Until = Cut;
		}
		const FTransform Car = CarPlace(MomentStage);
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(true, Front, Back, Seat, bTall);
		S.During.bSeated = S.After.bSeated = true;
		Still(0.f, FVector(764, 166, 150), FVector(230, 160, 114), 60.f);
		// under the wiper
		const FVector Paper = Car.TransformPosition(FVector(Seat.X + 84, -8, Seat.Z + SeatsDown + 34));
		USceneComponent* Check = AddGroup(Root, Paper, FRotator(-38, Stages[MomentStage].CarYaw, 0));
		Box(Check, FVector::ZeroVector, FVector(0.3f, 13, 20), FLinearColor(0.55f, 0.53f, 0.42f));
		// one stroke for each dinner, the way waitresses count, with the fifth across the other four: one more than you are
		const FLinearColor Ink(0.03f, 0.04f, 0.12f);
		Box(Check, FVector(-0.3f, 0, 7.6f), FVector(0.2f, 10, 1.3f), FLinearColor(0.32f, 0.03f, 0.02f)); Box(Check, FVector(-0.3f, 0, -7.8f), FVector(0.2f, 9, 0.3f), Ink);
		const int32 Dinners = Party.Num() + 1;
		for (int32 i = 0; i < Dinners; ++i)
		{
			const float Row = 2.8f - 6.4f * (i / 5);
			if (i % 5 == 4) { Box(Check, FVector(-0.45f, -0.5f, Row), FVector(0.2f, 8.6f, 0.5f), Ink, FRotator(0, 0, 24)); }
			else { Box(Check, FVector(-0.3f, -3.6f + 2.f * (i % 5), Row), FVector(0.2f, 0.5f, 5.f), Ink, FRotator(0, 0, 4.f * (i % 3) - 4.f)); }
		}
		Box(Check, FVector(0.6f, 14, 10.4f), FVector(0.8f, 62, 1.4f), MoDark);
		const FVector Eye = Car.TransformPosition(FVector(Seat.X + 8, -4, Seat.Z + 52)), Far = W(420, 40, 118);
		// near enough to count; then the faces that are counting; then past it, to the lamps
		const FVector Near = Paper + (Eye - Paper).GetSafeNormal() * 52.f;
		MoStill(MoCut(S, Cut, Near, Near, Paper, Paper, 34.f, 0.f)).Stop = 8.f;
		const FVector Hood = Car.TransformPosition(FVector(Seat.X + 172, 6, Seat.Z + 63)), Faces = Car.TransformPosition(FVector(Seat.X, -4, Seat.Z + 64));
		MoStill(MoCut(S, 9.8f, Hood, Hood, Faces, Faces, 44.f, 0.f));
		FWRSeqCam& Glass = MoStill(MoCut(S, 12.2f, Eye, Eye, FMath::Lerp(Eye, Far, 0.3f) - FVector(0, 0, 14), Far, 50.f, 0.f));
		Glass.Focus = 640.f; Glass.Stop = 4.f;
		DiHold(S.After, Eye - O, FMath::Lerp(Eye, Far, 0.3f) - FVector(0, 0, 14) - O, 50.f);
		MoCue(S, 14.4f, [this]() { DouseLamps(TEXT("diner"), true); });
		Sound(1.4f, TEXT("diner_bell"), 0.45f); Sound(Cut - 0.4f, TEXT("door"), 0.6f);
	}
	MoFade(S, 0.f, 0.6f, 1.f, 0.f);
}

// ------------------------------------------------------------------ the kid by the road, and the gas stop she gets out at

namespace
{
	const FLinearColor MoSnowsuit(0.17f, 0.035f, 0.3f);
	const float KidSize = 0.72f;
	const FVector KidMark(700, -112, 0); // the mile marker, on the right-hand side of the road
	const float KidLane = -262.f;        // the middle of the car, when it is on the road

	/** Everybody in the car, and the car there. */
	void MoAboard(FWRHold& H, const FVector& CarAt, float Yaw = 0.f) { H.bSeated = true; H.bCar = true; H.CarAt = CarAt; H.CarYaw = Yaw; }
}

/** Boot prints in the snow, one after the other along a line. Small: how much smaller than a grown person's. */
void AWRDirector::AddTracks(const TArray<FVector>& Line, float Small, TArray<TWeakObjectPtr<USceneComponent>>* Out)
{
	int32 n = 0;
	for (int32 i = 1; i < Line.Num(); ++i)
	{
		const FVector Way = Line[i] - Line[i - 1], Dir = Way.GetSafeNormal2D(), Side(-Dir.Y, Dir.X, 0);
		const float Step = 62.f * Small;
		for (float D = 0.f; D < Way.Size2D(); D += Step, ++n)
		{
			USceneComponent* P = AddShape(Root, Sphere, Line[i - 1] + Dir * D + Side * (n % 2 ? 9.f : -9.f) * Small + FVector(0, 0, 1.2f), FRotator(0, (float)Dir.Rotation().Yaw + (n % 2 ? 6.f : -6.f), 0), FVector(0.3f * Small, 0.13f * Small, 0.016f), FLinearColor(0.06f, 0.075f, 0.1f), false, false);
			if (Out) { Out->Add(P); }
		}
	}
}

/** She sits in the back, in the middle, asleep, a blanket over her. If that seat is taken she is on somebody's knees. */
void AWRDirector::SeatKid(FMoPlayer& Kid)
{
	const int32 People = Game->GetPresentCompanions().Num() + 1;
	FVector At(-87, 0, 88);
	if (RealSeats.Num()) { At = RealSeats[FMath::Min(People, RealSeats.Num() - 1)]; if (RealSeats.Num() > 4) { At = RealSeats[4]; } }
	if (People >= FMath::Max(1, RealSeats.Num() ? RealSeats.Num() : 5)) { At += FVector(20, 0, 9); }
	Kid.bOnCar = true;
	Kid.Keys.Reset();
	Kid.At = FVector2D(At.X, At.Y); Kid.Z = (float)At.Z - 56.f * KidSize; Kid.Yaw = 0.f;
	MoAct(*Moment, Kid, -1.f, TEXT("kid_sleep"), false, 0.f);
	if (USceneComponent* Fig = Kid.Fig.Get())
	{
		USceneComponent* Blanket = AddGroup(Fig, FVector(12, 0, 58));
		SeqNamed.Add(TEXT("blanket"), Blanket);
		AddShape(Blanket, Sphere, FVector(14, 0, 8), FRotator(-8, 0, 0), FVector(0.66f, 0.6f, 0.2f), FLinearColor(0.2f, 0.17f, 0.12f));
		AddShape(Blanket, Sphere, FVector(-4, 0, 30), FRotator(66, 0, 0), FVector(0.5f, 0.56f, 0.16f), FLinearColor(0.2f, 0.17f, 0.12f));
	}
}

void AWRDirector::KidIntro(FWRSequence& S)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin, K = O + KidMark;
	const auto At = [&](double X, double Y, double Z) { return K + FVector(X, Y, Z); };
	S.Name = TEXT("the kid at the mile marker");
	S.Length = 16.f;
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(IsRealStage(MomentStage), Front, Back, Seat, bTall);

	USceneComponent* Post = AddGroup(Root, At(4, 27, 0));
	SeqNamed.Add(TEXT("post"), Post);
	Box(Post, FVector(0, 0, 62), FVector(6, 6, 124), FLinearColor(0.3f, 0.31f, 0.33f));
	Box(Post, FVector(-4, 0, 108), FVector(1.5f, 17, 28), FLinearColor(0.02f, 0.13f, 0.07f));
	Box(Post, FVector(-5, 0, 108), FVector(0.8f, 3, 16), FLinearColor(0.7f, 0.7f, 0.7f));

	FMoPlayer* Kid = AddPlayer(IsRealStage(MomentStage), TEXT("roadkid"), TEXT("roadkid"), TEXT("stranger_female"), K, 180.f, MoSnowsuit, KidSize);
	MoAct(M, *Kid, 0.f, TEXT("kid_cold"), false, 0.f);
	MoAct(M, *Kid, 4.6f, TEXT("wave"), false, 0.5f);
	MoAct(M, *Kid, 10.2f, TEXT("kid_post"), true, 0.7f);

	// from far down the road, and slower and slower. It has not stopped when the picture goes to her
	const FVector Far = O + FVector(-6400, KidLane, 0), Near = O + FVector(-560, KidLane, 0);
	MoSlide(S, CarRoot, 0.f, 13.f, Far, Near, FRotator::ZeroRotator, FRotator::ZeroRotator);
	MoAboard(S.During, Far - O);
	MoAboard(S.After, Near - O);

	// she has heard it long before you see her
	MoStill(MoCut(S, 0.f, At(250, 74, 112), FVector::ZeroVector, At(-700, -40, 92), FVector::ZeroVector, 46.f));
	// what the car sees
	if (bTall) { MoCut(S, 5.4f, FVector(Front + 30, 0, 190), FVector(Front + 30, 0, 190), FVector(2600, 130, 70), FVector(2600, 130, 70), 24.f, 0.25f, true).Stop = 11.f; }
	else { MoCut(S, 5.4f, FVector(Seat.X + 30, 0, Seat.Z + 58), FVector(Seat.X + 30, 0, Seat.Z + 58), FVector(2600, 130, 78), FVector(2600, 130, 78), 28.f, 0.25f, true).Stop = 11.f; }
	// and what it cannot see: that she does not look at the car, but along the windows
	MoZoom(MoCut(S, 9.6f, At(-400, -66, 112), FVector::ZeroVector, At(8, 6, 90), FVector::ZeroVector, 44.f, 0.f), 1.2f, 33.f);
	DiHold(S.After, At(-400, -66, 112) - O, At(8, 6, 92) - O, 33.f);
	MoFade(S, 0.f, 1.2f, 1.f, 0.f);
	MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
}

void AWRDirector::KidOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRMoment& M = *Moment;
	const bool bReal = IsRealStage(MomentStage);
	const FVector O = Stages[MomentStage].Origin, K = O + KidMark;
	const auto At = [&](double X, double Y, double Z) { return K + FVector(X, Y, Z); };
	const auto Flat = [&](double X, double Y) { return MoFlat(K) + FVector2D(X, Y); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	/** A picture that stands still, and is also the one behind the text. */
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam&
	{
		DiHold(S.After, Eye - O, Look - O, FOV);
		return MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f));
	};
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f)); };
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(bReal, Front, Back, Seat, bTall);
	FMoPlayer* Kid = M.Player(TEXT("roadkid"));
	if (!Kid) { return; }
	const auto Drive = [&](float T0, float T1, double X0, double X1) { MoSlide(S, CarRoot, T0, T1, O + FVector(X0, KidLane, 0), O + FVector(X1, KidLane, 0), FRotator::ZeroRotator, FRotator::ZeroRotator); };
	const auto Aboard = [&](double X0, double X1) { MoAboard(S.During, FVector(X0, KidLane, 0)); MoAboard(S.After, FVector(X1, KidLane, 0)); };
	const double Come = -260.; // where the car is when the outcome begins
	const double Rear = KidMark.X - (Seat.X - 92.); // the back door is beside her
	Kid->Keys.Reset();

	if (ChoiceId == TEXT("stop"))
	{
		// she goes round to the back door without being told which one; a door; then the back seat, and she is asleep
		MoAct(M, *Kid, -5.f, TEXT("kid_post"), true, 0.f);
		MoStop(*Kid, 2.2f);
		MoGo(*Kid, 2.7f, { Flat(2, -42) }, 62.f);
		MoFace(*Kid, 3.9f, -90.f, 0.5f);
		Drive(0.f, 2.9f, Come, Rear);
		Still(0.f, At(330, 250, 128), At(-20, -70, 88), 50.f); // from her side of the road
		Sound(4.1f, TEXT("door"), 0.8f); Sound(7.5f, TEXT("door"), 0.9f);
		const bool bLost = Text.Contains(TEXT("scrape the ice"));
		FMoPlayer* In = AddPlayer(bReal, TEXT("roadkid_in"), TEXT("roadkid"), TEXT("stranger_female"), K, 0.f, MoSnowsuit, KidSize);
		SeatKid(*In);
		// in from the side of the road, on her hands, over whoever sits there. Asleep before she is warm
		const float Climb = 4.4f;
		In->Keys.Reset();
		MoAct(M, *In, Climb, TEXT("bench_in"), true, 0.f, 1.f, true);
		MoAct(M, *In, bLost ? Climb + 3.1f : Climb + 8.2f, TEXT("kid_sleep"), false, 1.f);
		In->From = Climb;
		// the blanket is a bundle in her lap until she sits, and then it goes up to her chin
		if (USceneComponent* Blanket = SeqNamed.FindRef(TEXT("blanket")).Get())
		{
			TWeakObjectPtr<USceneComponent> Wool = Blanket;
			const float Up = Climb + 2.9f;
			const auto Pull = [Wool, Up](float T) { if (Wool.IsValid()) { const float A = MoEase((T - Up) / 1.3f); Wool->SetRelativeScale3D(T < Up ? FVector(0.001) : FVector(0.4 + 0.6 * A, 0.45 + 0.55 * A, 0.2 + 0.8 * A)); } };
			TFunction<void(float)> Before = S.Tick;
			S.Tick = [Before, Pull](float T) { if (Before) { Before(T); } Pull(T); };
			MoCue(S, 1000.f, [Pull]() { Pull(1000.f); }); // skipped: she is asleep under it
		}
		Kid->Until = Climb;
		const FVector Eye(Seat.X + 88, 6, Seat.Z + 62), Look(Seat.X - 100, 0, Seat.Z + 30);
		const auto Inside = [&](float T)
		{
			if (bTall) { MoCut(S, T, FVector(Front + 420, 250, 170), FVector(Front + 420, 250, 170), FVector(Seat.X, 0, Seat.Z + 20), FVector(Seat.X, 0, Seat.Z + 20), 32.f, 0.1f, true); }
			else { MoCut(S, T, Eye, Eye, Look, Look, 60.f, 0.06f, true); }
		};
		if (!bLost)
		{
			S.Length = 17.f;
			const double End = Rear + 3600.;
			Drive(8.4f, 16.8f, Rear, End);
			Inside(Climb);
			Aboard(Come, End);
			const FVector C(End, KidLane, 0);
			if (bTall) { DiHold(S.After, C + FVector(Front + 420, 250, 170), C + FVector(Seat.X, 0, Seat.Z + 20), 32.f); } else { DiHold(S.After, C + Eye, C + Look, 60.f); }
		}
		else
		{
			// further on. You clear the glass; on the far side of the car, where nobody looks, something small and red walks away
			S.Length = 24.f;
			const double Stop = -2700.;
			Inside(Climb);
			MoFade(S, 9.2f, 10.f, 0.f, 1.f); MoFade(S, 10.4f, 11.2f, 1.f, 0.f);
			In->Until = 10.2f;
			Drive(10.2f, 10.21f, Rear, Stop);
			const FVector Car = O + FVector(Stop, KidLane, 0);
			const auto C = [&](double X, double Y, double Z) { return Car + FVector(X, Y, Z); };
			FMoPlayer* Walk = AddPlayer(bReal, TEXT("roadkid_out"), TEXT("roadkid"), TEXT("stranger_female"), C(Seat.X + 90, 560, 0), 78.f, MoSnowsuit, KidSize);
			Walk->From = 10.2f; Walk->Until = 17.4f; // among the trees by then
			MoGo(*Walk, 10.21f, { MoFlat(C(Seat.X + 330, 1500, 0)), MoFlat(C(Seat.X + 420, 2100, 0)) }, 118.f);
			// until then the player sits at the wheel, where the rules have them
			const float Ground = (float)O.Z, Nose = Front, Beside = (float)Seat.X;
			MoCue(S, 10.2f, [this, Car, Ground, Nose, Beside]()
			{
				FMoPlayer* You = BorrowPlayer(TEXT("player"));
				if (!You) { return; }
				const auto Spot = [&](double X, double Y) { return MoFlat(Car + FVector(X, Y, 0)); };
				You->Keys.Reset();
				You->At = Spot(Nose + 58, -46); You->Yaw = 180.f; You->Z = Ground;
				MoAct(*Moment, *You, 0.f, TEXT("scrape"), false, 0.f);
				MoPlace(*You, 17.4f, Spot(Nose + 70, 60), 150.f);
				MoGo(*You, 17.45f, { Spot(Nose + 40, 185), Spot(Beside + 70, 296) }, 118.f);
				MoFace(*You, 20.8f, 76.f, 0.8f);
				MoAct(*Moment, *You, 21.4f, TEXT("call_out"), true, 0.4f);
			});
			TArray<TWeakObjectPtr<USceneComponent>> Prints;
			AddTracks({ C(Seat.X - 60, 176, 0), C(Seat.X + 90, 560, 0), C(Seat.X + 330, 1500, 0) }, 0.7f, &Prints);
			for (int32 i = 0; i < 7; ++i) { const double Y = 330 + 34 * i + 9 * (i % 3); AddTracks({ C(Seat.X - 420 - 30 * i, Y, 0), C(Seat.X + 700, Y + 14 * (i % 2 ? 1 : -1), 0), C(Seat.X + 1900, Y - 30, 0) }, i % 2 ? 1.f : 0.86f, &Prints); } // everybody else who walked here
			for (const TWeakObjectPtr<USceneComponent>& P : Prints) { MoCue(S, 0.f, [P]() { if (P.IsValid()) { P->SetVisibility(false, true); } }); MoCue(S, 17.3f, [P]() { if (P.IsValid()) { P->SetVisibility(true, true); } }); }
			Still(10.2f, C(Front + 330, -330, 140), C(Front - 150, 130, 104), 50.f);
			Keep(17.4f, C(Seat.X - 330, 236, 158), C(Seat.X + 130, 480, 66), 58.f);
			Aboard(Come, Stop);
			Sound(9.6f, TEXT("door"), 0.5f);
		}
	}
	else if (ChoiceId == TEXT("window"))
	{
		// her face comes up over the edge of the glass, and goes along the seats: one, two, three
		S.Length = 21.f;
		const double Side = KidMark.X - Seat.X - 40; // the front window is beside her
		MoAct(M, *Kid, -5.f, TEXT("kid_post"), true, 0.f);
		MoStop(*Kid, 2.4f);
		MoGo(*Kid, 2.9f, { Flat(6, -26) }, 50.f);
		MoFace(*Kid, 3.8f, -90.f, 0.6f);
		MoAct(M, *Kid, 4.8f, TEXT("kid_count"), false, 0.3f);
		MoStop(*Kid, 12.6f);
		MoGo(*Kid, 13.2f, { Flat(0, 0) }, 48.f);
		MoFace(*Kid, 14.2f, 180.f, 0.7f);
		MoAct(M, *Kid, 15.f, TEXT("kid_post"), true, 0.6f);
		Drive(0.f, 2.9f, Come, Side);
		Drive(14.6f, 21.f, Side, Side + 3000.);
		Still(0.f, At(-330, 330, 128), At(40, -80, 92), 50.f);
		const FVector C = O + FVector(Side, KidLane, 0);
		if (bTall) { Still(5.f, At(260, 210, 120), At(0, -60, 110), 44.f); }
		else { Still(5.f, C + FVector(Seat.X + 26, -56, Seat.Z + 52), C + FVector(Seat.X + 54, 126, Seat.Z + 36), 44.f); }
		Keep(12.8f, At(-330, 74, 112), At(120, -70, 82), 46.f);
		Aboard(Come, Side + 3000.);
	}
	else if (ChoiceId == TEXT("feed"))
	{
		// it is dropped, not given. In the mirror she has the blanket round her, and works at a can
		S.Length = 15.f;
		MoAct(M, *Kid, -5.f, TEXT("kid_post"), true, 0.f);
		MoPlace(*Kid, 6.82f, Flat(0, -20), -6.f);
		MoAct(M, *Kid, 6.83f, TEXT("kid_can"), false, 0.f);
		const FLinearColor Wool(0.2f, 0.17f, 0.12f), Tin(0.42f, 0.42f, 0.44f);
		USceneComponent* Bag = AddGroup(Root, At(-74, -52, 116));
		AddShape(Bag, Sphere, FVector(0, 0, 10), FRotator(0, 20, 0), FVector(0.62f, 0.42f, 0.24f), Wool);
		for (int32 i = 0; i < 3; ++i) { AddShape(Bag, Cylinder, FVector(30 + 9 * i, 16 - 13 * i, 6), FRotator::ZeroRotator, FVector(0.075f, 0.075f, 0.11f), Tin); }
		TWeakObjectPtr<USceneComponent> WBag = Bag;
		MoCue(S, 0.f, [WBag]() { if (WBag.IsValid()) { WBag->SetVisibility(false, true); } });
		MoCue(S, 2.89f, [WBag]() { if (WBag.IsValid()) { WBag->SetVisibility(true, true); } }); // inside the car, on its way out of the window
		MoSlide(S, Bag, 2.9f, 3.25f, At(-74, -108, 104), At(-74, -50, 108), FRotator::ZeroRotator, FRotator(0, 0, 14));
		MoSlide(S, Bag, 3.26f, 3.66f, At(-74, -50, 108), At(-74, -40, 0), FRotator(0, 0, 14), FRotator::ZeroRotator);
		MoCue(S, 6.8f, [WBag]() { if (WBag.IsValid()) { WBag->SetVisibility(false, true); } });
		USceneComponent* Wrap = AddGroup(Kid->Fig.Get(), FVector::ZeroVector);
		AddShape(Wrap, Sphere, FVector(-9, 0, 112), FRotator::ZeroRotator, FVector(0.4f, 0.62f, 0.78f), Wool);
		TWeakObjectPtr<USceneComponent> WWrap = Wrap;
		MoCue(S, 0.f, [WWrap]() { if (WWrap.IsValid()) { WWrap->SetVisibility(false, true); } });
		MoCue(S, 6.85f, [WWrap]() { if (WWrap.IsValid()) { WWrap->SetVisibility(true, true); } });
		Drive(0.f, 2.8f, Come, KidMark.X - Seat.X - 76.);
		Drive(4.2f, 6.8f, KidMark.X - Seat.X - 76., KidMark.X + 700.);
		Drive(6.85f, 14.8f, KidMark.X + 700., KidMark.X + 2100.);
		Still(0.f, At(-300, 210, 100), At(-20, -70, 66), 52.f);
		const FVector End(KidMark.X + 2100., KidLane, 0), Eye(Back - 24, 40, 146);
		FWRSeqCam& Mirror = MoCut(S, 6.8f, Eye, Eye, FVector(-900, 150, 92), FVector(-2100, 150, 74), 34.f, 0.12f, true);
		Mirror.FOV1 = 13.f; Mirror.Stop = 11.f;
		DiHold(S.After, End + Eye, KidMark + FVector(0, 0, 84), 13.f);
		Aboard(Come, End.X);
	}
	else if (ChoiceId == TEXT("pass"))
	{
		// past her, and the picture stays with her. She runs, as well as you can in that, and then she stands there
		S.Length = 15.f;
		MoAct(M, *Kid, -2.f, TEXT("wave"), false, 0.f);
		Drive(0.f, 5.6f, Come - 300., 5600.);
		MoGo(*Kid, 3.1f, { Flat(150, -70), Flat(1000, -96) }, 250.f, true);
		MoFace(*Kid, 7.9f, -4.f, 0.4f);
		MoAct(M, *Kid, 8.f, TEXT("stand_dead"), true, 1.2f);
		Still(0.f, At(-330, 250, 118), At(120, -110, 86), 54.f);
		Keep(6.2f, At(440, 60, 112), At(1500, -120, 74), 38.f);
		Aboard(Come - 300., 5600.);
		Sound(1.2f, TEXT("engines"), 0.5f);
	}
}

// ------------------------------------------------------------------ somebody from another opening, met on the road

namespace
{
	/** Where each of them waits, measured from the mile marker, and how. */
	struct FMoGuest
	{
		const TCHAR* Id;
		FVector2D At; float Yaw; float Sit;   // Sit: the height of what they sit on, 0 for somebody who stands
		const TCHAR* Waits; const TCHAR* Sees; // before they have seen the car, and when it stops
		FVector Eye; float Look;              // the picture of the choice: from where, and at what height. Measured from them
		float FOV;
	};
	const FMoGuest MoGuests[] =
	{
		{ TEXT("priya"), { 0, -34 }, 0.f, 0.f, TEXT("probe"), TEXT("call_out"), FVector(-560, -120, 134), 124.f, 42.f },
		{ TEXT("gus"), { 147, 214 }, 28.f, 0.f, TEXT("open_hands"), TEXT("wave"), FVector(-420, -400, 136), 128.f, 48.f },
		{ TEXT("holt"), { 40, -36 }, 180.f, 0.f, TEXT("stand_dead"), TEXT("halt"), FVector(-560, -50, 130), 124.f, 44.f },
		{ TEXT("lucille"), { 250, -22 }, 90.f, 0.f, TEXT("look_in"), TEXT("open_hands"), FVector(-560, -110, 136), 122.f, 44.f },
		{ TEXT("sam"), { 120, 60 }, -90.f, 0.f, TEXT("stand_dead"), TEXT("stand_dead"), FVector(-520, -330, 126), 150.f, 50.f },
		{ TEXT("agnes"), { 60, 62 }, -90.f, 46.f, TEXT("hall_sit"), TEXT("hall_turn"), FVector(-310, -400, 118), 108.f, 44.f },
		{ TEXT("joss"), { 0, -20 }, 180.f, 0.f, TEXT("thumb"), TEXT("thumb"), FVector(-550, -90, 128), 122.f, 42.f },
		{ TEXT("tove"), { 60, 70 }, 28.f, 0.f, TEXT("stamp"), TEXT("call_out"), FVector(-520, -200, 138), 118.f, 46.f },
		{ TEXT("emil"), { 90, 50 }, -90.f, 40.f, TEXT("hall_sit"), TEXT("hall_turn"), FVector(-310, -400, 114), 106.f, 44.f },
	};
	const FMoGuest* MoGuestOf(const FString& EventId)
	{
		for (const FMoGuest& G : MoGuests) { if (EventId == FString(TEXT("g_")) + G.Id) { return &G; } }
		return nullptr;
	}
}

/** What stands around whoever it is. Plain shapes and the cars there are; the parts that change afterwards have a name. */
void AWRDirector::GuestPlace(const FString& Id, bool bReal)
{
	const FVector K = Stages[MomentStage].Origin + KidMark;
	const auto At = [&](double X, double Y, double Z) { return K + FVector(X, Y, Z); };
	const FLinearColor Wood(0.09f, 0.055f, 0.035f), Steel(0.1f, 0.1f, 0.11f), Snow(0.62f, 0.66f, 0.72f), Lit = FLinearColor(1.f, 0.62f, 0.28f) * 6.f;
	const auto Glow = [&](USceneComponent* On, const FVector& Where, float Candelas, float Radius) { USceneComponent* G = AddGroup(On, Where); AddPointLight(G, FVector::ZeroVector, FLinearColor(1.f, 0.6f, 0.3f), Candelas, Radius, true); AddShape(G, Sphere, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.07f), Lit, true, false); SeqNamed.Add(TEXT("glow"), G); return G; };
	if (Id == TEXT("gus"))
	{
		// the cat has stopped half off the road. The fire is on the floor of the cab
		USceneComponent* Cat = AddSeqVehicle(bReal, TEXT("snowcat"), At(290, 222, 0), 118.f, FLinearColor(0.42f, 0.022f, 0.016f), 0.f);
		Glow(Cat, FVector(60, 0, 150), 26.f, 900.f);
	}
	else if (Id == TEXT("holt"))
	{
		for (const float Y : { -118.f, -396.f }) { Box(Root, At(0, Y + 112, 52), FVector(10, 10, 104), Steel); }
		USceneComponent* Bar = AddGroup(Root, At(0, -6, 98)); // hinged beside him
		for (int32 i = 0; i < 7; ++i) { Box(Bar, FVector(0, -20 - 40 * i, 0), FVector(7, 40, 11), i % 2 ? FLinearColor(0.42f, 0.02f, 0.015f) : FLinearColor(0.6f, 0.6f, 0.58f)); }
		SeqNamed.Add(TEXT("bar"), Bar);
		USceneComponent* Hat = AddShape(Root, Sphere, At(0, -6, 112), FRotator::ZeroRotator, FVector(0.27f, 0.24f, 0.17f), FLinearColor(0.05f, 0.06f, 0.035f));
		Hat->SetVisibility(false, true);
		SeqNamed.Add(TEXT("helmet"), Hat);
	}
	else if (Id == TEXT("lucille"))
	{
		const TCHAR* Cars[] = { TEXT("hatchback"), TEXT("estate"), TEXT("sedan"), TEXT("suv") };
		for (int32 i = 0; i < 6; ++i) { AddSeqVehicle(bReal, Cars[i % 4], At(300 + 560 * i, 118 + (i % 2) * 14, 0), 2.f - 3.f * (i % 3), FLinearColor(0.1f, 0.1f, 0.12f), 0.f); }
	}
	else if (Id == TEXT("sam"))
	{
		USceneComponent* Van = AddSeqVehicle(bReal, TEXT("minibus"), At(230, 190, 0), 176.f, FLinearColor(0.6f, 0.6f, 0.58f), 0.f);
		AddShape(Van, Cylinder, FVector(-90, 0, 330), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 3.4f), Steel);
		AddShape(Van, Sphere, FVector(-90, 0, 502), FRotator::ZeroRotator, FVector(0.06f), FLinearColor(1.f, 0.05f, 0.03f) * 9.f, true, false);
		Glow(Van, FVector(-60, 20, 118), 9.f, 600.f);
	}
	else if (Id == TEXT("agnes"))
	{
		USceneComponent* G = AddGroup(Root, At(60, 70, 0));
		Box(G, FVector(0, 34, 112), FVector(230, 5, 224), Steel); Box(G, FVector(116, 0, 112), FVector(5, 72, 224), Steel);
		Box(G, FVector(0, -8, 228), FVector(250, 110, 8), Steel); Box(G, FVector(0, -8, 240), FVector(250, 110, 18), Snow);
		Box(G, FVector(0, 6, 42), FVector(190, 40, 6), Wood);
		for (const float X : { -84.f, 84.f }) { Box(G, FVector(X, 6, 20), FVector(6, 34, 40), Steel); AddShape(G, Sphere, FVector(X * 0.94f, 0, 18), FRotator::ZeroRotator, FVector(0.74f, 0.8f, 0.6f), Snow); }
		AddShape(G, Cylinder, FVector(-150, -30, 120), FRotator::ZeroRotator, FVector(0.06f, 0.06f, 2.4f), Steel); Box(G, FVector(-150, -30, 214), FVector(4, 34, 34), FLinearColor(0.5f, 0.36f, 0.03f));
	}
	else if (Id == TEXT("joss")) { AddTracks({ At(20, -20, 0), At(700, -10, 0), At(2600, 30, 0) }, 1.f); }
	else if (Id == TEXT("tove"))
	{
		// nose down in the ditch, the ice shut round the hood
		USceneComponent* Truck = AddSeqVehicle(bReal, TEXT("tow"), At(330, 200, -36), 24.f, FLinearColor(0.35f, 0.22f, 0.02f), 0.f);
		Truck->SetWorldRotation(FRotator(-13, 24, 4));
		SeqNamed.Add(TEXT("tow"), Truck);
		AddShape(Root, Sphere, At(560, 300, -2), FRotator(0, 24, 0), FVector(3.6f, 2.6f, 0.05f), FLinearColor(0.03f, 0.045f, 0.06f));
	}
	else if (Id == TEXT("emil"))
	{
		USceneComponent* G = AddGroup(Root, At(90, 140, 0));
		Box(G, FVector(0, 0, 105), FVector(170, 130, 210), FLinearColor(0.3f, 0.29f, 0.26f));
		Box(G, FVector(0, -28, 236), FVector(180, 86, 8), Wood, FRotator(0, 0, -34)); Box(G, FVector(0, 28, 236), FVector(180, 86, 8), Wood, FRotator(0, 0, 34));
		Box(G, FVector(0, -66, 92), FVector(66, 3, 150), FLinearColor(0.02f, 0.02f, 0.022f)); // the open door
		Box(G, FVector(0, -86, 18), FVector(110, 44, 36), FLinearColor(0.2f, 0.2f, 0.2f));
		Box(G, FVector(0, -68, 262), FVector(4, 4, 40), Wood); Box(G, FVector(0, -68, 268), FVector(24, 4, 4), Wood);
		Glow(G, FVector(52, -78, 150), 12.f, 800.f); // beside the door
	}
}

/** What they have in their hands. On the figure, so it goes where they go. Seated: how they have it in the car. */
USceneComponent* AWRDirector::GuestThings(FMoPlayer& P, const FString& Id, bool bSeated)
{
	USceneComponent* Fig = P.Fig.Get();
	if (!Fig) { return nullptr; }
	USceneComponent* G = AddGroup(Fig, FVector::ZeroVector);
	const FLinearColor Steel(0.3f, 0.31f, 0.33f), Leather(0.06f, 0.025f, 0.02f);
	if (Id == TEXT("priya")) { AddShape(G, Cylinder, bSeated ? FVector(46, 0, 88) : FVector(40, 6, 118), bSeated ? FRotator(-78, 14, 0) : FRotator(-7, 0, 0), FVector(0.025f, 0.025f, bSeated ? 1.9f : 2.5f), FLinearColor(0.5f, 0.12f, 0.02f)); }
	else if (Id == TEXT("agnes"))
	{
		Box(G, bSeated ? FVector(26, 0, 78) : FVector(28, 0, 74), FVector(16, 38, 26), Leather);
		if (bSeated) { AddShape(G, Cylinder, FVector(50, 15, 90), FRotator::ZeroRotator, FVector(0.05f, 0.05f, 0.1f), FLinearColor(0.6f, 0.2f, 0.02f)); } // her fare
	}
	else if (Id == TEXT("emil") && !bSeated) { AddShape(G, Cylinder, FVector(34, 0, 74), FRotator::ZeroRotator, FVector(0.27f, 0.27f, 0.015f), FLinearColor(0.6f, 0.6f, 0.58f)); AddShape(G, Cylinder, FVector(34, 0, 79), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.08f), FLinearColor(0.2f, 0.09f, 0.03f)); }
	else if (Id == TEXT("lucille") && !bSeated) { AddSpotLight(G, FVector(24, 14, 112), FRotator(-14, 0, 0), FLinearColor(1.f, 0.95f, 0.8f), 60.f, 900.f, 16.f, false); }
	else if (Id == TEXT("lucille")) { AddShape(G, Sphere, FVector(42, 0, 4), FRotator::ZeroRotator, FVector(0.46f, 0.5f, 0.34f), FLinearColor(0.2f, 0.16f, 0.1f)); } // the sack of cans, under her boots
	else if (Id == TEXT("sam") && bSeated)
	{
		AddShape(G, Cylinder, FVector(2, 0, 110), FRotator(8, 0, 0), FVector(0.24f, 0.24f, 0.025f), MoDark); // headphones, round the neck
		for (const float Y : { -11.f, 11.f }) { AddShape(G, Cylinder, FVector(8, Y, 107), FRotator(90, 0, 0), FVector(0.08f, 0.08f, 0.04f), Steel); }
	}
	else if (Id == TEXT("tove") && bSeated) { Box(G, FVector(44, 0, 85), FVector(4, 40, 2.5f), Steel, FRotator(0, 14, 0)); Box(G, FVector(39, -20, 85), FVector(9, 9, 3), Steel); }
	else if (Id == TEXT("joss") && !bSeated) { HoldProp(&P, FMoProp::Bag); }
	return G;
}

void AWRDirector::GuestIntro(FWRSequence& S, const FString& EventId)
{
	const FMoGuest& G = *MoGuestOf(EventId);
	const FString Id = G.Id;
	FWRMoment& M = *Moment;
	const bool bReal = IsRealStage(MomentStage);
	const FVector O = Stages[MomentStage].Origin, K = O + KidMark, Where = K + FVector(G.At.X, G.At.Y, 0);
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(bReal, Front, Back, Seat, bTall);
	S.Name = TEXT("somebody on the road: ") + Id;
	// what is said to the car can only be said once it is there, so it does not take long over getting there
	const float Sees = 3.f, Close = 6.6f, Stops = 8.4f;
	S.Length = 10.4f;
	GuestPlace(Id, bReal);

	const bool bUnseen = Id == TEXT("sam"); // only a voice, and a van with a light in it
	if (!bUnseen)
	{
		// the hips of somebody sitting are 56 cm up, and about 10 above the seat
		FMoPlayer* P = AddPlayer(bReal, TEXT("guest"), *Id, Id == TEXT("gus") || Id == TEXT("holt") || Id == TEXT("emil") ? TEXT("stranger_male") : TEXT("stranger_female"), Where + FVector(0, 0, G.Sit > 0.f ? G.Sit - 46.f : 0.f), G.Yaw, MoDark, 1.f);
		if (USceneComponent* Things = GuestThings(*P, Id)) { SeqNamed.Add(TEXT("things"), Things); }
		MoAct(M, *P, 0.f, G.Waits, G.Sit <= 0.f, 0.f);
		if (Id == TEXT("tove")) { for (const float T : { 1.9f, 3.8f }) { MoAct(M, *P, T, G.Waits, false, 0.2f); } }
		if (Id == TEXT("lucille")) { MoStop(*P, Sees); MoFace(*P, Close - 1.f, 178.f, 0.9f); }
		else if (G.Sit <= 0.f && FMath::Abs(G.Yaw) < 179.f) { MoStop(*P, Close - 0.2f); MoFace(*P, Close + 0.2f, 180.f, 0.8f); }
		MoAct(M, *P, Close + 0.9f, G.Sees, true, 0.5f);
	}

	const FVector Far = O + FVector(-5000, KidLane, 0), Near = O + FVector(-560, KidLane, 0);
	MoSlide(S, CarRoot, 0.f, Stops, Far, Near, FRotator::ZeroRotator, FRotator::ZeroRotator);
	MoAboard(S.During, Far - O);
	MoAboard(S.After, Near - O);

	// they are there already, and the headlights are a long way off
	const bool bBare = Id == TEXT("priya") || Id == TEXT("holt") || Id == TEXT("joss"); // nothing beside them: from behind their shoulder. The others from the road
	MoStill(MoCut(S, 0.f, Where + (bBare ? FVector(330, 150, 150) : FVector(470, -300, 146)), FVector::ZeroVector, Where + (bBare ? FVector(-700, -190, 96) : FVector(-900, 120, 92)), FVector::ZeroVector, 50.f));
	// what the car sees: too small to be sure of
	if (bTall) { MoCut(S, Sees, FVector(Front + 30, 0, 190), FVector(Front + 30, 0, 190), FVector(2600, 150, 70), FVector(2600, 150, 70), 24.f, 0.2f, true).Stop = 11.f; }
	else { MoCut(S, Sees, FVector(Seat.X + 30, 0, Seat.Z + 58), FVector(Seat.X + 30, 0, Seat.Z + 58), FVector(2600, 150, 78), FVector(2600, 150, 78), 28.f, 0.2f, true).Stop = 11.f; }
	const FVector Look = Where + FVector(bUnseen ? 90 : 0, bUnseen ? 90 : 0, G.Look);
	MoStill(MoCut(S, Close, Where + G.Eye, FVector::ZeroVector, Look, FVector::ZeroVector, G.FOV, 0.f));
	DiHold(S.After, Where + G.Eye - O, Look - O, G.FOV);
	// and the other side: whoever answers, through the windshield, by the lamp in the roof
	const FVector Wheel = CarSeat(0), Beside = CarSeat(1), Two = (Game->GetPresentCompanions().Num() ? (Wheel + Beside) * 0.5 : Wheel) + FVector(4, 0, 64);
	UPointLightComponent* Roof = AddPointLight(CarRoot, Two + FVector(40, 0, 10), MoWarm, 3.f, 420.f, false);
	TWeakObjectPtr<USceneComponent> Lit = Roof;
	const auto Lamp = [Lit](bool bOn) { if (Lit.IsValid()) { Lit->SetVisibility(bOn, true); } };
	MoCue(S, 0.f, [Lamp]() { Lamp(false); }); MoCue(S, Close, [Lamp]() { Lamp(true); }); MoCue(S, S.Length - 0.001f, [Lamp]() { Lamp(false); });
	MoStill(MoCut(S, Close, Near + FVector(Front + 90, Two.Y * 0.4, Two.Z - 16), FVector::ZeroVector, Near + Two - FVector(0, 0, 4), // from below the edge of the roof
		 FVector::ZeroVector, 46.f, 0.f));
	S.Listen.Add(S.Cams.Last()); S.Cams.RemoveAt(S.Cams.Num() - 1);
	MoFade(S, 0.f, 1.f, 1.f, 0.f);
}

void AWRDirector::GuestOutcome(FWRSequence& S, const FString& EventId, const FString& ChoiceId, const FString& Text)
{
	const FMoGuest& G = *MoGuestOf(EventId);
	const FString Id = G.Id;
	FWRMoment& M = *Moment;
	const bool bReal = IsRealStage(MomentStage);
	const FVector O = Stages[MomentStage].Origin, K = O + KidMark, Where = K + FVector(G.At.X, G.At.Y, 0);
	const FVector2D Spot = MoFlat(Where);
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(bReal, Front, Back, Seat, bTall);
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f)); };
	/** A picture that stands still, and is also the one behind the text. */
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) { DiHold(S.After, Eye - O, Look - O, FOV); Still(T, Eye, Look, FOV); };
	const auto Lane = [&](double X, double Y = KidLane) { return O + FVector(X, Y, 0); };
	const auto Drive = [&](float T0, float T1, double X0, double X1) { MoSlide(S, CarRoot, T0, T1, Lane(X0), Lane(X1), FRotator::ZeroRotator, FRotator::ZeroRotator); };
	const auto Aboard = [&](double X0, double X1) { MoAboard(S.During, FVector(X0, KidLane, 0)); MoAboard(S.After, FVector(X1, KidLane, 0)); };
	/** Something of the place that comes or goes at a time. */
	const auto Show = [&](const TCHAR* Name, float T, bool bOn) { if (const TWeakObjectPtr<USceneComponent>* C = SeqNamed.Find(Name)) { TWeakObjectPtr<USceneComponent> W = *C; MoCue(S, T, [W, bOn]() { if (W.IsValid()) { W->SetVisibility(bOn, true); } }); } };
	/** The bar goes up for the car and comes down behind it. */
	const auto LiftBar = [&](float Up, float Down)
	{
		USceneComponent* Bar = SeqNamed.FindRef(TEXT("bar")).Get();
		if (!Bar) { return; }
		const FVector B = Bar->GetComponentLocation();
		MoSlide(S, Bar, Up, Up + 1.2f, B, B, FRotator::ZeroRotator, FRotator(0, 0, 80));
		MoSlide(S, Bar, Down, Down + 1.4f, B, B, FRotator(0, 0, 80), FRotator::ZeroRotator);
	};
	const double Come = -560., Gone = KidMark.X + 5200.;

	FMoPlayer* P = M.Player(TEXT("guest"));
	const bool bRides = Game->GetPresentCompanions().Contains(Id); // the rules have put them in the car already
	if (bRides)
	{
		// the car stops; they walk to their door; the place where they were, with nobody in it; and them in the car, through the window
		const TArray<FString> Party = Game->GetPresentCompanions();
		const int32 Mine = Party.IndexOfByKey(Id) + 1;
		const FVector Place = CarSeat(Mine);
		const bool bSits = G.Sit > 0.f, bCarried = Id == TEXT("sam"), bBar = Id == TEXT("holt");
		// beside the door. At the barrier the car goes through first, and he closes it behind
		const double Stop = Where.X - O.X - Place.X + (bBar ? 330. : -40.);
		const FVector2D Door = MoFlat(Lane(Stop + Place.X, KidLane + 142.));
		const FVector2D From = bCarried ? MoFlat(K + FVector(150, 76, 0)) : Spot;
		if (P) { P->Until = 0.f; }
		// their own body: the rules have already given them a seat
		FMoPlayer* W = BorrowPlayer(Id);
		if (!W) { return; }
		W->Keys.Reset();
		const float Floor = W->Z;
		// he does not leave the barrier before he has been told that he may; somebody who has to be lifted says so first
		const bool bTold = bBar && ChoiceId == TEXT("relieve"), bAsks = bCarried && ChoiceId == TEXT("take");
		const float Late = bAsks ? 6.2f : 0.f, Off = bCarried ? 4.4f + Late : bTold ? 11.4f : bBar && ChoiceId == TEXT("take") ? 10.2f : bBar ? 5.f : bSits ? 4.6f : 2.6f;
		const float There = MoArrive(Off, From, { Door }, 88.f), In = bCarried ? 5.6f + Late : There + 0.9f, Inside = In + 2.2f;
		S.Length = Inside + 5.f;
		MoPlace(*W, 0.f, From, bSits || bCarried ? -90.f : Id == TEXT("gus") ? G.Yaw : 180.f);
		if (bSits || bCarried)
		{
			W->Z = Floor + (bCarried ? 0.f : G.Sit - 46.f);
			MoAct(M, *W, 0.02f, TEXT("hall_sit"), false, 0.f);
			if (bSits) { MoAct(M, *W, Off - 2.6f, TEXT("hall_rise"), true, 0.4f); }
		}
		if (Id == TEXT("gus")) { MoAct(M, *W, 0.3f, TEXT("stamp"), false, 0.3f); Show(TEXT("glow"), 1.5f, false); } // you should never leave one going
		if (bBar)
		{
			LiftBar(0.1f, 3.4f);
			if (bTold) { Show(TEXT("helmet"), Off - 0.1f, true); }
		}
		USceneComponent* Held = GuestThings(*W, Id);
		if (bCarried)
		{
			// they do not walk: somebody has got out, and bends down to them. The rest is a door
			FMoPlayer* Help = BorrowPlayer(Party.Num() > 1 ? Party[0] : FString(TEXT("player")));
			if (Help && Help != W)
			{
				Help->Keys.Reset();
				const FVector2D Beside = From + FVector2D(-20, -74);
				MoPlace(*Help, 0.f, MoFlat(Lane(Stop + Front + 60., KidLane + 120.)), 60.f);
				MoGo(*Help, 0.2f, { Beside }, 90.f);
				MoFace(*Help, 2.4f, 90.f, 0.5f);
				MoAct(M, *Help, 3.f + Late, TEXT("pick_up"), true, 0.4f);
				Help->Until = In; // back in their seat, on the cut
			}
			Show(TEXT("glow"), In, false);
		}
		else
		{
			MoGo(*W, Off, { Door }, 88.f);
			MoFace(*W, There - 0.2f, -90.f, 0.4f);
		}
		// on the cut they are in their seat
		const FVector Sit = Lane(Stop) + Place;
		MoPlace(*W, In, MoFlat(Sit), 0.f);
		MoAct(M, *W, In + 0.01f, TEXT("hall_sit"), false, 0.f);
		if (bBar || Id == TEXT("joss")) { MoAct(M, *W, Inside + 0.6f, TEXT("hall_back"), true, 0.4f, 1.f, Place.Y < 0.f); }
		else if (Id == TEXT("agnes")) { MoAct(M, *W, Inside + 0.8f, TEXT("hall_turn"), true, 0.4f, 1.f, Place.Y > 0.f); }
		TWeakObjectPtr<USceneComponent> Out = Held, Lap = GuestThings(*W, Id, true);
		const float Height = (float)Sit.Z - 56.f;
		if (Lap.IsValid()) { Lap->SetRelativeScale3D(FVector(0.001)); } // not by visibility: showing the figure shows all that is on it
		MoCue(S, In, [this, Id, Height, Out, Lap]()
		{
			if (FMoPlayer* Q = Moment.IsValid() ? Moment->Player(Id) : nullptr) { Q->Z = Height; for (FMoProp& H : Q->Props) { H.DropT = -1.e5f; H.DropAt = FVector(0, 0, -4000); } }
			if (Out.IsValid()) { Out->SetVisibility(false, true); }
			if (Lap.IsValid()) { Lap->SetRelativeScale3D(FVector(1.0)); }
		});
		if (Id == TEXT("emil"))
		{
			// somebody else has to hold the plate
			int32 Lap2 = Mine;
			for (int32 i = 1; i <= Party.Num(); ++i) { if (i != Mine && FMath::Abs(CarSeat(i).X - Place.X) < 40.) { Lap2 = i; } }
			USceneComponent* Cake = AddGroup(Root, Lane(Stop) + CarSeat(Lap2) + FVector(36, 0, 24));
			AddShape(Cake, Cylinder, FVector::ZeroVector, FRotator::ZeroRotator, FVector(0.27f, 0.27f, 0.015f), FLinearColor(0.6f, 0.6f, 0.58f)); AddShape(Cake, Cylinder, FVector(0, 0, 5), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.08f), FLinearColor(0.2f, 0.09f, 0.03f));
			SeqNamed.Add(TEXT("cake"), Cake);
			Show(TEXT("cake"), 0.f, false); Show(TEXT("cake"), In, true);
		}
		if (bCarried) { Drive(0.f, 0.1f, Stop, Stop); } else { Drive(0.f, 2.4f, Come, Stop); }
		Aboard(bCarried ? Stop : Come, Stop);
		Sound(In - 0.8f, TEXT("door"), 0.8f); Sound(In + 0.2f, TEXT("door"), 0.9f);
		if (ChoiceId == TEXT("squeeze") || Text.Contains(TEXT("boxes")))
		{
			// what had to go, in a row on the road
			for (int32 i = 0; i < 4; ++i) { Box(Root, Lane(Stop + Back - 60. - 58. * i, KidLane + 60. - 9. * (i % 2)) + FVector(0, 0, 18), FVector(44, 36, 36), FLinearColor(0.16f, 0.11f, 0.06f), FRotator(0, 8 * i - 10, 0)); }
			for (int32 i = 0; i < 3; ++i) { AddShape(Root, Cylinder, Lane(Stop + Back - 84. - 58. * i, KidLane + 108.) + FVector(0, 0, 17), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.34f), FLinearColor(0.12f, 0.2f, 0.28f)); }
		}
		// the lamp in the roof
		AddPointLight(Root, Sit + FVector(44, Place.Y < 0. ? 22 : -22, 74), MoWarm, 5.f, 420.f, false);
		const double X = Where.X - O.X;
		Still(0.f, bCarried ? K + FVector(-420, 40, 138) : Lane(X - 640., KidMark.Y + 90.) + FVector(0, 0, 142), bCarried ? K + FVector(130, 20, 84) : Lane(X + (bBar ? 120. : 10.), KidLane + 130.) + FVector(0, 0, 92), 48.f);
		Still(In, Where + FVector(-430, 60, 140), Where + FVector(60, 40, 84), 44.f);
		// the front row and whoever sits in the middle through the windshield, the others through their own window
		const FVector Head = Sit + FVector(4, 0, 64);
		const bool bGlass = Mine < 2 || FMath::Abs(Place.Y) < 30.;
		Keep(Inside, bGlass ? Lane(Stop + Front + 70.) + FVector(0, Mine > 1 && Place.Y > 5. ? -50 : Place.Y < 0. ? -70 : 70, Head.Z - O.Z + 14.) : Head + FVector(80, Place.Y < 0. ? -150 : 124, 8), Head + FVector(0, 0, 3), bGlass ? 36.f : 48.f);
		return;
	}
	if (Id == TEXT("tove") && ChoiceId == TEXT("pull"))
	{
		// a chain from bumper to bumper, and the truck comes, or the chain does
		USceneComponent* Truck = SeqNamed.FindRef(TEXT("tow")).Get();
		if (!Truck || !P) { return; }
		const bool bSnaps = Text.Contains(TEXT("chain parts"));
		const double Stop = KidMark.X - 560.;
		const FVector Down = Truck->GetComponentLocation(), Up = Lane(KidMark.X + 200., KidMark.Y + 60.), Hook = Lane(Stop + Front, KidLane + 20.) + FVector(0, 0, 46);
		const FVector Tail = Down + FRotator(0, 24, 0).RotateVector(FVector(-232, 0, 0)) + FVector(0, 0, 84);
		USceneComponent* Chain = AddGroup(Root, (Hook + Tail) * 0.5, (Tail - Hook).Rotation());
		Box(Chain, FVector::ZeroVector, FVector((Tail - Hook).Size(), 3, 3), FLinearColor(0.05f, 0.05f, 0.055f));
		TWeakObjectPtr<USceneComponent> WChain = Chain;
		P->Keys.Reset();
		MoPlace(*P, 0.f, MoFlat(K + FVector(-60, 230, 0)), -20.f); // clear of what comes backward out of the ditch
		MoAct(M, *P, 0.2f, TEXT("wave"), false, 0.3f);
		MoSlide(S, CarRoot, 0.f, 0.1f, Lane(Stop), Lane(Stop), FRotator::ZeroRotator, FRotator::ZeroRotator);
		Drive(1.4f, 5.4f, Stop, Stop - 90.);
		Sound(1.2f, TEXT("mo_spin"), 0.5f);
		if (bSnaps)
		{
			// the loose end comes back over the hood, and there was somebody beside it
			S.Length = 11.f;
			const double At = Stop - 70.;
			FString Who;
			for (const FWRPersonStatus& Q : Game->GetPeopleStatus()) { if (Who.IsEmpty() && Q.Condition.Contains(TEXT("hurt"))) { Who = Q.Id; } }
			if (Who.IsEmpty()) { const TArray<FString> Party = Game->GetPresentCompanions(); Who = Party.Num() ? Party[0] : FString(TEXT("player")); }
			const FVector2D Mark = MoFlat(Lane(At + Front - 30., KidLane + 150.));
			if (FMoPlayer* Hit = BorrowPlayer(Who))
			{
				Hit->Keys.Reset();
				MoPlace(*Hit, 0.f, Mark, 20.f);
				MoAct(M, *Hit, 4.66f, TEXT("reel"), true, 0.1f);
				MoPlace(*Hit, 6.4f, Mark, 60.f);
				MoAct(M, *Hit, 6.41f, TEXT("hold_arm"), true, 0.f);
			}
			USceneComponent* Whip = AddGroup(Root, Lane(At + Front) + FVector(0, 0, 50));
			Box(Whip, FVector(120, 0, 0), FVector(240, 4, 4), FLinearColor(0.05f, 0.05f, 0.055f));
			SeqNamed.Add(TEXT("whip"), Whip);
			Show(TEXT("whip"), 0.f, false); Show(TEXT("whip"), 4.6f, true);
			const FVector End = Whip->GetComponentLocation();
			MoSlide(S, Whip, 4.6f, 4.9f, End, End, FRotator(8, 24, 0), FRotator(160, 14, 0));
			MoSlide(S, Truck, 2.4f, 4.6f, Down, Down + FVector(-46, -18, 12), FRotator(-13, 24, 4), FRotator(-10, 24, 3));
			MoSlide(S, Truck, 4.62f, 5.1f, Down + FVector(-46, -18, 12), Down + FVector(14, 6, -22), FRotator(-10, 24, 3), FRotator(-17, 24, 6));
			MoCue(S, 4.6f, [WChain]() { if (WChain.IsValid()) { WChain->SetVisibility(false, true); } });
			Sound(4.6f, TEXT("crash"), 0.9f);
			MoStop(*P, 3.6f); MoAct(M, *P, 4.7f, TEXT("flinch"), false, 0.1f); MoFace(*P, 6.4f, 200.f, 0.8f);
			Aboard(Stop, Stop - 90.);
			Still(0.f, K + FVector(-190, 620, 150), K + FVector(60, 20, 70), 56.f);
			Still(3.4f, FVector(Mark.X + 330., Mark.Y + 330., O.Z + 142.), FVector(Mark.X - 10., Mark.Y - 60., O.Z + 96.), 50.f);
			Keep(6.4f, FVector(Mark.X - 400., Mark.Y + 170., O.Z + 142.), FVector(Mark.X + 150., Mark.Y + 90., O.Z + 116.), 52.f);
			return;
		}
		S.Length = 14.f;
		MoSlide(S, Truck, 2.2f, 5.6f, Down, Up, FRotator(-13, 24, 4), FRotator(0, 0, 0));
		MoCue(S, 5.5f, [WChain]() { if (WChain.IsValid()) { WChain->SetVisibility(false, true); } });
		P->Until = 7.f; // at the wheel
		// turned round on the cut: she goes back the way you came
		const FVector Turned = Lane(KidMark.X + 160., KidLane - 270.);
		MoSlide(S, Truck, 7.f, 7.02f, Turned, Turned, FRotator(0, 180, 0), FRotator(0, 180, 0));
		MoSlide(S, Truck, 7.4f, 14.f, Turned, Turned - FVector(5200, 0, 0), FRotator(0, 180, 0), FRotator(0, 180, 0));
		if (USceneComponent* Lamp = AddGroup(Truck, FVector(236, 66, 86))) { AddSpotLight(Lamp, FVector::ZeroVector, FRotator(-3, 0, 0), FLinearColor(1.f, 0.9f, 0.7f), 700.f, 5000.f, 24.f, false); TWeakObjectPtr<USceneComponent> L = Lamp; MoCue(S, 0.f, [L]() { if (L.IsValid()) { L->SetVisibility(false, true); } }); MoCue(S, 7.f, [L]() { if (L.IsValid()) { L->SetVisibility(true, true); } }); }
		Sound(7.2f, TEXT("engines"), 0.5f);
		Aboard(Stop, Stop - 90.);
		Still(0.f, K + FVector(-190, 620, 150), K + FVector(60, 20, 70), 56.f);
		Keep(7.f, K + FVector(760, 90, 146), K + FVector(-700, -230, 84), 46.f);
		return;
	}

	// they stay where they are
	const auto Resume = [&](float T) // what they were doing before you came
	{
		if (!P) { return; }
		if (G.Sit > 0.f) { MoAct(M, *P, T, G.Waits, false, 0.9f); return; }
		MoStop(*P, T);
		MoFace(*P, T + 0.3f, Id == TEXT("priya") || Id == TEXT("joss") || Id == TEXT("holt") ? 0.f : G.Yaw, 0.9f);
		MoAct(M, *P, T + 1.6f, Id == TEXT("holt") ? TEXT("stand_dead") : G.Waits, true, 0.8f);
	};
	if (P) { P->Keys.Reset(); if (G.Sit <= 0.f) { MoPlace(*P, 0.f, Spot, 180.f); } MoAct(M, *P, 0.02f, G.Sees, true, 0.f); }
	if (ChoiceId == TEXT("follow"))
	{
		// at walking pace, her in front with the pole. Then she stands aside
		S.Length = 13.f;
		if (P)
		{
			P->Keys.Reset();
			MoPlace(*P, 0.f, MoFlat(Lane(KidMark.X - 260.)), 0.f);
			MoGo(*P, 0.1f, { MoFlat(Lane(KidMark.X + 180.)) }, 70.f);
			MoPlace(*P, 7.f, MoFlat(Lane(KidMark.X + 200., KidLane + 190.)), -110.f);
			MoAct(M, *P, 7.3f, TEXT("wave"), false, 0.3f);
			MoFace(*P, 9.8f, 0.f, 0.8f);
		}
		MoSlide(S, CarRoot, 0.f, 7.f, Lane(Come - 240.), Lane(KidMark.X - 380.), FRotator::ZeroRotator, FRotator::ZeroRotator);
		Drive(7.f, 13.f, KidMark.X - 380., Gone);
		Aboard(Come - 240., Gone);
		Still(0.f, K + FVector(420, 130, 128), K + FVector(-300, -150, 92), 50.f);
		Keep(7.f, K + FVector(-420, 190, 134), K + FVector(700, -90, 108), 48.f);
		return;
	}
	if (ChoiceId == TEXT("round"))
	{
		// out past her, on the side where nobody can see the edge
		S.Length = 11.f;
		const bool bDrops = Text.Contains(TEXT("left side drops"));
		const double Wide = KidLane - 90.;
		if (P) { MoPlace(*P, 0.01f, Spot, 0.f); MoAct(M, *P, 0.03f, G.Waits, false, 0.f); }
		MoSlide(S, CarRoot, 0.f, 3.f, Lane(Come), Lane(KidMark.X - 300., Wide), FRotator::ZeroRotator, FRotator(0, -3, 0));
		if (bDrops)
		{
			MoSlide(S, CarRoot, 3.f, 3.7f, Lane(KidMark.X - 300., Wide), Lane(KidMark.X - 120., Wide - 16.) - FVector(0, 0, 16), FRotator(0, -3, 0), FRotator(-3, -2, -9));
			MoSlide(S, CarRoot, 4.9f, 6.2f, Lane(KidMark.X - 120., Wide - 16.) - FVector(0, 0, 16), Lane(KidMark.X + 160., Wide), FRotator(-3, -2, -9), FRotator::ZeroRotator);
			Sound(3.6f, TEXT("crash"), 0.7f); Sound(4.8f, TEXT("mo_spin"), 0.4f);
			if (P) { MoFace(*P, 3.8f, -120.f, 0.5f); MoAct(M, *P, 4.4f, TEXT("call_out"), true, 0.3f); }
		}
		else { MoSlide(S, CarRoot, 3.f, 5.4f, Lane(KidMark.X - 300., Wide), Lane(KidMark.X + 700., Wide), FRotator(0, -3, 0), FRotator::ZeroRotator); }
		const double On = KidMark.X + (bDrops ? 160. : 700.);
		MoSlide(S, CarRoot, bDrops ? 6.6f : 5.4f, 11.f, Lane(On, Wide), Lane(Gone), FRotator::ZeroRotator, FRotator::ZeroRotator);
		Aboard(Come, Gone);
		Still(0.f, Where + FVector(560, 210, 132), Where + FVector(-240, -130, 80), 54.f);
		Keep(6.4f, Where + FVector(-600, 90, 134), Where + FVector(500, -90, 112), 44.f);
		return;
	}
	const bool bStops = ChoiceId != TEXT("pass");
	if (bStops)
	{
		// a word through the window, or something handed over. Then you go, and they stay
		S.Length = 13.5f;
		const double Stop = Where.X - O.X - Seat.X - 46.;
		// for these you have to get out
		const bool bOut = ChoiceId == TEXT("count") || ChoiceId == TEXT("med") || ChoiceId == TEXT("bag");
		if (bOut) { Drive(0.f, 0.1f, Stop, Stop); } else { Drive(0.f, 2.2f, Come, Stop); }
		Drive(7.f, 13.5f, Stop, Gone);
		Aboard(bOut ? Stop : Come, Gone);
		if (FMoPlayer* You = bOut ? BorrowPlayer(TEXT("player")) : nullptr)
		{
			You->Keys.Reset();
			You->Until = 6.8f; // back at the wheel, on the cut
			if (ChoiceId == TEXT("count"))
			{
				You->Z += G.Sit - 46.f;
				MoPlace(*You, 0.f, Spot + FVector2D(-54, 2), -90.f);
				MoAct(M, *You, 0.02f, TEXT("hall_sit"), false, 0.f);
				MoAct(M, *You, 1.6f, TEXT("hall_turn"), true, 0.5f, 1.f, true);
			}
			else
			{
				const FVector2D To = ChoiceId == TEXT("med") ? MoFlat(K + FVector(150, 58, 0)) : Spot + FVector2D(-8, -86);
				MoPlace(*You, 0.f, MoFlat(Lane(Stop + Front + 40., KidLane + 110.)), 60.f);
				MoGo(*You, 0.2f, { To }, 96.f);
				MoFace(*You, 1.9f, 90.f, 0.5f);
				MoAct(M, *You, 2.8f, ChoiceId == TEXT("med") ? TEXT("look_in") : TEXT("pick_up"), true, 0.4f);
				if (ChoiceId == TEXT("bag")) { MoStop(*You, 4.6f); MoFace(*You, 4.9f, -100.f, 0.7f); MoGo(*You, 5.4f, { MoFlat(Lane(Stop + Front + 40., KidLane + 110.)) }, 100.f); }
			}
		}
		if (P && G.Sit <= 0.f)
		{
			const FVector2D Window = MoFlat(Lane(Stop + Seat.X, KidLane + 138.));
			MoStop(*P, 1.2f);
			MoGo(*P, 1.6f, { Window }, 80.f);
			MoFace(*P, 3.8f, -90.f, 0.5f);
			MoAct(M, *P, 4.4f, Id == TEXT("joss") ? TEXT("open_hands") : TEXT("look_in"), true, 0.5f);
			MoPlace(*P, 6.8f, Spot, Id == TEXT("lucille") || Id == TEXT("gus") ? G.Yaw : 0.f);
			MoAct(M, *P, 6.81f, Id == TEXT("lucille") || Id == TEXT("gus") || Id == TEXT("joss") ? G.Waits : TEXT("stand_dead"), true, 0.f);
		}
		LiftBar(0.2f, 9.4f);
		if (ChoiceId == TEXT("bag")) { Show(TEXT("things"), 3.7f, false); }
		if (ChoiceId == TEXT("med")) { Sound(3.2f, TEXT("door"), 0.6f); }
		// what was given stands there afterwards
		if (ChoiceId == TEXT("trade") || ChoiceId == TEXT("med"))
		{
			USceneComponent* Left = AddGroup(Root, Where + FVector(60, -84, 0));
			for (int32 i = 0; i < 2; ++i) { AddShape(Left, Cylinder, FVector(0, 24.f * i, 17), FRotator::ZeroRotator, FVector(0.2f, 0.2f, 0.34f), Id == TEXT("lucille") ? FLinearColor(0.12f, 0.2f, 0.28f) : FLinearColor(0.3f, 0.28f, 0.24f)); }
			TWeakObjectPtr<USceneComponent> L = Left;
			MoCue(S, 0.f, [L]() { if (L.IsValid()) { L->SetVisibility(false, true); } }); MoCue(S, 6.85f, [L]() { if (L.IsValid()) { L->SetVisibility(true, true); } });
		}
		Still(0.f, Lane(Where.X - O.X + 620., KidLane - 30.) + FVector(0, 0, 138), Lane(Where.X - O.X - 60., KidLane + 90.) + FVector(0, 0, 104), 42.f);
		Keep(6.8f, Where + FVector(-580, 50, 134), Where + FVector(420, -90, 112), 44.f);
		return;
	}
	// past them, and the picture stays with them
	S.Length = 10.5f;
	if (Id == TEXT("holt"))
	{
		// round the end of the barrier, on the wrong side of the road
		const double Wide = KidMark.Y - 420.;
		MoSlide(S, CarRoot, 0.f, 1.5f, Lane(Come), Lane(KidMark.X - 100., Wide), FRotator(0, -14, 0), FRotator(0, -6, 0));
		MoSlide(S, CarRoot, 1.5f, 3.f, Lane(KidMark.X - 100., Wide), Lane(KidMark.X + 1000.), FRotator(0, -6, 0), FRotator(0, 6, 0));
		Drive(3.f, 5.2f, KidMark.X + 1000., KidMark.X + 3400.);
	}
	else { Drive(0.f, 5.2f, Come, KidMark.X + 3400.); }
	Drive(5.2f, 10.5f, KidMark.X + 3400., Gone + 2600.);
	Aboard(Come, Gone + 2600.);
	if (Id == TEXT("lucille") && P) { MoStop(*P, 3.f); MoPlace(*P, 4.8f, MoFlat(Lane(Where.X - O.X - 40., KidLane + 60.)), 0.f); MoAct(M, *P, 4.81f, TEXT("stand_dead"), true, 0.f); } // out in the road, looking after you
	else { Resume(3.f); }
	Sound(1.f, TEXT("engines"), 0.5f);
	if (Id == TEXT("holt")) { Still(0.f, K + FVector(620, 170, 142), Where + FVector(-60, -130, 90), 50.f); }
	else if (Id == TEXT("gus")) { Still(0.f, Lane(Where.X - O.X - 420., KidLane + 300.) + FVector(0, 0, 138), Where + FVector(60, -70, 100), 56.f); }
	else { Still(0.f, Lane(Where.X - O.X + 560., KidLane - 250.) + FVector(0, 0, 138), Where + FVector(-40, -50, 96), 50.f); }
	Keep(4.8f, Where + FVector(-580, 50, 134), Where + FVector(520, -100, 112), 44.f);
}

void AWRDirector::GasIntro(FWRSequence& S)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin;
	const FTransform Car = CarPlace(MomentStage);
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	const auto W = [&](double X, double Y, double Z) { return O + FVector(X, Y, Z); };
	const auto C = [&](double X, double Y, double Z) { return Car.TransformPosition(FVector(X, Y, Z)); };
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(true, Front, Back, Seat, bTall);
	S.Name = TEXT("the back seat");
	S.Length = 17.f;

	// they come back from the shop, one behind the other, with what there was
	TArray<FString> Party = Game->GetPresentCompanions();
	Party.Insert(TEXT("player"), 0);
	const FVector2D Spots[7] = { At(232, 416), At(-66, 446), At(330, 474), At(-140, 380), At(420, 370), At(-190, 460), At(-120, 520) };
	for (int32 i = 0; i < Party.Num(); ++i)
	{
		FMoPlayer* P = BorrowPlayer(Party[i]);
		if (!P) { continue; }
		const FVector2D Spot = Spots[i % 7];
		// out of the door and along the front of the shop, not through it
		static const float Out[7][4] = { { 200, 500, 262, 470 }, { 130, 530, -36, 470 }, { 262, 525, 360, 490 }, { 66, 505, -110, 515 }, { 350, 535, 420, 450 }, { 0, 530, -160, 530 }, { -60, 535, -90, 530 } };
		const float* Q = Out[i % 7];
		P->At = At(Q[0], Q[1]); P->Yaw = -110.f;
		const float T = 0.2f + 0.5f * i;
		MoGo(*P, T, { At(Q[2], Q[3]), Spot }, 96.f);
		MoFace(*P, FMath::Max(8.4f, MoArrive(T, P->At, { At(Q[2], Q[3]), Spot }, 96.f)), MoYaw(Spot, i ? At(150, 700) : At(60, 640)), 0.8f);
		if (i == 0) { HoldProp(P, FMoProp::Can); }
	}
	AddTracks({ C(Seat.X - 60, 150, 0), W(70, 190, 0), W(96, 440, 0), W(520, 520, 0), W(640, 900, 0) }, 0.7f);

	MoStill(MoCut(S, 0.f, W(-560, -330, 142), FVector::ZeroVector, W(80, 260, 106), FVector::ZeroVector, 54.f));
	// the same picture of the back seat as when she slept there
	if (bTall) { MoStill(MoCut(S, 5.2f, C(Seat.X + 80, 330, 190), FVector::ZeroVector, C(Seat.X, 0, Seat.Z + 10), FVector::ZeroVector, 40.f)); }
	else { MoStill(MoCut(S, 5.2f, C(Seat.X + 88, 6, Seat.Z + 62), FVector::ZeroVector, C(Seat.X - 100, 0, Seat.Z + 30), FVector::ZeroVector, 60.f)); }
	MoStill(MoCut(S, 9.4f, W(50, 132, 158), FVector::ZeroVector, W(100, 520, 116), FVector::ZeroVector, 64.f));
	DiHold(S.After, FVector(50, 132, 158), FVector(100, 520, 116), 64.f);
	MoFade(S, 0.f, 1.f, 1.f, 0.f);
	MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
}

void AWRDirector::GasOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin;
	const FTransform Car = CarPlace(MomentStage);
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	const auto W = [&](double X, double Y, double Z) { return O + FVector(X, Y, Z); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, O + Eye, O + Eye, O + Look, O + Look, FOV, 0.f)); };
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { DiHold(S.After, Eye, Look, FOV); return Still(T, Eye, Look, FOV); };
	const TArray<FString> Here = Game->GetPresentCompanions();
	TArray<FMoPlayer*> Party; // the player first
	FMoPlayer* Lost = nullptr; // somebody who went to look and is not of the party any more
	for (const TSharedPtr<FMoPlayer>& P : M.Players)
	{
		if (P->Who.IsEmpty()) { continue; }
		if (P->Who != TEXT("player") && !Here.Contains(P->Who)) { Lost = P.Get(); } else { Party.Add(P.Get()); }
	}
	if (!Party.Num()) { return; }
	FMoPlayer& You = *Party[0];
	for (FMoProp& H : You.Props) { if (H.Kind == FMoProp::Can) { H.DropT = -1.f; H.DropAt = W(-6, 150, 40); } } // set down by the car
	const auto Put = [](FMoPlayer& P, const FVector2D& Spot, float Yaw) { P.Keys.Reset(); P.At = Spot; P.Yaw = Yaw; };

	if (ChoiceId == TEXT("onward"))
	{
		// the horn, three times. Nobody comes. The car goes, and the prints are still there
		S.Length = 16.f;
		MoAboard(S.During, Car.GetLocation() - O);
		MoAboard(S.After, FVector(5200, -760, 0));
		for (FMoPlayer* P : Party) { P->Keys.Reset(); P->Until = -1.f; }
		for (int32 i = 0; i < 3; ++i) { Sound(0.9f + 1.5f * i, TEXT("mo_horn"), 0.32f); }
		MoSlide(S, CarRoot, 7.2f, 10.2f, Car.GetLocation(), W(900, -300, 0), FRotator::ZeroRotator, FRotator(0, -34, 0));
		MoSlide(S, CarRoot, 10.21f, 16.f, W(900, -300, 0), W(5200, -760, 0), FRotator(0, -34, 0), FRotator::ZeroRotator);
		Still(0.f, FVector(620, -330, 140), FVector(20, 60, 112), 48.f);
		Keep(6.f, FVector(-210, 520, 150), FVector(360, -60, 62), 60.f);
		for (const FMoProp& H : You.Props) { TWeakObjectPtr<USceneComponent> Can = H.G; MoCue(S, 6.f, [Can]() { if (Can.IsValid()) { Can->SetVisibility(false, true); } }); } // it goes with them
		return;
	}
	if (Text.Contains(TEXT("bottom of the bank")))
	{
		// something red, moving. You run at it. It is a rag
		S.Length = 15.f;
		const FVector2D Ditch = At(1040, 1196);
		AddShape(Root, Sphere, W(1060, 1212, 1), FRotator(0, 8, 0), FVector(3.6f, 1.5f, 0.02f), FLinearColor(0.002f, 0.003f, 0.005f));
		for (int32 i = 0; i < 4; ++i) { Box(Root, W(930 + 84 * i, 1160 + (i % 2 ? 84 : 0), 5), FVector(70 - 6 * i, 46 + 7 * i, 7), FLinearColor(0.42f, 0.52f, 0.6f), FRotator(i % 2 ? 12 : -9, 24 * i, 5)); }
		Put(You, At(560, 700), 40.f);
		MoAct(M, You, -0.8f, TEXT("call_out"), false, 0.f);
		MoGo(You, 2.1f, { At(820, 980), Ditch }, 300.f, true);
		const float There = MoArrive(2.1f, You.At, { At(820, 980), Ditch }, 300.f);
		MoAct(M, You, There - 0.35f, TEXT("fall_face"), true, 0.2f);
		Sound(There + 0.5f, TEXT("crash"), 0.4f);
		for (int32 i = 1; i < Party.Num(); ++i)
		{
			// the nearest one comes after you; the others are still looking the other way
			Put(*Party[i], i == 1 ? At(330, 620) : At(-250 + 150 * i, 420 + 60 * i), 90.f);
			if (i != 1) { continue; }
			const TArray<FVector2D> Way = { At(760, 930), At(1010, 1100) };
			MoGo(*Party[i], There + 0.6f, Way, 290.f, true);
			MoFace(*Party[i], MoArrive(There + 0.6f, Party[i]->At, Way, 290.f), 62.f, 0.4f);
			MoAct(M, *Party[i], MoArrive(There + 0.6f, Party[i]->At, Way, 290.f) + 0.3f, TEXT("kneel_by"), true, 0.4f);
		}
		FWRSeqCam& Rag = Still(0.f, FVector(1120, 1420, 92), FVector(1030, 1180, 78), 50.f);
		Rag.Focus = 140.f; Rag.Focus1 = 560.f; Rag.FocusAt = 2.4f; Rag.Stop = 3.2f;
		Keep(There + 0.1f, FVector(1300, 960, 118), FVector(1010, 1170, 40), 52.f);
		return;
	}
	if (Lost)
	{
		// they come back to the car one by one. Then what is left in the snow: two lines of prints, a yard apart, like two people who are talking
		S.Length = 17.f;
		Lost->Keys.Reset(); Lost->Until = -1.f;
		for (int32 i = 0; i < Party.Num(); ++i)
		{
			static const float Back7[7][2] = { { -300, 150 }, { -150, 262 }, { 60, 262 }, { -20, 400 }, { 140, 300 }, { -90, 345 }, { -200, 400 } }; // between the pumps and the shop
			const FVector2D Spot = At(Back7[i % 7][0], Back7[i % 7][1]);
			Put(*Party[i], At(-520 - 50 * i, 420 + 60 * (i % 3)), -20.f);
			const float T = 0.3f + 1.1f * i;
			MoGo(*Party[i], T, { Spot }, 124.f);
			MoFace(*Party[i], FMath::Max(7.f, MoArrive(T, Party[i]->At, { Spot }, 124.f)), 52.f, 0.8f);
		}
		MoAct(M, You, 8.4f, TEXT("call_out"), true, 0.4f);
		AddTracks({ W(640, 540, 0), W(960, 1060, 0), W(1420, 1900, 0) }, 1.f);
		AddTracks({ W(560, 600, 0), W(872, 1110, 0), W(1330, 1950, 0) }, 0.7f);
		Still(0.f, FVector(480, 372, 150), FVector(-170, 190, 104), 58.f);
		Keep(9.4f, FVector(560, 420, 166), FVector(930, 1130, 44), 54.f);
		return;
	}
	// her prints go out to the road, and there somebody has stopped, and driven on
	S.Length = 15.f;
	const FLinearColor Rut(0.07f, 0.085f, 0.11f);
	const auto Track = [&](double Y) { for (int32 i = 0; i < 16; ++i) { const double U = (i - 7.5) / 7.5; Box(Root, W(1250 + 900 * U, -250 + Y - 230 * U * U, 1), FVector(150, 21, 1.6f), Rut, FRotator(0, (float)(-FMath::RadiansToDegrees(FMath::Atan(460. * U / 900.))), 0)); } };
	Track(0); Track(-148);
	AddTracks({ W(640, 900, 0), W(900, 300, 0), W(1210, -190, 0) }, 0.7f);
	Put(You, At(470, 520), 60.f);
	MoAct(M, You, 0.2f, TEXT("call_out"), false, 0.4f);
	MoPlace(You, 5.2f, At(980, 130), -66.f);
	MoGo(You, 5.25f, { At(1090, -60), At(1130, -160) }, 124.f);
	const float Got = MoArrive(5.25f, At(980, 130), { At(1090, -60), At(1130, -160) }, 124.f);
	MoFace(You, Got, -16.f, 1.f);
	MoAct(M, You, Got + 0.8f, TEXT("stand_dead"), true, 0.8f);
	for (int32 i = 1; i < Party.Num(); ++i)
	{
		static const float Seek[7][4] = { { 0, 0, 0, 0 }, { 170, 430, -120, 480 }, { 300, 480, 340, 340 }, { 430, 380, 650, 520 }, { 560, 430, 820, 560 }, { 690, 480, 960, 380 }, { 820, 380, 1040, 300 } };
		const float* Q = Seek[i % 7];
		Put(*Party[i], At(Q[0], Q[1]), 60.f + 70.f * i);
		MoGo(*Party[i], 0.3f + 0.4f * i, { At(Q[2], Q[3]) }, 104.f);
		MoPlace(*Party[i], 5.2f, At(790 + 60 * (i % 2), 260 + 120 * i), -60.f);
		MoGo(*Party[i], 5.5f + 0.7f * i, { At(1000 - 110 * i, -210 + 90 * i) }, 112.f);
	}
	Still(0.f, FVector(-420, 40, 146), FVector(330, 560, 96), 56.f);
	Keep(5.2f, FVector(800, -560, 176), FVector(1210, -190, 72), 62.f);
}

// ------------------------------------------------------------------ a voice you know: the radio, and what is at the marker post

/** A small radio on the dashboard with a light behind its dial. The needle does not move, whatever it says. Its light. */
UPointLightComponent* AWRDirector::AddRadio(const FVector& Seat)
{
	USceneComponent* G = AddGroup(CarRoot, FVector::ZeroVector);
	G->SetRelativeLocation(FVector(Seat.X + 62, 0, Seat.Z + SeatsDown + 24));
	Box(G, FVector(4, 0, 0), FVector(14, 26, 9), FLinearColor(0.016f, 0.016f, 0.018f));
	UStaticMeshComponent* Dial = Box(G, FVector(-3.3f, -2, 0.8f), FVector(0.6f, 15, 3.6f), FLinearColor(1.f, 0.55f, 0.18f) * 2.2f);
	Dial->ComponentTags.Add(TEXT("dial"));
	for (int32 i = 0; i < 9; ++i) { Box(G, FVector(-3.7f, -8.6f + 1.65f * i, 1.4f), FVector(0.3f, 0.25f, i % 2 ? 1.f : 1.8f), FLinearColor(0.02f, 0.012f, 0.008f)); }
	Box(G, FVector(-3.9f, 0.6f, 0.8f), FVector(0.3f, 0.35f, 3.6f), FLinearColor(0.5f, 0.01f, 0.01f));
	for (const float Y : { -10.8f, 9.5f }) { AddShape(G, Cylinder, FVector(-4.2f, Y, -0.6f), FRotator(90, 0, 0), FVector(0.028f, 0.028f, 0.02f), FLinearColor(0.12f, 0.12f, 0.13f)); }
	SeqNamed.Add(TEXT("radio"), G);
	return AddPointLight(G, FVector(-10, -2, 3), FLinearColor(1.f, 0.55f, 0.2f), 1.2f, 160.f, false);
}

void AWRDirector::VoiceIntro(FWRSequence& S)
{
	const FString Stage = MomentStage;
	const FVector O = Stages[Stage].Origin;
	VoiceOf = Game->GetHeard();
	S.Name = TEXT("a voice you know");
	S.Length = 17.f;
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(IsRealStage(Stage), Front, Back, Seat, bTall);
	TWeakObjectPtr<UPointLightComponent> Lit = AddRadio(Seat);
	if (Lit.IsValid()) { Lit->SetIntensity(0.f); }
	MoCue(S, 0.f, [this]() { bSeqScroll = true; });
	MoCue(S, 5.6f, [Lit]() { if (Lit.IsValid()) { Lit->SetIntensity(1.2f); } }); // by itself
	MoCue(S, 0.f, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); } }); // and not a sound from it before that
	MoCue(S, 5.6f, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Extra, TEXT("radio"), 1.f); } });
	MoCue(S, 5.6f, [this]() { if (Audio) { Audio->PlayOnce(TEXT("static"), 0.9f); } }, true);
	S.During.Drive = S.After.Drive = 1;
	const FWRShot Out = Stages[Stage].Shots.Num() ? Stages[Stage].Shots[0] : FWRShot();
	MoStill(MoCut(S, 0.f, O + Out.Pos, FVector::ZeroVector, O + Out.Look, FVector::ZeroVector, Out.FOV));
	// the radio, from between the seats; then who is listening
	const FVector Eye(Seat.X + (bTall ? 12 : -18), 13, Seat.Z + SeatsDown + 47), Dial(Seat.X + 62, -1, Seat.Z + SeatsDown + 25);
	MoStill(MoCut(S, 4.8f, O + Eye, FVector::ZeroVector, O + Dial, FVector::ZeroVector, 40.f)).Stop = 5.f;
	MoStill(MoCut(S, 9.4f, O + FVector(Front + 200, -96, Seat.Z + 58), FVector::ZeroVector, O + FVector(Seat.X - 30, 0, Seat.Z + 36), FVector::ZeroVector, 38.f));
	MoZoom(MoCut(S, 13.4f, O + Eye, FVector::ZeroVector, O + Dial, FVector::ZeroVector, 40.f, 0.f), 0.4f, 30.f);
	DiHold(S.After, Eye, Dial + FVector(0, 0, -3), 30.f);
	MoFade(S, 0.f, 0.8f, 1.f, 0.f); MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
}

/** Answered from the car, without stopping. */
void AWRDirector::VoiceOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	const FString Stage = MomentStage;
	const FVector O = Stages[Stage].Origin;
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(IsRealStage(Stage), Front, Back, Seat, bTall);
	TWeakObjectPtr<UPointLightComponent> Lit;
	TWeakObjectPtr<USceneComponent> Glow;
	if (USceneComponent* G = SeqNamed.FindRef(TEXT("radio")).Get())
	{
		TArray<USceneComponent*> Parts; G->GetChildrenComponents(true, Parts);
		for (USceneComponent* C : Parts) { if (UPointLightComponent* L = Cast<UPointLightComponent>(C)) { Lit = L; } if (C->ComponentHasTag(TEXT("dial"))) { Glow = C; } }
	}
	if (Lit.IsValid()) { Lit->SetIntensity(1.2f); }
	const FVector Dialed = Glow.IsValid() ? Glow->GetRelativeScale3D() : FVector(1.0);
	// by its size: showing the car again would show a hidden dial again
	const auto Light = [Lit, Glow, Dialed](bool bOn) { if (Lit.IsValid()) { Lit->SetIntensity(bOn ? 1.2f : 0.f); } if (Glow.IsValid()) { Glow->SetRelativeScale3D(bOn ? Dialed : FVector(0.0001)); } };
	MoCue(S, 0.f, [this]() { bSeqScroll = true; });
	S.During.Drive = S.After.Drive = 1;
	const FVector Eye(Seat.X + (bTall ? 12 : -18), 13, Seat.Z + SeatsDown + 47), Dial(Seat.X + 62, -1, Seat.Z + SeatsDown + 25);
	const auto Radio = [&](float T, float FOV) -> FWRSeqCam& { DiHold(S.After, Eye, Dial + FVector(0, 0, -3), FOV); return MoStill(MoCut(S, T, O + Eye, FVector::ZeroVector, O + Dial, FVector::ZeroVector, FOV)); };
	const auto Faces = [&](float T) { MoStill(MoCut(S, T, O + FVector(Front + 200, -96, Seat.Z + 58), FVector::ZeroVector, O + FVector(Seat.X - 30, 0, Seat.Z + 36), FVector::ZeroVector, 38.f)); };
	const auto Behind = [&](float T)
	{
		// the car from behind, a long way back, getting on with it
		const FVector Pos(Back - 1250, -210, 168), Look(Back + 600, 0, 112);
		MoStill(MoCut(S, T, O + Pos, FVector::ZeroVector, O + Look, FVector::ZeroVector, 30.f));
		DiHold(S.After, Pos, Look, 30.f);
	};
	if (ChoiceId == TEXT("off"))
	{
		// a click, and the light behind the dial is gone. Nobody looks at anybody
		S.Length = 15.f;
		const float Off = 5.8f; // it has said what it has to say
		Radio(0.f, 34.f);
		MoCue(S, Off, [Light]() { Light(false); });
		MoCue(S, Off, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Extra, NAME_None, 0.f); } });
		MoCue(S, Off, [this]() { if (Audio) { Audio->PlayOnce(TEXT("click"), 1.f, 0.2f); } }, true);
		Faces(Off + 1.f);
		Behind(10.8f);
	}
	else if (Text.Contains(TEXT("does not argue")))
	{
		// it says one thing more, and nobody has an answer; least of all in the back seat
		S.Length = 14.f;
		Radio(0.f, 34.f);
		if (bTall) { Faces(4.8f); } else { MoStill(MoCut(S, 4.8f, O + FVector(Seat.X + 88, 6, Seat.Z + 62), FVector::ZeroVector, O + FVector(Seat.X - 100, 0, Seat.Z + 34), FVector::ZeroVector, 60.f)); }
		Behind(9.6f);
	}
	else
	{
		// it is kind about it. It asks one more thing, and it is gone while you look at it
		S.Length = 18.f;
		Faces(0.f);
		Radio(5.2f, 34.f);
		for (int32 i = 0; i < 3; ++i) { MoCue(S, 13.9f + 0.4f * i, [Light]() { Light(false); }); if (i < 2) { MoCue(S, 14.02f + 0.4f * i, [Light]() { Light(true); }); } }
		// and from ahead of them, by the road: the headlights coming on
		const FVector Pos(Front + 980, -330, 118), Look(Front - 60, 0, 104);
		MoStill(MoCut(S, 15.f, O + Pos, FVector::ZeroVector, O + Look, FVector::ZeroVector, 32.f));
		DiHold(S.After, Pos, Look + FVector(0, 0, 14), 32.f);
	}
	MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
}

/** You turned around, or you stopped at a marker post. On the road. */
void AWRDirector::VoiceRoad(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRMoment& M = *Moment;
	const bool bReal = IsRealStage(MomentStage);
	const FVector O = Stages[MomentStage].Origin, K = O + KidMark;
	const auto At = [&](double X, double Y, double Z) { return K + FVector(X, Y, Z); };
	const auto Flat = [&](double X, double Y) { return MoFlat(K) + FVector2D(X, Y); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f)); };
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { DiHold(S.After, Eye - O, Look - O, FOV); return Still(T, Eye, Look, FOV); };
	const auto Drive = [&](float T0, float T1, double X0, double X1) { MoSlide(S, CarRoot, T0, T1, O + FVector(X0, KidLane, 0), O + FVector(X1, KidLane, 0), FRotator::ZeroRotator, FRotator::ZeroRotator); };
	const auto Aboard = [&](double X0, double X1) { MoAboard(S.During, FVector(X0, KidLane, 0)); MoAboard(S.After, FVector(X1, KidLane, 0)); };
	float Front, Back; FVector Seat; bool bTall;
	MeasureCar(bReal, Front, Back, Seat, bTall);
	S.During.Stage = S.After.Stage = MomentStage;
	MoFade(S, 0.f, 0.9f, 1.f, 0.f); MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);

	USceneComponent* Post = AddGroup(Root, At(4, 0, 0));
	Box(Post, FVector(0, 0, 62), FVector(6, 6, 124), FLinearColor(0.3f, 0.31f, 0.33f));
	Box(Post, FVector(-4, 0, 108), FVector(1.5f, 17, 28), FLinearColor(0.02f, 0.13f, 0.07f));
	Box(Post, FVector(-5, 0, 108), FVector(0.8f, 9, 14), FLinearColor(0.7f, 0.7f, 0.7f));
	/** The player gets out on a cut. Until then they are at the wheel. */
	const auto GetOut = [&](float T, TFunction<void(FMoPlayer&)> Do)
	{
		const float Ground = (float)O.Z;
		MoCue(S, T, [this, Ground, Do]() { if (FMoPlayer* You = BorrowPlayer(TEXT("player"))) { You->Keys.Reset(); You->Z = Ground; Do(*You); } });
	};

	if (ChoiceId == TEXT("feed"))
	{
		// a red bag, tied to the post. Then the same post from among the trees, where nobody is
		S.Length = 19.f;
		const double Beside = KidMark.X - Seat.X - 210.;
		USceneComponent* Bag = AddGroup(Root, At(-9, 0, 0));
		AddShape(Bag, Sphere, FVector(-4, 0, 76), FRotator::ZeroRotator, FVector(0.2f, 0.26f, 0.32f), FLinearColor(0.36f, 0.015f, 0.012f));
		AddShape(Bag, Cylinder, FVector(1, 0, 95), FRotator(16, 0, 0), FVector(0.03f, 0.05f, 0.12f), FLinearColor(0.36f, 0.015f, 0.012f));
		const FVector2D Spot = Flat(-46, 4), Door = Flat(-96, -46);
		GetOut(0.f, [this, Spot, Door](FMoPlayer& You)
		{
			You.At = Spot; You.Yaw = 0.f;
			MoAct(*Moment, You, 0.f, TEXT("tie_bag"), false, 0.f);
			MoStop(You, 5.2f);
			MoGo(You, 5.6f, { Door }, 96.f);
			You.Until = 8.f; // back in the car, on the cut
		});
		Aboard(Beside, 6400.);
		Drive(9.2f, 17.5f, Beside, 6400.);
		Still(0.f, At(-250, 240, 140), At(-18, -20, 112), 50.f);
		Keep(8.f, At(500, 1560, 150), At(-60, -60, 86), 17.f);
		Sound(8.6f, TEXT("door"), 0.3f);
		return;
	}

	// ---------- turn. What the headlights find
	const bool bPrints = Text.Contains(TEXT("last two prints")), bDead = Text.Contains(TEXT("snow up to the chest")), bNo = Text.Contains(TEXT("takes the foot out"));
	const TArray<FString> Here = Game->GetPresentCompanions();
	if (VoiceOf.IsEmpty()) { for (const FString& Id : Game->GetAllCompanionIds()) { if (!Here.Contains(Id)) { VoiceOf = Id; break; } } }
	FMoPlayer* Left = nullptr;
	if (!bPrints)
	{
		Left = Here.Contains(VoiceOf) ? BorrowPlayer(VoiceOf) : AddPlayer(bReal, TEXT("left"), *VoiceOf, TEXT("stranger_male"), At(-19, 0, 0), 180.f, MoDark, 1.f);
		if (!Left) { return; }
		Left->Keys.Reset(); Left->At = Flat(-19, 0); Left->Z = (float)O.Z; Left->Yaw = 180.f;
		MoAct(M, *Left, -3.f, TEXT("sit_post"), true, 0.f);
	}
	const double Stop = KidMark.X - Seat.X - 330.; // it stops well short, with the post in its lights
	Drive(0.f, 5.6f, -5200., Stop - 500.);
	Drive(5.61f, 8.f, Stop - 500., Stop);
	Aboard(-5200., Stop);
	const FVector Hood = bTall ? FVector(Front + 30, 0, 190) : FVector(Seat.X + 30, 0, Seat.Z + 58);
	MoCut(S, 0.f, Hood, Hood, FVector(2600, 130, 74), FVector(2600, 130, 74), 26.f, 0.25f, true).Stop = 11.f;
	const FVector Car = O + FVector(Stop, KidLane, 0);
	/** From inside, past the radio with its light on, at whoever is out there. */
	const auto Inside = [&](float T)
	{
		AddRadio(Seat);
		if (bTall) { Keep(T, Car + FVector(Front - 60, -330, 150), At(-20, -20, 70), 44.f); }
		else { Keep(T, Car + FVector(Seat.X - 16, -8, Seat.Z + 48), Car + FVector(Seat.X + 330, 118, 68), 58.f); }
	};
	Sound(8.6f, TEXT("door"), 0.6f);

	if (bPrints)
	{
		// one line of prints out of the trees, to the edge of the road, and there the last two side by side
		S.Length = 20.f;
		const FVector Edge = At(-46, 34, 0);
		AddTracks({ At(560, 1900, 0), At(210, 900, 0), Edge + FVector(6, 22, 0) });
		for (const float Side : { -9.f, 9.f }) { AddShape(Root, Sphere, Edge + FVector(Side, -16, 1.2f), FRotator(0, -90, 0), FVector(0.3f, 0.13f, 0.016f), FLinearColor(0.06f, 0.075f, 0.1f), false, false); }
		const FVector2D From = MoFlat(Car + FVector(Seat.X + 150, 130, 0)), Spot = Flat(-235, 40);
		GetOut(6.4f, [this, From, Spot](FMoPlayer& You)
		{
			You.At = From; You.Yaw = 0.f;
			MoGo(You, 7.4f, { Spot }, 92.f);
			const float There = MoArrive(7.4f, From, { Spot }, 92.f);
			MoFace(You, There, 2.f, 0.4f);
			MoAct(*Moment, You, There + 0.3f, TEXT("stand_dead"), true, 0.8f);
			MoStop(You, There + 3.2f);
			MoFace(You, There + 3.7f, 62.f, 1.2f);
		});
		Still(6.4f, At(-70, -236, 168), At(6, 118, 0), 56.f); // from the road: where they come from, and that they go nowhere
		Inside(14.4f);
	}
	else if (bDead)
	{
		// you kneel there. Then, behind you, through the open door, the radio
		S.Length = 19.f;
		AddShape(Root, Sphere, At(-36, 0, 4), FRotator(0, 14, 0), FVector(1.15f, 1.05f, 1.12f), FLinearColor(0.72f, 0.78f, 0.86f));
		AddShape(Root, Sphere, At(-20, 18, 6), FRotator(0, 60, 0), FVector(0.85f, 0.75f, 1.16f), FLinearColor(0.72f, 0.78f, 0.86f));
		const FVector2D From = MoFlat(Car + FVector(Seat.X + 150, 130, 0)), Spot = Flat(-104, -8);
		GetOut(6.4f, [this, From, Spot](FMoPlayer& You)
		{
			You.At = From; You.Yaw = 0.f;
			MoGo(You, 6.6f, { Spot }, 92.f);
			MoAct(*Moment, You, MoArrive(6.6f, From, { Spot }, 92.f) + 0.2f, TEXT("kneel_by"), true, 0.5f);
		});
		Still(6.4f, At(150, -330, 128), At(-70, -6, 88), 50.f);
		Inside(13.6f);
	}
	else if (bNo)
	{
		// one foot in the car, and out again. Then the mirror: somebody walking behind, in the red of the lamps, smaller and smaller
		S.Length = 21.f;
		const double Beside = KidMark.X - Seat.X + 120.;
		const FVector C = O + FVector(Beside, KidLane, 0);
		const FVector2D Door = MoFlat(C + FVector(Seat.X - 90, 136, 0));
		Drive(6.41f, 6.42f, Stop, Beside);
		Aboard(-5200., Beside + 1500.);
		MoPlace(*Left, 6.4f, Door, -90.f);
		MoAct(M, *Left, 6.41f, TEXT("look_in"), true, 0.f);
		MoStop(*Left, 9.f);
		MoAct(M, *Left, 9.6f, TEXT("step_back"), true, 0.4f);
		MoPlace(*Left, 13.f, MoFlat(O + FVector(Beside + Back - 460, KidLane + 60, 0)), 0.f);
		MoGo(*Left, 13.05f, { MoFlat(O + FVector(Beside + 1500 + Back - 1180, KidLane + 60, 0)) }, 104.f);
		HoldProp(Left, FMoProp::Bag, 13.f);
		Drive(13.f, 20.8f, Beside, Beside + 1500.);
		Still(6.4f, C + FVector(Seat.X - 420, 330, 142), C + FVector(Seat.X - 40, 90, 108), 46.f);
		const FVector Eye(Back - 24, 40, 146);
		MoCut(S, 13.f, Eye, Eye, FVector(Back - 420, 60, 112), FVector(Back - 900, 60, 104), 40.f, 0.12f, true).Stop = 11.f;
		DiHold(S.After, FVector(Beside + 1500., KidLane, 0) + Eye, FVector(Beside + 1500., KidLane, 0) + FVector(Back - 1180, 60, 104), 34.f);
	}
	else
	{
		// it does not move. Then one hand comes up against the light
		S.Length = 21.f;
		MoAct(M, *Left, 8.8f, TEXT("sit_post_hand"), true, 0.4f);
		Still(6.4f, At(-280, 110, 92), At(-14, 2, 66), 44.f);
		const FVector2D Walk0 = Flat(-70, 6), Walk1 = MoFlat(Car + FVector(Seat.X - 40, 176, 0)), Door = MoFlat(Car + FVector(Seat.X - 92, 140, 0));
		MoPlace(*Left, 13.f, Walk0, 180.f);
		MoGo(*Left, 13.05f, { Walk1, Door }, 58.f);
		MoFace(*Left, MoArrive(13.05f, Walk0, { Walk1, Door }, 58.f), -90.f, 0.8f);
		GetOut(6.4f, [this, Walk0, Walk1](FMoPlayer& You)
		{
			You.At = Walk0 + FVector2D(-420, 40); You.Yaw = 0.f;
			You.Until = 19.7f;
			MoPlace(You, 13.f, Walk0 + FVector2D(4, 58), 180.f);
			MoGo(You, 13.05f, { Walk1 + FVector2D(30, 64) }, 58.f);
			MoFace(You, MoArrive(13.05f, Walk0 + FVector2D(4, 58), { Walk1 + FVector2D(30, 64) }, 58.f), -112.f, 0.8f);
		});
		Still(13.f, Car + FVector(Seat.X - 520, 380, 146), Car + FVector(Seat.X + 110, 120, 116), 54.f);
		// everybody is in. One more than before
		S.Length = 22.6f;
		if (Here.Contains(VoiceOf)) { Left->Until = 19.7f; }
		Keep(19.7f, Car + FVector(Front + 200, -96, Seat.Z + 58), Car + FVector(Seat.X - 30, 0, Seat.Z + 40), 38.f);
		Sound(19.8f, TEXT("door"), 0.6f);
	}
}

// ------------------------------------------------------------------ all home: the church hall

namespace
{
	/** The second row has a chair for each of them. The first is the player's. */
	FVector HaSeat(int32 i) { static const float Y[8] = { 112, 172, 232, -112, -172, -232, 292, -292 }; return FVector(590, Y[FMath::Clamp(i, 0, 7)], 0); }
	const FVector HaCandle(868, 24, 77);
	const TCHAR* const HaLocals[7] = { TEXT("townsman"), TEXT("townswoman"), TEXT("hall1"), TEXT("hall2"), TEXT("hall3"), TEXT("hall4"), TEXT("hall5") };
	const FVector2D HaPlaces[7] = { { 480, -112 }, { 480, 112 }, { 700, -122 }, { 700, 182 }, { 700, 122 }, { 700, -182 }, { 480, -182 } };
}

/** A wooden chair, with a name on the back of it: the first is Thomas Ware's, the second Marion Ware's. */
USceneComponent* AWRDirector::AddChair(const FVector& At, int32 Name)
{
	USceneComponent* C = AddGroup(Root, At);
	if (OwnModel(C, TEXT("Church_hall/SM_Hall_Chair"), FVector::ZeroVector))
	{
		static const int32 Papers[8] = { 1, 2, 11, 12, 3, 6, 8, 9 };
		OwnModel(C, FString::Printf(TEXT("Church_hall/SM_Hall_Name%d"), Papers[FMath::Clamp(Name, 0, 7)]), FVector(-26.4f, 0, 77));
		return C;
	}
	const FLinearColor Wood(0.09f, 0.055f, 0.035f);
	Box(C, FVector(0, 0, 43), FVector(42, 44, 4), Wood); Box(C, FVector(-21, 0, 70), FVector(4, 44, 26), Wood);
	for (const float X : { -18.f, 18.f }) { for (const float Y : { -19.f, 19.f }) { Box(C, FVector(X, Y, 21), FVector(4, 4, 42), Wood); } }
	for (const float Y : { -19.f, 19.f }) { Box(C, FVector(-21, Y, 62), FVector(4, 4, 42), Wood); }
	Box(C, FVector(-24, 0, 74), FVector(0.6f, 18, 9), FLinearColor(0.6f, 0.57f, 0.48f));
	return C;
}

/** The clerk's candle, the one light in the hall that stays. */
void AWRDirector::AddCandle(const FVector& At)
{
	USceneComponent* Candle = AddGroup(Root, At);
	SeqNamed.Add(TEXT("candle"), Candle);
	AddShape(Candle, Cylinder, FVector(0, 0, 0.6f), FRotator::ZeroRotator, FVector(0.11f, 0.11f, 0.012f), FLinearColor(0.2f, 0.2f, 0.2f));
	AddShape(Candle, Cylinder, FVector(0, 0, 6), FRotator::ZeroRotator, FVector(0.028f, 0.028f, 0.11f), FLinearColor(0.7f, 0.66f, 0.52f));
	AddShape(Candle, Sphere, FVector(0, 0, 14), FRotator::ZeroRotator, FVector(0.014f, 0.014f, 0.036f), FLinearColor(1.f, 0.62f, 0.22f) * 9.f, true);
	AddPointLight(Candle, FVector(0, 0, 20), FLinearColor(1.f, 0.6f, 0.26f), 12.f, 1300.f, true);
}

void AWRDirector::HallIntro(FWRSequence& S)
{
	FWRMoment& M = *Moment;
	const FVector O = Stages[MomentStage].Origin;
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	S.Name = TEXT("all home");
	S.Length = 35.5f;
	// outside; taken by the hand; a chair is patted; her smile, too long; every head; the clerk, and out go the lamps
	const float Meet = 4.2f, Pat = 9.2f, Beam = 12.8f, In = 16.6f, Desk = 22.6f, Dark = 26.6f, Night = 28.f;
	const float Chair = 10.f; // alone, nobody has a chair patted for them: from her hands straight to her smile

	TArray<FString> Party = Game->GetPresentCompanions();
	Party.Insert(TEXT("player"), 0);

	// a chair for each, and no more
	for (int32 i = 0; i < FMath::Min(Party.Num(), 8); ++i)
	{
		AddChair(O + HaSeat(i), i);
	}
	// the candle is the only light that stays
	AddCandle(O + HaCandle);

	for (int32 i = 0; i < 7; ++i)
	{
		const FVector2D P = At(HaPlaces[i].X, HaPlaces[i].Y);
		FMoPlayer* L = AddPlayer(true, HaLocals[i], HaLocals[i], i == 0 || i == 4 ? TEXT("stranger_male") : TEXT("stranger_female"), FVector(P.X, P.Y, O.Z), 0.f, MoDark, i % 3 ? 0.98f : 1.02f);
		MoAct(M, *L, -0.9f * i, TEXT("hall_sit"), false, 0.f);
		// each of them looks round at whoever sits down next to them. All together, and then for too long
		if (HaPlaces[i].X > 600) { MoAct(M, *L, In + 0.7f, TEXT("hall_back"), true, 0.2f, 1.1f, HaPlaces[i].Y > 0); }
		if (HaPlaces[i].X > 600) { MoAct(M, *L, Desk + 0.1f, TEXT("hall_sit"), false, 0.f); }
	}
	FMoPlayer* Clerk = AddPlayer(true, TEXT("clerk"), TEXT("clerk"), TEXT("stranger_female"), O + FVector(945, 0, 0), 180.f, MoDark, 0.97f);
	MoAct(M, *Clerk, 0.f, TEXT("hall_fold"), false, 0.f);
	MoAct(M, *Clerk, Dark + 1.6f, TEXT("hall_write"), false, 0.6f);

	// first they are kind. She takes your hand in both of hers; he has kept a chair
	FMoPlayer* Hostess = M.Player(TEXT("townswoman"));
	FMoPlayer* Host = M.Player(TEXT("townsman"));
	Hostess->Keys.Reset(); Hostess->At = At(500, 10); Hostess->Yaw = 180.f;
	MoAct(M, *Hostess, 0.f, TEXT("hall_beam"), true, 0.f);
	MoAct(M, *Hostess, Meet + 1.7f, TEXT("hall_welcome"), true, 0.5f);
	const float Smile = Party.Num() > 1 ? Beam : Chair;
	MoPlace(*Hostess, Smile, At(668, 60), MoYaw(FVector2D(668, 60), FVector2D(590, 112)));
	MoAct(M, *Hostess, Smile + 0.01f, TEXT("hall_beam"), true, 0.f, 0.5f);
	MoPlace(*Hostess, In, At(HaPlaces[1].X, HaPlaces[1].Y), 0.f);
	MoAct(M, *Hostess, In + 0.01f, TEXT("hall_sit"), false, 0.f);
	if (Party.Num() > 1)
	{
		MoPlace(*Host, Pat, At(533, 224), -56.f);
		MoAct(M, *Host, Pat + 0.01f, TEXT("hall_pat"), true, 0.f);
		MoPlace(*Host, Beam, At(HaPlaces[0].X, HaPlaces[0].Y), 0.f);
		MoAct(M, *Host, Beam + 0.01f, TEXT("hall_sit"), false, 0.f);
	}

	for (int32 i = 0; i < Party.Num(); ++i)
	{
		FMoPlayer* P = BorrowPlayer(Party[i]);
		if (!P) { continue; }
		const FVector2D From = At(-520 - 88 * (i / 2), i % 2 ? 62 : -48);
		P->At = From; P->Yaw = 0.f;
		MoGo(*P, 0.4f + 0.2f * i, { At(-190 - 70 * (i / 2), i % 2 ? 44 : -36) }, 84.f);
		const FVector Seat = HaSeat(i);
		if (i == 0)
		{
			MoPlace(*P, Meet, At(196, -14), 0.f);
			MoGo(*P, Meet + 0.05f, { At(412, 2) }, 88.f);
			MoAct(M, *P, Meet + 2.4f, TEXT("hall_give"), true, 0.4f);
			if (Party.Num() > 1) { MoPlace(*P, Pat, At(Seat.X, Seat.Y), 0.f); MoAct(M, *P, Pat + 0.01f, TEXT("hall_sit"), false, 0.f); }
			MoPlace(*P, Smile, At(-260, -420), 0.f); // these are your eyes
		}
		else if (i == 1)
		{
			MoPlace(*P, Pat, At(668, 60), 90.f);
			MoGo(*P, Pat + 0.05f, { At(640, 148) }, 78.f);
			MoFace(*P, Pat + 1.4f, 172.f, 0.6f);
		}
		MoPlace(*P, In, At(Seat.X, Seat.Y), 0.f);
		MoAct(M, *P, In + 0.001f - 0.7f * i, TEXT("hall_sit"), false, 0.f);
		P->Keys.Last().T = In + 0.001f;
		MoAct(M, *P, In + 1.8f + 0.3f * i, TEXT("hall_turn"), true, 0.5f, 1.f, i % 2 != 0);
		MoAct(M, *P, Desk + 0.1f, TEXT("hall_sit"), false, 0.f);
	}

	MoStill(MoCut(S, 0.f, O + FVector(-900, -170, 150), FVector::ZeroVector, O + FVector(0, 20, 150), FVector::ZeroVector, 46.f, 0.f));
	// from here to the dark no shot looks toward the back rows: those are coats, and nobody may see it yet
	MoStill(MoCut(S, Meet, O + FVector(388, -156, 150), FVector::ZeroVector, O + FVector(462, 6, 142), FVector::ZeroVector, 54.f, 0.f));
	if (Party.Num() > 1) { MoStill(MoCut(S, Pat, O + FVector(420, 6, 146), FVector::ZeroVector, O + FVector(578, 178, 116), FVector::ZeroVector, 62.f, 0.f)); }
	MoStill(MoCut(S, Smile, O + FVector(586, 116, 126), FVector::ZeroVector, O + FVector(664, 62, 162), FVector::ZeroVector, 46.f, 0.f));
	MoStill(MoCut(S, In, O + FVector(408, 0, 190), FVector::ZeroVector, O + FVector(700, 20, 96), FVector::ZeroVector, 84.f, 0.f));
	MoStill(MoCut(S, Desk, O + FVector(520, 6, 124), FVector::ZeroVector, O + FVector(900, 0, 108), FVector::ZeroVector, 38.f, 0.f));
	const FVector Eye(1010, 100, 142), Look(560, -10, 102);
	MoStill(MoCut(S, Night, O + Eye, FVector::ZeroVector, O + Look, FVector::ZeroVector, 62.f, 0.f));
	DiHold(S.After, Eye, Look, 62.f);
	// it is all said here, and not again on the page behind it. He and she answer while they are in the picture; the lamps go when the clerk says so
	{
		struct FSaid { const TCHAR* Key; float T; };
		const FSaid When[] = { { TEXT("Good evening"), 4.8f }, { TEXT("All settled"), Desk + 0.1f }, { TEXT("still looking at us"), In + 1.3f } };
		float Next = 0.4f; int32 Homes = 0;
		for (const FString& Para : Game->GetScreen().Paras)
		{
			for (const FWRLine& L : WRLines::Split(Para, Game->FindTemplate(Para), NameToId))
			{
				float From = Next;
				for (const FSaid& W : When) { if (L.Text.Contains(W.Key)) { From = FMath::Max(From, W.T); } }
				if (L.Text.StartsWith(TEXT("All home"))) { From = FMath::Max(From, Homes++ ? 14.4f : 11.2f); }
				FWRSeqSub Sub; Sub.Line = L; Sub.Who = L.Speaker; Sub.T0 = From; Sub.T1 = From + 1.4f + 0.055f * L.Text.Len();
				S.Subs.Add(Sub);
				Next = Sub.T1;
			}
		}
		S.bTextShown = Homes > 0;
	}
	const FString Stage = MomentStage;
	// the lamps go, the smiles stay: nothing in those faces moves from here on
	MoCue(S, Dark, [this, Stage]() { DouseLamps(Stage, true); for (const TCHAR* L : HaLocals) { SetMood(L, nullptr, true); } SetMood(TEXT("clerk"), nullptr, true); });
	// the storm stays outside with the door; one chair, for you. The breathing comes up with the heads, and stops with the lamps
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Room = [this](const TCHAR* Storm, float Wind, float Breath) { if (Audio) { Audio->SetLoop(UWRAudio::Wind, Storm, Wind); Audio->SetLoop(UWRAudio::Bed, Breath > 0.f ? FName(TEXT("hall")) : FName(NAME_None), Breath); Audio->SetLoop(UWRAudio::Extra, TEXT("air"), 0.7f); } };
	MoCue(S, 0.f, [Room]() { Room(TEXT("wind2"), 0.8f, 0.f); });
	Sound(Meet - 0.3f, TEXT("door"), 0.4f);
	MoCue(S, Meet, [Room]() { Room(TEXT("wind1"), 0.35f, 0.25f); });
	Sound((Party.Num() > 1 ? Pat : In) + 0.5f, TEXT("chair"), 0.5f);
	MoCue(S, In + 0.7f, [Room]() { Room(TEXT("wind1"), 0.2f, 1.f); });
	Sound(10.4f, TEXT("all_home"), 0.6f); // she has asked, and the whole room says it
	MoCue(S, Dark, [this]() { HushNow(); });
	Sound(Dark, TEXT("click"), 0.7f);
	MoCue(S, Dark, [Room]() { Room(TEXT("wind1"), 0.05f, 0.f); });
	MoCue(S, Night + 0.6f, [Room]() { Room(TEXT("wind1"), 0.35f, 1.f); });
	MoFade(S, 0.f, 1.4f, 1.f, 0.f);
}

void AWRDirector::HallOutcome(FWRSequence& S, const FString& ChoiceId, const FString& Text)
{
	FWRMoment& M = *Moment;
	const FString Stage = MomentStage;
	const FVector O = Stages[Stage].Origin;
	const auto At = [&](double X, double Y) { return FVector2D(O.X + X, O.Y + Y); };
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { return MoStill(MoCut(S, T, O + Eye, FVector::ZeroVector, O + Look, FVector::ZeroVector, FOV, 0.f)); };
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) -> FWRSeqCam& { DiHold(S.After, Eye, Look, FOV); return Still(T, Eye, Look, FOV); };
	const TArray<FString> Here = Game->GetPresentCompanions();
	TArray<FMoPlayer*> Party, Locals;
	FMoPlayer* You = nullptr; FMoPlayer* Lost = nullptr; // whoever does not come out with the others
	for (const TSharedPtr<FMoPlayer>& P : M.Players)
	{
		if (P->Who.IsEmpty()) { if (P->Name != TEXT("clerk")) { Locals.Add(P.Get()); } continue; }
		Party.Add(P.Get());
		if (P->Who == TEXT("player")) { You = P.Get(); } else if (!Here.Contains(P->Who)) { Lost = P.Get(); }
	}
	FMoPlayer* Clerk = M.Player(TEXT("clerk"));
	FMoPlayer* Man = M.Player(TEXT("townsman"));
	FMoPlayer* Woman = M.Player(TEXT("townswoman"));
	if (!You || !Clerk || !Man || !Woman || Locals.Num() < 7) { return; }
	DouseLamps(Stage, true);
	const auto SitStill = [&](FMoPlayer& P, float T) { MoAct(M, P, T, TEXT("hall_sit"), false, 0.f); };
	/** A lamp in somebody's hand: nothing but dark until the match. */
	const auto LightLamp = [&](float T)
	{
		USceneComponent* G = AddGroup(Root, O + FVector(HaSeat(0).X + 74, HaSeat(0).Y - 20, 128));
		AddShape(G, Cylinder, FVector(0, 0, -11), FRotator::ZeroRotator, FVector(0.15f, 0.15f, 0.05f), FLinearColor(0.1f, 0.1f, 0.11f));
		AddShape(G, Cylinder, FVector(0, 0, 10), FRotator::ZeroRotator, FVector(0.12f, 0.12f, 0.04f), FLinearColor(0.1f, 0.1f, 0.11f));
		AddShape(G, Sphere, FVector(0, 0, 0), FRotator::ZeroRotator, FVector(0.1f, 0.1f, 0.15f), FLinearColor(1.f, 0.66f, 0.3f) * 5.f, true);
		TWeakObjectPtr<UPointLightComponent> L = AddPointLight(G, FVector(0, 0, 26), FLinearColor(1.f, 0.7f, 0.4f), 20.f, 1700.f, true);
		G->SetVisibility(false, true);
		TWeakObjectPtr<USceneComponent> Lamp = G;
		MoSlide(S, G, T, T + 1.f, G->GetComponentLocation() - FVector(6, 12, 24), G->GetComponentLocation() + FVector(0, 0, 14), FRotator::ZeroRotator, FRotator::ZeroRotator);
		MoCue(S, T, [Lamp]() { if (Lamp.IsValid()) { Lamp->SetVisibility(true, true); } });
		return G;
	};
	/** Out along the aisle, one behind the other, from the cut on. */
	const auto WalkOut = [&](float T, const FMoPlayer* Stays)
	{
		int32 k = 0;
		for (int32 i = Party.Num() - 1; i >= 0; --i)
		{
			FMoPlayer* P = Party[i];
			if (P == Stays) { continue; }
			const FVector2D From = At(430 + 54 * k, k % 2 ? 30 : -30);
			MoPlace(*P, T, From, 180.f);
			MoGo(*P, T + 0.01f, { At(260, k % 2 ? 4 : -34), At(40, k % 2 ? -14 : -46), At(-110, k % 2 ? -14 : -46), At(-150 - 40 * (k % 3), -330 - 50 * k) }, 88.f); // and round the corner, out of sight
			++k;
		}
	};
	/** Every head turns, and goes on turning, after whoever goes out. Nobody is smiling now; the faces change on the cut before it. */
	const auto After = [&](float Cuts, float T) { MoCue(S, Cuts, [this]() { for (const TCHAR* L : HaLocals) { SetMood(L, TEXT("Crowd_Stare"), false); } }); int32 i = 0; for (FMoPlayer* L : Locals) { MoAct(M, *L, T + 0.12f * (i++ % 3), TEXT("hall_back"), true, 0.3f, 0.8f, L->At.Y > O.Y); } };

	const FVector Front(1010, 100, 142), Across(560, -10, 102), Door(18, 62, 152);

	if (ChoiceId == TEXT("own") && Text.Contains(TEXT("wrists")))
	{
		// up, and then a great many hands. None of them is angry
		S.Length = 19.f;
		MoAct(M, *You, 0.8f, TEXT("hall_rise"), true, 0.3f, 1.2f);
		Still(0.f, FVector(960, -80, 134), FVector(590, 90, 126), 46.f);
		const float Cut = 6.f;
		const FVector Seat = HaSeat(0);
		MoAct(M, *You, Cut, TEXT("hall_held"), false, 0.f);
		MoAct(M, *You, 13.f, TEXT("hall_held"), false, 1.2f, 0.45f); // tired
		MoPlace(*Woman, Cut, At(Seat.X - 34, Seat.Y + 2), 0.f); MoAct(M, *Woman, Cut, TEXT("hall_stroke"), false, 0.f);
		FMoPlayer* Left = M.Player(TEXT("hall3")); FMoPlayer* Right = M.Player(TEXT("hall2"));
		MoPlace(*Left, Cut, At(Seat.X + 30, Seat.Y - 86), 90.f); MoAct(M, *Left, Cut, TEXT("hall_grip"), false, 0.f);
		// on the other side whoever sits there has made room
		for (FMoPlayer* P : Party) { if (P != You && FMath::Abs(P->At.X - O.X - Seat.X) < 5 && FMath::Abs(P->At.Y - O.Y - 172) < 5) { MoPlace(*P, Cut, At(Seat.X - 56, 226), -30.f); } }
		MoPlace(*Right, Cut, At(Seat.X + 30, Seat.Y + 86), -90.f); MoAct(M, *Right, Cut, TEXT("hall_grip"), false, 0.f);
		MoAct(M, *Clerk, 0.f, TEXT("hall_fold"), false, 0.5f);
		Still(Cut, FVector(850, 50, 134), FVector(590, 114, 120), 58.f);
		Keep(12.6f, FVector(960, 210, 146), FVector(590, 60, 104), 50.f);
	}
	else if (ChoiceId == TEXT("own"))
	{
		// one stands up. A long time later, another
		S.Length = 25.5f;
		MoAct(M, *You, 0.8f, TEXT("hall_rise"), true, 0.3f);
		MoAct(M, *Man, 8.4f, TEXT("hall_rise"), true, 0.4f, 0.42f);
		MoAct(M, *Clerk, 0.f, TEXT("hall_fold"), false, 0.5f);
		Still(0.f, FVector(960, -80, 134), FVector(590, 90, 126), 46.f);
		Still(7.f, FVector(470, 60, 128), FVector(503, -116, 126), 50.f); // from the side: the coats behind him are for the lamp
		Still(18.4f, FVector(700, 40, 122), FVector(945, 0, 106), 36.f);
		Keep(21.2f, Front, Across + FVector(0, 0, 14), 62.f);
	}
	else if (ChoiceId == TEXT("answer") && Lost)
	{
		// somebody sits up straight. Then looks round, politely, to see who that is you are talking to
		S.Length = 18.f;
		const FVector2D P = Lost->At - MoFlat(O);
		const double Side = P.Y > 0 ? 1 : -1;
		MoAct(M, *Lost, -0.5f, TEXT("hall_sit_up"), true, 0.f, 0.7f);
		MoAct(M, *You, 5.6f, TEXT("hall_rise"), true, 0.4f, 1.3f);
		Still(0.f, FVector(P.X + 86, P.Y - 40 * Side, 122), FVector(P.X, P.Y + 2 * Side, 117), 62.f);
		const float Cut = 7.f;
		MoPlace(*You, Cut, At(P.X + 40, P.Y + 74 * Side), (float)(Side * -122.));
		MoAct(M, *You, Cut, TEXT("kneel_by"), true, 0.f, 20.f);
		for (FMoPlayer* Q : Party) { if (Q != You && Q != Lost && FMath::Abs(Q->At.Y - Lost->At.Y - 60 * Side) < 6) { MoPlace(*Q, Cut, Lost->At + FVector2D(-54, 64 * Side), (float)(Side * -48.)); } } // up, and behind them
		MoAct(M, *Lost, Cut + 2.f, TEXT("hall_turn"), true, 0.5f, 0.8f, Side < 0);
		MoAct(M, *Lost, 13.4f, TEXT("hall_sit"), false, 1.4f);
		Keep(Cut, FVector(P.X + 88, P.Y - 16 * Side, 128), FVector(P.X, P.Y + 22 * Side, 126), 76.f);
	}
	else if (ChoiceId == TEXT("answer"))
	{
		// it costs nothing. A dish, a tick, and a page that is all in one hand
		S.Length = 17.f;
		MoAct(M, *Clerk, 0.f, TEXT("hall_fold"), false, 0.4f);
		MoAct(M, *Clerk, 8.6f, TEXT("hall_write"), false, 0.f);
		Still(0.f, FVector(520, 6, 124), FVector(900, 0, 108), 38.f);
		const FVector Seat = HaSeat(0);
		USceneComponent* Dish = AddGroup(Root, O + Seat + FVector(34, 0, 78));
		AddShape(Dish, Cylinder, FVector(0, 0, 0), FRotator::ZeroRotator, FVector(0.22f, 0.22f, 0.07f), FLinearColor(0.42f, 0.4f, 0.34f));
		AddShape(Dish, Sphere, FVector(0, 0, 2), FRotator::ZeroRotator, FVector(0.19f, 0.19f, 0.06f), FLinearColor(0.2f, 0.09f, 0.03f));
		Dish->SetVisibility(false, true);
		TWeakObjectPtr<USceneComponent> Given = Dish;
		MoCue(S, 3.6f, [Given]() { if (Given.IsValid()) { Given->SetVisibility(true, true); } }); // on the cut
		MoAct(M, *You, 3.6f, TEXT("sit_stare"), true, 0.f);
		MoAct(M, *Woman, 3.6f, TEXT("hall_sit_up"), true, 0.f);
		Still(3.6f, FVector(690, 44, 132), FVector(572, 116, 96), 68.f);
		// the register, over the clerk's shoulder: line under line, and every line the same hand
		USceneComponent* Page = AddGroup(Root, O + FVector(896, -14, 79.9f));
		for (int32 i = 0; i < 15; ++i)
		{
			const FLinearColor Ink = FMath::Lerp(FLinearColor(0.02f, 0.02f, 0.05f), FLinearColor(0.2f, 0.09f, 0.04f), i / 14.f); // brown at the top of the page
			for (const float Side : { -1.f, 1.f }) { Box(Page, FVector(-13.f + 1.9f * i, Side * 13.f - 2.f, 0), FVector(0.5f, 13.f + (i * 7) % 5, 0.12f), Ink); Box(Page, FVector(-13.f + 1.9f * i, Side * 13.f + 8.f, 0), FVector(0.9f, 0.9f, 0.12f), Ink); }
		}
		Keep(8.6f, FVector(952, -44, 142), FVector(884, -6, 82), 44.f);
		Sound(9.2f, TEXT("mo_scratch"), 0.25f);
	}
	else if (ChoiceId == TEXT("strike") && Lost)
	{
		// they go. One of them sits, and watches them to the door, and somebody takes hold of a hand
		S.Length = 18.f;
		const FVector2D P = Lost->At - MoFlat(O);
		const double Side = P.Y > 0 ? 1 : -1;
		for (int32 i = 0; i < Party.Num(); ++i) { if (Party[i] != Lost) { MoAct(M, *Party[i], 0.7f + 0.5f * i, TEXT("hall_rise"), true, 0.3f, 1.2f); } }
		Still(0.f, Front, Across + FVector(0, 0, 14), 62.f);
		const float Cut = 5.4f;
		WalkOut(Cut, Lost);
		MoAct(M, *Lost, Cut, TEXT("hall_back"), true, 0.f, 0.9f, Side > 0);
		After(Cut, Cut + 0.4f);
		Still(Cut, Door, FVector(620, P.Y > 0 ? 20 : -60, 104), 54.f);
		// she sits beside them now
		bool bChair = false;
		for (int32 i = 0; i < FMath::Min(Party.Num(), 8); ++i) { bChair = bChair || FMath::Abs(HaSeat(i).Y - P.Y - 60 * Side) < 6; }
		if (!bChair) { AddChair(O + FVector(P.X, P.Y + 60 * Side, 0), 7)->SetVisibility(true, true); }
		MoPlace(*Woman, 12.f, At(P.X, P.Y + 60 * Side), 0.f);
		MoCue(S, 12.f, [this]() { SetMood(TEXT("townswoman"), TEXT("Crowd_Happy"), true); });
		MoAct(M, *Woman, 12.f, TEXT("hall_turn"), true, 0.f, 6.f, Side > 0);
		MoAct(M, *Lost, 12.f, TEXT("hall_back"), true, 0.f, 6.f, Side > 0);
		MoAct(M, *Lost, 13.2f, TEXT("hall_turn"), true, 1.4f, 1.f, Side < 0);
		Keep(12.f, FVector(P.X + 88, P.Y - 6 * Side, 124), FVector(P.X, P.Y + 26 * Side, 118), 74.f);
	}
	else if (ChoiceId == TEXT("lamp"))
	{
		const bool bCoats = Text.Contains(TEXT("only coats"));
		const float Lit = 3.2f;
		MoAct(M, *You, 0.5f, TEXT("hall_rise"), true, 0.3f, 1.4f);
		MoAct(M, *You, Lit - 0.6f, TEXT("hall_lamp"), true, 0.5f);
		USceneComponent* Lamp = LightLamp(Lit);
		MoAct(M, *Clerk, 0.f, TEXT("hall_fold"), false, 0.5f);
		Sound(Lit - 0.1f, TEXT("mo_match"), 0.5f);
		if (bCoats)
		{
			// the light goes back along the rows. A row of people, and a row, and then coats
			S.Length = 19.f;
			Still(0.f, Front, Across + FVector(0, 0, 14), 62.f);
			for (FMoPlayer* P : Party) { if (P != You) { MoAct(M, *P, Lit + 1.6f, TEXT("hall_back"), true, 0.3f, 0.9f, P->At.Y > O.Y); } }
			// a few steps along the aisle with it
			MoPlace(*You, 7.4f, At(536, 6), 180.f);
			MoAct(M, *You, 7.4f, TEXT("hall_lamp"), true, 0.f, 20.f);
			MoSlide(S, Lamp, 7.4f, 7.41f, O + FVector(470, -14, 142), O + FVector(470, -14, 142), FRotator::ZeroRotator, FRotator::ZeroRotator);
			Still(7.4f, FVector(640, 44, 156), FVector(300, 110, 104), 54.f);
			// and what the clerk has for you
			USceneComponent* Tins = AddGroup(Root, O + FVector(866, -48, 77));
			Box(Tins, FVector(0, 0, 9), FVector(26, 36, 18), FLinearColor(0.22f, 0.15f, 0.08f));
			for (int32 i = 0; i < 6; ++i) { AddShape(Tins, Cylinder, FVector(i % 2 ? 6 : -6, -11.f + 11.f * (i / 2), 18), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.1f), FLinearColor(0.4f, 0.4f, 0.42f)); }
			MoAct(M, *Clerk, 12.4f, TEXT("hall_write"), false, 0.f);
			MoSlide(S, Tins, 12.8f, 14.4f, O + FVector(890, -56, 77), O + FVector(862, -48, 77), FRotator::ZeroRotator, FRotator::ZeroRotator);
			Tins->SetVisibility(false, true);
			TWeakObjectPtr<USceneComponent> Box6 = Tins;
			MoCue(S, 12.4f, [Box6]() { if (Box6.IsValid()) { Box6->SetVisibility(true, true); } });
			Keep(12.4f, FVector(640, -40, 128), FVector(905, -14, 100), 42.f);
		}
		else
		{
			// every face away from it, at once. Then the wall
			S.Length = 19.f;
			for (FMoPlayer* L : Locals) { MoAct(M, *L, Lit + 0.15f, TEXT("hall_away"), true, 0.12f, 1.f, L->At.Y > O.Y + 100); }
			Still(0.f, Front, Across + FVector(0, 0, 14), 62.f);
			const float Knock = 8.f;
			for (int32 i = 0; i < 3; ++i) { Sound(Knock + 0.45f * i, TEXT("mo_knock"), 0.55f); Sound(Knock + 3.f + 0.3f * i, TEXT("mo_knock"), 0.8f); Sound(Knock + 5.f + 0.22f * i, TEXT("mo_knock"), 1.f); }
			for (FMoPlayer* P : Party) { if (P != You) { MoAct(M, *P, Knock + 0.5f, TEXT("hall_turn"), true, 0.25f, 1.6f); } }
			for (FMoPlayer* L : Locals) { MoAct(M, *L, Knock + 1.6f, TEXT("hall_ears"), true, 0.4f); }
			MoAct(M, *Clerk, Knock + 1.4f, TEXT("hall_ears"), true, 0.5f);
			Still(7.4f, FVector(840, -150, 128), FVector(560, 330, 118), 50.f); // the dark window above them
			Keep(12.6f, FVector(930, -290, 138), FVector(520, 60, 98), 58.f);
		}
	}
	else if (ChoiceId == TEXT("slip"))
	{
		// nobody lays a hand on them. The faces come round after them, one row after the other
		const bool bWrong = Lost != nullptr && CarRoot && Game->HasCar();
		S.Length = bWrong ? 22.f : 17.f;
		for (int32 i = 0; i < Party.Num(); ++i) { MoAct(M, *Party[i], 0.5f + 0.4f * i, TEXT("hall_rise"), true, 0.3f, 1.3f); }
		Still(0.f, Front, Across + FVector(0, 0, 14), 62.f);
		const float Cut = 4.8f;
		WalkOut(Cut, Lost);
		const FString Coat = Lost ? TEXT("coat_") + Lost->Who : FString();
		const TCHAR* Instead = WreckPeople.Has(*Coat) ? *Coat : TEXT("townswoman");
		if (bWrong)
		{
			// she is not in her chair any more. Somebody in the right coat is the last to leave, with the head down
			MoPlace(*Woman, Cut, At(-260, -420), 0.f);
			FMoPlayer* Last = AddPlayer(true, TEXT("last"), Instead, TEXT("stranger_female"), O + FVector(430 + 54 * (Party.Num() - 1), 0, 0), 180.f, MoDark, 0.98f);
			Last->From = Cut;
			MoGo(*Last, Cut + 0.01f, { At(260, -20), At(40, -30), At(-110, -30), At(-190, -420) }, 84.f);
		}
		if (Lost) { MoPlace(*Lost, Cut, At(HaSeat(7).X, -292), 0.f); MoAct(M, *Lost, Cut, TEXT("hall_sit"), false, 0.f); }
		After(Cut, Cut + 0.6f);
		Keep(Cut, Door, FVector(640, -30, 104), 56.f);
		if (bWrong)
		{
			// in the car. The light goes on
			const float Car = 12.f, On = 14.f;
			const FWRStageDef& St = Stages[Stage];
			float Front1, Back1; FVector Seat; bool bTall;
			MeasureCar(true, Front1, Back1, Seat, bTall);
			for (FMoPlayer* P : Party) { P->Until = FMath::Min(P->Until, Car); }
			Lost->Until = Car;
			S.During.bSeated = S.After.bSeated = true;
			const int32 Free = FMath::Clamp(Here.Num() + 1, 1, FMath::Max(1, RealSeats.Num() - 1));
			const FVector Sit = RealSeats.IsValidIndex(Free) ? RealSeats[Free] : FVector(-87, 0, 88);
			FMoPlayer* Her = AddPlayer(true, TEXT("instead"), Instead, TEXT("stranger_female"), O, 0.f, MoDark, 0.98f);
			Her->bOnCar = true; Her->At = MoFlat(Sit); Her->Z = (float)Sit.Z - 56.f; Her->Yaw = 0.f; Her->From = Car;
			Her->Keys.Reset(); MoAct(M, *Her, -1.f, TEXT("hall_sit"), false, 0.f);
			TWeakObjectPtr<UPointLightComponent> Dome = AddPointLight(CarRoot, FVector(Seat.X - 34, 0, Seat.Z + 66), FLinearColor(1.f, 0.8f, 0.56f), 0.f, 420.f, false);
			SeqNamed.Add(TEXT("dome"), Dome.Get());
			MoCue(S, On, [Dome]() { if (Dome.IsValid()) { Dome->SetIntensity(3.2f); } });
			const FRotator Turned(0, St.CarYaw, 0);
			const FVector Eye = St.CarPos + Turned.RotateVector(FVector(Front1 + 170, -60, Seat.Z + 56)), To = St.CarPos + Turned.RotateVector(FVector(Seat.X - 40, 0, Seat.Z + 34));
			if (!bTall) { Still(Car, Eye, To, 38.f); }
			Keep(bTall ? Car : 17.4f, St.CarPos + Turned.RotateVector(FVector(Sit.X + 104, (float)Sit.Y * 0.3f, Sit.Z + 70)), St.CarPos + Turned.RotateVector(FVector(Sit.X, Sit.Y, Sit.Z + 62)), 56.f);
			Sound(Car + 0.2f, TEXT("door"), 0.6f); Sound(On, TEXT("mo_pat"), 0.2f);
		}
	}
	MoFade(S, 0.f, 0.6f, 1.f, 0.f);
}

// ------------------------------------------------------------------ boxes to go: the bag from the diner, at the fire

namespace
{
	/** Where the crate with the boxes stands: by the fire, on the side of the one who has the bag. */
	FVector BoSpot(const FVector& Middle, const FVector& C) { const FVector D = (C - Middle).GetSafeNormal2D(); return Middle + FRotator(0, 52, 0).RotateVector(D) * 128.f; }
	/** Where the light stops. */
	FVector BoOut(const FVector& Middle, const FString& Stage) { return Middle + MoWayIn(Stage) * 430.f; }
}

/** A white box from the diner with a name on the lid. Open: the lid stands up, the fork is clean and the napkin is folded, or there is still pie in it. */
USceneComponent* AWRDirector::AddPieBox(USceneComponent* On, const FVector& At, float Yaw, int32 Inside)
{
	USceneComponent* G = AddGroup(On, At, FRotator(0, Yaw, 0));
	const FLinearColor White(0.62f, 0.6f, 0.55f), Pencil(0.05f, 0.09f, 0.25f);
	if (Inside == 0)
	{
		if (DinerModel(G, TEXT("Box"), FVector::ZeroVector)) { return G; }
		Box(G, FVector(0, 0, 3.5f), FVector(20, 20, 7), White);
		Box(G, FVector(0, 0, 7.1f), FVector(3, 9, 0.2f), Pencil);
		return G;
	}
	Box(G, FVector(0, 0, 0.4f), FVector(20, 20, 0.8f), White);
	for (const float Side : { -9.7f, 9.7f }) { Box(G, FVector(Side, 0, 3), FVector(0.5f, 20, 6), White); Box(G, FVector(0, Side, 3), FVector(20, 0.5f, 6), White); }
	AddShape(G, Cube, FVector(12.6f, 0, 14.4f), FRotator(-16, 0, 0), FVector(0.005f, 0.2f, 0.19f), White);
	if (Inside == 1)
	{
		Box(G, FVector(2, -3, 1.2f), FVector(7, 7, 0.8f), FLinearColor(0.5f, 0.06f, 0.05f)); // the napkin, in a square
		Box(G, FVector(-2, 5, 1.2f), FVector(14, 1, 0.4f), FLinearColor(0.5f, 0.5f, 0.52f));
	}
	else { AddShape(G, Cylinder, FVector(0, 0, 2.6f), FRotator::ZeroRotator, FVector(0.17f, 0.17f, 0.034f), Inside == 3 ? FLinearColor(0.3f, 0.27f, 0.26f) : FLinearColor(0.42f, 0.22f, 0.07f)); }
	if (Inside == 3)
	{
		// frozen, with frost on it; bitten, and given up; the napkin in a ball
		for (int32 i = 0; i < 3; ++i) { AddShape(G, Sphere, FVector(-5.5f + 2.6f * i, 5.2f - 1.7f * i, 3.2f), FRotator::ZeroRotator, FVector(0.062f, 0.055f, 0.05f), White); }
		for (int32 i = 0; i < 9; ++i) { const float A = 2.4f * i; AddShape(G, Sphere, FVector(5.f * FMath::Cos(A) + 2.f, 5.f * FMath::Sin(A) - 1.5f, 4.4f), FRotator(0, 40.f * i, 0), FVector(0.026f, 0.014f, 0.006f), FLinearColor(0.75f, 0.85f, 0.95f)); }
		for (int32 i = 0; i < 3; ++i) { Box(G, FVector(15 + 2.f * i, -15 + 2.4f * (i % 2), 2.4f), FVector(5, 4, 4), FLinearColor(0.5f, 0.06f, 0.05f), FRotator(30 * i, 50 * i, 24 * i)); }
	}
	return G;
}

void AWRDirector::BoxIntro(FWRSequence& S, const FVector& C, bool bGotOut)
{
	const FString Stage = MomentStage;
	const FVector O = Stages[Stage].Origin, Fire = Moment->Middle, B = BoSpot(Fire, C);
	S.Name = TEXT("boxes to go");
	S.Length = 13.f;
	const float Yaw = (float)(Fire - B).Rotation().Yaw;
	const int32 People = FMath::Min(Game->GetPresentCompanions().Num() + 1, 8);
	USceneComponent* Crate = AddGroup(Root, B, FRotator(0, Yaw + 90.f, 0));
	SeqNamed.Add(TEXT("crate"), Crate);
	Box(Crate, FVector(0, 0, 14), FVector(118, 50, 28), FLinearColor(0.11f, 0.07f, 0.04f));
	for (const float Z : { 5.f, 14.f, 23.f }) { Box(Crate, FVector(0, 0, Z), FVector(120, 52, 7), FLinearColor(0.16f, 0.1f, 0.055f)); }
	// two rows; the last one stands a little apart
	for (int32 i = 0; i < People; ++i) { SeqNamed.Add(FString::Printf(TEXT("pie%d"), i), AddPieBox(Crate, FVector(-46 + 24 * (i / 2), i % 2 ? 12 : -12, 28), 90.f + 5.f * ((i * 5) % 3 - 1))); }
	SeqNamed.Add(TEXT("last"), AddPieBox(Crate, FVector(46, 0, 28), 82.f));
	USceneComponent* Bag = AddGroup(Root, B + FRotator(0, Yaw + 90.f, 0).RotateVector(FVector(-86, 6, 0)), FRotator(0, Yaw + 70.f, 0));
	SeqNamed.Add(TEXT("bag"), Bag);
	Box(Bag, FVector(0, 0, 17), FVector(30, 19, 34), FLinearColor(0.3f, 0.19f, 0.1f));
	const FVector D = (B - Fire).GetSafeNormal2D(), R(-D.Y, D.X, 0);
	const FWRShot Wide = PickView(Stage, bGotOut, { { B + D * 330 + R * 150 + FVector(0, 0, 138), Fire + FVector(0, 0, 74) }, { B + D * 330 - R * 150 + FVector(0, 0, 138), Fire + FVector(0, 0, 74) }, { B + R * 380 + FVector(0, 0, 138), Fire + FVector(0, 0, 74) }, { B - R * 380 + FVector(0, 0, 138), Fire + FVector(0, 0, 74) } }, 54.f);
	MoStill(MoCut(S, 0.f, Wide.Pos, Wide.Pos, Wide.Look, Wide.Look, 54.f, 0.f));
	const FVector Eye = B + D * 116 + R * 34 + FVector(0, 0, 118);
	MoStill(MoCut(S, 5.2f, Eye, Eye, B + FVector(0, 0, 30), B + FVector(0, 0, 30), 52.f, 0.f));
	MoStill(MoCut(S, 9.4f, Wide.Pos, Wide.Pos, Wide.Look, Wide.Look, 54.f, 0.f));
	DiHold(S.After, Wide.Pos - O, Wide.Look - O, 54.f);
	SeqNamed.Add(TEXT("eye"), AddGroup(Root, Wide.Pos)); // the same view again, after the choice
	MoFade(S, 0.f, 0.9f, 1.f, 0.f);
}

void AWRDirector::BoxOutcome(FWRSequence& S, const FVector& C, const FString& ChoiceId, const FString& Text)
{
	const FString Stage = MomentStage;
	const FVector O = Stages[Stage].Origin, Fire = Moment->Middle, B = BoSpot(Fire, C), D = (B - Fire).GetSafeNormal2D(), R(-D.Y, D.X, 0);
	USceneComponent* Crate = SeqNamed.FindRef(TEXT("crate")).Get();
	USceneComponent* Eye0 = SeqNamed.FindRef(TEXT("eye")).Get();
	if (!Crate || !Eye0) { return; }
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Still = [&](float T, const FVector& Eye, const FVector& Look, float FOV) { MoStill(MoCut(S, T, Eye, Eye, Look, Look, FOV, 0.f)); };
	const auto Keep = [&](float T, const FVector& Eye, const FVector& Look, float FOV) { DiHold(S.After, Eye - O, Look - O, FOV); Still(T, Eye, Look, FOV); };
	const auto Show = [this, &S](const FString& Name, float T, bool bShow)
	{
		TWeakObjectPtr<USceneComponent> P = SeqNamed.FindRef(Name).Get();
		MoCue(S, T, [P, bShow]() { if (P.IsValid()) { P->SetVisibility(bShow, true); } });
	};
	/** Something that is there from the cut on. */
	const auto Later = [&](USceneComponent* P, float T) { P->SetVisibility(false, true); TWeakObjectPtr<USceneComponent> W = P; MoCue(S, T, [W]() { if (W.IsValid()) { W->SetVisibility(true, true); } }); };
	const auto Wide = [&](float T) { Still(T, Eye0->GetComponentLocation(), Fire + FVector(0, 0, 74), 54.f); };
	const FVector Last = Crate->GetComponentTransform().TransformPosition(FVector(46, 0, 32));
	const FVector Near = Last + D * 86 + R * 30 + FVector(0, 0, 62);
	const int32 People = FMath::Min(Game->GetPresentCompanions().Num() + 1, 8);
	const float Cut = 6.f;
	/** Each of them with a box in one hand and a fork in the other. Who sits by the fire goes on sitting. */
	const auto Eat = [&](float T)
	{
		TArray<FString> Party = Game->GetPresentCompanions();
		Party.Insert(TEXT("player"), 0);
		for (int32 i = 0; i < People; ++i) { Show(FString::Printf(TEXT("pie%d"), i), T, false); }
		const FSceneLook* Look = IsRealStage(Stage) && !Hold.bOut ? SceneLooks.Find(Stage) : nullptr;
		FMoPlayer* You = nullptr;
		for (int32 i = 0; i < Party.Num(); ++i)
		{
			if (i && Look && Look->Sits.Contains(SpotOf(Party[i]))) { continue; }
			FMoPlayer* P = BorrowPlayer(Party[i]);
			if (!P) { continue; }
			if (!i) { You = P; }
			MoAct(*Moment, *P, T - 1.3f * i, TEXT("eat_box"), false, 0.f, 0.94f + 0.05f * (i % 3));
			P->Keys.Last().In = 0.f;
			HoldProp(P, FMoProp::PieBox, T); HoldProp(P, FMoProp::Fork, T);
		}
		return You;
	};
	/** Your own face over the box. */
	const auto Close = [&](float T, const FMoPlayer* You)
	{
		if (!You) { Wide(T); return; }
		const FVector At(You->At.X, You->At.Y, O.Z), Ahead = FRotator(0, You->Yaw, 0).RotateVector(FVector(1, 0, 0)), Side(-Ahead.Y, Ahead.X, 0);
		Still(T, At + Ahead * 132 + Side * 78 + FVector(0, 0, 150), At + Ahead * 14 + FVector(0, 0, 147), 46.f);
	};
	/** A grey morning, and the fire is out. */
	const auto Morning = [&](float T, const FVector& Near0)
	{
		const FVector Way = MoWayIn(Stage), Side(-Way.Y, Way.X, 0);
		TWeakObjectPtr<UPointLightComponent> Dawn = AddPointLight(Root, Near0 + Way * 160 - Side * 260 + FVector(0, 0, 420), FLinearColor(0.68f, 0.8f, 1.f), 0.f, 3200.f, true);
		MoCue(S, T, [this, Dawn]() { DouseFire(true); if (Dawn.IsValid()) { Dawn->SetIntensity(80.f); } });
	};

	if (ChoiceId == TEXT("eat"))
	{
		// it was shut. Nobody was looking at it
		const bool bGone = Text.Contains(TEXT("napkin has been folded"));
		S.Length = bGone ? 15.f : 17.5f;
		Still(0.f, Near, Last, 46.f);
		Close(3.4f, Eat(3.4f));
		Wide(7.2f);
		if (bGone)
		{
			Show(TEXT("last"), 10.4f, false); Later(AddPieBox(Crate, FVector(46, 0, 28), 262.f, 1), 10.4f); // not before the fork has been heard
			Sound(8.4f, TEXT("mo_scratch"), 0.35f); Sound(9.3f, TEXT("mo_scratch"), 0.35f);
			Keep(10.4f, Near, Last, 46.f);
		}
		else
		{
			// in the morning, on a wall by the road, with the lid closed
			const FVector Way = MoWayIn(Stage), Side(-Way.Y, Way.X, 0), W = BoOut(Fire, Stage);
			const float Yaw = (float)Way.Rotation().Yaw, T = 11.2f;
			USceneComponent* Wall = AddGroup(Root, W, FRotator(0, Yaw + 90.f, 0));
			for (int32 Row = 0; Row < 3; ++Row) { for (int32 i = 0; i < 7; ++i) { const float Grey = 0.13f + 0.03f * ((i * 3 + Row) % 4); Box(Wall, FVector(-150 + 48 * i + 22 * (Row % 2), 2.f * ((i + Row) % 3), 11 + 21 * Row), FVector(45, 32, 19), FLinearColor(Grey, Grey, Grey * 1.06f), FRotator(0, 3.f * ((i * 5 + Row) % 3 - 1), 0)); } }
			Box(Wall, FVector(4, 0, 66), FVector(330, 36, 5), FLinearColor(0.72f, 0.78f, 0.86f));
			AddPieBox(Wall, FVector(0, 0, 68), 96.f);
			Later(Wall, T);
			Show(TEXT("last"), T, false);
			Morning(T, W);
			MoFade(S, 10.2f, 11.1f, 0.f, 1.f); MoFade(S, 11.7f, 12.7f, 1.f, 0.f);
			Keep(T, W + Way * 70 + Side * 176 + FVector(0, 0, 124), W + FVector(0, 0, 80), 46.f);
		}
	}
	else if (ChoiceId == TEXT("share"))
	{
		const bool bTaken = Text.Contains(TEXT("paper bag has gone"));
		S.Length = 14.5f;
		Show(TEXT("last"), 0.f, false);
		USceneComponent* Open = AddPieBox(Crate, FVector(46, 0, 28), 262.f, 2);
		SeqNamed.Add(TEXT("open"), Open);
		Still(0.f, Near, Last, 46.f);
		Close(3.6f, Eat(3.6f));
		Wide(7.f);
		Show(TEXT("open"), 7.f, false); Later(AddPieBox(Crate, FVector(46, 0, 28), 262.f, 3), 7.f);
		if (bTaken)
		{
			// where the bag stood there is a square without snow on it
			const float Yaw0 = (float)Crate->GetComponentRotation().Yaw - 20.f;
			const FVector Was = Crate->GetComponentTransform().TransformPosition(FVector(-86, 6, 0));
			Show(TEXT("bag"), 10.f, false);
			Morning(10.f, Was);
			S.Length = 16.f;
			MoFade(S, 9.2f, 9.95f, 0.f, 1.f); MoFade(S, 10.4f, 11.3f, 1.f, 0.f);
			AddShape(Root, Cube, Was + FVector(0, 0, 0.8f), FRotator(0, Yaw0, 0), FVector(0.32f, 0.2f, 0.012f), FLinearColor(0.09f, 0.085f, 0.08f), false, false);
			Keep(10.f, Was + D * 150 + R * 60 + FVector(0, 0, 118), Was + FVector(0, 0, 12), 50.f);
		}
		else { Keep(10.f, Near, Last, 46.f); }
	}
	else if (ChoiceId == TEXT("out"))
	{
		// out where the light stops, with the fire a long way behind it
		const bool bTrod = Text.Contains(TEXT("trodden flat"));
		S.Length = 16.f;
		const FVector Way = MoWayIn(Stage), Side(-Way.Y, Way.X, 0), P = BoOut(Fire, Stage);
		const float Yaw = (float)Way.Rotation().Yaw;
		Show(TEXT("last"), 0.f, false);
		for (int32 i = 0; i < People; ++i) { Show(FString::Printf(TEXT("pie%d"), i), 0.f, false); } // theirs have been eaten
		Morning(Cut + 0.1f, P);
		USceneComponent* Shut = AddPieBox(Root, P + FVector(0, 0, 3), Yaw + 12.f);
		SeqNamed.Add(TEXT("shut"), Shut);
		const FVector Eye = P + Way * 180 + Side * 58 + FVector(0, 0, 50), Look = FMath::Lerp(P, Fire, 0.3f) + FVector(0, 0, 22);
		Still(0.f, Eye, Look, 48.f);
		MoFade(S, Cut - 1.f, Cut, 0.f, 1.f); MoFade(S, Cut + 0.6f, Cut + 1.6f, 1.f, 0.f); // the night
		if (bTrod)
		{
			TArray<FVector> Ring;
			for (int32 i = 0; i <= 14; ++i) { const float A = 2.f * PI * i / 14.f, Far = 62.f + 9.f * FMath::Sin(A * 3.f); Ring.Add(P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Far); }
			for (int32 i = 0; i <= 14; ++i) { const float A = 2.f * PI * i / 14.f + 0.2f, Far = 84.f + 7.f * FMath::Sin(A * 2.f); Ring.Add(P + FVector(FMath::Cos(A), FMath::Sin(A), 0) * Far); }
			TArray<TWeakObjectPtr<USceneComponent>> Prints;
			AddTracks(Ring, 1.f, &Prints);
			for (const TWeakObjectPtr<USceneComponent>& T : Prints) { if (T.IsValid()) { T->SetVisibility(false, true); } }
			MoCue(S, Cut + 0.2f, [Prints]() { for (const TWeakObjectPtr<USceneComponent>& T : Prints) { if (T.IsValid()) { T->SetVisibility(true, true); } } });
			Keep(Cut + 0.1f, P + Way * 190 + Side * 80 + FVector(0, 0, 150), P + FVector(0, 0, 4), 52.f);
		}
		else
		{
			Show(TEXT("shut"), Cut + 0.2f, false);
			Later(AddPieBox(Root, P + FVector(0, 0, 3), Yaw + 192.f, 1), Cut + 0.2f);
			USceneComponent* Can = AddGroup(Root, P - Side * 34 + FVector(0, 0, 0), FRotator(0, Yaw + 60.f, 0));
			Box(Can, FVector(0, 0, 18), FVector(17, 30, 36), FLinearColor(0.36f, 0.025f, 0.02f)); Box(Can, FVector(0, 4, 39), FVector(3, 16, 3), FLinearColor(0.36f, 0.025f, 0.02f)); Box(Can, FVector(0, -11, 39), FVector(5, 5, 6), FLinearColor(0.05f, 0.05f, 0.05f));
			Later(Can, Cut + 0.2f);
			Keep(Cut + 0.1f, Eye, Look, 48.f);
		}
	}
	else if (ChoiceId == TEXT("burn"))
	{
		// all of it, into the fire
		S.Length = 13.f;
		for (int32 i = 0; i < People; ++i) { Show(FString::Printf(TEXT("pie%d"), i), 0.f, false); }
		Show(TEXT("last"), 0.f, false); Show(TEXT("bag"), 0.f, false);
		for (int32 i = 0; i < 4; ++i) { AddPieBox(Root, Fire + FVector(i % 2 ? 13 : -11, i < 2 ? 9 : -12, 15 + 7 * (i / 2)), 40.f * i); }
		USceneComponent* Flame = AddGroup(Root, Fire + FVector(0, 0, 34));
		for (int32 i = 0; i < 3; ++i) { AddShape(Flame, Cone, FVector(9.f * (i - 1), 6.f * (i % 2), 6), FRotator::ZeroRotator, FVector(0.09f, 0.09f, 0.42f), FLinearColor(0.12f, 0.35f, 1.f) * 1.4f, true); }
		TWeakObjectPtr<UPointLightComponent> Blue = AddPointLight(Root, Fire + FVector(0, 0, 74), FLinearColor(0.55f, 0.7f, 1.f), 6.f, 900.f, false);
		TWeakObjectPtr<USceneComponent> Edge = Flame;
		S.Tick = [Blue, Edge](float T)
		{
			const float A = 0.75f + 0.25f * FMath::Sin(T * 9.f) * FMath::Sin(T * 5.3f);
			if (Blue.IsValid()) { Blue->SetIntensity(6.f * A); }
			if (Edge.IsValid()) { Edge->SetRelativeScale3D(FVector(1.f, 1.f, A)); }
		};
		Still(0.f, Fire + D * 150 + R * 40 + FVector(0, 0, 92), Fire + FVector(0, 0, 34), 46.f);
		Keep(6.f, Eye0->GetComponentLocation(), Fire + FVector(0, 0, 74), 54.f);
	}
	MoFade(S, 0.f, 0.6f, 1.f, 0.f);
}

#include "WRNights.inl"
#include "WRSleeper.inl"
#include "WRStops.inl"
#include "WRBridge.inl"

#include "WREndings.inl"

// ------------------------------------------------------------------ how an event begins

TSharedPtr<FWRSequence> AWRDirector::BuildEventIntro(const FString& EventId)
{
	static const TCHAR* Known[] = { TEXT("n_headlights"), TEXT("r_checkpoint"), TEXT("r_flare"), TEXT("n_strangers"), TEXT("n_wolves"), TEXT("n_window"), TEXT("r_walker"), TEXT("r_diner"), TEXT("r_kid"), TEXT("x_kid"), TEXT("r_voice"), TEXT("n_meeting"), TEXT("n_boxes"), TEXT("x_narrows"), TEXT("x_narrows_hold"), TEXT("n_lights"), TEXT("r_plow") };
	bool bKnown = false;
	for (const TCHAR* K : Known) { bKnown = bKnown || EventId == K; }
	const bool bFire = MoNight(EventId) == 1, bRoom = MoNight(EventId) == 2, bInside = MoNight(EventId) == 3; // the nights of WRNights.inl
	const bool bSeat = MoNight(EventId) == 4; // who gets a seat, WRSleeper.inl
	bKnown = bKnown || bFire || bRoom || bInside || bSeat || MoGuestOf(EventId) || MoIsStop(EventId);
	if (!bKnown) { return nullptr; }
	const FString Stage = StageFor(Game->GetScreen().Stage); // at night: where they chose to sleep
	const bool bCar = CarRoot && Game->HasCar();
	if ((EventId == TEXT("n_window") || EventId == TEXT("r_walker") || EventId == TEXT("r_kid") || EventId == TEXT("x_kid") || EventId == TEXT("r_voice")) && !bCar) { return nullptr; }
	if ((MoGuestOf(EventId) || bSeat) && !bCar) { return nullptr; }
	if (EventId == TEXT("r_plow") && (!bCar || Stage != TEXT("car_interior") || !IsRealStage(Stage))) { return nullptr; } // the road of basic shapes keeps its plain picture
	if (EventId == TEXT("r_diner") && (Stage != TEXT("diner") || !IsRealStage(Stage))) { return nullptr; } // there is no diner of basic shapes
	if (bInside && (!bCar || !Stages[Stage].bSeated)) { return nullptr; }
	if (bRoom && (Stage != TEXT("back_room") || !IsRealStage(Stage))) { return nullptr; }
	if (EventId == TEXT("n_meeting") && (Stage != TEXT("church_hall") || !IsRealStage(Stage))) { return nullptr; }
	if (EventId == TEXT("x_kid") && (Stage != TEXT("gas_stop") || !IsRealStage(Stage))) { return nullptr; }
	if (EventId.StartsWith(TEXT("x_narrows")) && (Stage != TEXT("narrows") || !IsRealStage(Stage) || !bCar)) { return nullptr; }

	StartMoment(EventId, Stage);
	const FWRStageDef& St = Stages[Stage];
	// whoever slept in the car gets out for these
	const bool bGotOut = St.bSeated && (EventId == TEXT("n_headlights") || EventId == TEXT("n_strangers") || EventId == TEXT("n_wolves") || EventId == TEXT("n_boxes") || EventId == TEXT("n_lights") || bFire);
	const FVector O = St.Origin, Up(0, 0, 1);
	const bool bReal = IsRealStage(Stage); // the people and cars of the event look like the scene they come into
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.bKeepProps = true;
	FWRMoment& M = *Moment;
	if (bGotOut) { MoGetOut(S.During); MoGetOut(S.After); }
	const FVector C = O + (bGotOut ? S.During.Spots[0] : (St.bSeated ? St.CarPos : St.PlayerSpot));
	bCaptureSeq = true;
	if (EventId == TEXT("n_strangers") || EventId == TEXT("n_wolves") || EventId == TEXT("n_boxes") || bFire)
	{
		// these need a fire. Where they sleep without one there is a small one now, in front of the player
		const bool bCamp = Stage == TEXT("campfire");
		M.Middle = bCamp ? O + FVector(260, bReal ? 20 : 0, 0) : C + FVector(112, 62, 0);
		const FWRJ& Lit = ScenesData[TEXT("scenes")][TEXT("campfire")][TEXT("fires")][0];
		if (!bCamp && bReal && Lit.IsObj()) { USceneComponent* Own = AddGroup(Root, M.Middle - FVector(Lit[TEXT("at")][0].N(), Lit[TEXT("at")][1].N(), 0)); BuildSceneFire(Own, Lit); SeqNamed.Add(TEXT("fire"), Own); }
		else if (!bCamp) { USceneComponent* Own = AddGroup(Root, M.Middle); AddFire(Own, FVector::ZeroVector, 20.f); SeqNamed.Add(TEXT("fire"), Own); }
	}
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	// the storm goes when the picture shows what is there, not when somebody says so afterwards; also when the scene is skipped
	const auto Hush = [this, &S](float T) { MoCue(S, T, [this]() { HushNow(); }); };
	/** The first of these views that nobody and nothing stands in. */
	const auto Pick = [&](const TArray<TPair<FVector, FVector>>& Views, float FOV) { return PickView(Stage, bGotOut, Views, FOV); };
	const auto View = [](const FVector& Eye, const FVector& At) { return TPair<FVector, FVector>(Eye, At); };
	const auto CutTo = [&S](float T, const FWRShot& V, const FVector& Move, const FVector& Look, float Shake) -> FWRSeqCam& { return MoCut(S, T, V.Pos, V.Pos + Move, V.Look, Look, V.FOV, Shake); };
	/** The camera of the choice: where the last shot ends, relative to the stage. */
	const auto Stay = [&](const FVector& Pos, const FVector& Look, float FOV) { MoHoldShot(S.After, Pos - O, Look - O, FOV); };

	if (EventId == TEXT("r_diner")) { DinerIntro(S); }
	else if (MoGuestOf(EventId)) { GuestIntro(S, EventId); }
	else if (MoIsStop(EventId)) { StopIntro(S, EventId); }
	else if (EventId == TEXT("r_kid")) { KidIntro(S); Hush(9.6f); }
	else if (EventId == TEXT("x_kid")) { GasIntro(S); Hush(5.2f); } // the empty seat
	else if (EventId == TEXT("r_voice")) { VoiceIntro(S); }
	else if (EventId == TEXT("n_meeting")) { HallIntro(S); }
	else if (EventId.StartsWith(TEXT("x_narrows"))) { BridgeIntro(S, EventId == TEXT("x_narrows_hold")); }
	else if (EventId == TEXT("n_boxes")) { BoxIntro(S, C, bGotOut); }
	else if (bFire || bRoom || bInside || bSeat) { NightIntro(S, EventId, C); }
	else if (EventId == TEXT("n_headlights"))
	{
		// two sets of headlights turn off the road and creep in; doors; five figures, black against their own lights
		S.Name = TEXT("raid: headlights");
		S.Length = 17.f;
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal(), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const float Yaw = (float)(-D).Rotation().Yaw;
		const FVector End1 = W(800, 200, 0), End2 = W(980, -260, 0); // inside the clearing, in front of the tree line
		USceneComponent* V1 = AddSeqVehicle(bReal, TEXT("raiders_a"), End1 + D * 3200, Yaw, MoDark, 130.f);
		USceneComponent* V2 = AddSeqVehicle(bReal, TEXT("raiders_b"), End2 + D * 3600, Yaw, MoDark, 130.f);
		SeqNamed.Add(TEXT("v1"), V1); SeqNamed.Add(TEXT("v2"), V2);
		MoSlide(S, V1, 0.f, 9.f, End1 + D * 3200, End1, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		MoSlide(S, V2, 0.5f, 9.6f, End2 + D * 3600, End2, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		// out of the cars while the camera is on the party. They come round to the front and wait there: what happens next is your choice
		for (int32 i = 0; i < 5; ++i)
		{
			const FVector To = W(MoWait[i][0], MoWait[i][1], 0);
			FMoPlayer* F = AddPlayer(bReal, FString::Printf(TEXT("raider%d"), i + 1), *FString::Printf(TEXT("raider%d"), i + 1), TEXT("raider"), W(MoDoor[i][0], MoDoor[i][1], 0), Yaw, MoDark, 1.02f + 0.02f * (i % 3));
			F->From = 10.3f; // on the cut
			TArray<FVector2D> Path;
			if (i == 2) { Path.Add(MoFlat(W(MoNose[i][0], MoNose[i][1], 0))); }
			Path.Add(MoFlat(To));
			const float Off = 10.4f + 0.35f * ((i * 2) % 5), Speed = 88.f + 5.f * (i % 3);
			MoGo(*F, Off, Path, Speed);
			MoFace(*F, MoArrive(Off, F->At, Path, Speed), MoYaw(MoFlat(To), MoFlat(C)) + (i % 2 ? 9.f : -6.f));
			if (i == 1) { HoldProp(F, FMoProp::Rifle); }
			if (i == 2) { HoldProp(F, FMoProp::Bar); }
		}
		S.During.bLook = S.After.bLook = true;
		S.During.LookAt = W(1500, 0, 0); S.After.LookAt = W(600, 40, 0);
		S.During.bAlarm = S.After.bAlarm = true;
		MoStill(CutTo(0.f, Pick({ View(W(-440, 170, 152), W(1500, -40, 118)), View(W(-230, -270, 152), W(1500, -40, 118)), View(W(-150, -400, 152), W(1500, -40, 118)) }, 46.f), D * 38, W(1300, -40, 120), 0.2f));
		MoCut(S, 6.6f, W(700, -70, 100), W(620, -60, 104), W(0, 210, 115), W(0, 210, 115), 48.f, 0.2f);
		CutTo(10.3f, Pick({ View(W(-150, 300, 150), W(820, 10, 122)), View(W(60, -250, 150), W(820, 10, 122)), View(W(180, -300, 150), W(820, 10, 122)) }, 38.f), D * 14, W(760, 20, 122), 0.3f);
		const FWRShot Behind = Pick({ View(W(-430, -112, 150), W(420, 140, 112)), View(W(-260, -420, 150), W(440, 80, 112)), View(W(-120, -520, 150), W(420, 70, 112)) }, 54.f);
		MoStill(CutTo(13.6f, Behind, D * 20, Behind.Look, 0.2f));
		Stay(Behind.Pos + D * 20, Behind.Look, 54.f);
		MoOpenAndClose(S, 0.4f);
		Sound(0.f, TEXT("engines"), 1.f); Sound(9.2f, TEXT("door"), 0.8f); Sound(9.8f, TEXT("door"), 0.7f);
		Hush(9.f); // the engines have stopped; the doors are heard in it
	}
	else if (EventId == TEXT("n_lights"))
	{
		// a whole line of headlights comes down the road and stops; the ones in front get out and stand at the edge of the light
		S.Name = TEXT("lights on the road");
		S.Length = 13.f;
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal(), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const float Yaw = (float)(-D).Rotation().Yaw;
		// the heavy one with the blade is in front and stands for the tractor, which has no model
		struct FLate { const TCHAR* Id; float Far, Aside, Stops; };
		static const FLate Line[] = { { TEXT("hauler"), 1780.f, 270.f, 5.4f }, { TEXT("estate"), 1330.f, -190.f, 6.2f }, { TEXT("pickup"), 1960.f, -20.f, 7.2f }, { TEXT("minibus"), 2620.f, -130.f, 8.f }, { TEXT("suv"), 3280.f, 40.f, 8.8f } };
		const bool bTown = Stage == TEXT("town_street"); // a house stands beside the road there
		for (int32 i = 0; i < UE_ARRAY_COUNT(Line); ++i)
		{
			// real beams from the first two; the others are far enough away to be two bright points and a glow
			const FVector End = W(Line[i].Far + (bTown && i > 1 ? 560.f : 0.f), bTown && i == 0 ? 60.f : Line[i].Aside, 0), From = End + D * 2600.;
			USceneComponent* V = AddSeqVehicle(bReal, Line[i].Id, From, Yaw, MoDark, i < 2 ? 110.f : 0.f);
			SeqNamed.Add(FString::Printf(TEXT("line%d"), i), V);
			MoSlide(S, V, 0.f, Line[i].Stops, From, End, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
			if (i < 2) { continue; }
			const FWRJ& Lamp = WreckArt[TEXT("vehicles")][Line[i].Id][TEXT("lamp")];
			const FVector At = bReal && Lamp.Len() > 2 ? FVector(Lamp[0].N(), Lamp[1].N(), Lamp[2].N()) : FVector(232, 66, 74);
			for (const float Hand : { -1.f, 1.f }) { AddShape(V, Sphere, FVector(At.X + 6, Hand * At.Y, At.Z), FRotator::ZeroRotator, FVector(0.05f, 0.17f, 0.17f), FLinearColor(1.f, 0.88f, 0.68f) * 30.f, true, false); }
			AddPointLight(V, FVector(At.X + 90, 0, At.Z), FLinearColor(1.f, 0.88f, 0.68f), 30.f, 1500.f, false)->SetVolumetricScatteringIntensity(1.6f);
		}
		// on the cut: whoever has climbed out, black against their own lights. One of them you may know
		static const TCHAR* Folk[] = { TEXT("townswoman"), TEXT("townsman"), TEXT("hall2") };
		static const float Where[][2] = { { 730, 10 }, { 800, 118 }, { 860, -86 } };
		for (int32 i = 0; i < 3; ++i)
		{
			if (bReal && !WreckPeople.Has(Folk[i])) { continue; }
			FMoPlayer* F = AddPlayer(bReal, FString::Printf(TEXT("line_%d"), i), Folk[i], i == 1 ? TEXT("stranger_male") : TEXT("stranger_female"), W(Where[i][0], Where[i][1], 0), Yaw + 6.f * (i - 1), MoDark, i == 1 ? 1.02f : 0.98f);
			F->From = 9.6f;
		}
		const FString Back = Game->GetHeard();
		if (!Back.IsEmpty() && !Game->GetPresentCompanions().Contains(Back) && (!bReal || WreckPeople.Has(*Back))) { AddPlayer(bReal, TEXT("left"), *Back, TEXT("stranger_male"), W(640, 86, 0), Yaw, MoDark, 1.f)->From = 9.6f; }
		S.During.bLook = S.After.bLook = true;
		S.During.LookAt = W(1500, 0, 0); S.After.LookAt = W(700, 40, 0);
		S.During.bAlarm = S.After.bAlarm = true;
		MoStill(CutTo(0.f, Pick({ View(W(-440, 170, 152), W(1500, -40, 118)), View(W(-230, -270, 152), W(1500, -40, 118)), View(W(-150, -400, 152), W(1500, -40, 118)) }, 46.f), D * 38, W(1300, -40, 120), 0.2f));
		MoCut(S, 6.f, W(640, -70, 104), W(580, -60, 106), W(0, 210, 115), W(0, 210, 115), 48.f, 0.2f);
		const FWRShot Row = Pick({ View(W(-150, 300, 150), W(900, 10, 122)), View(W(60, -250, 150), W(900, 10, 122)), View(W(180, -300, 150), W(900, 10, 122)) }, 46.f);
		MoStill(CutTo(9.6f, Row, FVector::ZeroVector, Row.Look, 0.f));
		Stay(Row.Pos, Row.Look, 46.f);
		MoOpenAndClose(S, 0.4f);
		Sound(0.f, TEXT("engines"), 0.8f); Sound(8.9f, TEXT("door"), 0.6f); Sound(9.5f, TEXT("door"), 0.5f);
	}
	else if (EventId == TEXT("r_plow"))
	{
		// orange lamps far ahead, then the whole truck, throwing the snow aside. They come up behind it and stay there
		S.Name = TEXT("behind the plow");
		S.Length = 10.f;
		float Front, Rear; FVector Seat; bool bTall;
		MeasureCar(true, Front, Rear, Seat, bTall);
		const FVector End = O + FVector(Front + 1560, 0, 0), From = End + FVector(5600, 0, 0);
		USceneComponent* V = AddSeqVehicle(true, TEXT("snowplow"), From, 0.f, MoDark, 90.f);
		SeqNamed.Add(TEXT("plow"), V);
		const FWRJ& Model = WreckArt[TEXT("vehicles")][TEXT("snowplow")];
		const float Tail = (float)Model[TEXT("tail")].N(), Nose = Model.Has(TEXT("front")) ? (float)Model[TEXT("front")].N() : (float)Model[TEXT("lamp")][0].N() + 20.f;
		AddPointLight(V, FVector(Tail - 40, 0, 120), FLinearColor(1.f, 0.05f, 0.03f), 1.6f, 700.f, false);
		for (const float Hand : { -1.f, 1.f })
		{
			AddShape(V, Sphere, FVector(Tail - 4, Hand * 100, 112), FRotator::ZeroRotator, FVector(0.05f, 0.14f, 0.14f), FLinearColor(1.f, 0.03f, 0.02f) * 6.f, true, false);
			AddBlinker(V, FVector(Tail - 12, Hand * 100, 236), FLinearColor(1.f, 0.42f, 0.04f), 14.f, 0.9f, Hand > 0.f ? 0.f : 0.45f);
		}
		// the wave off the blade: powder that rolls over on both sides, most of it to the right
		for (int32 i = 0; i < 9; ++i)
		{
			const bool bRight = i % 3 != 2;
			const FVector At(Nose - 90 - 88 * i, (bRight ? 1.f : -1.f) * (178 + 13 * (i % 4)), 74 + 16 * (i % 3));
			USceneComponent* P = AddPuff(V, At, 190.f + 16 * i, 130.f + 9 * i, FLinearColor(0.5f, 0.56f, 0.64f), 0.26f);
			if (!P) { continue; }
			FAlive A; A.Part = P; A.Rest = (FVector(Rear - 540, -300, 180) - FVector(Front + 1560, 0, 0) - At).Rotation(); A.Swing = FRotator(0, 0, 17.f + 3.f * (i % 3)); A.Every = 0.8f + 0.13f * (i % 4); A.Phase = 1.9f * i;
			P->SetRelativeRotation(A.Rest);
			Alive.Add(A);
		}
		MoSlide(S, V, 0.f, 7.6f, From, End, FRotator::ZeroRotator, FRotator::ZeroRotator);
		MoCue(S, 0.f, [this]() { bSeqScroll = true; });
		S.During.Drive = S.After.Drive = 1;
		const FVector Eye(Rear - 540, -300, bTall ? 300 : 186), Ahead(Front + 1500, 40, bTall ? 190 : 150);
		MoStill(MoCut(S, 0.f, O + Eye, O + Eye, O + Ahead, O + Ahead, 44.f));
		MoStill(MoCut(S, 4.6f, O + FVector(Front + 200, -96, Seat.Z + 58), FVector::ZeroVector, O + FVector(Seat.X - 30, 0, Seat.Z + 36), FVector::ZeroVector, 38.f));
		MoStill(MoCut(S, 7.f, O + Eye, O + Eye, O + Ahead, O + Ahead, 40.f));
		DiHold(S.After, Eye, Ahead, 40.f);
		MoFade(S, 0.f, 0.8f, 1.f, 0.f); MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
	}
	else if (EventId == TEXT("r_checkpoint"))
	{
		// the car is on the road, everybody in it, and the rifle points at the windscreen
		S.Name = TEXT("checkpoint");
		S.Length = 11.f;
		const float Lane = -300.f;
		for (int32 h = 0; h < 2; ++h) // the barrier in two halves, for when somebody drives through it
		{
			USceneComponent* Half = AddGroup(Root, O + FVector(900, Lane + (h ? 180.f : -180.f), 100));
			for (int32 i = 0; i < 5; ++i) { Box(Half, FVector(0, -144 + i * 72, 0), FVector(12, 72, 15), ((i + h) & 1) ? FLinearColor(0.55f, 0.04f, 0.03f) : FLinearColor(0.65f, 0.65f, 0.65f)); }
			SeqNamed.Add(h ? TEXT("barrier1") : TEXT("barrier0"), Half);
		}
		Box(Root, O + FVector(900, -690, 60), FVector(20, 20, 120), MoDark);
		Box(Root, O + FVector(900, 90, 60), FVector(20, 20, 120), MoDark);
		for (int32 i = 0; i < 4; ++i) { Box(Root, O + FVector(720 + 130 * (i % 2), i < 2 ? -760 : 190, 45), FVector(200, 80, 90), FLinearColor(0.3f, 0.3f, 0.32f)); }
		if (bReal) { AddSeqVehicle(true, TEXT("armytruck"), O + FVector(1560, 400, 0), 180.f, MoDark, 0.f); } // there is no realistic tent
		else
		{
			Box(Root, O + FVector(1200, 330, 95), FVector(320, 420, 190), FLinearColor(0.1f, 0.13f, 0.07f));
			Box(Root, O + FVector(1200, 330, 198), FVector(340, 440, 18), FLinearColor(0.8f, 0.84f, 0.92f), FRotator(0, 0, 4));
		}
		AddPointLight(Root, O + FVector(1010, 60, 205), MoWarm, 16.f, 1700.f, true); // one lamp, low and to the side, still burning
		AddShape(Root, Sphere, O + FVector(1010, 60, 205), FRotator::ZeroRotator, FVector(0.12f), MoWarm * 12.f, true, false);
		FMoPlayer* Soldier = AddPlayer(bReal, TEXT("soldier"), TEXT("roadsoldier"), TEXT("stranger_male"), O + FVector(745, -215, 0), 184.f, FLinearColor(0.12f, 0.16f, 0.08f), 0.97f);
		HoldProp(Soldier, FMoProp::Rifle);
		MoAct(M, *Soldier, 0.f, TEXT("rifle_aim"), false, 0.f);
		const FVector Halt = O + FVector(110, Lane, 0);
		S.During.bSeated = S.After.bSeated = bCar;
		S.After.bCar = S.During.bCar = bCar; S.After.CarAt = S.During.CarAt = Halt - O; S.After.CarYaw = S.During.CarYaw = 0.f;
		if (bCar) { MoSlide(S, CarRoot, 0.f, 4.f, Halt - FVector(1500, 0, 0), Halt, FRotator::ZeroRotator, FRotator::ZeroRotator); }
		MoCut(S, 0.f, O + FVector(1240, -520, 150), O + FVector(1205, -505, 150), O + FVector(470, -270, 108), O + FVector(470, -270, 108), 44.f, 0.2f);
		MoZoom(MoCut(S, 4.6f, O + FVector(350, -400, 146), O + FVector(385, -385, 146), O + FVector(745, -205, 142), O + FVector(745, -205, 142), 32.f, 0.3f), 1.f, 30.f);
		MoStill(MoCut(S, 8.f, O + FVector(620, -860, 148), O + FVector(630, -840, 148), O + FVector(430, -250, 110), O + FVector(430, -250, 110), 62.f, 0.2f));
		Stay(O + FVector(630, -840, 148), O + FVector(430, -250, 110), 56.f);
		MoOpenAndClose(S, 0.4f);
		Hush(4.6f); // the rifle
	}
	else if (EventId == TEXT("r_flare"))
	{
		// a red light swinging in the road; a man beside a car that has gone nose-first into the drift
		S.Name = TEXT("the man with the flare");
		S.Length = 10.5f;
		FMoPlayer* Man = AddPlayer(bReal, TEXT("man"), TEXT("flareman"), TEXT("stranger_male"), O + FVector(930, -215, 0), 184.f, FLinearColor(0.16f, 0.14f, 0.12f), 1.f);
		HoldProp(Man, FMoProp::Flare);
		MoAct(M, *Man, 0.f, TEXT("flare_wave"), false, 0.f);
		USceneComponent* Saloon = AddSeqVehicle(bReal, TEXT("stuck"), O + FVector(1190, 190, -22), 38.f, FLinearColor(0.1f, 0.12f, 0.16f), 0.f);
		Saloon->SetWorldRotation(FRotator(-13, 38, 4));
		const FVector Halt = O + FVector(150, -300, 0);
		S.During.bSeated = S.After.bSeated = bCar;
		S.After.bCar = S.During.bCar = bCar; S.After.CarAt = S.During.CarAt = Halt - O;
		if (bCar) { MoSlide(S, CarRoot, 0.f, 6.2f, Halt - FVector(2600, 0, 0), Halt, FRotator::ZeroRotator, FRotator::ZeroRotator); }
		MoCut(S, 0.f, O + FVector(1250, -560, 150), O + FVector(1220, -550, 150), O + FVector(650, -254, 135), O + FVector(650, -254, 135), 56.f, 0.2f);
		MoCut(S, 5.f, O + FVector(560, -395, 142), O + FVector(590, -385, 142), O + FVector(935, -205, 160), O + FVector(935, -205, 160), 44.f, 0.15f);
		MoStill(MoCut(S, 7.9f, O + FVector(400, -735, 146), O + FVector(420, -725, 146), O + FVector(620, -200, 112), O + FVector(620, -200, 112), 62.f, 0.15f));
		Stay(O + FVector(420, -725, 146), O + FVector(620, -200, 112), 62.f);
		MoOpenAndClose(S, 0.4f);
	}
	else if (EventId == TEXT("n_strangers"))
	{
		// a woman walks into the camp out of the dark with a small boy on her back, and stops well short
		S.Name = TEXT("strangers at the fire");
		S.Length = 13.5f;
		const FVector D = MoWayIn(Stage), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const bool bCamp = Stage == TEXT("campfire");
		const FVector Start = C + D * 1650, Halt = C + D * 830;
		const float Yaw = (float)(-D).Rotation().Yaw;
		FMoPlayer* Woman = AddPlayer(bReal, TEXT("woman"), TEXT("woman"), TEXT("stranger_female"), Start, Yaw, FLinearColor(0.2f, 0.16f, 0.13f), 0.97f);
		if (bReal)
		{
			// there is no realistic child. Somebody small, sitting on her back, is a shape in the dark: the camera never comes nearer than six metres
			const TArray<FString> All = Game->GetAllCompanionIds();
			for (const TCHAR* Who : { TEXT("june"), TEXT("sam"), TEXT("toby"), TEXT("tove") })
			{
				if (All.Contains(Who) || !WreckPeople[Who].IsObj()) { continue; }
				USceneComponent* Boy = AddGroup(Woman->Fig.Get(), FVector(-25, 0, 46), FRotator(-8, 0, 0));
				Boy->SetRelativeScale3D(FVector(0.6));
				SeqNamed.Add(TEXT("boy"), Boy);
				if (USkeletalMeshComponent* Base = AddRealPerson(Boy, Who, 2.f)) { PoseReal(Base, Who, true, false, 2.f); }
				break;
			}
		}
		else { AddFigure(Woman->Fig.Get(), FVector(-20, 0, 66), FLinearColor(0.12f, 0.2f, 0.28f), 0.52f); }
		MoGo(*Woman, 0.4f, { MoFlat(Halt) }, 86.f);
		MoAct(M, *Woman, MoArrive(0.4f, Woman->At, { MoFlat(Halt) }, 86.f) - 0.2f, TEXT("open_hands"), true, 0.7f);
		S.During.bLook = S.After.bLook = true;
		S.During.LookAt = S.After.LookAt = Halt;
		S.During.bAlarm = S.After.bAlarm = true;
		if (bCamp)
		{
			MoStill(MoCut(S, 0.f, C + FVector(520, -300, 150), C + FVector(515, -270, 148), C + D * 1200 + Up * 112, C + D * 900 + Up * 112, 38.f, 0.15f));
			MoCut(S, 8.3f, C + FVector(1000, 510, 146), C + FVector(970, 510, 146), C + FVector(230, 640, 114), C + FVector(200, 500, 116), 58.f, 0.12f);
			Stay(C + FVector(970, 510, 146), C + FVector(200, 500, 116), 56.f);
		}
		else
		{
			const FWRShot Behind = Pick({ View(W(-200, -330, 150), W(1200, 20, 112)), View(W(-60, -420, 150), W(1200, 20, 112)), View(W(60, -300, 150), W(1200, 20, 112)) }, 40.f);
			MoStill(CutTo(0.f, Behind, D * 28, W(900, 20, 112), 0.15f));
			MoCut(S, 8.3f, W(800, -520, 146), W(775, -515, 146), W(620, 10, 114), W(480, 20, 116), 62.f, 0.12f);
			const FWRShot Ring = Pick({ View(W(-160, -420, 148), W(440, 40, 116)), View(W(-20, -500, 148), W(440, 40, 116)) }, 56.f);
			Stay(Ring.Pos, Ring.Look, 56.f);
		}
		Hush(1.5f);
		MoOpenAndClose(S, 0.4f);
	}
	else if (EventId == TEXT("n_wolves"))
	{
		// something moving just outside the light: eyes, low to the snow, on every side. Everybody has their back to the fire
		S.Name = TEXT("wolves at the edge of the light");
		S.Length = 12.f;
		const FVector Fire = M.Middle;
		for (int32 i = 0; i < 14; ++i)
		{
			// the first ones where the first shot looks
			const float A = FMath::DegreesToRadians(128.f + i * 129.f), R = (bReal ? 650.f : 620.f) + 85.f * ((i * 2) % 3);
			FMoEyes E;
			E.Home = Fire + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
			E.Phase = 1.7f * i + 0.4f;
			USceneComponent* Wolf = AddGroup(Root, E.Home);
			const float Eye = 0.055f;
			for (int32 s = -1; s <= 1; s += 2) { AddShape(Wolf, Sphere, FVector(27, s * Eye * 100.f, 56), FRotator::ZeroRotator, FVector(Eye), FLinearColor(0.75f, 1.f, 0.35f) * 9.f, true, false); }
			if (!bReal) // there is no realistic wolf: there, only the eyes are seen
			{
				AddShape(Wolf, Sphere, FVector(-45, 0, 42), FRotator::ZeroRotator, FVector(1.15f, 0.34f, 0.42f), FLinearColor(0.01f, 0.01f, 0.012f));
				AddShape(Wolf, Sphere, FVector(14, 0, 52), FRotator::ZeroRotator, FVector(0.3f, 0.22f, 0.22f), FLinearColor(0.01f, 0.01f, 0.012f));
			}
			E.G = Wolf;
			// in from the dark one after another: they start far out and are there from the first frame
			E.Away = 350.f; E.Leave = -100.f; E.Pace = 1.f;
			M.Eyes.Add(E);
		}
		TWeakObjectPtr<AWRDirector> Me(this);
		S.Tick = [Me](float T)
		{
			if (!Me.IsValid() || !Me->Moment.IsValid()) { return; }
			for (int32 i = 0; i < Me->Moment->Eyes.Num(); ++i) { Me->Moment->Eyes[i].Away = 350.f * (1.f - MoEase((T + 2.f - 0.3f * i) / 4.5f)); }
		};
		MoCue(S, S.Length - 0.1f, [Me]() { if (Me.IsValid() && Me->Moment.IsValid()) { for (FMoEyes& E : Me->Moment->Eyes) { E.Away = 0.f; } } }); // also when it is skipped
		S.During.bLook = S.After.bLook = S.During.bLookOut = S.After.bLookOut = true;
		S.During.LookAt = S.After.LookAt = Fire;
		S.During.bAlarm = S.After.bAlarm = true;
		MoCut(S, 0.f, Fire + FVector(700, -560, 66), Fire + FVector(660, -590, 70), Fire + Up * 112, Fire + Up * 112, 46.f, 0.15f);
		const FWRShot Round = Pick({ View(Fire + FVector(-600, -40, 146), Fire + FVector(160, -20, 100)), View(Fire + FVector(-440, -410, 146), Fire + FVector(120, 110, 100)), View(Fire + FVector(-120, -590, 146), Fire + FVector(30, 160, 100)), View(Fire + FVector(290, -530, 146), Fire + FVector(-80, 140, 100)), View(Fire + FVector(570, -190, 146), Fire + FVector(-150, 50, 100)) }, 58.f);
		MoStill(CutTo(6.4f, Round, (Round.Look - Round.Pos).GetSafeNormal2D() * 35, Round.Look, 0.2f));
		// one of them gives way, a step, and another
		if (FMoPlayer* Shy = NextTo(Fire + FVector(170, -40, 0)))
		{
			MoFace(*Shy, 0.f, MoYaw(MoFlat(Fire), Shy->At), 0.1f);
			MoAct(M, *Shy, 8.f, TEXT("step_back"), true, 0.3f);
		}
		Stay(Round.Pos, Round.Look, 56.f);
		Hush(0.3f);
		MoOpenAndClose(S, 0.4f);
		Sound(0.6f, TEXT("wolves"), 1.f);
	}
	else if (EventId == TEXT("n_window"))
	{
		// the car has got darker: men, shoulder to shoulder, at every window
		S.Name = TEXT("faces at the glass");
		S.Length = 17.f;
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(bReal, Front, Back, Seat, bTall);
		const FTransform Car = CarPlace(Stage);
		const auto W = [&](double x, double y, double z) { return Car.TransformPosition(FVector(x, y, z)); };
		const float Glass = bTall ? 165.f : 129.f; // from the middle of the car to their feet
		// x, y, the way they face. The first is the nearest one, at the driver's window
		const float Spots[7][3] = { { (float)Seat.X + 28.f, -Glass, 90 }, { (float)Seat.X - 44.f, -Glass - 5, 86 }, { (float)Seat.X - 118.f, -Glass - 1, 93 }, { (float)Seat.X + 14.f, Glass + 2, -90 }, { (float)Seat.X - 58.f, Glass, -86 }, { Front + 44.f, 58, 180 }, { Back - 42.f, -14, 0 } };
		static const TCHAR* Who[] = { TEXT("raider3"), TEXT("flareman"), TEXT("raider1"), TEXT("raider4"), TEXT("raider2"), TEXT("raider5"), TEXT("roadsoldier") };
		for (int32 i = 0; i < 7; ++i)
		{
			FMoPlayer* P = AddPlayer(bReal, FString::Printf(TEXT("man%d"), i), Who[i], TEXT("raider"), W(Spots[i][0], Spots[i][1], 0), St.CarYaw + Spots[i][2], MoDark, 1.f + 0.015f * (i % 3));
			MoAct(M, *P, 0.f, TEXT("stand_dead"), true, 0.f);
			if (i == 0) { MoAct(M, *P, 8.6f, TEXT("breathe_wipe"), false, 1.2f); }
		}
		// the little light there is comes out of the car, past them
		AddPointLight(Root, W(Seat.X + 35, 0, Seat.Z + 30), MoWarm, bReal ? 11.f : 7.f, 1100.f, true)->SetVolumetricScatteringIntensity(1.5f);
		if (!bTall)
		{
			MoStill(MoCut(S, 0.f, W(Seat.X + 64, -14, Seat.Z + 53), W(Seat.X + 61, -16, Seat.Z + 53), W(Seat.X - 6, -130, Seat.Z + 54), W(Seat.X - 6, -130, Seat.Z + 54), 66.f, 0.08f));
			MoZoom(MoCut(S, 4.6f, W(Front + 150, -650, 148), W(Front + 136, -628, 148), W(0, 40, 112), W(0, 40, 112), 50.f, 0.08f), 1.2f, 45.f);
			MoCut(S, 9.f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 44, 28, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 42.f, 0.06f);
			MoStill(MoCut(S, 13.8f, W(Back - 330, -440, 148), W(Back - 300, -420, 148), W(0, -30, 112), W(0, -30, 112), 44.f, 0.08f));
		}
		else
		{
			MoStill(MoCut(S, 0.f, W(Front + 340, -430, 148), W(Front + 300, -410, 148), W(200, -40, 142), W(200, -40, 142), 48.f, 0.08f));
			MoCut(S, 6.f, W(Seat.X + 250, -260, 158), W(Seat.X + 235, -255, 158), W(Seat.X, -Glass, 152), W(Seat.X, -Glass, 152), 36.f, 0.06f);
			MoStill(MoCut(S, 12.f, W(Seat.X - 420, -470, 148), W(Seat.X - 390, -450, 148), W(Seat.X, -60, 140), W(Seat.X, -60, 140), 44.f, 0.08f));
		}
		Stay(W(Front + 136, -628, 148), W(0, 40, 146), 44.f);
		S.During.bMen = S.After.bMen = true;
		MoFade(S, 0.f, 2.f, 1.f, 0.f); MoFade(S, S.Length - 0.4f, S.Length, 0.f, 1.f);
		Hush(0.f);
	}
	else
	{
		// the headlights are iced up; somebody comes out of the trees, at an even pace, and looks in at every seat
		S.Name = TEXT("the man in the long coat");
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(bReal, Front, Back, Seat, bTall);
		const FTransform Car = CarPlace(Stage);
		const auto W = [&](double x, double y, double z) { return Car.TransformPosition(FVector(x, y, z)); };
		const float CarYaw = St.CarYaw, Glass = bTall ? 165.f : 130.f;
		S.During.bSeated = S.After.bSeated = true;
		S.During.bCar = S.After.bCar = true; S.During.CarAt = S.After.CarAt = Car.GetLocation() - O; S.During.CarYaw = S.After.CarYaw = CarYaw;

		FMoPlayer* You = BorrowPlayer(TEXT("player"));
		if (You)
		{
			You->At = MoFlat(W(Front + 38, -72, 0)); You->Yaw = CarYaw + 180.f; You->Until = 100.f; // on a cut, below
			MoAct(M, *You, 0.f, TEXT("scrape"), false, 0.f);
			MoAct(M, *You, 5.3f, TEXT("look_up"), true, 0.f);
			MoFace(*You, 6.f, CarYaw + 90.f, 1.f);
			MoGo(*You, 7.1f, { MoFlat(W(Front + 48, -170, 0)), MoFlat(W(Seat.X + 30, -Glass - 14, 0)) }, 120.f); // and gets in
			Sound(10.f, TEXT("door"), 0.7f);
		}
		FMoPlayer* Man = AddPlayer(bReal, TEXT("walker"), TEXT("walker"), TEXT("stranger_male"), W(560, 960, 0), CarYaw - 100.f, FLinearColor(0.03f, 0.03f, 0.035f), 1.05f);
		HoldProp(Man, FMoProp::Can); // he has it with him from the start
		const FVector2D Rear = MoFlat(W(Seat.X - 95, Glass, 0)), Near = MoFlat(W(Seat.X, Glass, 0)), Driver = MoFlat(W(Seat.X + 8, -Glass, 0));
		const TArray<FVector2D> In = { MoFlat(W(330, 560, 0)), Rear };
		const float Walk = 112.f, T1 = MoArrive(0.3f, Man->At, In, Walk);
		MoGo(*Man, 0.3f, In, Walk);
		MoFace(*Man, T1, CarYaw - 90.f, 0.7f);
		MoAct(M, *Man, T1 + 0.6f, TEXT("look_in"), true, 0.3f);
		if (You) { You->Until = T1 - 0.4f; }
		const float T2 = T1 + 2.2f;
		MoStop(*Man, T2);
		MoGo(*Man, T2 + 0.5f, { Near }, 62.f);
		const float T3 = MoArrive(T2 + 0.5f, Rear, { Near }, 62.f);
		MoFace(*Man, T3, CarYaw - 90.f, 0.6f);
		MoAct(M, *Man, T3 + 0.5f, TEXT("look_in"), true, 0.3f);
		const float T4 = T3 + 1.9f;
		MoStop(*Man, T4);
		const FVector2D Turn0 = MoFlat(W(Front + 60, 190, 0));
		const TArray<FVector2D> Round = { MoFlat(W(Front + 105, 100, 0)), MoFlat(W(Front + 105, -125, 0)), Driver };
		MoPlace(*Man, T4 + 0.2f, Turn0, CarYaw - 45.f); // on the cut he is already at the bumper
		MoGo(*Man, T4 + 0.24f, Round, Walk);
		const float T5 = MoArrive(T4 + 0.24f, Turn0, Round, Walk);
		MoFace(*Man, T5, CarYaw + 90.f, 0.7f);
		MoAct(M, *Man, T5 + 0.6f, TEXT("look_in"), true, 0.3f);
		S.Length = T5 + 3.8f;

		MoStill(MoCut(S, 0.f, W(Front + 150, -380, 142), W(Front + 135, -365, 142), W(Front + 60, 80, 114), W(Front + 60, 80, 114), 46.f, 0.12f)); // the work at the lamp; behind it, between the trees, somebody is walking
		MoCut(S, 4.7f, W(480, 800, 158), W(300, 560, 158), W(Front + 20, -60, 122), W(Front + 20, -60, 122), 40.f, 0.12f); // over his shoulder
		if (T1 > 9.6f) { MoCut(S, 9.f, W(Front + 100, 210, 150), W(Front + 90, 205, 150), W(206, 440, 138), W(-20, 190, 138), 46.f, 0.12f); } // he does not slow down
		if (!bTall)
		{
			// from his side: bent down, his face in the light of the car, at one window and at the next
			MoCut(S, T1 - 0.4f, W(Seat.X + 175, 285, 142), W(Seat.X + 190, 270, 142), W(Seat.X - 85, 105, 136), W(Seat.X - 5, 105, 136), 42.f, 0.05f);
		}
		else { MoCut(S, T1 - 0.4f, W(Seat.X - 420, 430, 146), W(Seat.X - 390, 420, 146), W(Seat.X - 40, 120, 140), W(Seat.X, 120, 140), 44.f, 0.1f); }
		MoCut(S, T4 + 0.2f, W(Front + 560, -330, 140), W(Front + 540, -322, 140), W(Front - 40, 30, 116), W(Front - 80, -50, 116), 42.f, 0.1f); // through his own shadow, across the headlights
		if (!bTall) { MoCut(S, T5 + 0.4f, W(Seat.X + 52, 38, Seat.Z + 51), W(Seat.X + 49, 34, Seat.Z + 51), W(Seat.X + 2, -125, Seat.Z + 55), W(Seat.X + 2, -125, Seat.Z + 55), 52.f, 0.05f); }
		Stay(W(Front + 210, -330, 146), W(Seat.X + 20, -60, 136), 44.f);
		AddPointLight(Root, W(Seat.X - 30, 0, Seat.Z + 52), MoWarm, bReal ? 7.f : 5.f, 900.f, true);
		MoOpenAndClose(S, 0.4f);
		Hush(4.7f); // over his shoulder
	}
	bCaptureSeq = false;
	for (const TSharedPtr<FMoPlayer>& P : M.Players) { MoSettle(*P); }
	return Out;
}

// ------------------------------------------------------------------ what you chose, acted out

TSharedPtr<FWRSequence> AWRDirector::BuildEventOutcome(const FString& EventId, const FString& ChoiceId)
{
	const FWRScreen& Now = Game->GetScreen();
	const FString Text = Now.See;
	const bool bDies = Now.Cine == TEXT("death") || Now.Type == EWRScreenType::Ending;
	const bool bCar = CarRoot && Game->HasCar();
	const FVector Up(0, 0, 1);
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.bKeepProps = true;
	S.Name = EventId + TEXT("/") + ChoiceId;
	bMomentOver = true;
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };

	// ---------- moments that have no beginning of their own

	if (EventId == TEXT("r_whiteout"))
	{
		// only the bad roll is acted: the road bends and the car does not
		if (ChoiceId != TEXT("push") || !Text.Contains(TEXT("ditch")) || !bCar) { return nullptr; }
		StartMoment(EventId, TEXT("car_interior"));
		S.Length = 9.5f;
		const FVector R = Stages[TEXT("car_interior")].Origin, Ditch = R + FVector(140, -430, -14);
		S.During.Drive = 1;
		S.During.Stage = S.After.Stage = TEXT("car_interior");
		S.After.Drive = -1; S.After.bCar = true; S.After.CarAt = Ditch - R; S.After.CarYaw = -22.f; S.After.CarTilt = FRotator(-4, 0, 9);
		MoHoldShot(S.After, FVector(690, -940, 142), FVector(130, -420, 74), 44.f);
		MoCut(S, 0.f, R + FVector(-720, -170, 112), R + FVector(-640, -200, 112), R + FVector(220, -60, 110), R + FVector(200, -260, 90), 58.f, 0.9f);
		MoCut(S, 5.2f, R + FVector(720, -1000, 142), R + FVector(690, -940, 142), R + FVector(130, -420, 74), R + FVector(130, -420, 74), 44.f, 0.12f);
		MoSlide(S, CarRoot, 1.2f, 4.8f, R, Ditch, FRotator::ZeroRotator, FRotator(-4, -22, 9));
		MoCue(S, 0.f, [this]() { bSeqScroll = true; SnowTarget = 1.f; FogTarget = 0.06f; });
		MoCue(S, 4.4f, [this]() { bSeqScroll = false; });
		Sound(4.6f, TEXT("crash"), 0.55f); Sound(5.f, TEXT("mo_horn"), 0.35f);
		MoOpenAndClose(S, 0.4f);
		return Out;
	}
	if (EventId == TEXT("r_ice"))
	{
		// two miles of ice, windows down, nobody breathing
		if (ChoiceId != TEXT("cross") || !bCar) { return nullptr; }
		StartMoment(EventId, TEXT("roadside"));
		bCaptureSeq = true;
		S.Length = 14.f;
		const bool bDrops = Text.Contains(TEXT("back end drops"));
		const FVector O = Stages[TEXT("roadside")].Origin;
		AddShape(Root, Plane, O + FVector(0, -4300, 9), FRotator::ZeroRotator, FVector(95, 42, 1), FLinearColor(0.3f, 0.4f, 0.5f), false, false);
		const FVector A = O + FVector(-2700, -4300, 10), B = O + FVector(2800, -4300, 10), Mid = FMath::Lerp(A, B, 0.5f), Mid2 = FMath::Lerp(A, B, 0.6f);
		S.During.Stage = TEXT("roadside"); S.During.bSeated = true;
		Box(Root, B + FVector(1180, 0, -4), FVector(1700, 5200, 46), FLinearColor(0.035f, 0.033f, 0.03f), FRotator(1.5f, 0, 0)); // the other side
		S.During.bCar = true; S.During.CarAt = A - O;
		// what is left to look at: the hole and what floats in it, or the front wheels on the gravel
		S.After = S.During;
		S.After.CarAt = B - O + FVector(210, 0, 24); S.After.CarTilt = FRotator(5, 0, 0);
		if (bDrops) { MoHoldShot(S.After, Mid - O + FVector(-520, 380, 150), Mid - O + FVector(-190, 0, 24), 46.f); }
		else { MoHoldShot(S.After, B - O + FVector(690, 330, 128), B - O + FVector(260, 0, 96), 44.f); }
		if (bDrops)
		{
			MoSlide(S, CarRoot, 0.6f, 7.6f, A, Mid, FRotator::ZeroRotator, FRotator::ZeroRotator);
			MoSlide(S, CarRoot, 7.8f, 8.3f, Mid, Mid + FVector(20, 0, -38), FRotator::ZeroRotator, FRotator(12, 0, 3));
			MoSlide(S, CarRoot, 8.8f, 10.8f, Mid + FVector(20, 0, -38), Mid2, FRotator(12, 0, 3), FRotator::ZeroRotator);
			MoSlide(S, CarRoot, 10.8f, 13.8f, Mid2, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			Sound(7.7f, TEXT("crash"), 0.8f); Sound(8.7f, TEXT("mo_spin"), 0.8f);
			// the hole: black water, the ice round it standing on edge, and what slides out of the boot into it
			const FVector Hole = Mid + FVector(-190, 0, 0);
			TArray<TWeakObjectPtr<USceneComponent>> Broken;
			Broken.Add(AddShape(Root, Sphere, Hole + FVector(0, 0, 1), FRotator(0, 12, 0), FVector(4.6f, 3.4f, 0.02f), FLinearColor(0.002f, 0.003f, 0.005f)));
			Broken.Add(AddShape(Root, Sphere, Hole + FVector(-150, 90, 1), FRotator(0, -30, 0), FVector(2.4f, 2.f, 0.02f), FLinearColor(0.002f, 0.003f, 0.005f)));
			const float Slab[5][3] = { { 215, 120, 24 }, { -60, 185, 80 }, { -245, 60, 160 }, { -120, -170, -110 }, { 170, -150, -40 } };
			for (int32 i = 0; i < 5; ++i)
			{
				const FVector At = Hole + FVector(Slab[i][0], Slab[i][1], 4);
				UStaticMeshComponent* Ice = Box(Root, At, FVector(150 - 14 * i, 105 + 9 * i, 9), FLinearColor(0.42f, 0.52f, 0.6f), FRotator(0, Slab[i][2], 0));
				MoSlide(S, Ice, 7.72f + 0.03f * i, 8.25f, At, At + FVector(0, 0, 14), FRotator(0, Slab[i][2], 0), FRotator(-24 - 3 * i, Slab[i][2], 5 * (i % 3) - 5));
				Broken.Add(Ice);
			}
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector In = Mid + FVector(-205, -40 + 27 * i, 34), Lip = Mid + FVector(-300 - 12 * (i % 2), -70 + 48 * i, 14), Under = Lip + FVector(-34 + 50 * (i < 2), 8, i < 2 ? -5 : -70); // two go down, two float
				USceneComponent* Thing = AddGroup(Root, In);
				if (i % 2) { Box(Thing, FVector::ZeroVector, FVector(33, 16, 40), FLinearColor(0.32f, 0.022f, 0.012f)); } else { Box(Thing, FVector::ZeroVector, FVector(46, 30, 28), FLinearColor(0.09f, 0.08f, 0.05f)); }
				const float T = 8.5f + 0.42f * i;
				MoSlide(S, Thing, T, T + 0.75f, In, Lip, FRotator(12, 0, 0), FRotator(30, 25 * i - 30, 12));
				MoSlide(S, Thing, T + 0.75f, T + 2.1f, Lip, Under, FRotator(30, 25 * i - 30, 12), FRotator(74, 25 * i, 40));
				Broken.Add(Thing);
			}
			const auto Show = [Broken](bool bOn) { for (const TWeakObjectPtr<USceneComponent>& P : Broken) { if (USceneComponent* X = P.Get()) { X->SetVisibility(bOn, true); } } };
			MoCue(S, 0.f, [Show]() { Show(false); });
			MoCue(S, 7.72f, [Show]() { Show(true); });
		}
		else
		{
			MoSlide(S, CarRoot, 0.6f, 12.5f, A, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			MoSlide(S, CarRoot, 12.5f, 13.6f, B, B + FVector(210, 0, 24), FRotator::ZeroRotator, FRotator(5, 0, 0)); // the front wheels bump up onto gravel
			Sound(4.5f, TEXT("crash"), 0.3f); Sound(9.f, TEXT("crash"), 0.3f);
		}
		MoCut(S, 0.f, A + FVector(1900, 620, 142), A + FVector(1960, 600, 142), A + FVector(100, 0, 90), A + FVector(bDrops ? 1250 : 900, 0, 90), 44.f, 0.1f);
		MoCut(S, 4.f, FVector(430, -120, 146), FVector(400, -110, 146), FVector(0, 0, 124), FVector(0, 0, 124), 38.f, 0.25f, true); // their faces, through the windscreen
		MoCut(S, 6.9f, Mid + (bDrops ? FVector(-560, 400, 152) : FVector(-640, 420, 116)), Mid + (bDrops ? FVector(-545, 392, 152) : FVector(-620, 410, 116)), Mid + FVector(-150, 0, 56), (bDrops ? Mid + FVector(-150, 0, 40) : Mid2 + FVector(0, 0, 60)), 46.f, bDrops ? 0.7f : 0.2f);
		{ MoCut(S, bDrops ? 11.2f : 10.4f, B + FVector(500, 260, 140), B + FVector(480, 250, 140), B + FVector(-600, 0, 90), B + FVector(0, 0, 90), 40.f, 0.15f); }
		MoOpenAndClose(S, 0.4f);
		bCaptureSeq = false;
		return Out;
	}

	// ---------- the rest goes on where its intro stopped

	if (!Moment.IsValid() || PropsEvent != EventId) { return nullptr; }
	if (EventId == TEXT("r_voice") && (ChoiceId == TEXT("turn") || ChoiceId == TEXT("feed")))
	{
		StartMoment(EventId, TEXT("roadside")); // out of the car: another place
		bCaptureSeq = true;
		VoiceRoad(S, ChoiceId, Text);
		bCaptureSeq = false;
		for (const TSharedPtr<FMoPlayer>& P : Moment->Players) { MoSettle(*P); }
		return Out;
	}
	SettleMoment();
	const FString Stage = MomentStage;
	const FWRStageDef& St = Stages[Stage];
	const FVector O = St.Origin, C = O + (Hold.bOut && Hold.Spots.Num() ? Hold.Spots[0] : (St.bSeated ? St.CarPos : St.PlayerSpot));
	const bool bReal = IsRealStage(Stage);
	FWRMoment& M = *Moment;
	/** The companion the text names, or the first one. */
	const auto Named = [&]()
	{
		const TArray<FString> Here = Game->GetPresentCompanions();
		for (const FWRPersonStatus& P : Game->GetPeopleStatus()) { if (Here.Contains(P.Id) && !P.Name.IsEmpty() && Text.Contains(*P.Name)) { return P.Id; } }
		return Here.Num() ? Here[0] : FString();
	};
	S.During = Hold; S.After = Hold; // the party goes on as it was, unless a moment says otherwise
	S.During.Stage = S.After.Stage = Stage;
	const auto Stay = [&](const FVector& Pos, const FVector& Look, float FOV) { MoHoldShot(S.After, Pos - O, Look - O, FOV); };
	const auto Finish = [&]()
	{
		bCaptureSeq = false;
		for (const TSharedPtr<FMoPlayer>& P : M.Players) { MoSettle(*P); }
	};
	const auto Pick = [&](const TArray<TPair<FVector, FVector>>& Views, float FOV) { return PickView(Stage, Hold.bOut, Views, FOV); };
	const auto View = [](const FVector& Eye, const FVector& At) { return TPair<FVector, FVector>(Eye, At); };
	const auto CutTo = [&S](float T, const FWRShot& V, const FVector& Move, const FVector& Look, float Shake) -> FWRSeqCam& { return MoCut(S, T, V.Pos, V.Pos + Move, V.Look, Look, V.FOV, Shake); };
	/** Not worth a sequence: the picture behind the text changes on the cut. */
	const auto Quiet = [&]() { Finish(); NextHold = S.After; return TSharedPtr<FWRSequence>(); };
	const auto Driving = [&]() { S.After = FWRHold(); S.After.Stage = TEXT("car_interior"); S.After.Drive = 1; };
	bCaptureSeq = true;

	if (EventId == TEXT("r_diner")) { DinerOutcome(S, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId == TEXT("r_kid")) { KidOutcome(S, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (MoGuestOf(EventId)) { GuestOutcome(S, EventId, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId == TEXT("r_voice")) { VoiceOutcome(S, ChoiceId, Text); }
	else if (EventId == TEXT("n_meeting")) { HallOutcome(S, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId == TEXT("n_boxes")) { BoxOutcome(S, C, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (MoIsStop(EventId)) { StopOutcome(S, EventId, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId.StartsWith(TEXT("x_narrows"))) { BridgeOutcome(S, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (MoNight(EventId)) { NightOutcome(S, EventId, C, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId == TEXT("x_kid")) { GasOutcome(S, ChoiceId, Text); if (!S.Cams.Num()) { return Quiet(); } }
	else if (EventId == TEXT("n_headlights"))
	{
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal(), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const float Yaw = (float)(-D).Rotation().Yaw;
		const FVector End1 = W(800, 200, 0), End2 = W(980, -260, 0);
		USceneComponent* V1 = SeqNamed.FindRef(TEXT("v1")).Get();
		USceneComponent* V2 = SeqNamed.FindRef(TEXT("v2")).Get();
		FMoPlayer* R[5];
		for (int32 i = 0; i < 5; ++i) { R[i] = M.Player(FString::Printf(TEXT("raider%d"), i + 1)); if (!R[i]) { bCaptureSeq = false; return nullptr; } }
		const auto Leave = [&](float T)
		{
			DriveAway(S, V2, T, End2, D, false); DriveAway(S, V1, T + 1.f, End1, D, true);
			Sound(T - 1.6f, TEXT("door"), 0.8f); Sound(T - 1.f, TEXT("door"), 0.7f); Sound(T - 0.3f, TEXT("engines"), 0.7f);
		};
		/** Back round the noses of their cars to the doors. */
		const auto Back = [&](int32 i, float T, float Speed, bool bRun)
		{
			MoGo(*R[i], T, { MoFlat(W(MoNose[i][0], MoNose[i][1], 0)), MoFlat(W(MoDoor[i][0], MoDoor[i][1], 0)) }, Speed, bRun);
		};
		/** Under the black at the beginning, or on a cut: they have come closer. */
		const auto Near = [&](int32 i, float T) { const FVector2D At = MoFlat(W(MoNear[i][0], MoNear[i][1], 0)); MoPlace(*R[i], T, At, MoYaw(At, MoFlat(C))); };
		const FWRShot Away = Pick({ View(W(-430, 45, 150), W(1100, 0, 112)), View(W(-230, -250, 150), W(1100, 0, 112)), View(W(-120, -380, 150), W(1100, 0, 112)) }, 46.f);
		const FWRShot Behind = Pick({ View(W(-430, -112, 150), W(420, 140, 112)), View(W(-260, -420, 150), W(440, 80, 112)), View(W(-120, -520, 150), W(420, 70, 112)) }, 54.f);
		/** The last two get to their doors, seen past the party. */
		const auto Doors = [&](float T)
		{
			for (int32 i = 0; i < 5; ++i) { if (i > 1) { R[i]->Until = FMath::Min(R[i]->Until, T); } }
			for (int32 i = 0; i < 2; ++i)
			{
				MoPlace(*R[i], T, MoFlat(W(i ? 700 : 590, i ? -130 : 70, 0)), Yaw + 180.f);
				MoGo(*R[i], T - 0.4f + 0.3f * i, { MoFlat(W(MoDoor[i][0], MoDoor[i][1], 0)) }, 100.f);
				R[i]->Until = T + 2.6f;
			}
			CutTo(T, Pick({ View(W(-430, -190, 150), W(700, -10, 112)), View(W(-200, -330, 150), W(700, -10, 112)), View(W(-80, -420, 150), W(700, -10, 112)) }, 38.f), D * 5, W(760, -10, 112), 0.15f);
		};
		/** The faces, in the light of their lamps; doors, engines; then what is seen past the party: the lights going. */
		const auto Gone = [&](float T)
		{
			for (int32 i = 0; i < 5; ++i) { R[i]->Until = FMath::Min(R[i]->Until, T); }
			MoCut(S, T, W(330, -150, 140), W(322, -146, 140), W(-20, 90, 134), W(-20, 90, 134), 48.f, 0.12f);
			Leave(T + 1.7f);
			CutTo(T + 2.f, Away, D * 20, W(1300, 0, 112), 0.15f);
		};
		const TArray<FString> Party = PartyOnFeet();
		const FString Fell = bDies ? WhoFell() : FString();
		const FTransform Car = CarPlace(Stage);
		S.After.bLook = true; S.After.LookAt = W(1500, 0, 0);

		if (ChoiceId == TEXT("slip"))
		{
			// it did not come to that: the fire out, lights off, the engine barely turning, gone before they have turned in
			S.Length = 12.f;
			MoCue(S, 0.5f, [this]() { DouseFire(true); });
			for (int32 i = 0; i < 5; ++i)
			{
				// they come on foot into an empty camp
				R[i]->Keys.Reset();
				R[i]->From = 6.f;
				MoPlace(*R[i], 0.f, MoFlat(W(500 + 30 * (i % 3), -240 + 130 * i, 0)), Yaw);
				MoGo(*R[i], 5.7f + 0.2f * i, { MoFlat(W(250 + 30 * (i % 2), -200 + 105 * i, 0)) }, 88.f);
				if (i % 2 == 0) { AddSpotLight(R[i]->Fig.Get(), FVector(30, 18, 112), FRotator(-14, i * 6.f - 12.f, 0), FLinearColor(1.f, 0.95f, 0.85f), 55.f, 2400.f, 15.f, i == 0)->SetVolumetricScatteringIntensity(3.f); }
			}
			if (V1) { MoSlide(S, V1, 0.f, 5.6f, End1 + D * 4400, End1, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0)); }
			if (V2) { MoSlide(S, V2, 0.f, 6.f, End2 + D * 4900, End2, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0)); }
			S.During.bEmpty = !bCar; S.During.bSeated = bCar;
			const FVector Cp = Car.GetLocation();
			if (bCar)
			{
				// out by the other way
				const FSceneLook* Look = bReal ? SceneLooks.Find(Stage) : nullptr;
				const FVector Out2 = Stage == TEXT("town_street") ? FVector(-1, 0, 0) : (Look && !Look->WayIn.IsZero() && Stage != TEXT("campfire") ? Look->WayIn : FVector(-0.889f, 0.459f, 0)), Turn(-Out2.Y, Out2.X, 0);
				const FVector To = bReal ? Cp + Out2 * 2800 : Cp - D * 3000 - Side * 500;
				const float Way = (float)(To - Cp).Rotation().Yaw;
				S.During.bCar = true; S.During.CarAt = Cp - O; S.During.CarYaw = Way;
				MoDrive(S, CarRoot, 0.7f, 7.f, { Cp, Cp + (To - Cp) * 0.2, Cp + (To - Cp) * 0.6, To }, false, false, true);
				MoCue(S, 6.f, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } });
				S.After = FWRHold(); S.After.Stage = TEXT("car_interior"); S.After.Drive = -1; // stopped somewhere else, in the dark
				MoCut(S, 0.f, Cp - Out2 * 570 - Turn * 100 + Up * 140, Cp - Out2 * 545 - Turn * 95 + Up * 140, Cp + Up * 95, Cp + Out2 * 580 + Up * 90, 50.f, 0.15f);
			}
			else
			{
				S.After = FWRHold(); S.After.Stage = Stage; S.After.bEmpty = true; Stay(W(-330, 330, 146), W(300, 60, 90), 50.f);
				for (int32 i = 0; i < 5; ++i) { R[i]->Until = MoLast; }
				for (USceneComponent* V : { V1, V2 }) { TWeakObjectPtr<USceneComponent> X = V; MoCue(S, S.Length - 0.001f, [X]() { if (X.IsValid()) { X->SetVisibility(false, true); } }); }
				MoCut(S, 0.f, W(-430, 300, 146), W(-400, 290, 146), W(700, 0, 110), W(700, 0, 110), 50.f, 0.15f);
			}
			MoCut(S, 6.f, W(-330, 330, 146), W(-300, 320, 146), W(300, 20, 110), W(300, 20, 110), 50.f, 0.2f); // the warm patch, and who has come for it
			Sound(1.f, TEXT("engines"), 0.6f); Sound(5.9f, TEXT("door"), 0.6f);
		}
		else if (ChoiceId == TEXT("pay"))
		{
			// hands up; they go through the camp without hurry
			S.Length = 24.f;
			for (int32 i = 0; i < 5; ++i) { Near(i, 0.f); }
			for (int32 i = 0; i < Party.Num(); ++i)
			{
				if (FMoPlayer* P = BorrowPlayer(Party[i]))
				{
					MoFace(*P, 0.f, MoYaw(P->At, MoFlat(W(480, 40, 0))), 0.1f);
					MoAct(M, *P, 0.2f + 0.25f * i, TEXT("hands_up"), true);
					MoStop(*P, 15.4f + 0.4f * i);
				}
			}
			// two go to what lies behind the car, and carry it off; the first one comes up to you
			const FRotator CarR(0, St.CarYaw, 0);
			float Front, Tail; FVector Seat; bool bTall;
			MeasureCar(bReal, Front, Tail, Seat, bTall);
			const FVector2D Boot = MoFlat(Car.TransformPosition(FVector(Tail - 75, 40, 0))), Boot2 = MoFlat(Car.TransformPosition(FVector(Tail - 75, -45, 0)));
			for (int32 k = 0; k < 2; ++k)
			{
				FMoPlayer& P = *R[k ? 4 : 2];
				const FVector2D To = k ? Boot2 : Boot;
				MoGo(P, 0.5f + 0.7f * k, { MoFlat(W(k ? 478 : 600, k ? 95 : 60, 0)), MoFlat(W(612, -20, 0)), MoFlat(W(662, -160, 0)), MoFlat(W(655, -345, 0)), MoFlat(W(60, -470, 0)) }, 150.f); // behind the others, and out of the picture
				MoPlace(P, 5.2f, To, St.CarYaw); // on a cut
				MoAct(M, P, 5.5f + 0.7f * k, TEXT("pick_up"), true, 0.4f);
				HoldProp(&P, FMoProp::Bag, 5.5f + 0.7f * k + 1.35f);
				MoGo(P, 8.6f + 0.6f * k, { MoFlat(Car.TransformPosition(FVector(Tail - 260, k ? -180 : 160, 0))) }, 100.f);
			}
			FMoPlayer& One = *R[0];
			const FVector2D Me = MoFlat(C), By = MoFlat(W(58, -4, 0));
			MoGo(One, 0.8f, { MoFlat(W(270, -75, 0)), By }, 92.f);
			MoAct(M, One, 9.4f, TEXT("pat_cheek"));
			MoCut(S, 0.f, W(300, -660, 146), W(280, -600, 146), W(200, 80, 118), W(180, 80, 118), 50.f, 0.15f);
			MoCut(S, 5.2f, Car.TransformPosition(FVector(Tail - 420, 330, 142)), Car.TransformPosition(FVector(Tail - 400, 310, 142)), Car.TransformPosition(FVector(Tail - 50, 0, 90)), Car.TransformPosition(FVector(Tail - 70, 0, 100)), 42.f, 0.15f);
			// over his shoulder: the hand, and the face it pats
			MoCut(S, 9.f, W(112, 128, 156), W(106, 122, 156), W(14, -8, 150), W(14, -8, 150), 40.f, 0.12f);
			Doors(12.4f);
			Gone(15.f);
			Stay(Behind.Pos + D * 20, Behind.Look, 54.f);
		}
		else if (ChoiceId == TEXT("shoot"))
		{
			// one shot into the air; either they think better of it, or they answer
			const float Answer = 2.2f; // what comes back, once it has been said
			S.Length = bDies ? 20.f + Answer : 19.4f;
			for (int32 i = 0; i < 5; ++i) { Near(i, 0.f); }
			if (FMoPlayer* You = BorrowPlayer(TEXT("player")))
			{
				MoFace(*You, 0.f, MoYaw(You->At, MoFlat(W(480, 40, 0))), 0.1f);
				HoldProp(You, FMoProp::Rifle);
				MoAct(M, *You, -1.1f, TEXT("rifle_sky"), true, 0.f);
				if (!bDies) { MoAct(M, *You, 6.6f, TEXT("rifle_hang"), true, 0.f); }
			}
			const float Bang = 0.42f; // the warning comes after the shot
			MoCue(S, Bang, [this, C, D]() { Flash(C + D * 45 + FVector(0, 0, 236), FLinearColor(1.f, 0.85f, 0.6f), 500.f); });
			Sound(Bang, TEXT("shot"), 1.f);
			for (const FString& Id : Party) { if (Id != TEXT("player") && Id != Fell) { if (FMoPlayer* P = BorrowPlayer(Id)) { MoFace(*P, 0.f, MoYaw(P->At, MoFlat(W(480, 40, 0))), 0.1f); MoAct(M, *P, Bang + 0.04f * M.Players.Num() - 0.2f, TEXT("flinch"), false, 0.08f, 1.f, M.Players.Num() % 2 == 0); } } }
			for (int32 i = 0; i < 5; ++i) { MoAct(M, *R[i], Bang + 0.05f * i, TEXT("flinch"), false, 0.08f, 1.f, i % 2 == 1); }
			MoCut(S, 0.f, W(235, -205, 150), W(225, -200, 152), W(-20, 60, 138), W(-20, 60, 144), 46.f, 0.35f);
			if (bDies)
			{
				const FVector2D By = MoFlat(Car.TransformPosition(FVector(120, -150, 0)));
				if (FMoPlayer* P = Fell.IsEmpty() ? nullptr : BorrowPlayer(Fell))
				{
					MoPlace(*P, 0.f, By, MoYaw(By, MoFlat(W(600, 0, 0))));
					MoAct(M, *P, 4.45f + Answer, TEXT("fall"), true, 0.05f);
				}
				for (const FString& Id : Party) { if (Id != TEXT("player") && Id != Fell) { if (FMoPlayer* P = BorrowPlayer(Id)) { MoAct(M, *P, 3.72f + Answer + 0.05f * (M.Players.Num() % 3), TEXT("flinch"), false, 0.08f); } } }
				MoCut(S, 2.7f, W(-150, -150, 156), W(-140, -150, 156), W(560, 40, 128), W(560, 40, 128), 40.f, 0.5f);
				MoAct(M, *R[1], 2.5f + Answer, TEXT("rifle_aim"), false, 0.3f);
				const FVector Muzzle = W(410, -95, 148);
				for (int32 k = 0; k < 3; ++k)
				{
					const float T = 3.7f + Answer + 0.72f * k;
					MoCue(S, T, [this, Muzzle]() { Flash(Muzzle, FLinearColor(1.f, 0.85f, 0.6f), 420.f); });
					Sound(T, TEXT("shot"), 0.8f);
				}
				const FVector Lie(By.X, By.Y, 0), Wheel = Car.TransformPosition(Stage == TEXT("campfire") ? FVector(60, -470, 0) : FVector(430, -420, 0)); // from where nobody stands in the way
				MoCut(S, 4.2f + Answer, Wheel + Up * 138, Wheel + Up * 134, Lie + Up * 95, Lie + Up * 60, 40.f, 0.5f);
				Doors(7.4f + Answer);
				Leave(10.4f + Answer);
				// nobody holds a rifle over a friend
				const FVector Eye = (Wheel - Lie).GetSafeNormal2D();
				FVector ToYou(-Eye.Y, Eye.X, 0); // along the car, so that nobody kneels between the camera and the one who lies there
				if (ToYou.X * (C.X - Lie.X) + ToYou.Y * (C.Y - Lie.Y) < 0) { ToYou = -ToYou; }
				if (FMoPlayer* You = BorrowPlayer(TEXT("player")))
				{
					const FVector2D There = MoFlat(Lie + ToYou * 98);
					MoAct(M, *You, 4.9f + Answer, TEXT("rifle_hang"), true, 0.f);
					MoPlace(*You, 10.f + Answer, MoFlat(Lie + ToYou * 330), MoYaw(MoFlat(Lie + ToYou * 330), MoFlat(Lie)));
					MoGo(*You, 10.f + Answer, { There }, 105.f);
					MoAct(M, *You, 13.f + Answer, TEXT("kneel_by"), true, 0.4f);
				}
				// and one more comes up behind, and stops
				FString Second;
				for (const FString& Id : Party) { if (Second.IsEmpty() && Id != TEXT("player") && Id != Fell) { Second = Id; } }
				if (FMoPlayer* P = Second.IsEmpty() ? nullptr : BorrowPlayer(Second))
				{
					const FVector From = Lie + ToYou * 470 + Eye * 90, To = Lie + ToYou * 190 + Eye * 40;
					MoPlace(*P, 10.f + Answer, MoFlat(From), MoYaw(MoFlat(From), MoFlat(Lie)));
					MoGo(*P, 10.6f + Answer, { MoFlat(To) }, 90.f);
				}
				MoCut(S, 10.f + Answer, Wheel + Up * 60, Lie + (Wheel - Lie) * 0.84f + Up * 62, Lie + Up * 44, Lie + Up * 46, 46.f, 0.06f);
				Stay(Wheel + Up * 100, Lie + Up * 40, 44.f);
			}
			else
			{
				for (int32 i = 0; i < 5; ++i) { Back(i, 5.f + 0.3f * i, 118.f, false); }
				MoCut(S, 3.5f, W(-240, -210, 156), W(-230, -204, 156), W(560, 81, 126), W(700, 60, 126), 52.f, 0.25f);
				Gone(10.4f);
				Stay(Behind.Pos + D * 20, Behind.Look, 54.f);
			}
		}
		else
		{
			// the fight: silhouettes against the headlights, a jack handle, and then it is over
			const bool bLost = Now.Type == EWRScreenType::Ending;
			S.Length = bLost ? 9.f : 22.f;
			for (int32 i = 3; i < 5; ++i)
			{
				// two who only watch, and come a step nearer, and then think again
				Near(i, 0.f);
				MoGo(*R[i], 2.2f + 0.6f * (i - 3), { MoFlat(W(i == 3 ? 500 : 425, i == 3 ? -190 : 275, 0)) }, 75.f);
				if (!bDies) { MoAct(M, *R[i], 7.2f + 0.07f * (i - 3), TEXT("flinch"), false, 0.08f, 1.f, i == 3); }
			}
			FString Hurt = Fell;
			for (const FWRPersonStatus& P : Game->GetPeopleStatus()) { if (Hurt.IsEmpty() && P.Id != TEXT("player") && P.Condition.Contains(TEXT("hurt")) && Party.Contains(P.Id)) { Hurt = P.Id; } }
			for (const FString& Id : Party) { if (Hurt.IsEmpty() && Id != TEXT("player")) { Hurt = Id; } }
			// pairs, side by side across the lights
			TArray<FString> Us; Us.Add(TEXT("player"));
			if (!Hurt.IsEmpty()) { Us.Add(Hurt); }
			for (const FString& Id : Party) { if (Us.Num() < 3 && !Us.Contains(Id)) { Us.Add(Id); } }
			const float Pair[3][2] = { { 330, -30 }, { 360, 190 }, { 300, -230 } };
			const int32 Foe[3] = { 0, 2, 1 };
			for (int32 i = 0; i < Us.Num(); ++i)
			{
				FMoPlayer* P = BorrowPlayer(Us[i]);
				if (!P) { continue; }
				FMoPlayer& F = *R[Foe[i]];
				const FVector2D A = MoFlat(W(Pair[i][0] - 42, Pair[i][1], 0)), B = MoFlat(W(Pair[i][0] + 42, Pair[i][1] + 8, 0));
				MoPlace(*P, 0.f, MoFlat(W(Pair[i][0] - 230, Pair[i][1] * 0.7f, 0)), Yaw + 180.f);
				MoGo(*P, 0.1f, { A }, 210.f, true);
				MoPlace(F, 0.f, MoFlat(W(Pair[i][0] + 165, Pair[i][1], 0)), Yaw);
				MoGo(F, 0.3f, { B }, 190.f, true);
				MoFace(*P, 1.5f, Yaw + 180.f, 0.2f); MoFace(F, 1.6f, Yaw, 0.2f);
				if (i == 0) { HoldProp(P, FMoProp::Bar); }
				const bool bDown = Us[i] == Hurt || bLost || (bDies && i == 0), bDead = bDies && Us[i] == Hurt; // you go down too, and get up; one does not
				// blow by blow: ours lands, theirs lands
				MoAct(M, *P, 1.7f + 0.3f * i, TEXT("swing"), false, 0.2f, 1.15f); MoAct(M, F, 2.4f + 0.3f * i, TEXT("reel"), false, 0.12f, 1.f, i % 2 == 1);
				MoAct(M, F, 4.2f + 0.25f * i, TEXT("swing"), false, 0.2f, 1.15f, i % 2 == 1); MoAct(M, *P, 4.9f + 0.25f * i, bDead ? TEXT("fall_face") : (bDown ? TEXT("fall") : TEXT("reel")), bDown, 0.1f);
				if (!bDown) { MoAct(M, *P, 6.4f + 0.2f * i, TEXT("swing"), false, 0.25f, 1.1f); }
				if (i == 0 && !bDown) { MoAct(M, F, 7.05f, TEXT("reel"), false, 0.1f); Sound(7.05f, TEXT("mo_pat"), 1.f); } // the one that decides it
				if (bDown && !bDead && !bLost) { MoAct(M, *P, 13.2f, TEXT("get_up"), true, 0.f); MoStop(*P, 21.f); }
				Sound(2.35f + 0.3f * i, TEXT("mo_pat"), 0.9f); Sound(4.85f + 0.25f * i, TEXT("mo_pat"), 1.f);
			}
			// the camera stays low and to the side, with the headlights behind them
			MoCut(S, 0.f, W(-190, -120, 138), W(-120, -100, 138), W(560, 30, 116), W(560, 30, 116), 50.f, 0.9f);
			MoCut(S, 3.7f, W(-160, -500, 130), W(-140, -470, 130), W(300, -86, 104), W(300, -86, 104), 46.f, 1.f);
			if (bLost)
			{
				// from the snow: boots, and a sole
				const FVector Eye = W(326, -52, 12), Sole = W(380, -44, 14);
				MoCut(S, 5.9f, Eye, Eye, Sole, Sole + Up * 31, 66.f, 0.3f);
				MoPlace(*R[0], 5.9f, MoFlat(W(530, -2, 0)), Yaw);
				MoGo(*R[0], 5.92f, { MoFlat(W(418, -36, 0)) }, 112.f);
				MoAct(M, *R[0], 7.35f, TEXT("stamp"), true, 0.15f);
				// lit by your own headlights, from behind you
				TWeakObjectPtr<UPointLightComponent> Low2 = AddPointLight(Root, W(200, -160, 45), MoWarm, 0.f, 900.f, true);
				MoCue(S, 5.9f, [Low2]() { if (Low2.IsValid()) { Low2->SetIntensity(14.f); } });
				MoFade(S, 8.42f, 8.46f, 0.f, 1.f);
				Sound(8.42f, TEXT("crash"), 0.5f);
				for (int32 i = 0; i < 5; ++i) { R[i]->Until = MoLast; }
				// what is left to look at: the snow, and their lights
				S.After.bEmpty = true; Stay(W(240, -420, 40), W(620, 0, 78), 50.f);
			}
			else
			{
				if (bDies)
				{
					// they are in no hurry: three carry what there was, one stands over whoever is down, and then follows
					MoCut(S, 7.f, W(-60, -360, 140), W(-50, -350, 140), W(560, 60, 108), W(620, 50, 108), 50.f, 0.4f);
					const float Off[5] = { 9.0f, 7.4f, 7.1f, 7.9f, 8.6f };
					MoStop(*R[0], 6.9f);
					MoFace(*R[0], 7.2f, MoYaw(MoFlat(W(Pair[0][0] + 42, Pair[0][1] + 8, 0)), MoFlat(W(Pair[1][0], Pair[1][1], 0))), 0.8f);
					for (int32 i = 0; i < 5; ++i)
					{
						Back(i, Off[i], i ? 112.f : 135.f, false); R[i]->Until = 12.6f;
						if (i > 0 && i < 4) { HoldProp(R[i], FMoProp::Bag, 7.f); }
					}
				}
				else
				{
					MoCut(S, 6.6f, W(-60, -360, 140), W(-50, -350, 140), W(560, 60, 108), W(620, 50, 108), 48.f, 0.6f);
					const float Off[5] = { 8.3f, 7.75f, 7.4f, 8.45f, 8.8f }; // so that nobody runs into anybody
					for (int32 i = 0; i < 5; ++i) { Back(i, Off[i], 230.f, true); R[i]->Until = 12.6f; }
				}
				const FVector2D Low = MoFlat(W(Pair[1][0] - 42, Pair[1][1], 0));
				const FVector Lie(Low.X, Low.Y, 0);
				MoCut(S, 12.6f, Lie - D * 380 - Side * 200 + Up * 84, Lie - D * 370 - Side * 190 + Up * (bDies ? 84 : 128), Lie + D * 260 + Up * 72, Lie + D * 160 + Up * (bDies ? 74 : 104), 50.f, 0.15f); // whoever is down, and past them the lights swinging away
				Leave(12.8f);
				Stay(Lie - D * 330 - Side * 230 + Up * 135, Lie + D * 60 + Up * (bDies ? 90 : 124), 52.f);
			}
		}
		if (!(ChoiceId == TEXT("fight") && Now.Type == EWRScreenType::Ending)) { MoFade(S, S.Length - (bDies ? 1.6f : 0.6f), S.Length, 0.f, 1.f); }
		MoFade(S, 0.f, 0.6f, 1.f, 0.f);
		S.Fades.StableSort([](const FWRSeqFade& X, const FWRSeqFade& Y) { return X.T0 < Y.T0; });
	}
	else if (EventId == TEXT("r_checkpoint"))
	{
		FMoPlayer* Soldier = M.Player(TEXT("soldier"));
		USceneComponent* Half[2] = { SeqNamed.FindRef(TEXT("barrier0")).Get(), SeqNamed.FindRef(TEXT("barrier1")).Get() };
		if (!Soldier || !Half[0] || !Half[1]) { bCaptureSeq = false; return nullptr; }
		if (ChoiceId == TEXT("detour")) { Driving(); return Quiet(); }
		if (ChoiceId != TEXT("ram") || !bCar)
		{
			// the rifle comes down. If you have paid, the barrier stands open
			Soldier->Keys.Reset();
			MoAct(M, *Soldier, 0.f, TEXT("rifle_hang"), true, 0.f);
			if (ChoiceId == TEXT("talk"))
			{
				Soldier->Keys.Reset(); // the rifle hangs from one hand, at the ground
				MoAct(M, *Soldier, 0.f, TEXT("stand_dead"), true, 0.f);
				// one of you out there with him, hands open. He does not look up
				if (FMoPlayer* P = BorrowPlayer(Named()))
				{
					const FVector2D There = MoFlat(O + FVector(606, -290, 0));
					MoPlace(*P, 0.f, There, MoYaw(There, Soldier->At));
					MoAct(M, *P, 0.f, TEXT("open_hands"), true, 0.f);
				}
				Stay(O + FVector(500, -620, 146), O + FVector(670, -230, 146), 46.f);
			}
			if (ChoiceId == TEXT("pay"))
			{
				MoPlace(*Soldier, 0.f, MoFlat(O + FVector(800, -480, 0)), 172.f);
				Stay(O + FVector(330, -760, 146), O + FVector(800, -390, 196), 58.f);
				for (int32 h = 0; h < 2; ++h) { Half[h]->SetWorldLocationAndRotation(O + FVector(900, -690, h ? 520 : 160), FRotator(0, 0, 90)); }
			}
			return Quiet();
		}
		// straight through: the barrier goes over the roof in two pieces
		S.Length = 8.f;
		const bool bFires = Text.Contains(TEXT("He fires"));
		const FVector From = CarRoot->GetComponentLocation();
		const FVector To = O + FVector(bReal ? 3000 : 1100, -300, 0); // the basic-shape set has a lorry across the road further on
		MoSlide(S, CarRoot, 0.9f, bReal ? 4.6f : 2.9f, From, To, FRotator::ZeroRotator, FRotator::ZeroRotator);
		const float Hit = bReal ? 1.93f : 1.98f;
		for (int32 h = 0; h < 2; ++h)
		{
			const float Out2 = h ? 1.f : -1.f;
			const FVector A = Half[h]->GetComponentLocation();
			MoSlide(S, Half[h], Hit, Hit + 0.55f, A, A + FVector(190, Out2 * 60, 190), FRotator::ZeroRotator, FRotator(60 * Out2, 30, 70 * Out2));
			MoSlide(S, Half[h], Hit + 0.55f, Hit + 1.2f, A + FVector(190, Out2 * 60, 190), A + FVector(120, Out2 * 330, -94), FRotator(60 * Out2, 30, 70 * Out2), FRotator(4, 70 * Out2, 180 * Out2));
		}
		Sound(Hit, TEXT("crash"), 0.9f); Sound(0.8f, TEXT("mo_spin"), 0.5f);
		// out of the way, and then he stands there
		Soldier->Keys.Reset();
		MoAct(M, *Soldier, -1.f, TEXT("rifle_aim"), false, 0.f);
		MoGo(*Soldier, 0.95f, { MoFlat(O + FVector(720, -45, 0)) }, 260.f, true);
		MoFace(*Soldier, 1.9f, 15.f, 0.9f);
		MoAct(M, *Soldier, 2.4f, TEXT("rifle_aim"), false, 0.4f);
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(bReal, Front, Back, Seat, bTall);
		if (bFires)
		{
			MoAct(M, *Soldier, 3.4f, TEXT("rifle_kick"), true, 0.f);
			MoAct(M, *Soldier, 5.4f, TEXT("rifle_hang"), true, 0.f);
			MoCue(S, 3.4f, [this, O]() { Flash(O + FVector(830, -20, 146), FLinearColor(1.f, 0.85f, 0.6f), 450.f); });
			Sound(3.4f, TEXT("shot"), 0.9f); Sound(3.45f, TEXT("crash"), 0.35f);
			// from the dashboard, looking back: somebody is thrown forward and to the side, and does not sit up again
			const TArray<FString> Here = Game->GetPresentCompanions();
			TWeakObjectPtr<USceneComponent> Hit2 = Here.Num() ? Figures.FindRef(Here.Last()).Get() : nullptr;
			const TFunction<void(float)> Before = S.Tick;
			S.Tick = [Before, Hit2](float T)
			{
				if (Before) { Before(T); }
				if (USceneComponent* X = Hit2.Get()) { X->SetRelativeRotation(FRotator(-13.f * MoEase((T - 3.42f) / 0.14f), 0, 15.f * MoEase((T - 3.45f) / 0.3f))); }
			};
			MoCue(S, S.Length - 0.001f, [Hit2]() { if (USceneComponent* X = Hit2.Get()) { X->SetRelativeRotation(FRotator::ZeroRotator); } });
		}
		else { MoAct(M, *Soldier, 4.2f, TEXT("rifle_hang"), true, 0.f); } // he does not. It comes down, and he stands there
		MoCut(S, 0.f, O + FVector(1290, -625, 126), O + FVector(1260, -610, 126), O + FVector(620, -290, 104), O + FVector(860, -290, 104), 50.f, 0.7f);
		if (bFires) { MoCut(S, 2.75f, FVector(Seat.X + 62, 0, Seat.Z + 55), FVector(Seat.X + 60, 0, Seat.Z + 55), FVector(Seat.X - 150, 0, Seat.Z + 34), FVector(Seat.X - 150, 0, Seat.Z + 34), 66.f, 1.2f, true); }
		MoCut(S, bFires ? 4.7f : 3.05f, O + FVector(bReal ? 1500 : 1180, -300, 144), O + FVector(bReal ? 1700 : 1260, -300, 146), O + FVector(760, -150, 120), O + FVector(780, -200, 120), bReal ? 34.f : 44.f, 0.4f); // the way the mirror sees it
		if (!bReal) { MoCue(S, 3.05f, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } }); }
		MoOpenAndClose(S, 0.4f);
		if (bFires)
		{
			// the back seat
			Driving();
			S.After.bShot = true;
			S.After.Shot.Pos = FVector(Seat.X + 66, 0, Seat.Z + 56) + Stages[TEXT("car_interior")].CarPos; S.After.Shot.Look = FVector(Seat.X - 150, 0, Seat.Z + 58) + Stages[TEXT("car_interior")].CarPos; S.After.Shot.FOV = 66.f;
		}
		else
		{
			// in the mirror he is still standing there
			S.After.bLook = false; S.After.CarAt = FVector(5200, -300, 0);
			Stay(O + FVector(1500, -300, 146), O + FVector(780, -190, 160), 34.f);
		}
	}
	else if (EventId == TEXT("r_flare"))
	{
		FMoPlayer* Man = M.Player(TEXT("man"));
		if (!Man) { bCaptureSeq = false; return nullptr; }
		if (ChoiceId == TEXT("pass") && bCar)
		{
			// his face goes past the side window, already turning to watch you leave
			S.Length = 3.6f;
			const FVector From = CarRoot->GetComponentLocation();
			float Front, Back; FVector Seat; bool bTall;
			MeasureCar(bReal, Front, Back, Seat, bTall);
			MoSlide(S, CarRoot, -1.5f, 5.f, From + FVector(90, -10, 0), From + FVector(1130, -10, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
			Man->Keys.Reset();
			const FVector2D Verge = MoFlat(O + FVector(930, -168, 0));
			MoPlace(*Man, 0.f, Verge, 180.f);
			MoAct(M, *Man, 0.f, TEXT("flare_low"), true, 0.f);
			MoFace(*Man, 0.7f, 262.f, 1.1f); MoFace(*Man, 1.9f, 345.f, 1.3f);
			MoCut(S, 0.f, FVector(Seat.X + 64, -24, Seat.Z + 55), FVector(Seat.X + 64, -24, Seat.Z + 55), FVector(Seat.X + 200, 150, Seat.Z + 54), FVector(Seat.X - 20, 190, Seat.Z + 54), 60.f, 0.35f, true);
			Driving();
			MoOpenAndClose(S, 0.4f);
			Finish();
			return Out;
		}
		if (ChoiceId == TEXT("pass")) { Driving(); return Quiet(); }
		S.After.bSeated = false;
		Man->Keys.Reset();
		const TArray<FString> Here = Game->GetPresentCompanions();
		if (ChoiceId == TEXT("take"))
		{
			// he stands very still where he stood, the flare burning low in his hand, while two of you empty his boot
			const FVector2D At = MoFlat(O + FVector(840, -120, 0));
			MoPlace(*Man, 0.f, At, 74.f); // his eyes on the can
			MoAct(M, *Man, 0.f, TEXT("flare_low"), true, 0.f);
			for (int32 k = 0; k < 2; ++k)
			{
				FMoPlayer* P = k ? (Here.Num() ? BorrowPlayer(Here[0]) : nullptr) : BorrowPlayer(TEXT("player"));
				if (!P) { continue; }
				const FVector2D By = MoFlat(O + (k ? FVector(1010, -45, 0) : FVector(808, 62, 0)));
				MoPlace(*P, 0.f, By, MoYaw(By, MoFlat(O + FVector(1040, 80, 0))));
				if (k) { MoAct(M, *P, -1.6f, TEXT("pick_up"), true, 0.f, 0.01f); }
				else { HoldProp(P, FMoProp::Can); MoFace(*P, 0.f, MoYaw(By, At), 0.05f); }
			}
			S.After.bLook = true; S.After.LookAt = FVector(At.X, At.Y, 0);
			Stay(O + FVector(660, -440, 146), O + FVector(950, -90, 142), 52.f);
			return Quiet();
		}
		// you have stopped and got out: he stands with you
		const FVector2D At = MoFlat(O + (bReal ? FVector(395, -215, 0) : FVector(330, -190, 0)));
		const FVector2D With = MoFlat(O + St.PlayerSpot);
		MoPlace(*Man, 0.f, At, MoYaw(At, With));
		S.After.bLook = true; S.After.LookAt = FVector(At.X, At.Y, 0);
		if (ChoiceId == TEXT("share"))
		{
			// his own can already on the ground between you
			MoAct(M, *Man, 0.f, TEXT("flare_low"), true, 0.f);
			HoldProp(Man, FMoProp::Can, -1.e6f, -1.e6f, FVector(At.X - 62, At.Y + 34, O.Z + 40), 35.f);
			Stay(O + FVector(715, -70, 146), O + FVector(290, -90, 140), 50.f);
		}
		else
		{
			// one of you has gone up to him, the rest hang back
			if (FMoPlayer* P = BorrowPlayer(Named()))
			{
				const FVector2D By = At + FVector2D(-86, 28);
				MoPlace(*P, 0.f, By, MoYaw(By, At));
				MoAct(M, *P, 0.f, TEXT("open_hands"), true, 0.f);
				Man->Keys.Reset();
				MoPlace(*Man, 0.f, At, MoYaw(At, By));
			}
			Stay(O + FVector(700, 130, 146), O + FVector(330, -190, 142), 44.f);
		}
		return Quiet();
	}
	else if (EventId == TEXT("n_strangers"))
	{
		FMoPlayer* Woman = M.Player(TEXT("woman"));
		if (!Woman) { bCaptureSeq = false; return nullptr; }
		const FVector D = MoWayIn(Stage), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const bool bCamp = Stage == TEXT("campfire");
		if (ChoiceId == TEXT("trade")) { return Quiet(); }
		if (ChoiceId == TEXT("away"))
		{
			// she does not argue; she shifts the boy higher on her back and walks out the way she came
			S.Length = 12.f;
			MoFace(*Woman, 1.6f, (float)D.Rotation().Yaw, 1.4f);
			MoGo(*Woman, 3.f, { MoFlat(C + D * 1900) }, 92.f);
			Woman->Until = MoLast;
			if (bCamp)
			{
				MoCut(S, 0.f, C + FVector(860, 420, 146), C + FVector(850, 430, 146), C + FVector(230, 520, 116), C + FVector(260, 640, 116), 50.f, 0.12f);
				MoCut(S, 4.6f, C + FVector(520, -300, 150), C + FVector(518, -290, 150), C + D * 1000 + Up * 112, C + D * 1300 + Up * 112, 36.f, 0.12f);
				Stay(C + FVector(518, -290, 150), C + D * 700 + Up * 112, 46.f);
			}
			else
			{
				MoCut(S, 0.f, W(740, -470, 146), W(745, -465, 146), W(640, 10, 116), W(740, 10, 116), 56.f, 0.12f);
				const FWRShot Behind = Pick({ View(W(-200, -330, 150), W(1000, 20, 112)), View(W(-60, -420, 150), W(1000, 20, 112)), View(W(60, -300, 150), W(1000, 20, 112)) }, 38.f);
				CutTo(4.6f, Behind, D * 10, W(1300, 20, 112), 0.12f);
				Stay(Behind.Pos, W(700, 40, 112), 46.f);
			}
		}
		else
		{
			// they make room. In the morning there is nobody
			const FVector Fire = M.Middle;
			const FVector2D Warm = MoFlat(Fire + FVector(46, -122, 0)), Child = MoFlat(Fire + FVector(-26, -128, 0));
			const bool bMitten = bCar && Text.Contains(TEXT("mitten"));
			S.Length = bMitten ? 18.f : 12.f;
			S.After.bLook = S.During.bLook = true; S.After.LookAt = S.During.LookAt = FVector(Warm.X, Warm.Y, 0);
			if (FMoPlayer* Kind = NextTo(FVector(Warm.X, Warm.Y, 0)))
			{
				// whoever is in the way moves up
				const FVector2D Off = Kind->At - Warm, To = Kind->At + Off * (75.0 / FMath::Max(1.0, Off.Size()));
				MoGo(*Kind, 1.2f, { To }, 70.f);
				MoFace(*Kind, MoArrive(1.2f, Kind->At, { To }, 70.f), MoYaw(To, Warm), 1.f);
			}
			MoStop(*Woman, 0.3f);
			MoGo(*Woman, 0.9f, { Woman->At + (Warm - Woman->At) * 0.62 }, 82.f);
			if (bCamp) { MoCut(S, 0.f, C + FVector(1000, 480, 146), C + FVector(985, 474, 146), C + FVector(200, 640, 112), C + FVector(170, 470, 112), 56.f, 0.1f); }
			else { MoCut(S, 0.f, W(760, -510, 146), W(745, -505, 146), W(560, 10, 112), W(400, 20, 112), 60.f, 0.1f); }
			// by the fire: she on her heels, he beside her, falling asleep sitting
			MoPlace(*Woman, 5.2f, Warm, MoYaw(Warm, MoFlat(Fire)));
			MoAct(M, *Woman, 5.2f, TEXT("kneel_warm"), false, 0.f);
			TWeakObjectPtr<USceneComponent> Boy = SeqNamed.FindRef(TEXT("boy")).Get();
			const FVector Sat(Child.X, Child.Y, O.Z - 40.f);
			const float BoyYaw = MoYaw(Child, MoFlat(Fire));
			MoCue(S, 5.2f, [this, Boy, Sat, BoyYaw]()
			{
				if (!Boy.IsValid()) { return; }
				Boy->AttachToComponent(Root, FAttachmentTransformRules::KeepWorldTransform);
				Boy->SetWorldLocationAndRotation(Sat, FRotator(-9, BoyYaw, 4));
			});
			MoCut(S, 5.2f, Fire + FVector(330, -350, 118), Fire + FVector(315, -335, 118), Fire + FVector(8, -60, 74), Fire + FVector(8, -60, 74), 48.f, 0.06f);
			const float Dark = bMitten ? 11.4f : S.Length - 0.001f;
			Woman->Until = Dark;
			MoCue(S, Dark, [Boy]() { if (Boy.IsValid()) { Boy->SetVisibility(false, true); } });
			if (bMitten)
			{
				// grey light, a dead fire, and what lies on the bonnet
				float Front, Back; FVector Seat; bool bTall;
				MeasureCar(bReal, Front, Back, Seat, bTall);
				const FTransform Car = CarPlace(Stage);
				FVector Bonnet(Front - 62, -34, 100);
				if (bReal && RealCar)
				{
					const FWRJ& V = WreckArt[TEXT("vehicles")][RealCarId];
					if (V.Has(TEXT("bonnet"))) { Bonnet = FVector(V[TEXT("bonnet")][0].N(), V[TEXT("bonnet")][1].N(), V[TEXT("bonnet")][2].N()); }
					else { Bonnet.Z = V[TEXT("lamp")][2].N() + (bTall ? 62.f : 33.f); } // it lies about this far above the lamps
				}
				const FVector On = Car.TransformPosition(Bonnet);
				USceneComponent* Left = AddGroup(Root, On, FRotator(0, St.CarYaw + 24, 0));
				const FLinearColor Wool(0.4f, 0.05f, 0.035f);
				AddShape(Left, Sphere, FVector(0, 0, 2), FRotator::ZeroRotator, FVector(0.135f, 0.085f, 0.045f), Wool);
				AddShape(Left, Sphere, FVector(2, 5.4f, 2), FRotator(0, 48, 0), FVector(0.07f, 0.035f, 0.035f), Wool);
				AddShape(Left, Cylinder, FVector(-7.5f, 0, 2), FRotator(90, 0, 0), FVector(0.05f, 0.07f, 0.035f), Wool * 0.5f);
				AddShape(Left, Sphere, FVector(0.5f, -0.5f, 5.4f), FRotator(0, 20, 6), FVector(0.095f, 0.07f, 0.055f), FLinearColor(0.09f, 0.09f, 0.095f));
				TWeakObjectPtr<USceneComponent> Thing = Left;
				TWeakObjectPtr<UPointLightComponent> Dawn = AddPointLight(Root, On + FVector(-130, -260, 330), FLinearColor(0.68f, 0.8f, 1.f), 0.f, 2600.f, true);
				MoCue(S, 0.f, [Thing]() { if (Thing.IsValid()) { Thing->SetVisibility(false, true); } });
				MoCue(S, 11.4f, [this, Thing, Dawn]() { DouseFire(true); if (Thing.IsValid()) { Thing->SetVisibility(true, true); } if (Dawn.IsValid()) { Dawn->SetIntensity(70.f); } });
				MoFade(S, 10.f, 11.2f, 0.f, 1.f); MoFade(S, 11.8f, 13.4f, 1.f, 0.f);
				const FVector Eye0 = Car.TransformPosition(FVector(Front + 96, -150, Bonnet.Z + 48)), Eye1 = Car.TransformPosition(FVector(Front + 78, -134, Bonnet.Z + 42));
				MoCut(S, 11.4f, Eye0, Eye1, On + Up * 3, On + Up * 3, 34.f, 0.04f);
				S.After.bEmpty = true;
				Stay(Eye1, On + Up * 3, 36.f);
			}
			else
			{
				const FWRShot Behind = Pick({ View(C - D * 420 + FVector(120, 0, 150), C + D * 600 + Up * 104), View(W(-160, -420, 148), W(440, 40, 128)), View(W(-20, -500, 148), W(440, 40, 128)) }, 48.f);
				Stay(Behind.Pos, Behind.Look, 48.f);
			}
		}
		MoOpenAndClose(S, 0.7f);
		S.Fades.StableSort([](const FWRSeqFade& X, const FWRSeqFade& Y) { return X.T0 < Y.T0; });
	}
	else if (EventId == TEXT("n_wolves"))
	{
		if (ChoiceId == TEXT("car"))
		{
			// the doors shut; they come as far as the bags
			for (FMoEyes& E : M.Eyes) { E.Home = M.Middle + (E.Home - M.Middle) * 0.5f; }
			for (const TSharedPtr<FMoPlayer>& P : M.Players) { GiveBack(*P); } // everybody has a seat
			const FTransform Car = CarPlace(Stage);
			S.After.bSeated = bCar; S.After.bLook = false; S.After.bAlarm = false;
			if (bCar) { S.After.bCar = true; S.After.CarAt = Car.GetLocation() - O; S.After.CarYaw = St.CarYaw; }
			Stay(Car.TransformPosition(FVector(-420, 330, 146)), M.Middle + Up * 70, 52.f);
			return Quiet();
		}
		for (const TSharedPtr<FMoPlayer>& P : M.Players) { if (!P->Who.IsEmpty() && P->Who != TEXT("player")) { MoStop(*P, 0.5f); } } // the one who stepped back stands easy again
		const bool bShot = ChoiceId == TEXT("shot");
		S.Length = bShot ? 9.f : 11.f;
		const FVector Fire = M.Middle;
		FMoPlayer* You = BorrowPlayer(TEXT("player"));
		if (bShot)
		{
			if (You)
			{
				MoFace(*You, 0.f, MoYaw(MoFlat(Fire), You->At), 0.1f);
				HoldProp(You, FMoProp::Rifle);
				MoAct(M, *You, 0.f, TEXT("rifle_aim"), false, 0.f);
				const FVector At(You->At.X, You->At.Y, 0), Ahead = (At - Fire).GetSafeNormal2D();
				MoCue(S, 2.2f, [this, At, Ahead]() { Flash(At + Ahead * 105 + FVector(0, 0, 146), FLinearColor(1.f, 0.85f, 0.6f), 480.f); });
				Sound(2.2f, TEXT("shot"), 1.f);
				const FVector Over(-Ahead.Y, Ahead.X, 0), Dark = At + Ahead * 800 + Up * 88;
				// over the shoulder where nobody stands in the way
				const FWRShot Aim = Pick({ View(At - Ahead * 320 + Over * 105 + Up * 158, Dark), View(At - Ahead * 320 - Over * 105 + Up * 158, Dark), View(At - Ahead * 265 + Over * 95 + Up * 158, Dark), View(At - Ahead * 265 - Over * 95 + Up * 158, Dark), View(At - Ahead * 110 + Over * 85 + Up * 158, Dark), View(At - Ahead * 110 - Over * 85 + Up * 158, Dark) }, 46.f);
				CutTo(0.f, Aim, Ahead * 15, Dark, 0.3f);
			}
			// all at once: the eyes are out
			for (int32 i = 0; i < M.Eyes.Num(); ++i) { M.Eyes[i].Leave = 2.22f; M.Eyes[i].Away = 900.f; M.Eyes[i].Pace = 1.f; M.Eyes[i].Shut = 2.24f + 0.012f * i; }
			for (const FString& Id : PartyOnFeet()) { if (Id != TEXT("player")) { if (FMoPlayer* P = BorrowPlayer(Id)) { MoAct(M, *P, 2.24f, TEXT("flinch"), false, 0.08f); } } }
			MoCut(S, 5.f, Fire + FVector(700, -560, 118), Fire + FVector(690, -550, 118), Fire + Up * 108, Fire + Up * 108, 46.f, 0.15f);
		}
		else
		{
			if (You)
			{
				const FVector2D At = MoFlat(Fire) + (You->At - MoFlat(Fire)) * (92.0 / FMath::Max(93.0, (You->At - MoFlat(Fire)).Size()));
				MoPlace(*You, 0.f, You->At, MoYaw(You->At, MoFlat(Fire)));
				MoGo(*You, 0.2f, { At }, 100.f);
				MoAct(M, *You, 2.3f, TEXT("feed_fire"), false, 0.4f);
				MoFace(*You, 6.2f, MoYaw(MoFlat(Fire), At), 1.2f);
			}
			// the fire goes up, and the light with it
			UPointLightComponent* Blaze = AddPointLight(Root, Fire + Up * 95, FLinearColor(1.f, 0.46f, 0.16f), 0.f, 3200.f, true);
			TWeakObjectPtr<UPointLightComponent> Light = Blaze;
			S.Tick = [Light](float T) { if (Light.IsValid()) { Light->SetIntensity(34.f * MoEase((T - 4.1f) / 1.6f) * (0.86f + 0.09f * FMath::Sin(T * 11.f) + 0.05f * FMath::Sin(T * 23.f))); } };
			MoCue(S, 10.8f, [Light]() { if (Light.IsValid()) { Light->SetIntensity(30.f); } });
			for (int32 i = 0; i < M.Eyes.Num(); ++i) { M.Eyes[i].Leave = 4.6f + 0.22f * i; M.Eyes[i].Away = 480.f; M.Eyes[i].Pace = 4.5f; }
			MoCut(S, 0.f, Fire + FVector(450, -370, 132), Fire + FVector(420, -350, 132), Fire + FVector(-40, 0, 104), Fire + FVector(-40, 0, 104), 48.f, 0.15f);
			const FWRShot Round = Pick({ View(Fire + FVector(-600, -40, 146), Fire + FVector(160, -20, 100)), View(Fire + FVector(-440, -410, 146), Fire + FVector(120, 110, 100)), View(Fire + FVector(-120, -590, 146), Fire + FVector(30, 160, 100)), View(Fire + FVector(290, -530, 146), Fire + FVector(-80, 140, 100)), View(Fire + FVector(570, -190, 146), Fire + FVector(-150, 50, 100)) }, 50.f);
			CutTo(6.4f, Round, (Round.Look - Round.Pos).GetSafeNormal2D() * 35, Round.Look, 0.15f);
		}
		MoOpenAndClose(S, 0.4f);
	}
	else if (EventId == TEXT("n_window"))
	{
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(bReal, Front, Back, Seat, bTall);
		const FTransform Car = CarPlace(Stage);
		const auto W = [&](double x, double y, double z) { return Car.TransformPosition(FVector(x, y, z)); };
		FMoPlayer* P[7];
		for (int32 i = 0; i < 7; ++i) { P[i] = M.Player(FString::Printf(TEXT("man%d"), i)); if (!P[i]) { bCaptureSeq = false; return nullptr; } }
		/** One behind the other, back into the dark they came from. The nearest one goes last. */
		const auto File = [&](float T, bool bTogether)
		{
			const int32 Order[7] = { 2, 1, 6, 4, 3, 5, 0 };
			for (int32 k = 0; k < 7; ++k)
			{
				FMoPlayer& X = *P[Order[k]];
				float Go = T;
				TArray<FVector2D> Path;
				if (Order[k] == 3 || Order[k] == 4) { Path.Add(MoFlat(W(Back - 120, 190, 0))); Path.Add(MoFlat(W(Back - 130, -150, 0))); }
				if (Order[k] == 5) { Path.Add(MoFlat(W(Front + 60, -230, 0))); }
				// away down the road they stand on: to the car's left, where no trees are
				if (bTogether) { const FVector L = Car.InverseTransformPosition(FVector(X.At.X, X.At.Y, 0)); Path.Add(MoFlat(W(FMath::Clamp(L.X * 1.4, -420.0, 420.0) - 60, -2300 + 60 * (k % 3), 0))); }
				else
				{
					// all of them through one place, one after another, and from there the same way
					Path.Add(MoFlat(W(Back - 120, -330, 0)));
					Go = FMath::Max(T - 0.8f, T + 3.4f + 1.3f * k - (MoArrive(0.f, X.At, Path, 98.f) - 0.5f)); 
					Path.Add(MoFlat(W(Back - 60, -1300, 0))); Path.Add(MoFlat(W(Back + 60, -2700, 0)));
				}
				MoStop(X, Go - 0.4f);
				MoGo(X, Go, Path, bTogether ? 104.f : 98.f);
				X.Until = MoLast;
			}
		};
		S.After.bMen = false;
		const FVector Wide0 = W(Front + 420, -300, 148), Wide1 = W(Front + 400, -280, 148);
		if (ChoiceId == TEXT("still") && Text.Contains(TEXT("open the back")))
		{
			// eyes shut, listening: two of them at the back, very careful
			S.Length = 15.f;
			if (!bTall) { MoCut(S, 0.f, W(Seat.X + 72, 8, Seat.Z + 50), W(Seat.X + 70, 6, Seat.Z + 50), W(Seat.X - 150, -30, Seat.Z + 46), W(Seat.X - 150, -30, Seat.Z + 46), 58.f, 0.04f); }
			else { MoCut(S, 0.f, Wide0, Wide1, W(0, -40, 120), W(0, -40, 120), 44.f, 0.06f); }
			const FVector2D A = MoFlat(W(Back - 66, -52, 0)), B = MoFlat(W(Back - 66, 40, 0));
			FMoPlayer* Two[2] = { P[2], P[6] };
			for (int32 k = 0; k < 2; ++k)
			{
				FMoPlayer& X = *Two[k];
				MoPlace(X, 4.4f, k ? B : A, St.CarYaw);
				MoAct(M, X, 4.7f + 1.1f * k, TEXT("pick_up"), true, 0.5f, 0.75f);
				HoldProp(&X, FMoProp::Bag, 4.7f + 1.1f * k + 1.8f);
				MoGo(X, 9.f + 0.8f * k, { MoFlat(W(Back - 210, k ? -150 : -260, 0)), MoFlat(W(Back - 60, -1900, 0)) }, 86.f);
			}
			for (int32 i = 0; i < 7; ++i) { P[i]->Until = MoLast; }
			MoCut(S, 4.4f, W(Back - 330, -400, 142), W(Back - 310, -380, 142), W(Back + 20, 0, 98), W(Back + 20, 0, 98), 44.f, 0.06f);
			MoCut(S, 11.f, W(Back + 330, -560, 146), W(Back + 320, -550, 146), W(Back - 160, -120, 112), W(Back - 190, -330, 112), 52.f, 0.06f);
			Sound(2.4f, TEXT("door"), 0.25f); Sound(8.7f, TEXT("door"), 0.18f);
		}
		else if (ChoiceId == TEXT("still"))
		{
			// until four. Then they walk away in single file, as if a shift had ended
			S.Length = 22.f;
			if (!bTall) { MoCut(S, 0.f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 45, 31, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 40.f, 0.04f); }
			else { MoCut(S, 0.f, Wide0, Wide1, W(0, -40, 120), W(0, -40, 120), 44.f, 0.06f); }
			MoFade(S, 2.8f, 3.4f, 0.f, 1.f); MoFade(S, 3.7f, 4.6f, 1.f, 0.f);
			File(5.f, false);
			MoCut(S, 3.5f, W(Front + 230, -360, 148), W(Front + 200, -350, 148), W(Back - 40, -190, 112), W(Back - 120, -420, 112), 52.f, 0.06f);
			MoCut(S, 12.4f, W(Back + 60, 520, 150), W(Back + 56, 505, 150), W(Back - 130, -560, 108), W(Back - 40, -1300, 108), 36.f, 0.06f);
		}
		else if (ChoiceId == TEXT("horn"))
		{
			const bool bScatter = Text.Contains(TEXT("scatter"));
			S.Length = bScatter ? 8.5f : 16.f;
			Sound(0.9f, TEXT("mo_horn"), 1.f);
			MoCut(S, 0.f, Wide0, Wide1, W(-10, -40, 112), W(-10, -60, 112), bScatter ? 56.f : 46.f, 0.12f);
			if (bScatter)
			{
				for (int32 i = 0; i < 7; ++i)
				{
					const FVector2D Off = P[i]->At - MoFlat(W(0, 0, 0)), Way = Off * (1.0 / FMath::Max(1.0, Off.Size()));
					MoAct(M, *P[i], 0.95f + 0.03f * i, TEXT("flinch"), false, 0.07f);
					MoGo(*P[i], 1.45f + 0.09f * ((i * 3) % 5), { P[i]->At + Way * 2100.0 + FVector2D(-Way.Y, Way.X) * (i % 2 ? 260.0 : -260.0) }, 360.f + 15.f * (i % 3), true);
					P[i]->Until = MoLast;
				}
				MoCut(S, 4.4f, W(-120, -620, 150), W(-120, -600, 150), W(0, 0, 105), W(0, 0, 105), 48.f, 0.1f);
			}
			else
			{
				// not one of them flinches
				if (!bTall) { MoCut(S, 1.9f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 45, 31, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 38.f, 0.04f); }
				MoCut(S, 4.6f, W(Front + 230, -360, 148), W(Front + 200, -350, 148), W(Back + 60, -120, 112), W(-60, -620, 112), 54.f, 0.06f);
				File(6.f, true);
			}
		}
		else if (ChoiceId == TEXT("crack"))
		{
			// a mouth at the gap, eyes on the back seat. You look round. You look back
			S.Length = 14.f;
			P[0]->Keys.Reset();
			MoAct(M, *P[0], 0.f, TEXT("whisper"), true, 0.f, 1.f, true); // past you, at the back seat
			for (int32 i = 0; i < 7; ++i) { P[i]->Until = 6.3f; }
			const FVector In0 = W(Seat.X + 48, 34, Seat.Z + 52), In1 = W(Seat.X + 46, 24, Seat.Z + 52), At = W(Seat.X + 24, -128, Seat.Z + 60);
			if (!bTall)
			{
				MoCut(S, 0.f, In0, In1, At, At, 36.f, 0.04f);
				MoCut(S, 6.3f, W(Seat.X + 58, -8, Seat.Z + 56), W(Seat.X + 54, -4, Seat.Z + 56), W(Seat.X - 220, 6, Seat.Z + 34), W(Seat.X - 220, 6, Seat.Z + 34), 66.f, 0.1f);
				MoCut(S, 9.6f, In0, In1, At, At, 42.f, 0.06f);
			}
			else { MoCut(S, 0.f, W(Seat.X + 250, -260, 158), W(Seat.X + 235, -255, 158), W(Seat.X, -165, 152), W(Seat.X, -165, 152), 36.f, 0.06f); MoCut(S, 6.3f, W(Front + 420, 260, 148), W(Front + 420, 260, 148), W(Front, 0, 180), W(Front, 0, 180), 40.f, 0.05f); }
			MoCut(S, 11.8f, W(Front + 300, -410, 148), W(Front + 290, -400, 148), W(-10, -40, 112), W(-10, -40, 112), 42.f, 0.06f);
		}
		else
		{
			// they step aside in good time, as for a hearse; or all of them but one
			const bool bOne = Text.Contains(TEXT("all except one"));
			S.Length = bOne ? 8.4f : 12.f;
			S.During.bCar = true; S.During.CarAt = Car.GetLocation() - O; S.During.CarYaw = St.CarYaw;
			const FRotator CarR(0, St.CarYaw, 0);
			const float Off[7][2] = { { 0, -95 }, { 0, -90 }, { 0, -95 }, { 0, 95 }, { 0, 90 }, { 130, 190 }, { -60, 60 } };
			for (int32 i = 0; i < 7; ++i)
			{
				if (i == 5 && bOne)
				{
					// all except one: he walks out in front, turns round and stands there
					const FVector2D There = MoFlat(W(Front + 330, 6, 0));
					MoStop(*P[i], 0.3f); MoGo(*P[i], 0.6f, { There }, 130.f);
					MoFace(*P[i], MoArrive(0.6f, P[i]->At, { There }, 130.f) - 0.2f, St.CarYaw + 180.f, 0.9f);
					MoAct(M, *P[i], 4.f, TEXT("stand_dead"), true, 0.4f);
					P[i]->Until = 6.95f; continue;
				}
				const FVector2D To = P[i]->At + MoFlat(CarR.RotateVector(FVector(Off[i][0], Off[i][1], 0)));
				const float Back2 = P[i]->Yaw, T0 = 0.8f + 0.12f * i;
				MoStop(*P[i], 0.5f); MoGo(*P[i], T0, { To }, 80.f);
				const float T = MoArrive(T0, P[i]->At, { To }, 80.f);
				MoFace(*P[i], T, i == 5 ? St.CarYaw - 90.f : Back2, 1.f);
				MoAct(M, *P[i], T + 0.6f, TEXT("bow"), true, 0.5f);
				// and one after another they look after it
				if (!bOne && i != 6) { MoFace(*P[i], 8.6f + 0.25f * i, (i == 5 ? St.CarYaw - 90.f : Back2) + (i < 3 ? -30.f : 30.f), 1.6f); }
				P[i]->Until = MoLast;
			}
			const FVector From = Car.GetLocation(), Ahead = CarR.RotateVector(FVector(1, 0, 0)), Left = CarR.RotateVector(FVector(0, -1, 0));
			Sound(2.6f, TEXT("engines"), 0.5f);
			if (bOne)
			{
				// it is over before the car gets there: black, and what you feel through the wheel
				MoSlide(S, CarRoot, 3.8f, 7.1f, From, From + Ahead * 620, CarR, CarR);
				MoCut(S, 0.f, W(Front + 420, -430, 146), W(Front + 400, -410, 146), W(60, -20, 110), W(150, -10, 110), 56.f, 0.08f);
				MoCut(S, 4.2f, FVector(Seat.X - 40, 0, Seat.Z + 58), FVector(Seat.X - 40, 0, Seat.Z + 58), FVector(Seat.X + 400, 6, Seat.Z + 40), FVector(Seat.X + 400, 6, Seat.Z + 40), 50.f, 0.3f, true);
				MoFade(S, 5.88f, 5.91f, 0.f, 1.f);
				Sound(5.91f, TEXT("crash"), 0.6f);
			}
			else
			{
				MoDrive(S, CarRoot, 3.8f, 11.9f, { From, From + Ahead * 330, From + Ahead * 520 + Left * 60, From + Ahead * 500 + Left * 520, From + Ahead * 420 + Left * 3600 });
				MoCut(S, 0.f, W(Front + 420, -400, 146), W(Front + 400, -390, 146), W(-10, -20, 110), W(20, -20, 110), 54.f, 0.08f);
				MoCut(S, 6.3f, W(Back - 60, 560, 150), W(Back - 50, 545, 150), W(120, -200, 108), W(160, -420, 108), 50.f, 0.06f); // left behind, heads bowed, and the car going away down the road
			}
		}
		TArray<TWeakObjectPtr<USceneComponent>> Prints;
		const bool bPrints = Text.Contains(TEXT("handprints"));
		if (bPrints)
		{
			// what they leave: every one level with a sleeping face
			const float Out3 = (bTall ? 165.f : 129.f) - 33.5f;
			const float Where[6][3] = { { 20, -1, 0 }, { 2, -1, 3 }, { -62, -1, 1 }, { -84, -1, -2 }, { 12, 1, 1 }, { -70, 1, 0 } };
			for (int32 i = 0; i < 6; ++i) { Prints.Add(AddPrint(W(Seat.X + Where[i][0], Where[i][1] * Out3, Seat.Z + 52 + Where[i][2]), St.CarYaw, i % 2 == 1)); }
			MoCue(S, 3.5f, [Prints]() { for (const TWeakObjectPtr<USceneComponent>& P2 : Prints) { if (USceneComponent* X = P2.Get()) { X->SetVisibility(true, true); } } });
		}
		if (!Text.Contains(TEXT("all except one"))) { MoFade(S, S.Length - 0.6f, S.Length, 0.f, 1.f); }
		MoFade(S, 0.f, 0.7f, 1.f, 0.f);
		S.Fades.StableSort([](const FWRSeqFade& X, const FWRSeqFade& Y) { return X.T0 < Y.T0; });
		// nobody is out there any more: the set goes back to its own cameras
		S.After = FWRHold(); S.After.Stage = Stage;
		if (ChoiceId == TEXT("horn") || ChoiceId == TEXT("drive")) { S.During.bAlarm = S.After.bAlarm = true; } // nobody sleeps through that
		if (bPrints) { Stay(W(Seat.X + 24, -300, Seat.Z + 58), W(Seat.X - 28, -90, Seat.Z + 66), 40.f); }
	}
	else if (EventId == TEXT("r_walker"))
	{
		FMoPlayer* Man = M.Player(TEXT("walker"));
		if (!Man || !bCar) { bCaptureSeq = false; return nullptr; }
		float Front, Back; FVector Seat; bool bTall;
		MeasureCar(bReal, Front, Back, Seat, bTall);
		const FTransform Car = CarPlace(Stage);
		const auto W = [&](double x, double y, double z) { return Car.TransformPosition(FVector(x, y, z)); };
		const float CarYaw = St.CarYaw, Glass = bTall ? 165.f : 130.f;
		const FVector In0 = W(Seat.X + 52, 38, Seat.Z + 51), In1 = W(Seat.X + 49, 34, Seat.Z + 51), Face = W(Seat.X + 2, -125, Seat.Z + 56), Out0 = W(Front + 210, -330, 146);
		const auto Close = [&](float T, float FOV) { if (bTall) { MoCut(S, T, Out0, Out0, W(Seat.X, -Glass, 140), W(Seat.X, -Glass, 140), 40.f, 0.05f); } else { MoCut(S, T, In0, In1, Face, Face, FOV, 0.04f); } };
		/** Round the front of the car and into the trees he came from. */
		const TArray<FVector2D> Home = { MoFlat(W(Front + 110, -150, 0)), MoFlat(W(Front + 110, 150, 0)), MoFlat(W(430, 560, 0)), MoFlat(W(700, 1500, 0)) };
		const auto Go = [&](float T) { MoStop(*Man, T - 0.5f); MoGo(*Man, T, Home, 112.f); Man->Until = MoLast; };
		const FVector Back0 = W(-120, -430, 148), Back1 = W(-90, -410, 148);

		if (ChoiceId == TEXT("truth"))
		{
			// a full can of fuel, set down by the front wheel as if you had passed something
			S.Length = 17.5f;
			Close(0.f, 44.f);
			MoStop(*Man, 1.4f);
			const FVector2D Wheel = MoFlat(W(Front - 60, -Glass - 28, 0));
			MoPlace(*Man, 2.1f, Wheel, CarYaw);
			MoAct(M, *Man, 2.4f, TEXT("set_can"), false, 0.4f);
			for (FMoProp& H : Man->Props)
			{
				if (H.Kind != FMoProp::Can) { continue; }
				H.DropT = 3.9f; H.DropYaw = CarYaw;
				H.DropAt = FVector(Wheel.X, Wheel.Y, O.Z) + FRotator(0, CarYaw, 0).RotateVector(FVector(26, 27, 40));
			}
			MoCut(S, 2.1f, W(Front + 400, -500, 120), W(Front + 380, -485, 130), W(Front - 60, -130, 84), W(Front - 60, -130, 108), 46.f, 0.06f);
			TArray<FVector2D> Clear = Home; Clear.Insert(MoFlat(W(Front + 100, -Glass - 110, 0)), 0); Clear.Insert(MoFlat(W(Front - 40, -Glass - 100, 0)), 0); // round the can, not through it
			MoGo(*Man, 6.6f, Clear, 112.f); Man->Until = MoLast;
			MoStill(MoCut(S, 8.2f, Back0, Back1, W(Front + 120, 60, 112), W(640, 1200, 112), 48.f, 0.08f));
			Stay(W(Front + 250, -300, 124), W(Front - 90, -90, 96), 48.f);
		}
		else if (ChoiceId == TEXT("lie"))
		{
			// one bare hand, flat on the glass
			S.Length = 17.f;
			Close(0.f, 42.f);
			Man->Keys.Reset();
			MoAct(M, *Man, -100.f, TEXT("look_in"), true, 0.f);
			MoAct(M, *Man, 1.2f, TEXT("palm_glass"), true, 0.f, 1.f, true); // the other hand holds the can
			Go(7.9f);
			// the print: there while the hand still covers it, and after
			const FVector At = W(Seat.X + 8 + 23, -Glass + 34.6f, 143);
			USceneComponent* Print = AddPrint(At, CarYaw);
			TWeakObjectPtr<USceneComponent> Left = Print;
			MoCue(S, 0.f, [Left]() { if (Left.IsValid()) { Left->SetVisibility(false, true); } });
			MoCue(S, 3.6f, [Left]() { if (Left.IsValid()) { Left->SetVisibility(true, true); } });
			MoStill(MoCut(S, 6.f, Back0, Back1, W(Front + 120, 60, 112), W(600, 1000, 112), 48.f, 0.08f));
			if (!bTall) { MoCut(S, 13.f, W(Seat.X + 44, 20, Seat.Z + 46), W(Seat.X + 42, 12, Seat.Z + 46), At, At, 34.f, 0.04f); }
			Stay(W(Seat.X + 130, -300, 144), W(Seat.X + 14, -90, 146), 34.f);
		}
		else if (ChoiceId == TEXT("gun"))
		{
			// he looks at it the way you would look at a child's drawing
			S.Length = 12.f;
			Close(0.f, 46.f);
			Man->Keys.Reset();
			MoAct(M, *Man, -100.f, TEXT("look_in"), true, 0.f);
			MoAct(M, *Man, 0.8f, TEXT("look_down"), true, 0.f);
			MoStop(*Man, 3.5f);
			if (!bTall)
			{
				// what he looks at: the barrel, from the seat, up to the window
				const FVector Butt = W(Seat.X + 46, 14, Seat.Z + 42), Tip = W(Seat.X + 16, -82, Seat.Z + 47);
				USceneComponent* Gun = AddGroup(Root, Butt, (Tip - Butt).Rotation());
				const FLinearColor Steel(0.02f, 0.021f, 0.024f), Wood(0.055f, 0.026f, 0.012f);
				const float L = (float)(Tip - Butt).Size();
				AddShape(Gun, Cylinder, FVector(L * 0.5f, 0, 1.5f), FRotator(90, 0, 0), FVector(0.02f, 0.02f, L * 0.01f), Steel);
				Box(Gun, FVector(L * 0.28f, 0, -1), FVector(L * 0.5f, 3.6f, 4.4f), Wood);
				Box(Gun, FVector(L * 0.97f, 0, 3.2f), FVector(1.2f, 0.7f, 2.4f), Steel);
				TWeakObjectPtr<USceneComponent> Barrel = Gun;
				MoCue(S, 4.f, [Barrel]() { if (Barrel.IsValid()) { Barrel->SetVisibility(false, true); } });
			}
			Go(4.6f);
			MoStill(MoCut(S, 4.f, Back0, Back1, W(Front + 120, 60, 112), W(640, 1200, 112), 48.f, 0.08f));
			Stay(Out0, W(Seat.X + 20, -60, 134), 44.f);
		}
		else
		{
			// he does not step back; or he waits, with his hand on the roof, until the wheels bite
			const bool bPats = Text.Contains(TEXT("pats"));
			const FVector From = Car.GetLocation(), Fwd = FRotator(0, CarYaw, 0).RotateVector(FVector(1, 0, 0)), Far = O + FVector(bReal ? 3600 : 1050, -300, 0);
			const float Set = bPats ? 9.6f : 1.6f, Road2 = Set + 2.9f, Pats = 3.2f; // the pats come when his hand has been noticed // it goes; and the road, once he is out in it
			S.Length = Road2 + (bPats ? 4.4f : 7.4f);
			MoDrive(S, CarRoot, Set, Set + 7.f, { From, From + Fwd * 620, FVector(From.X + 700, O.Y - 300, O.Z), FVector(From.X + 1350, O.Y - 300, O.Z), Far });
			MoStop(*Man, 0.2f);
			if (bPats)
			{
				MoAct(M, *Man, 0.7f + Pats, TEXT("pat_roof"), true, 0.8f, 1.f, true);
				Sound(0.6f, TEXT("mo_spin"), 0.9f); Sound(4.7f + Pats, TEXT("mo_pat"), 0.9f); Sound(5.15f + Pats, TEXT("mo_pat"), 0.9f);
				MoCut(S, 0.f, W(Front + 120, -330, 150), W(Front + 112, -322, 150), W(Seat.X + 6, -96, 136), W(Seat.X + 6, -96, 136), 44.f, 0.15f);
			}
			else
			{
				Sound(0.9f, TEXT("mo_spin"), 0.6f);
				MoStop(*Man, 0.2f);
				MoAct(M, *Man, Set + 0.75f, TEXT("shoulder_knock"), false, 0.1f); // the mirror
				Sound(Set + 0.8f, TEXT("mo_pat"), 0.6f);
				MoCut(S, 0.f, W(Front + 210, -330, 146), W(Front + 200, -330, 146), W(Seat.X + 20, -60, 116), W(Seat.X + 60, -60, 116), 46.f, 0.15f);
			}
			// on the cut he is already out in the road. One arm goes up, slowly; or, after the two pats, it does not
			const FVector2D Road = MoFlat(O + FVector(-60, -300, 0));
			MoPlace(*Man, Road2, Road + FVector2D(-46, 26), 0.f);
			MoGo(*Man, Road2 - 0.5f, { Road }, 60.f);
			if (!bPats) { MoAct(M, *Man, Road2 + 1.f, TEXT("wave"), false, 0.9f, 1.f, true); }
			MoCut(S, Road2, O + FVector(320, -325, 146), O + FVector(1400, -325, 146), O + FVector(0, -295, 122), O + FVector(0, -295, 122), 34.f, 0.25f); // smaller and smaller, until the bend: the car has just gone past the camera
			if (!bReal) { MoCue(S, Road2, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } }); }
			// and that is what stays in the mirror
			S.After.bLook = false; S.After.bCar = true; S.After.CarAt = FVector(5200, -300, 0); S.After.CarYaw = 0.f;
			Stay(O + FVector(1050, -325, 146), O + FVector(0, -295, 132), 30.f);
		}
		MoOpenAndClose(S, 0.6f);
	}
	else if (EventId == TEXT("n_lights"))
	{
		// whoever takes the seat is with the party now, and not out there as well
		if (FMoPlayer* Back = M.Player(TEXT("left"))) { if (Game->GetPresentCompanions().Contains(Game->GetHeard())) { Back->Until = MoLast; } }
		if (ChoiceId != TEXT("dark")) { return Quiet(); }
		// no answer: they get back in, and the whole line drives off
		S.Length = 17.f;
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal(), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const float Leaves = 8.4f, Yaw = (float)D.Rotation().Yaw;
		for (const TSharedPtr<FMoPlayer>& P : M.Players) { if (P->Who.IsEmpty()) { P->Until = FMath::Min(P->Until, Leaves); } }
		for (int32 i = 0; i < 5; ++i)
		{
			// on the cut they have turned round; the last in the line is the first to go
			USceneComponent* V = SeqNamed.FindRef(FString::Printf(TEXT("line%d"), i)).Get();
			if (!V) { continue; }
			const FVector At = V->GetComponentLocation();
			const float Goes = Leaves + 0.2f + 0.45f * (4 - i);
			MoSlide(S, V, Leaves, Goes, At, At, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
			MoSlide(S, V, Goes, 16.f, At, At + D * 6200., FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
			for (const float Hand : { -1.f, 1.f }) { if (UStaticMeshComponent* Red = AddShape(V, Sphere, FVector(i == 0 ? -300 : -244, Hand * 72, 96), FRotator::ZeroRotator, FVector(0.05f, 0.14f, 0.12f), FLinearColor(1.f, 0.03f, 0.02f) * 6.f, true, false)) { (void)Red; } }
			TWeakObjectPtr<USceneComponent> Gone = V;
			MoCue(S, 16.f, [Gone]() { if (Gone.IsValid()) { Gone->SetVisibility(false, true); } }); // out of sight by then
		}
		MoCut(S, 0.f, W(640, -70, 104), W(600, -64, 105), W(0, 210, 115), W(0, 210, 115), 48.f, 0.15f);
		const FWRShot Away = Pick({ View(W(-440, 170, 152), W(1500, -40, 118)), View(W(-230, -270, 152), W(1500, -40, 118)), View(W(-150, -400, 152), W(1500, -40, 118)) }, 46.f);
		MoStill(CutTo(Leaves, Away, FVector::ZeroVector, Away.Look, 0.f));
		DiHold(S.After, Away.Pos - O, Away.Look - O, 46.f); // no further back: the car may stand there
		MoOpenAndClose(S, 0.4f);
		Sound(Leaves - 1.4f, TEXT("door"), 0.6f); Sound(Leaves - 0.8f, TEXT("door"), 0.5f); Sound(Leaves, TEXT("engines"), 0.6f);
	}
	else if (EventId == TEXT("r_plow"))
	{
		USceneComponent* V = SeqNamed.FindRef(TEXT("plow")).Get();
		if (!V) { bCaptureSeq = false; return nullptr; }
		const bool bTurnsOff = ChoiceId == TEXT("follow") && Text.Contains(TEXT("open ground")), bWait = ChoiceId == TEXT("wait");
		if (ChoiceId == TEXT("follow") && !bTurnsOff) { return Quiet(); } // still in its tracks
		if (ChoiceId == TEXT("pass"))
		{
			V->SetVisibility(false, true); // on the cut: it is behind them
			bCaptureSeq = false;
			return nullptr;
		}
		// it goes on without them: smaller and smaller, and then there are only the orange lamps
		S.Length = 11.f;
		const FVector At = V->GetComponentLocation();
		if (bTurnsOff) { MoDrive(S, V, 0.4f, 9.6f, { At, At + FVector(2600, 0, 0), At + FVector(4300, 500, 0), At + FVector(5600, 2300, 0) }, false, false, true); }
		else { MoSlide(S, V, 0.6f, 9.6f, At, At + FVector(bWait ? 9000 : 7000, 0, 0), FRotator::ZeroRotator, FRotator::ZeroRotator); }
		TWeakObjectPtr<USceneComponent> Gone = V;
		MoCue(S, 9.7f, [Gone]() { if (Gone.IsValid()) { Gone->SetVisibility(false, true); } });
		S.During.Drive = S.After.Drive = bWait ? -1 : 1;
		if (!bWait) { MoCue(S, 0.f, [this]() { bSeqScroll = true; }); }
		const FVector Pos = Hold.bShot ? Hold.Shot.Pos : FVector(-760, -300, 186), Look = Hold.bShot ? Hold.Shot.Look : FVector(1700, 40, 150);
		MoStill(MoCut(S, 0.f, O + Pos, O + Pos, O + Look, O + Look, 40.f));
		MoFade(S, 0.f, 0.5f, 1.f, 0.f); MoFade(S, S.Length - 0.02f, S.Length, 0.f, 0.f);
	}
	else { bCaptureSeq = false; return nullptr; }
	Finish();
	return Out;
}
