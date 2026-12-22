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
	enum EKind { Rifle, Can, Flare, Bag, Bar } Kind = Rifle;
	TWeakObjectPtr<USceneComponent> G;
	float From = -1.e6f, DropT = 1.e6f;
	FVector DropAt = FVector::ZeroVector;
	float DropYaw = 0.f;
	int32 Shown = -1;
};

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
	/** On show from, and until. Somebody of the party goes back to where the rules have them. */
	float From = -1.e6f, Until = 1.e6f;
	int32 Shown = -1;
	bool bGivenBack = false;
};

/** A pair of eyes in the dark. */
struct FMoEyes { TWeakObjectPtr<USceneComponent> G; FVector Home; float Phase = 0.f, Leave = 1.e6f, Pace = 0.f, Away = 0.f; };

struct FWRMoment
{
	TArray<TSharedPtr<FMoPlayer>> Players;
	TArray<FMoEyes> Eyes;
	FVector Middle = FVector::ZeroVector;
	float T = 0.f;
	FWRJ Moves;
	TMap<FString, FMoMove> Known;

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
	void MoOpenAndClose(FWRSequence& S, float Out = 0.6f) { MoFade(S, 0.f, 0.9f, 1.f, 0.f); MoFade(S, S.Length - Out, S.Length, 0.f, 1.f); }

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
	/** When somebody who sets off at T with this speed gets there. */
	float MoArrive(float T, const FVector2D& From, const TArray<FVector2D>& Path, float Speed)
	{
		float Len = 0.f; FVector2D At = From;
		for (const FVector2D& P : Path) { Len += (float)FVector2D::Distance(At, P); At = P; }
		return T + Len / Speed + 0.5f;
	}

	/** Everything about somebody at time T, worked out from the start. */
	const FMoKey* MoStateAt(const FMoPlayer& P, float T, const FMoMove& Run, FVector2D& Pos, float& Yaw, float& Gone, FWRMoveState& St)
	{
		Pos = P.At; Yaw = P.Yaw; Gone = P.Gone;
		float Pace = 0.f, Turn = 0.f, ActEnd = 0.f;
		bool bRun = false;
		const FMoKey* Act = nullptr;
		for (const FMoKey& K : P.Keys)
		{
			const float G = T - K.T;
			if (G < 0.f) { break; }
			if (K.Kind == FMoKey::Place) { Pos = K.Path[0]; Yaw = K.Yaw; Pace = 0.f; Act = nullptr; }
			else if (K.Kind == FMoKey::Face)
			{
				// they step round, they do not spin on their heels
				const float By = FRotator::NormalizeAxis(K.Yaw - Yaw), Over = FMath::Max(0.05f, K.Over), A = FMath::Clamp(G / Over, 0.f, 1.f);
				Yaw += By * MoEase(A);
				if (FMath::Abs(By) > 35.f && Over > 0.3f) { Gone += FMath::Abs(By) * 0.55f * MoEase(A); Turn = FMath::Sin(A * PI) * 0.7f; }
			}
			else if (K.Kind == FMoKey::Act) { Act = &K; ActEnd = (K.bHold || K.bLoop) ? 1.e6f : K.T + K.Move->Length / K.Rate; }
			else if (K.Kind == FMoKey::Stop) { ActEnd = FMath::Min(ActEnd, K.T + 0.6f); }
			else
			{
				if (Act) { ActEnd = FMath::Min(ActEnd, K.T + 0.5f); } // nobody slides along in the middle of a movement
				float Len = 0.f; FVector2D From = Pos;
				for (const FVector2D& Pt : K.Path) { Len += (float)FVector2D::Distance(From, Pt); From = Pt; }
				const float Ease = FMath::Min(0.5f, Len / K.Speed), Cruise = Len / K.Speed; // speeds up and slows down over half a second each
				float Done;
				if (G < Ease) { Pace = G / Ease; Done = 0.5f * G * Pace; }
				else if (G < Cruise) { Pace = 1.f; Done = G - 0.5f * Ease; }
				else if (G < Cruise + Ease) { Pace = (Cruise + Ease - G) / Ease; Done = Cruise - 0.5f * (Cruise + Ease - G) * Pace; }
				else { Pace = 0.f; Done = Cruise; }
				bRun = K.bRun;
				float Left = FMath::Clamp(Done * K.Speed, 0.f, Len);
				Gone += Left;
				From = Pos;
				for (const FVector2D& Pt : K.Path)
				{
					const FVector2D Way = Pt - From;
					const float L = FMath::Max(0.01f, (float)Way.Size()), Used = FMath::Min(Left, L);
					if (Used > 0.f && Len > 1.f) { Yaw += FRotator::NormalizeAxis(MoYaw(From, Pt) - Yaw) * MoEase(Used / 60.f); } // into the new direction over the first 60 cm of each leg
					Pos = From + Way * (Used / L);
					Left -= Used; From = Pt;
					if (Left <= 0.f) { break; }
				}
			}
		}
		St.WalkTime = Gone / P.ClipSpeed;
		St.WalkWeight = FMath::Max(Turn, FMath::SmoothStep(0.f, 0.8f, Pace));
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
		}
		if (bRun && Pace > 0.f && Run.IsValid())
		{
			St.Move = Run; St.bMirror = false;
			St.MoveTime = FMath::Fmod(Gone, MoRunStride) / MoRunStride * Run->Length;
			St.MoveWeight = FMath::SmoothStep(0.f, 0.6f, Pace);
			Doing = nullptr;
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
		if (Speed > 20.f) { P.ClipSpeed = Speed; }
	}
	Base->bPauseAnims = false;
	Base->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones; // posed while hidden, so the first frame on screen is right
	Base->SetAnimInstanceClass(UWRMoveAnim::StaticClass());
	if (UWRMoveAnim* A = Cast<UWRMoveAnim>(Base->GetAnimInstance())) { A->Setup(Walk, Idle); }
	// a movement may carry the body away from where the figure stands: without this it would be culled
	TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
	for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(3.f); } }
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
	}
	Moment->Players.Add(P);
	return P.Get();
}

void AWRDirector::GiveBack(FMoPlayer& P)
{
	if (P.Who.IsEmpty() || P.bGivenBack) { return; }
	P.bGivenBack = true;
	if (USkeletalMeshComponent* Base = P.Base.Get())
	{
		TArray<USceneComponent*> Parts; Base->GetChildrenComponents(true, Parts); Parts.Add(Base);
		for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetBoundsScale(1.f); } }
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
}

/** Everybody back to the party, everything the moment built is taken away by ClearSeqProps. */
void AWRDirector::EndMoment()
{
	bMomentOver = false;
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
		P.At = Pos; P.Yaw = Yaw; P.Gone = Gone; P.Phase += T;
		if (T < P.From || T >= P.Until) { P.From = P.Until = -1.e6f; } else { P.From = -1.e6f; P.Until = 1.e6f; }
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
	else { AddShape(G, Cylinder, FVector(0, 0, 22), FRotator::ZeroRotator, FVector(0.022f, 0.022f, 0.62f), Steel); }
	bCaptureSeq = bWas;
	TArray<USceneComponent*> Parts; G->GetChildrenComponents(true, Parts);
	for (USceneComponent* C : Parts) { if (UPrimitiveComponent* Prim = Cast<UPrimitiveComponent>(C)) { Prim->SetLightingChannels(true, true, false); } }
	P->Props.Add(H);
}

void AWRDirector::TickMoment(float Dt)
{
	if (!Moment.IsValid()) { return; }
	if (Seq.IsValid()) { Moment->T = SeqTime; } else { Moment->T += Dt; }
	const float T = Moment->T;
	const FMoMove Run = Moment->Find(TEXT("run"));
	bool bBack = false;
	for (const TSharedPtr<FMoPlayer>& Player : Moment->Players)
	{
		FMoPlayer& P = *Player;
		USceneComponent* Fig = P.Fig.Get();
		if (!Fig || P.bGivenBack) { continue; }
		const bool bShow = T >= P.From && T < P.Until;
		if (!P.Who.IsEmpty() && !bShow) { GiveBack(P); bBack = true; continue; }
		if (P.Shown != (bShow ? 1 : 0) || Fig->IsVisible() != bShow) { P.Shown = bShow ? 1 : 0; Fig->SetVisibility(bShow, true); }
		FVector2D Pos; float Yaw, Gone; FWRMoveState St;
		const FMoKey* Doing = MoStateAt(P, T, Run, Pos, Yaw, Gone, St);
		USkeletalMeshComponent* Base = P.Base.Get();
		if (Base)
		{
			Fig->SetWorldLocationAndRotation(FVector(Pos.X, Pos.Y, P.Z), FRotator(0, Yaw, 0));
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
			else if (H.Kind == FMoProp::Bag && Doing && Doing->Name == TEXT("pick_up")) { G->SetWorldLocationAndRotation((R + L) * 0.5f, FRotator(0, Yaw, 0)); }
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
		G->SetRelativeScale3D(FVector(1.f, 1.f, Blink < 0.13f ? 0.05f : 1.f));
	}
	if (bBack) { PlacePeople(); }
}

// ------------------------------------------------------------------ things several moments need

/** Where the party's car stands on that stage. A real one longer than a van stands further back. */
FTransform AWRDirector::CarPlace(const FString& Stage) const
{
	const FWRStageDef& D = Stages[Stage];
	FVector At = D.Origin + D.CarPos;
	if (IsRealStage(Stage) && !D.bSeated && RealCar) { At = At - FRotator(0, D.CarYaw, 0).RotateVector(FVector(FMath::Max(0.f, (float)WreckArt[TEXT("vehicles")][RealCarId][TEXT("lamp")][0].N() - 240.f), 0, 0)); }
	return FTransform(FRotator(0, D.CarYaw, 0), At);
}

/** The party's car, measured: the front, the back, the middle of the front row's hips, and whether somebody outside can look in at its windows. */
void AWRDirector::MeasureCar(bool bReal, float& Front, float& Back, FVector& Driver, bool& bTall) const
{
	Front = 225.f; Back = -222.f; Driver = FVector(15, -42, 88); bTall = false;
	if (!bReal || !RealCar) { return; }
	const FWRJ& V = WreckArt[TEXT("vehicles")][RealCarId];
	Front = (float)V[TEXT("lamp")][0].N() + 12.f; Back = (float)V[TEXT("tail")].N();
	if (RealSeats.Num()) { Driver = RealSeats[0]; }
	bTall = Driver.Z > 150.f;
}

/** A car that came nose first backs away, turns and goes. Along: the way it came. */
float AWRDirector::DriveAway(FWRSequence& S, USceneComponent* Car, float T, const FVector& From, const FVector& Along, float Turn)
{
	if (!Car) { return T; }
	const FVector Side(-Along.Y * Turn, Along.X * Turn, 0);
	const float Yaw = (float)(-Along).Rotation().Yaw;
	const FVector A = From + Along * 330 + Side * 90, B = From + Along * 620 - Side * 30;
	const FRotator R0(0, Yaw, 0), R1(0, Yaw + Turn * 62.f, 0), R2(0, Yaw + Turn * 180.f, 0);
	MoSlide(S, Car, T, T + 2.3f, From, A, R0, R1);
	MoSlide(S, Car, T + 2.5f, T + 4.9f, A, B, R1, R2);
	MoSlide(S, Car, T + 4.9f, T + 10.5f, B, B + Along * 4200, R2, R2);
	TWeakObjectPtr<USceneComponent> W = Car;
	const float Gone = FMath::Min(T + 10.4f, S.Length - 0.001f);
	MoCue(S, Gone, [W]() { if (W.IsValid()) { W->SetVisibility(false, true); } });
	return T + 10.4f;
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

// ------------------------------------------------------------------ how an event begins

TSharedPtr<FWRSequence> AWRDirector::BuildEventIntro(const FString& EventId)
{
	static const TCHAR* Known[] = { TEXT("n_headlights"), TEXT("r_checkpoint"), TEXT("r_flare"), TEXT("n_strangers"), TEXT("n_wolves"), TEXT("n_window"), TEXT("r_walker") };
	bool bKnown = false;
	for (const TCHAR* K : Known) { bKnown = bKnown || EventId == K; }
	if (!bKnown) { return nullptr; }
	FString Stage = Game->GetScreen().Stage;
	if (!Stages.Contains(Stage)) { Stage = TEXT("roadside"); }
	const bool bCar = CarRoot && Game->HasCar();
	if ((EventId == TEXT("n_window") || EventId == TEXT("r_walker")) && !bCar) { return nullptr; }

	StartMoment(EventId, Stage);
	const FWRStageDef& St = Stages[Stage];
	const FVector O = St.Origin, C = O + (St.bSeated ? St.CarPos : St.PlayerSpot), Up(0, 0, 1);
	const bool bReal = IsRealStage(Stage); // the people and cars of the event look like the scene they come into
	TSharedPtr<FWRSequence> Out = MakeShared<FWRSequence>();
	FWRSequence& S = *Out;
	S.bKeepProps = true;
	FWRMoment& M = *Moment;
	bCaptureSeq = true;
	const auto Sound = [this, &S](float T, const TCHAR* Name, float Vol) { const FName N(Name); MoCue(S, T, [this, N, Vol]() { if (Audio) { Audio->PlayOnce(N, Vol); } }, true); };
	const auto Tense = [this, &S]() { MoCue(S, 0.f, [this]() { if (Audio) { Audio->SetLoop(UWRAudio::Music, TEXT("m_tense"), 0.9f); Audio->SetLoop(UWRAudio::Extra, TEXT("heart"), 0.5f); } }); };
	/** The camera of the choice: where the last shot ends, relative to the stage. */
	const auto Stay = [&](const FVector& Pos, const FVector& Look, float FOV) { MoHoldShot(S.After, Pos - O, Look - O, FOV); };

	if (EventId == TEXT("n_headlights"))
	{
		// two sets of headlights turn off the road and creep in; doors; five figures, black against their own lights
		S.Name = TEXT("raid: headlights");
		S.Length = 21.f;
		const FVector D = FVector(0.82f, -0.57f, 0).GetSafeNormal(), Side(-D.Y, D.X, 0);
		const auto W = [&](float d, float s, float z) { return C + D * d + Side * s + Up * z; };
		const float Yaw = (float)(-D).Rotation().Yaw;
		const FVector End1 = W(800, 200, 0), End2 = W(980, -260, 0); // inside the clearing, in front of the tree line
		USceneComponent* V1 = AddSeqVehicle(bReal, TEXT("raiders_a"), End1 + D * 3200, Yaw, MoDark, 130.f);
		USceneComponent* V2 = AddSeqVehicle(bReal, TEXT("raiders_b"), End2 + D * 3600, Yaw, MoDark, 130.f);
		SeqNamed.Add(TEXT("v1"), V1); SeqNamed.Add(TEXT("v2"), V2);
		MoSlide(S, V1, 0.f, 9.f, End1 + D * 3200, End1, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		MoSlide(S, V2, 0.5f, 9.6f, End2 + D * 3600, End2, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0));
		// out of the cars while the camera is on the party; then they come, spread out, one a little ahead
		const float Door[5][2] = { { 780, 330 }, { 960, -130 }, { 800, 70 }, { 965, -395 }, { 690, 405 } };
		const float Stand[5][2] = { { 405, 30 }, { 500, -95 }, { 520, 150 }, { 575, -215 }, { 490, 285 } };
		for (int32 i = 0; i < 5; ++i)
		{
			const FVector From = W(Door[i][0], Door[i][1], 0), To = W(Stand[i][0], Stand[i][1], 0);
			FMoPlayer* F = AddPlayer(bReal, FString::Printf(TEXT("raider%d"), i + 1), *FString::Printf(TEXT("raider%d"), i + 1), TEXT("raider"), From, Yaw, MoDark, 1.02f + 0.02f * (i % 3));
			F->From = 10.3f; // on the cut
			// between the cars and round their noses, never through them
			TArray<FVector2D> Path;
			Path.Add(MoFlat(W(FMath::Min(Door[i][0], i == 1 || i == 3 ? 690.f : 520.f), Door[i][1], 0)));
			Path.Add(MoFlat(To));
			MoGo(*F, 10.7f + 0.5f * i, Path, 92.f + 5.f * (i % 3));
			MoFace(*F, MoArrive(10.7f + 0.5f * i, F->At, Path, 92.f + 5.f * (i % 3)), MoYaw(MoFlat(To), MoFlat(C)) + (i % 2 ? 9.f : -6.f));
			if (i == 1) { HoldProp(F, FMoProp::Rifle); }
			if (i == 2) { HoldProp(F, FMoProp::Bar); }
		}
		S.During.bLook = S.After.bLook = true;
		S.During.LookAt = W(1500, 0, 0); S.After.LookAt = W(480, 40, 0);
		S.During.bAlarm = S.After.bAlarm = true;
		MoCut(S, 0.f, W(-440, 170, 152), W(-400, 158, 150), W(1500, -40, 118), W(1300, -40, 120), 46.f, 0.2f);
		MoCut(S, 6.6f, W(1330, -20, 92), W(1290, -30, 96), W(0, 60, 122), W(0, 60, 122), 34.f, 0.2f);
		MoCut(S, 10.3f, W(-150, 300, 150), W(-140, 285, 150), W(820, 10, 122), W(760, 20, 122), 38.f, 0.3f);
		MoCut(S, 14.8f, W(300, -660, 146), W(290, -620, 146), W(255, 80, 118), W(255, 80, 118), 52.f, 0.2f);
		Stay(W(290, -620, 146), W(255, 80, 118), 52.f);
		MoOpenAndClose(S, 0.4f);
		Sound(0.f, TEXT("engines"), 1.f); Sound(9.2f, TEXT("door"), 0.8f); Sound(9.8f, TEXT("door"), 0.7f);
		Tense();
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
		MoCut(S, 0.f, O + FVector(1240, -110, 162), O + FVector(1200, -120, 160), O + FVector(300, -290, 108), O + FVector(300, -290, 108), 42.f, 0.2f);
		MoCut(S, 4.6f, O + FVector(350, -400, 146), O + FVector(385, -385, 146), O + FVector(745, -205, 142), O + FVector(745, -205, 142), 32.f, 0.3f);
		MoCut(S, 8.f, O + FVector(430, -735, 146), O + FVector(450, -725, 146), O + FVector(540, -200, 108), O + FVector(540, -200, 108), 62.f, 0.2f);
		Stay(O + FVector(450, -725, 146), O + FVector(540, -200, 108), 62.f);
		MoOpenAndClose(S, 0.4f);
		Tense();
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
		MoCut(S, 0.f, O + FVector(1190, -60, 158), O + FVector(1160, -70, 156), O + FVector(200, -300, 122), O + FVector(200, -300, 122), 44.f, 0.2f);
		MoCut(S, 5.f, O + FVector(560, -395, 142), O + FVector(590, -385, 142), O + FVector(935, -205, 138), O + FVector(935, -205, 138), 32.f, 0.15f);
		MoCut(S, 7.9f, O + FVector(400, -735, 146), O + FVector(420, -725, 146), O + FVector(620, -200, 112), O + FVector(620, -200, 112), 62.f, 0.15f);
		Stay(O + FVector(420, -725, 146), O + FVector(620, -200, 112), 62.f);
		MoOpenAndClose(S, 0.4f);
	}
	else if (EventId == TEXT("n_strangers"))
	{
		// a woman walks into the camp out of the dark with a small boy on her back, and stops well short
		S.Name = TEXT("strangers at the fire");
		S.Length = 13.5f;
		const FVector D = FVector(0.3f, 0.95f, 0).GetSafeNormal();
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
				if (USkeletalMeshComponent* Base = AddRealPerson(Boy, Who, 2.f)) { PoseReal(Base, Who, true, false, 2.f); }
				break;
			}
		}
		else { AddFigure(Woman->Fig.Get(), FVector(-20, 0, 66), FLinearColor(0.12f, 0.2f, 0.28f), 0.52f); }
		MoGo(*Woman, 0.4f, { MoFlat(Halt) }, 86.f);
		S.During.bLook = S.After.bLook = true;
		S.During.LookAt = S.After.LookAt = Halt;
		S.During.bAlarm = S.After.bAlarm = true;
		MoCut(S, 0.f, C - D * 430 + FVector(120, 0, 150), C - D * 390 + FVector(110, 0, 148), C + D * 1150 + Up * 112, C + D * 850 + Up * 112, 38.f, 0.15f);
		MoCut(S, 8.3f, C + FVector(1000, 530, 146), C + FVector(970, 530, 146), C + FVector(200, 470, 116), C + FVector(200, 470, 116), 56.f, 0.12f);
		Stay(C + FVector(970, 530, 146), C + FVector(200, 470, 116), 56.f);
		MoOpenAndClose(S, 0.4f);
	}
	else if (EventId == TEXT("n_wolves"))
	{
		// something moving just outside the light: eyes, low to the snow, on every side. Everybody has their back to the fire
		S.Name = TEXT("wolves at the edge of the light");
		S.Length = 12.f;
		const FVector Fire = O + FVector(260, bReal ? 20 : 0, 0);
		M.Middle = Fire;
		for (int32 i = 0; i < 9; ++i)
		{
			const float A = FMath::DegreesToRadians(-75.f + i * 41.f), R = (bReal ? 900.f : 620.f) + 85.f * ((i * 2) % 3);
			FMoEyes E;
			E.Home = Fire + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0);
			E.Phase = 1.7f * i + 0.4f;
			USceneComponent* Wolf = AddGroup(Root, E.Home);
			const float Eye = bReal ? 0.03f : 0.05f;
			for (int32 s = -1; s <= 1; s += 2) { AddShape(Wolf, Sphere, FVector(27, s * Eye * 100.f, 56), FRotator::ZeroRotator, FVector(Eye), FLinearColor(0.75f, 1.f, 0.35f) * 9.f, true, false); }
			if (!bReal) // there is no realistic wolf: there, only the eyes are seen
			{
				AddShape(Wolf, Sphere, FVector(-45, 0, 42), FRotator::ZeroRotator, FVector(1.15f, 0.34f, 0.42f), FLinearColor(0.01f, 0.01f, 0.012f));
				AddShape(Wolf, Sphere, FVector(14, 0, 52), FRotator::ZeroRotator, FVector(0.3f, 0.22f, 0.22f), FLinearColor(0.01f, 0.01f, 0.012f));
			}
			E.G = Wolf;
			// in from the dark one after another: they start far out and are there from the first frame
			E.Away = 900.f; E.Leave = -100.f; E.Pace = 1.f;
			M.Eyes.Add(E);
		}
		TWeakObjectPtr<AWRDirector> Me(this);
		S.Tick = [Me](float T)
		{
			if (!Me.IsValid() || !Me->Moment.IsValid()) { return; }
			for (int32 i = 0; i < Me->Moment->Eyes.Num(); ++i) { Me->Moment->Eyes[i].Away = 900.f * (1.f - MoEase((T - 0.3f - 0.35f * i) / 6.f)); }
		};
		MoCue(S, S.Length - 0.1f, [Me]() { if (Me.IsValid() && Me->Moment.IsValid()) { for (FMoEyes& E : Me->Moment->Eyes) { E.Away = 0.f; } } }); // also when it is skipped
		S.During.bLook = S.After.bLook = S.During.bLookOut = S.After.bLookOut = true;
		S.During.LookAt = S.After.LookAt = Fire;
		S.During.bAlarm = S.After.bAlarm = true;
		MoCut(S, 0.f, Fire + FVector(700, -560, 66), Fire + FVector(660, -590, 70), Fire + Up * 112, Fire + Up * 112, 46.f, 0.15f);
		MoCut(S, 6.4f, Fire + FVector(-600, -40, 146), Fire + FVector(-565, -45, 146), Fire + FVector(160, -20, 100), Fire + FVector(160, -20, 100), 50.f, 0.2f);
		Stay(Fire + FVector(-565, -45, 146), Fire + FVector(160, -20, 100), 50.f);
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
			FMoPlayer* P = AddPlayer(bReal, FString::Printf(TEXT("man%d"), i), Who[i], TEXT("raider"), W(Spots[i][0], Spots[i][1], 0), Spots[i][2], MoDark, 1.f + 0.015f * (i % 3));
			MoAct(M, *P, 0.f, TEXT("stand_dead"), true, 0.f);
			if (i == 0) { MoAct(M, *P, 8.6f, TEXT("breathe_wipe"), false, 1.2f); }
		}
		// the little light there is comes out of the car, past them
		AddPointLight(Root, W(Seat.X - 55, 0, Seat.Z + 52), MoWarm, bReal ? 11.f : 7.f, 1100.f, true)->SetVolumetricScatteringIntensity(1.5f);
		if (!bTall)
		{
			MoCut(S, 0.f, W(Seat.X + 52, 40, Seat.Z + 50), W(Seat.X + 49, 37, Seat.Z + 50), W(Seat.X - 45, -130, Seat.Z + 47), W(Seat.X - 45, -130, Seat.Z + 47), 66.f, 0.08f);
			MoCut(S, 4.6f, W(Front + 340, -430, 148), W(Front + 300, -410, 148), W(-10, -40, 112), W(-10, -40, 112), 42.f, 0.08f);
			MoCut(S, 9.f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 44, 28, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 42.f, 0.06f);
			MoCut(S, 13.8f, W(Back - 330, -440, 148), W(Back - 300, -420, 148), W(0, -30, 112), W(0, -30, 112), 44.f, 0.08f);
		}
		else
		{
			MoCut(S, 0.f, W(Front + 340, -430, 148), W(Front + 300, -410, 148), W(200, -40, 142), W(200, -40, 142), 48.f, 0.08f);
			MoCut(S, 6.f, W(Seat.X + 250, -260, 158), W(Seat.X + 235, -255, 158), W(Seat.X, -Glass, 152), W(Seat.X, -Glass, 152), 36.f, 0.06f);
			MoCut(S, 12.f, W(Seat.X - 420, -470, 148), W(Seat.X - 390, -450, 148), W(Seat.X, -60, 140), W(Seat.X, -60, 140), 44.f, 0.08f);
		}
		Stay(W(Front + 300, -410, 148), W(-10, -40, 112), 42.f);
		S.During.bMen = S.After.bMen = true;
		MoFade(S, 0.f, 2.f, 1.f, 0.f); MoFade(S, S.Length - 0.4f, S.Length, 0.f, 1.f);
		Tense();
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
			You->At = MoFlat(W(Front + 38, -72, 0)); You->Yaw = CarYaw + 180.f; You->Until = 10.5f;
			MoAct(M, *You, 0.f, TEXT("scrape"), false, 0.f);
			MoAct(M, *You, 5.3f, TEXT("look_up"), true, 0.f);
			MoFace(*You, 6.6f, CarYaw + 90.f, 1.3f);
		}
		FMoPlayer* Man = AddPlayer(bReal, TEXT("walker"), TEXT("walker"), TEXT("stranger_male"), W(620, 1180, 0), CarYaw - 100.f, FLinearColor(0.03f, 0.03f, 0.035f), 1.05f);
		const FVector2D Rear = MoFlat(W(Seat.X - 95, Glass, 0)), Near = MoFlat(W(Seat.X, Glass, 0)), Driver = MoFlat(W(Seat.X + 8, -Glass, 0));
		const TArray<FVector2D> In = { MoFlat(W(330, 560, 0)), Rear };
		const float Walk = 112.f, T1 = MoArrive(0.3f, Man->At, In, Walk);
		MoGo(*Man, 0.3f, In, Walk);
		MoFace(*Man, T1, CarYaw - 90.f, 0.7f);
		MoAct(M, *Man, T1 + 0.6f, TEXT("look_in"), true, 0.3f);
		const float T2 = T1 + 3.2f;
		MoStop(*Man, T2);
		MoGo(*Man, T2 + 0.5f, { Near }, 62.f);
		const float T3 = MoArrive(T2 + 0.5f, Rear, { Near }, 62.f);
		MoFace(*Man, T3, CarYaw - 90.f, 0.6f);
		MoAct(M, *Man, T3 + 0.5f, TEXT("look_in"), true, 0.3f);
		const float T4 = T3 + 2.9f;
		MoStop(*Man, T4);
		const TArray<FVector2D> Round = { MoFlat(W(Front + 105, 120, 0)), MoFlat(W(Front + 105, -125, 0)), Driver };
		MoGo(*Man, T4 + 0.5f, Round, Walk);
		const float T5 = MoArrive(T4 + 0.5f, Near, Round, Walk);
		MoFace(*Man, T5, CarYaw + 90.f, 0.7f);
		MoAct(M, *Man, T5 + 0.6f, TEXT("look_in"), true, 0.3f);
		S.Length = T5 + 5.f;

		MoCut(S, 0.f, W(Front + 150, -380, 142), W(Front + 135, -365, 142), W(Front + 60, 80, 114), W(Front + 60, 80, 114), 46.f, 0.12f); // the work at the lamp; behind it, between the trees, somebody is walking
		MoCut(S, 4.7f, W(540, 1020, 158), W(300, 740, 158), W(Front + 20, -60, 122), W(Front + 20, -60, 122), 40.f, 0.12f); // over his shoulder
		MoCut(S, 8.f, W(Front + 100, 210, 150), W(Front + 90, 205, 150), W(206, 440, 138), W(-20, 190, 138), 46.f, 0.12f); // he does not slow down
		if (!bTall) { MoCut(S, T1 - 0.4f, W(Seat.X + 50, -58, Seat.Z + 50), W(Seat.X + 48, -56, Seat.Z + 50), W(Seat.X - 70, 130, Seat.Z + 44), W(Seat.X - 25, 130, Seat.Z + 46), 62.f, 0.05f); }
		else { MoCut(S, T1 - 0.4f, W(Seat.X - 420, 430, 146), W(Seat.X - 390, 420, 146), W(Seat.X - 40, 120, 140), W(Seat.X, 120, 140), 44.f, 0.1f); }
		MoCut(S, T4 + 0.2f, W(Front + 430, -250, 138), W(Front + 400, -240, 138), W(Front - 60, 20, 116), W(Front - 60, -30, 116), 46.f, 0.1f); // through his own shadow, across the headlights
		if (!bTall) { MoCut(S, T5 + 0.4f, W(Seat.X + 52, 38, Seat.Z + 51), W(Seat.X + 49, 34, Seat.Z + 51), W(Seat.X + 2, -125, Seat.Z + 48), W(Seat.X + 2, -125, Seat.Z + 48), 52.f, 0.05f); }
		Stay(W(Front + 210, -330, 146), W(Seat.X + 20, -60, 116), 44.f);
		AddPointLight(Root, W(Seat.X - 30, 0, Seat.Z + 52), MoWarm, bReal ? 7.f : 5.f, 900.f, true);
		MoOpenAndClose(S, 0.4f);
		Tense();
	}
	bCaptureSeq = false;
	for (const TSharedPtr<FMoPlayer>& P : M.Players) { P->Keys.StableSort([](const FMoKey& X, const FMoKey& Y) { return X.T < Y.T; }); }
	return Out;
}

// ------------------------------------------------------------------ what you chose, acted out

TSharedPtr<FWRSequence> AWRDirector::BuildEventOutcome(const FString& EventId, const FString& ChoiceId)
{
	const FWRScreen& Now = Game->GetScreen();
	const FString Text = FString::Join(Now.Paras, TEXT(" "));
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
		S.During.bCar = true; S.During.CarAt = A - O;
		S.After.Stage = TEXT("car_interior"); S.After.Drive = 1; // off the ice and on the road again
		if (bDrops)
		{
			MoSlide(S, CarRoot, 0.6f, 7.6f, A, Mid, FRotator::ZeroRotator, FRotator::ZeroRotator);
			MoSlide(S, CarRoot, 7.8f, 8.3f, Mid, Mid + FVector(20, 0, -38), FRotator::ZeroRotator, FRotator(12, 0, 3));
			MoSlide(S, CarRoot, 8.8f, 10.8f, Mid + FVector(20, 0, -38), Mid2, FRotator(12, 0, 3), FRotator::ZeroRotator);
			MoSlide(S, CarRoot, 10.8f, 13.8f, Mid2, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			Sound(7.7f, TEXT("crash"), 0.8f); Sound(8.7f, TEXT("mo_spin"), 0.8f);
		}
		else
		{
			MoSlide(S, CarRoot, 0.6f, 13.6f, A, B, FRotator::ZeroRotator, FRotator::ZeroRotator);
			Sound(4.5f, TEXT("crash"), 0.3f); Sound(9.f, TEXT("crash"), 0.3f);
		}
		MoCut(S, 0.f, A + FVector(1900, 620, 142), A + FVector(1960, 600, 142), A + FVector(100, 0, 90), A + FVector(bDrops ? 1250 : 900, 0, 90), 44.f, 0.1f);
		MoCut(S, 4.f, FVector(430, -120, 146), FVector(400, -110, 146), FVector(0, 0, 124), FVector(0, 0, 124), 38.f, 0.25f, true); // their faces, through the windscreen
		MoCut(S, 6.9f, Mid + FVector(-640, 420, 96), Mid + FVector(-620, 410, 96), Mid + FVector(-150, 0, 60), Mid2 + FVector(0, 0, 60), 46.f, bDrops ? 0.7f : 0.2f);
		if (!bDrops) { MoCut(S, 10.4f, B + FVector(500, 260, 140), B + FVector(480, 250, 140), B + FVector(-600, 0, 90), B + FVector(0, 0, 90), 40.f, 0.15f); }
		MoOpenAndClose(S, 0.4f);
		bCaptureSeq = false;
		return Out;
	}

	// ---------- the rest goes on where its intro stopped

	if (!Moment.IsValid() || PropsEvent != EventId) { return nullptr; }
	SettleMoment();
	const FString Stage = MomentStage;
	const FWRStageDef& St = Stages[Stage];
	const FVector O = St.Origin, C = O + (St.bSeated ? St.CarPos : St.PlayerSpot);
	const bool bReal = IsRealStage(Stage);
	FWRMoment& M = *Moment;
	S.During = Hold; S.After = Hold; // the party goes on as it was, unless a moment says otherwise
	S.During.Stage = S.After.Stage = Stage;
	const auto Stay = [&](const FVector& Pos, const FVector& Look, float FOV) { MoHoldShot(S.After, Pos - O, Look - O, FOV); };
	const auto Finish = [&]()
	{
		bCaptureSeq = false;
		for (const TSharedPtr<FMoPlayer>& P : M.Players) { P->Keys.StableSort([](const FMoKey& X, const FMoKey& Y) { return X.T < Y.T; }); }
	};
	/** Not worth a sequence: the picture behind the text changes on the cut. */
	const auto Quiet = [&]() { Finish(); NextHold = S.After; return TSharedPtr<FWRSequence>(); };
	const auto Driving = [&]() { S.After = FWRHold(); S.After.Stage = TEXT("car_interior"); S.After.Drive = 1; };
	bCaptureSeq = true;

	if (EventId == TEXT("n_headlights"))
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
			DriveAway(S, V1, T, End1, D, 1.f); DriveAway(S, V2, T + 1.f, End2, D, -1.f);
			Sound(T - 1.f, TEXT("door"), 0.8f); Sound(T - 0.5f, TEXT("door"), 0.7f); Sound(T, TEXT("engines"), 0.7f);
		};
		/** Back to the cars, round their noses, and in while the camera is elsewhere. */
		const auto Back = [&](int32 i, float T, float Speed, bool bRun)
		{
			const float Door[5][2] = { { 780, 330 }, { 960, -130 }, { 800, 70 }, { 965, -395 }, { 690, 405 } };
			MoGo(*R[i], T, { MoFlat(W(FMath::Min(Door[i][0], i == 1 || i == 3 ? 690.f : 520.f), Door[i][1], 0)), MoFlat(W(Door[i][0], Door[i][1], 0)) }, Speed, bRun);
		};
		const TArray<FString> Party = PartyOnFeet();
		const FString Fell = bDies ? WhoFell() : FString();
		const FTransform Car = CarPlace(Stage);
		S.After.bLook = true; S.After.LookAt = W(1500, 0, 0);

		if (ChoiceId == TEXT("slip"))
		{
			// it did not come to that: lights off, engine barely turning, gone before they reach the fire
			S.Length = 14.f;
			for (int32 i = 0; i < 5; ++i)
			{
				// they come on foot into an empty camp
				R[i]->Keys.Reset();
				R[i]->From = 8.9f;
				MoPlace(*R[i], 0.f, MoFlat(W(500 + 30 * (i % 3), -240 + 130 * i, 0)), Yaw);
				MoGo(*R[i], 8.6f + 0.2f * i, { MoFlat(W(270 + 30 * (i % 2), -200 + 105 * i, 0)) }, 95.f);
				if (i % 2 == 0) { AddSpotLight(R[i]->Fig.Get(), FVector(30, 18, 112), FRotator(-14, i * 6.f - 12.f, 0), FLinearColor(1.f, 0.95f, 0.85f), 55.f, 2400.f, 15.f, i == 0)->SetVolumetricScatteringIntensity(3.f); }
			}
			if (V1) { MoSlide(S, V1, 2.f, 9.5f, End1 + D * 3600, End1, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0)); }
			if (V2) { MoSlide(S, V2, 2.5f, 10.f, End2 + D * 4000, End2, FRotator(0, Yaw, 0), FRotator(0, Yaw, 0)); }
			S.During.bEmpty = !bCar; S.During.bSeated = bCar;
			if (bCar)
			{
				const FVector From = Car.GetLocation(), To = From + (bReal ? FVector(-2500, 1290, 0) : -D * 3000 - Side * 500);
				const float Way = (float)(To - From).Rotation().Yaw;
				S.During.bCar = true; S.During.CarAt = From - O; S.During.CarYaw = Way;
				MoSlide(S, CarRoot, 0.8f, 8.6f, From, To, FRotator(0, Way, 0), FRotator(0, Way, 0));
				MoCue(S, 8.9f, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } });
				S.After = FWRHold(); S.After.Stage = TEXT("car_interior"); S.After.Drive = -1; // stopped somewhere else, in the dark
			}
			else { S.After = FWRHold(); S.After.Stage = Stage; S.After.bEmpty = true; Stay(W(-330, 330, 146), W(300, 60, 90), 50.f); for (int32 i = 0; i < 5; ++i) { R[i]->Until = 13.9f; } for (USceneComponent* V : { V1, V2 }) { TWeakObjectPtr<USceneComponent> X = V; MoCue(S, 13.9f, [X]() { if (X.IsValid()) { X->SetVisibility(false, true); } }); } }
			const FVector Cp = Car.GetLocation();
			if (bCar) { MoCut(S, 0.f, Cp + FVector(470, -330, 140), Cp + FVector(440, -330, 140), Cp + FVector(0, 0, 95), Cp + FVector(-520, 260, 90), 50.f, 0.15f); }
			else { MoCut(S, 0.f, W(-430, 300, 146), W(-400, 290, 146), W(700, 0, 110), W(700, 0, 110), 50.f, 0.15f); }
			MoCut(S, 8.9f, W(-330, 330, 146), W(-300, 320, 146), W(300, 20, 110), W(300, 20, 110), 50.f, 0.2f); // the warm patch, and who has come for it
			Sound(3.f, TEXT("engines"), 0.6f); Sound(8.8f, TEXT("door"), 0.6f);
		}
		else if (ChoiceId == TEXT("pay"))
		{
			// hands up; they go through the camp without hurry
			S.Length = 21.f;
			for (int32 i = 0; i < Party.Num(); ++i)
			{
				if (FMoPlayer* P = BorrowPlayer(Party[i]))
				{
					MoFace(*P, 0.f, MoYaw(P->At, MoFlat(W(480, 40, 0))), 0.1f);
					MoAct(M, *P, 0.2f + 0.25f * i, TEXT("hands_up"), true);
					MoStop(*P, 14.5f + 0.4f * i);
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
				MoPlace(P, 5.2f, To, St.CarYaw); // on a cut
				MoAct(M, P, 5.5f + 0.7f * k, TEXT("pick_up"), true, 0.4f);
				HoldProp(&P, FMoProp::Bag, 5.5f + 0.7f * k + 1.35f);
				MoGo(P, 8.6f + 0.6f * k, { MoFlat(Car.TransformPosition(FVector(Tail - 260, k ? -180 : 160, 0))) }, 100.f);
			}
			FMoPlayer& One = *R[0];
			const FVector2D Me = MoFlat(C), By = Me + (One.At - Me) * (58.0 / FMath::Max(60.0, (One.At - Me).Size()));
			MoGo(One, 0.8f, { MoFlat(W(270, -75, 0)), By }, 92.f);
			MoAct(M, One, 9.4f, TEXT("pat_cheek"));
			MoGo(One, 12.8f, { MoFlat(W(420, -160, 0)) }, 95.f);
			for (int32 i = 0; i < 5; ++i) { R[i]->Until = 14.f; }
			MoCut(S, 0.f, W(300, -660, 146), W(280, -600, 146), W(200, 80, 118), W(180, 80, 118), 50.f, 0.15f);
			MoCut(S, 5.2f, Car.TransformPosition(FVector(Tail - 420, 330, 142)), Car.TransformPosition(FVector(Tail - 400, 310, 142)), Car.TransformPosition(FVector(Tail - 50, 0, 90)), Car.TransformPosition(FVector(Tail - 70, 0, 100)), 42.f, 0.15f);
			const FVector Pat = FVector((Me.X + By.X) * 0.5, (Me.Y + By.Y) * 0.5, 0);
			MoCut(S, 9.f, Pat - Side * 215 + D * 40 + Up * 152, Pat - Side * 200 + D * 36 + Up * 152, Pat + Up * 147, Pat + Up * 147, 36.f, 0.12f);
			MoCut(S, 14.f, W(-430, 45, 150), W(-410, 40, 150), W(1100, 0, 112), W(1300, 0, 112), 46.f, 0.15f);
			Leave(14.2f);
			Stay(W(-410, 40, 150), W(420, 60, 112), 48.f);
		}
		else if (ChoiceId == TEXT("shoot"))
		{
			// one shot into the air; either they think better of it, or they answer
			S.Length = bDies ? 19.f : 18.f;
			if (FMoPlayer* You = BorrowPlayer(TEXT("player")))
			{
				MoFace(*You, 0.f, MoYaw(You->At, MoFlat(W(480, 40, 0))), 0.1f);
				HoldProp(You, FMoProp::Rifle);
				MoAct(M, *You, 0.f, TEXT("rifle_sky"), true, 0.f);
			}
			const float Bang = 1.52f;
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
					MoAct(M, *P, 4.45f, TEXT("fall"), true, 0.05f);
				}
				MoCut(S, 2.7f, W(-150, -150, 156), W(-140, -150, 156), W(560, 40, 128), W(560, 40, 128), 40.f, 0.5f);
				MoAct(M, *R[1], 2.5f, TEXT("rifle_aim"), false, 0.3f);
				const FVector Muzzle = W(410, -95, 148);
				for (int32 k = 0; k < 3; ++k)
				{
					const float T = 3.7f + 0.72f * k;
					MoCue(S, T, [this, Muzzle]() { Flash(Muzzle, FLinearColor(1.f, 0.85f, 0.6f), 420.f); });
					Sound(T, TEXT("shot"), 0.8f);
				}
				const FVector Lie(By.X, By.Y, 0), Wheel = Car.TransformPosition(FVector(430, -420, 0));
				MoCut(S, 4.2f, Wheel + Up * 138, Wheel + Up * 134, Lie + Up * 95, Lie + Up * 60, 40.f, 0.5f);
				for (int32 i = 0; i < 5; ++i) { R[i]->Until = 7.6f; }
				MoCut(S, 7.6f, W(-430, 45, 150), W(-420, 42, 150), W(1100, 0, 112), W(1300, 0, 112), 46.f, 0.2f);
				Leave(7.8f);
				MoCut(S, 13.4f, Wheel + Up * 60, Lie + (Wheel - Lie) * 0.8f + Up * 58, Lie + Up * 24, Lie + Up * 24, 36.f, 0.06f);
				Stay(Wheel + Up * 100, Lie + Up * 40, 44.f);
			}
			else
			{
				for (int32 i = 0; i < 5; ++i) { Back(i, 5.f + 0.3f * i, 118.f, false); R[i]->Until = 10.4f; }
				MoCut(S, 3.5f, W(-190, -160, 158), W(-180, -150, 158), W(560, 50, 126), W(700, 50, 126), 42.f, 0.25f);
				MoCut(S, 10.4f, W(-430, 45, 150), W(-410, 40, 150), W(1100, 0, 112), W(1300, 0, 112), 46.f, 0.15f);
				Leave(10.6f);
				Stay(W(-410, 40, 150), W(420, 60, 112), 48.f);
			}
		}
		else
		{
			// the fight: silhouettes against the headlights, a jack handle, and then it is over
			const bool bLost = Now.Type == EWRScreenType::Ending;
			S.Length = bLost ? 9.f : 21.f;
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
				const bool bDown = Us[i] == Hurt || bLost;
				// blow by blow: ours lands, theirs lands
				MoAct(M, *P, 1.7f + 0.3f * i, TEXT("swing"), false, 0.2f, 1.15f); MoAct(M, F, 2.4f + 0.3f * i, TEXT("reel"), false, 0.12f, 1.f, i % 2 == 1);
				MoAct(M, F, 4.2f + 0.25f * i, TEXT("swing"), false, 0.2f, 1.15f, i % 2 == 1); MoAct(M, *P, 4.9f + 0.25f * i, bDown ? TEXT("fall") : TEXT("reel"), bDown, 0.1f);
				if (!bDown) { MoAct(M, *P, 6.4f + 0.2f * i, TEXT("swing"), false, 0.25f, 1.1f); }
				if (bDown && !bDies) { MoAct(M, *P, 13.5f, TEXT("get_up"), true, 0.f); MoStop(*P, 20.f); }
				Sound(2.35f + 0.3f * i, TEXT("mo_pat"), 0.9f); Sound(4.85f + 0.25f * i, TEXT("mo_pat"), 1.f);
			}
			// the camera stays low and to the side, with the headlights behind them
			MoCut(S, 0.f, W(-190, -120, 138), W(-120, -100, 138), W(560, 30, 116), W(560, 30, 116), 50.f, 0.9f);
			MoCut(S, 3.7f, W(330, -640, 130), W(330, -560, 130), W(340, 0, 104), W(340, 0, 104), 48.f, 1.f);
			if (bLost)
			{
				// from the snow: boots, and a sole
				const FVector Eye = W(326, -52, 15), Sole = W(385, -34, 26);
				MoCut(S, 5.9f, Eye, Eye, Sole, Sole + Up * 8, 58.f, 0.3f);
				MoPlace(*R[0], 5.9f, MoFlat(W(560, 20, 0)), Yaw);
				MoGo(*R[0], 5.9f, { MoFlat(W(392, -36, 0)) }, 95.f);
				MoFade(S, 8.1f, 8.15f, 0.f, 1.f);
				Sound(8.1f, TEXT("crash"), 0.5f);
				S.After.bEmpty = false; Stay(W(-410, 40, 150), W(420, 60, 112), 48.f);
			}
			else
			{
				MoCut(S, 7.f, W(-240, 260, 144), W(-230, 250, 144), W(620, 0, 116), W(700, 0, 116), 44.f, 0.6f);
				const float Off[5] = { 0.9f, 0.35f, 0.f, 1.05f, 1.4f }; // so that nobody runs into anybody
				for (int32 i = 0; i < 5; ++i) { Back(i, 7.f + Off[i], 230.f, true); R[i]->Until = 10.8f; }
				const FVector2D Low = MoFlat(W(Pair[1][0] - 42, Pair[1][1], 0));
				const FVector Lie(Low.X, Low.Y, 0);
				MoCut(S, 10.8f, Lie - D * 380 - Side * 200 + Up * 84, Lie - D * 370 - Side * 190 + Up * (bDies ? 84 : 128), Lie + D * 260 + Up * 72, Lie + D * 160 + Up * (bDies ? 74 : 104), 50.f, 0.15f); // whoever is down, and past them the lights swinging away
				Leave(11.f);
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
			if (ChoiceId == TEXT("pay"))
			{
				MoPlace(*Soldier, 0.f, MoFlat(O + FVector(790, -40, 0)), 200.f);
				for (int32 h = 0; h < 2; ++h) { Half[h]->SetWorldLocationAndRotation(O + FVector(900, -690, h ? 520 : 160), FRotator(0, 0, 90)); }
			}
			return Quiet();
		}
		// straight through: the barrier goes over the roof in two pieces
		S.Length = 9.5f;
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
		if (bFires)
		{
			MoCue(S, 3.4f, [this, O]() { Flash(O + FVector(830, -20, 146), FLinearColor(1.f, 0.85f, 0.6f), 450.f); });
			Sound(3.4f, TEXT("shot"), 0.9f); Sound(3.5f, TEXT("crash"), 0.35f);
		}
		else { MoGo(*Soldier, 3.9f, { MoFlat(O + FVector(790, -235, 0)) }, 80.f); MoFace(*Soldier, 6.6f, 0.f, 0.5f); MoAct(M, *Soldier, 5.4f, TEXT("rifle_hang"), true, 0.5f); }
		MoCut(S, 0.f, O + FVector(1290, -625, 126), O + FVector(1260, -610, 126), O + FVector(620, -290, 104), O + FVector(860, -290, 104), 50.f, 0.7f);
		MoCut(S, 3.05f, O + FVector(bReal ? 1500 : 1180, -300, 144), O + FVector(bReal ? 1700 : 1260, -300, 146), O + FVector(760, -150, 120), O + FVector(780, -200, 120), bReal ? 34.f : 44.f, 0.4f); // the way the mirror sees it
		if (!bReal) { MoCue(S, 3.05f, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } }); }
		MoOpenAndClose(S, 0.4f);
		Driving();
	}
	else if (EventId == TEXT("r_flare"))
	{
		FMoPlayer* Man = M.Player(TEXT("man"));
		if (!Man) { bCaptureSeq = false; return nullptr; }
		if (ChoiceId == TEXT("pass")) { Driving(); return Quiet(); }
		// you have stopped and got out: he stands with you, the flare still in his hand
		S.After.bSeated = false;
		Man->Keys.Reset();
		const FVector2D At = MoFlat(O + (bReal ? FVector(395, -215, 0) : FVector(330, -190, 0)));
		MoPlace(*Man, 0.f, At, MoYaw(At, MoFlat(O + St.PlayerSpot)));
		S.After.bLook = true; S.After.LookAt = FVector(At.X, At.Y, 0);
		Stay(O + FVector(640, 270, 146), O + FVector(250, -60, 116), 56.f);
		return Quiet();
	}
	else if (EventId == TEXT("n_strangers"))
	{
		FMoPlayer* Woman = M.Player(TEXT("woman"));
		if (!Woman) { bCaptureSeq = false; return nullptr; }
		const FVector D = FVector(0.3f, 0.95f, 0).GetSafeNormal();
		if (ChoiceId == TEXT("trade")) { return Quiet(); }
		if (ChoiceId == TEXT("away"))
		{
			// she does not argue; she shifts the boy higher on her back and walks out the way she came
			S.Length = 12.f;
			MoFace(*Woman, 1.6f, (float)D.Rotation().Yaw, 1.4f);
			MoGo(*Woman, 3.f, { MoFlat(C + D * 1900) }, 92.f);
			Woman->Until = S.Length - 0.001f;
			MoCut(S, 0.f, C + FVector(860, 420, 146), C + FVector(850, 430, 146), C + FVector(230, 520, 116), C + FVector(260, 640, 116), 50.f, 0.12f);
			MoCut(S, 4.6f, C - D * 430 + FVector(120, 0, 150), C - D * 420 + FVector(120, 0, 150), C + D * 1000 + Up * 112, C + D * 1300 + Up * 112, 36.f, 0.12f);
			Stay(C - D * 420 + FVector(120, 0, 150), C + D * 700 + Up * 108, 46.f);
		}
		else
		{
			// they make room. In the morning there is nobody
			S.Length = 9.5f;
			const FVector2D Warm = MoFlat(O + (bReal ? FVector(395, 330, 0) : FVector(400, 330, 0)));
			MoGo(*Woman, 0.6f, { Warm }, 80.f);
			MoFace(*Woman, 5.4f, MoYaw(Warm, MoFlat(O + FVector(260, 20, 0))), 0.8f);
			Woman->Until = S.Length - 0.001f;
			S.After.bLook = false; S.After.bAlarm = false;
			MoCut(S, 0.f, C + FVector(860, 420, 146), C + FVector(830, 380, 146), C + FVector(190, 420, 112), C + FVector(190, 330, 112), 52.f, 0.1f);
			Stay(C - D * 420 + FVector(120, 0, 150), C + D * 600 + Up * 104, 48.f);
		}
		MoOpenAndClose(S, 0.7f);
	}
	else if (EventId == TEXT("n_wolves"))
	{
		if (ChoiceId == TEXT("car"))
		{
			// the doors shut; they come as far as the bags
			for (FMoEyes& E : M.Eyes) { E.Home = M.Middle + (E.Home - M.Middle) * 0.42f; }
			const FTransform Car = CarPlace(Stage);
			S.After.bSeated = bCar; S.After.bLook = false; S.After.bAlarm = false;
			if (bCar) { S.After.bCar = true; S.After.CarAt = Car.GetLocation() - O; S.After.CarYaw = St.CarYaw; }
			Stay(Car.TransformPosition(FVector(-420, 330, 146)), M.Middle + Up * 70, 52.f);
			return Quiet();
		}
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
				MoCut(S, 0.f, At - Ahead * 320 + FVector(-Ahead.Y, Ahead.X, 0) * 105 + Up * 158, At - Ahead * 300 + FVector(-Ahead.Y, Ahead.X, 0) * 102 + Up * 158, At + Ahead * 800 + Up * 88, At + Ahead * 800 + Up * 88, 46.f, 0.3f);
			}
			// all at once: turned, and gone between the trees
			for (int32 i = 0; i < M.Eyes.Num(); ++i) { M.Eyes[i].Leave = 2.25f + 0.04f * i; M.Eyes[i].Away = 1900.f; M.Eyes[i].Pace = 2.6f; }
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
			for (int32 i = 0; i < M.Eyes.Num(); ++i) { M.Eyes[i].Leave = 4.6f + 0.3f * i; M.Eyes[i].Away = 480.f; M.Eyes[i].Pace = 4.5f; }
			MoCut(S, 0.f, Fire + FVector(450, -370, 132), Fire + FVector(420, -350, 132), Fire + FVector(-40, 0, 104), Fire + FVector(-40, 0, 104), 48.f, 0.15f);
			MoCut(S, 6.4f, Fire + FVector(-600, -40, 146), Fire + FVector(-565, -45, 146), Fire + FVector(160, -20, 100), Fire + FVector(160, -20, 100), 50.f, 0.15f);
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
				const float Go = T + (bTogether ? 0.f : 1.05f * k);
				TArray<FVector2D> Path;
				if (Order[k] == 3 || Order[k] == 4) { Path.Add(MoFlat(W(Back - 120, 190, 0))); Path.Add(MoFlat(W(Back - 130, -150, 0))); }
				if (Order[k] == 5) { Path.Add(MoFlat(W(Front + 60, -230, 0))); }
				if (bTogether) { Path.Add(X.At + FVector2D(-0.42, -0.9) * (Path.Num() ? 1900.0 : 1750.0) + FVector2D(0, -200)); }
				else { Path.Add(MoFlat(W(Back - 260, -330, 0))); Path.Add(MoFlat(W(Back - 1050, -1350, 0))); Path.Add(MoFlat(W(Back - 1500, -2100, 0))); }
				MoStop(X, Go - 0.4f);
				MoGo(X, Go, Path, bTogether ? 104.f : 98.f);
				X.Until = S.Length - 0.001f;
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
				MoPlace(X, 4.4f, k ? B : A, 0.f);
				MoAct(M, X, 4.7f + 1.1f * k, TEXT("pick_up"), true, 0.5f, 0.75f);
				HoldProp(&X, FMoProp::Bag, 4.7f + 1.1f * k + 1.8f);
				MoGo(X, 9.f + 0.8f * k, { MoFlat(W(Back - 420, k ? -150 : -260, 0)), MoFlat(W(Back - 1500, -1500, 0)) }, 86.f);
			}
			for (int32 i = 0; i < 7; ++i) { P[i]->Until = S.Length - 0.001f; }
			MoCut(S, 4.4f, W(Back - 330, -400, 142), W(Back - 310, -380, 142), W(Back + 20, 0, 98), W(Back + 20, 0, 98), 44.f, 0.06f);
			MoCut(S, 11.f, W(Back - 60, -640, 146), W(Back - 80, -620, 146), W(Back - 120, -60, 112), W(Back - 220, -160, 112), 52.f, 0.06f);
			Sound(2.4f, TEXT("door"), 0.25f); Sound(8.7f, TEXT("door"), 0.18f);
		}
		else if (ChoiceId == TEXT("still"))
		{
			// until four. Then they walk away in single file, as if a shift had ended
			S.Length = 21.f;
			if (!bTall) { MoCut(S, 0.f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 45, 31, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 40.f, 0.04f); }
			else { MoCut(S, 0.f, Wide0, Wide1, W(0, -40, 120), W(0, -40, 120), 44.f, 0.06f); }
			MoFade(S, 2.8f, 3.4f, 0.f, 1.f); MoFade(S, 3.7f, 4.6f, 1.f, 0.f);
			File(5.f, false);
			MoCut(S, 3.5f, W(Front + 230, -360, 148), W(Front + 200, -350, 148), W(Back - 40, -190, 112), W(Back - 300, -460, 112), 52.f, 0.06f);
			MoCut(S, 12.4f, W(Back - 40, 330, 150), W(Back - 30, 310, 150), W(Back - 420, -620, 112), W(Back - 760, -1100, 112), 44.f, 0.06f);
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
					P[i]->Until = S.Length - 0.001f;
				}
				MoCut(S, 4.4f, W(-120, -620, 150), W(-120, -600, 150), W(0, 0, 105), W(0, 0, 105), 48.f, 0.1f);
			}
			else
			{
				// not one of them flinches
				if (!bTall) { MoCut(S, 1.9f, W(Seat.X + 46, 34, Seat.Z + 52), W(Seat.X + 45, 31, Seat.Z + 52), W(Seat.X + 24, -130, Seat.Z + 54), W(Seat.X + 24, -130, Seat.Z + 54), 38.f, 0.04f); }
				MoCut(S, 4.6f, W(Front + 230, -360, 148), W(Front + 200, -350, 148), W(Back + 60, -120, 112), W(Back - 200, -420, 112), 54.f, 0.06f);
				File(6.f, true);
			}
		}
		else if (ChoiceId == TEXT("crack"))
		{
			// a mouth at the gap, eyes on the back seat. You look round. You look back
			S.Length = 14.f;
			P[0]->Keys.Reset();
			MoAct(M, *P[0], 0.f, TEXT("whisper"), true, 0.f);
			for (int32 i = 0; i < 7; ++i) { P[i]->Until = 6.3f; }
			const FVector In0 = W(Seat.X + 48, 34, Seat.Z + 52), In1 = W(Seat.X + 46, 24, Seat.Z + 52), At = W(Seat.X + 24, -128, Seat.Z + 52);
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
			S.Length = bOne ? 7.2f : 15.f;
			S.During.Drive = 1;
			S.During.bCar = true; S.During.CarAt = Car.GetLocation() - O; S.During.CarYaw = St.CarYaw;
			const float Off[7][2] = { { 0, -95 }, { 0, -90 }, { 0, -95 }, { 0, 95 }, { 0, 90 }, { 130, 190 }, { -60, 60 } };
			for (int32 i = 0; i < 7; ++i)
			{
				if (i == 5 && bOne) { P[i]->Keys.Reset(); MoPlace(*P[i], 0.f, MoFlat(W(Front + 330, 6, 0)), 180.f); MoAct(M, *P[i], 0.f, TEXT("stand_dead"), true, 0.f); P[i]->Until = 5.7f; continue; }
				const FVector2D To = P[i]->At + FVector2D(Off[i][0], Off[i][1]);
				const float Back2 = P[i]->Yaw;
				MoStop(*P[i], 0.8f); MoGo(*P[i], 1.1f + 0.12f * i, { To }, 80.f);
				const float T = MoArrive(1.1f + 0.12f * i, P[i]->At, { To }, 80.f);
				MoFace(*P[i], T, i == 5 ? -90.f : Back2, 1.f);
				MoAct(M, *P[i], T + 0.7f, TEXT("bow"), true, 0.5f);
				P[i]->Until = S.Length - 0.001f;
			}
			const FVector From = Car.GetLocation();
			if (bOne)
			{
				// it is over before the car gets there: black, and what you feel through the wheel
				MoSlide(S, CarRoot, 2.6f, 5.9f, From, From + FVector(620, 0, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
				MoCut(S, 0.f, W(Front + 420, -430, 146), W(Front + 400, -410, 146), W(60, -20, 110), W(120, -10, 110), 52.f, 0.08f);
				MoCut(S, 3.f, FVector(Seat.X - 40, 0, Seat.Z + 58), FVector(Seat.X - 40, 0, Seat.Z + 58), FVector(Seat.X + 400, 6, Seat.Z + 40), FVector(Seat.X + 400, 6, Seat.Z + 40), 50.f, 0.3f, true);
				MoFade(S, 4.72f, 4.75f, 0.f, 1.f);
				Sound(4.75f, TEXT("crash"), 0.6f);
			}
			else
			{
				MoSlide(S, CarRoot, 4.4f, 12.f, From, From + FVector(3400, 0, 0), FRotator::ZeroRotator, FRotator::ZeroRotator);
				MoCut(S, 0.f, W(Front + 330, -400, 146), W(Front + 310, -390, 146), W(-10, -20, 110), W(-10, -20, 110), 54.f, 0.08f);
				MoCut(S, 6.8f, W(Front + 620, -170, 142), W(Front + 640, -170, 142), W(0, 0, 112), W(0, 0, 112), 42.f, 0.06f); // left behind in the road, heads bowed
			}
		}
		if (!Text.Contains(TEXT("all except one"))) { MoFade(S, S.Length - 0.6f, S.Length, 0.f, 1.f); }
		MoFade(S, 0.f, 0.7f, 1.f, 0.f);
		S.Fades.StableSort([](const FWRSeqFade& X, const FWRSeqFade& Y) { return X.T0 < Y.T0; });
		// nobody is out there any more: the set goes back to its own cameras
		S.After = FWRHold(); S.After.Stage = Stage;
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
		const FVector In0 = W(Seat.X + 52, 38, Seat.Z + 51), In1 = W(Seat.X + 49, 34, Seat.Z + 51), Face = W(Seat.X + 2, -125, Seat.Z + 48), Out0 = W(Front + 210, -330, 146);
		const auto Close = [&](float T, float FOV) { if (bTall) { MoCut(S, T, Out0, Out0, W(Seat.X, -Glass, 140), W(Seat.X, -Glass, 140), 40.f, 0.05f); } else { MoCut(S, T, In0, In1, Face, Face, FOV, 0.04f); } };
		/** Round the front of the car and into the trees he came from. */
		const TArray<FVector2D> Home = { MoFlat(W(Front + 110, -150, 0)), MoFlat(W(Front + 110, 150, 0)), MoFlat(W(430, 560, 0)), MoFlat(W(700, 1500, 0)) };
		const auto Go = [&](float T) { MoStop(*Man, T - 0.5f); MoGo(*Man, T, Home, 112.f); Man->Until = S.Length - 0.001f; };
		const FVector Back0 = W(-120, -430, 148), Back1 = W(-90, -410, 148);

		if (ChoiceId == TEXT("truth"))
		{
			// a full can of fuel, set down by the front wheel as if you had passed something
			S.Length = 19.f;
			Close(0.f, 44.f);
			MoStop(*Man, 1.8f);
			const FVector2D Wheel = MoFlat(W(Front - 60, -Glass - 28, 0));
			MoPlace(*Man, 3.2f, Wheel, CarYaw);
			MoAct(M, *Man, 3.6f, TEXT("set_can"), false, 0.4f);
			const FVector Down = FVector(Wheel.X, Wheel.Y, O.Z) + FRotator(0, CarYaw, 0).RotateVector(FVector(26, 27, 40));
			HoldProp(Man, FMoProp::Can, 3.15f, 5.1f, Down, CarYaw);
			MoCut(S, 3.2f, W(Front + 340, -480, 116), W(Front + 320, -465, 128), W(Front - 60, -130, 84), W(Front - 60, -130, 112), 46.f, 0.06f);
			MoGo(*Man, 7.7f, Home, 112.f); Man->Until = S.Length - 0.001f;
			MoCut(S, 8.7f, Back0, Back1, W(Front + 120, 60, 112), W(640, 1200, 112), 48.f, 0.08f);
			Stay(W(Front + 250, -300, 124), W(Front - 90, -90, 96), 48.f);
		}
		else if (ChoiceId == TEXT("lie"))
		{
			// one bare hand, flat on the glass
			S.Length = 18.f;
			Close(0.f, 42.f);
			Man->Keys.Reset();
			MoAct(M, *Man, -100.f, TEXT("look_in"), true, 0.f);
			MoAct(M, *Man, 1.6f, TEXT("palm_glass"), true, 0.f);
			Go(8.6f);
			MoCut(S, 8.4f, Back0, Back1, W(Front + 40, -60, 112), W(600, 1000, 112), 48.f, 0.08f);
			Stay(Out0, W(Seat.X + 20, -60, 116), 44.f);
		}
		else if (ChoiceId == TEXT("gun"))
		{
			// he looks at it the way you would look at a child's drawing
			S.Length = 16.f;
			Close(0.f, 46.f);
			MoStop(*Man, 3.8f);
			Go(5.4f);
			MoCut(S, 5.f, Back0, Back1, W(Front + 40, -60, 112), W(640, 1200, 112), 48.f, 0.08f);
			Stay(Out0, W(Seat.X + 20, -60, 116), 44.f);
		}
		else
		{
			// he does not step back; or he waits, with his hand on the roof, until the wheels bite
			const bool bPats = Text.Contains(TEXT("pats"));
			const FVector From = Car.GetLocation(), Join = O + FVector(620, -300, 0), Far = O + FVector(bReal ? 3000 : 1050, -300, 0);
			const float Set = bPats ? 7.f : 1.6f;
			S.Length = Set + 10.f;
			MoSlide(S, CarRoot, Set, Set + 3.2f, From, Join, FRotator(0, CarYaw, 0), FRotator(0, -14, 0));
			MoSlide(S, CarRoot, Set + 3.2f, Set + 7.4f, Join, Far, FRotator(0, -14, 0), FRotator::ZeroRotator);
			MoStop(*Man, 0.3f);
			if (bPats)
			{
				MoAct(M, *Man, 0.9f, TEXT("pat_roof"), true, 0.8f);
				Sound(0.6f, TEXT("mo_spin"), 0.9f); Sound(4.9f, TEXT("mo_pat"), 0.9f); Sound(5.35f, TEXT("mo_pat"), 0.9f);
				MoCut(S, 0.f, W(Front + 60, -390, 146), W(Front + 40, -380, 146), W(Seat.X, -90, 126), W(Seat.X, -90, 126), 44.f, 0.15f);
			}
			else
			{
				Sound(0.9f, TEXT("mo_spin"), 0.6f);
				MoAct(M, *Man, Set + 0.9f, TEXT("reel"), false, 0.3f, 0.6f); // the mirror
				MoCut(S, 0.f, W(Front + 210, -330, 146), W(Front + 200, -330, 146), W(Seat.X + 20, -60, 116), W(Seat.X + 60, -60, 116), 46.f, 0.15f);
			}
			// into the middle of the road, and one arm up
			const FVector2D Road = MoFlat(O + FVector(-60, -300, 0));
			MoGo(*Man, Set + 2.4f, { Road }, 100.f);
			const float There = MoArrive(Set + 2.4f, Man->At, { Road }, 100.f);
			MoFace(*Man, There, 0.f, 0.9f);
			MoAct(M, *Man, There + 0.7f, TEXT("wave"), false, 0.9f);
			MoCut(S, Set + 5.f, O + FVector(1200, -330, 146), O + FVector(1330, -330, 146), O + FVector(0, -290, 124), O + FVector(0, -290, 124), 26.f, 0.25f); // smaller and smaller, until the bend: the car has just gone past the camera
			if (!bReal) { MoCue(S, Set + 5.f, [this]() { if (CarRoot) { CarRoot->SetVisibility(false, true); } }); }
			Driving();
		}
		MoOpenAndClose(S, 0.6f);
	}
	else { bCaptureSeq = false; return nullptr; }
	Finish();
	return Out;
}
