// Where somebody in an acted scene puts their feet. Included by WRMoments.cpp.
//
// The keys say where a person is and which way they point. That alone turns a body on its heels and slides it over the snow. Here the whole way is
// looked at beforehand: the turns are made even, every step gets a place on the ground, and a foot that stands stays there until it is lifted.
// FWRMoveProxy then puts the legs on those places, under whatever the rest of the body does.

/** One foot from the moment it is lifted: from here to there, and there it stays until its next step. Places as seen from the first place of the way. */
struct FMoStep { float T0 = 0.f, T1 = 0.f; FVector2D From = FVector2D::ZeroVector, To = FVector2D::ZeroVector; float YawFrom = 0.f, YawTo = 0.f; /** How far the heel was up when it left the ground (degrees), and how big a step it is, 0 to 1. */ float Up = 0.f, Big = 0.f; };

/** A stretch between two places where they are put. */
struct FMoStretch { int32 First = 0; float From = -1.e6f; TArray<FMoStep> Steps[2]; };

/** Somebody's whole way, a sample for every 30th of a second. */
struct FMoWay
{
	uint32 Key = 0;
	float T0 = 0.f;
	TArray<FVector2D> Pos;
	/** Not wound back at 180 degrees. Phase: how many strides they have made; a whole number is the left foot coming down. */
	TArray<float> Yaw, Speed, Phase;
	TArray<FMoStretch> Stretches;
	bool bMoves = false;
};

namespace
{
	constexpr float MoStepRate = 30.f;
	/** The part of a stride that a foot is on the ground. */
	constexpr float MoOnGround = 0.62f;

	FVector2D MoAhead(float Yaw) { const float A = FMath::DegreesToRadians(Yaw); return FVector2D(FMath::Cos(A), FMath::Sin(A)); }
	FVector2D MoLeft(float Yaw) { const FVector2D A = MoAhead(Yaw); return FVector2D(A.Y, -A.X); }
	/** Where a foot stands, for somebody who stands or walks there. The feet are closer together in a walk. */
	FVector2D MoFootAt(const FVector2D& Pos, float Yaw, int32 Foot, float Walks) { const double Side = FMath::Lerp(11.5f, 6.4f, Walks) * (Foot == 0 ? 1.f : -1.f), Before = (Foot == 0 ? 1.5f : -2.5f) * (1.f - Walks); return Pos + MoLeft(Yaw) * Side + MoAhead(Yaw) * Before; }
	/** On top of the 6 to 8 degrees that our skeletons have at rest. */
	float MoToesOut(int32 Foot) { return Foot == 0 ? -1.f : 1.f; }

	/** The heel comes up as the body goes on ahead of a foot (degrees). Back: how far behind the body the foot is. */
	float MoHeelUp(float Back) { return 46.f * FMath::Pow(FMath::Clamp((Back - 9.f) / 27.f, 0.f, 1.f), 1.5f); }

	/** An even mean over some samples to both sides, from A up to B. */
	void MoEven(TArray<float>& V, int32 A, int32 B, int32 Far)
	{
		if (B - A < 2 || Far < 1) { return; }
		TArray<float> Sum; Sum.Add(0.f);
		const float Zero = V[A];
		for (int32 i = A; i < B; ++i) { Sum.Add(Sum.Last() + V[i] - Zero); }
		for (int32 i = A; i < B; ++i)
		{
			const int32 N = FMath::Min(Far, FMath::Min(i - A, B - 1 - i)), Lo = i - N - A, Hi = i + N + 1 - A;
			V[i] = Zero + (Sum[Hi] - Sum[Lo]) / (Hi - Lo);
		}
	}

	/** How far a stride takes somebody at a speed, whose stride is Stride at the speed Usual. */
	float MoStrideAt(float Speed, float Stride, float Usual) { return Stride * FMath::Clamp(FMath::Sqrt(FMath::Max(0.f, Speed) / Usual), 0.5f, 1.2f); }

	/** Puts the steps of one stretch on the ground. Stood: somebody whose feet are already somewhere */
	void MoPutSteps(FMoWay& W, FMoStretch& S, int32 End, const FMoPlayer* Stood, const FVector2D& Zero, float Stride, float Usual)
	{
		const float Dt = 1.f / MoStepRate;
		const int32 A = S.First, Last = End - 1;
		const auto Long = [Stride, Usual](float Speed) { return MoStrideAt(Speed, Stride, Usual); };
		const auto Walks = [&W](int32 i) { return FMath::Clamp((W.Speed[i] - 10.f) / 35.f, 0.f, 1.f); };
		FVector2D At[2]; float Yaw[2], Free[2] = { -1.f, -1.f }; // where each foot is or is going, and when it is down
		for (int32 f = 0; f < 2; ++f) { At[f] = MoFootAt(W.Pos[A], W.Yaw[A], f, 0.f); Yaw[f] = W.Yaw[A] + MoToesOut(f); if (Stood && FVector2D::Distance(Stood->StoodAt[f] - Zero, At[f]) < 60.) { At[f] = Stood->StoodAt[f] - Zero; Yaw[f] = W.Yaw[A] + FRotator::NormalizeAxis(Stood->StoodYaw[f] - W.Yaw[A]); } FMoStep& Q = S.Steps[f].AddDefaulted_GetRef(); Q.T0 = Q.T1 = -1.f; Q.From = Q.To = At[f]; Q.YawFrom = Q.YawTo = Yaw[f]; }
		const auto Step = [&](int32 f, int32 i, int32 Down, const FVector2D& To, float ToYaw, float Big)
		{
			FMoStep Q; Q.T0 = i * Dt; Q.T1 = Down * Dt; Q.From = At[f]; Q.To = To; Q.YawFrom = Yaw[f]; Q.YawTo = ToYaw; Q.Big = Big;
			Q.Up = MoHeelUp((float)((W.Pos[i] - At[f]) | MoAhead(Yaw[f])));
			S.Steps[f].Add(Q); At[f] = To; Yaw[f] = ToYaw; Free[f] = Q.T1;
		};
		// a step that is still in the air when the picture cuts goes on as if there were no cut
		const int32 After = Last + 40;
		const FVector2D On = Last > A ? W.Pos[Last] - W.Pos[Last - 1] : FVector2D::ZeroVector;
		const auto PosAt = [&W, On, Last](int32 k) { return k <= Last ? W.Pos[k] : W.Pos[Last] + On * (double)(k - Last); };
		const auto At_ = [Last](const TArray<float>& V, int32 k) { return V[FMath::Min(k, Last)]; };
		TArray<float> Come; Come.Add(0.f); // how far the body has come
		for (int32 i = A; i <= After; ++i) { Come.Add(Come.Last() + At_(W.Speed, i) * Dt); }
		int32 Next = -1;       // whose turn it is, while they walk
		float Since = -1.e6f;  // how far the body had come when the last foot was set down
		for (int32 i = A; i <= Last; ++i)
		{
			const float T = i * Dt, V = W.Speed[i];
			const bool bGoes = V > 9.f;
			if (!bGoes) { Next = -1; }
			else if (Next < 0)
			{
				// the first step is made with the foot on the side they turn to, or else with the one that is further behind
				const float By = W.Yaw[FMath::Min(Last, i + 18)] - W.Yaw[i];
				const FVector2D Way = W.Pos[FMath::Min(Last, i + 18)] - W.Pos[i];
				Next = FMath::Abs(By) > 25.f ? (By > 0.f ? 1 : 0) : ((float)((At[0] - At[1]) | Way.GetSafeNormal()) > 4.f ? 1 : 0);
				Since = -1.e6f;
			}
			for (int32 f = 0; f < 2; ++f)
			{
				if (T < Free[f] - 0.001f || T < Free[1 - f] - 0.001f) { continue; }
				if (bGoes)
				{
					// one foot after the other. It is lifted when the body has come over the one in front, or has turned too far over this one
					if (f != Next || (Come[i - A] - Since < (MoOnGround - 0.5f) * Long(V) && FMath::Abs(W.Yaw[i] + MoToesOut(f) - Yaw[f]) < 42.f)) { continue; }
					int32 Down = i;
					while (Down < i + 16 && Come[Down - A] - Come[i - A] < (1.f - MoOnGround) * Long(At_(W.Speed, Down)) && At_(W.Speed, Down) > 9.f) { ++Down; }
					Down = FMath::Max(Down, i + 9);
					// it is set down where the body will be over it half way through its time on the ground
					int32 Over = Down;
					const float Ahead = MoOnGround * 0.5f * Long(At_(W.Speed, Down));
					while (Over < After && Come[Over + 1 - A] - Come[Down - A] < Ahead && At_(W.Speed, Over) > 1.f) { ++Over; }
					const FVector2D To = MoFootAt(PosAt(Over), At_(W.Yaw, Over), f, Walks(FMath::Min(Last, Over)));
					Step(f, i, Down, To, At_(W.Yaw, Over) + MoToesOut(f), (float)FMath::Clamp(FVector2D::Distance(To, At[f]) / 100., 0., 1.));
					Next = 1 - f; Since = Come[Down - A];
					continue;
				}
				// they stand, or turn where they stand: a foot goes round when the body has gone too far for it, the one on the side of the turn first
				if (T < Free[1 - f] + 0.05f) { continue; }
				const int32 Soon = FMath::Min(Last, i + 11);
				if (W.Speed[Soon] > 9.f) { continue; } // the next thing is a step anyway
				const auto Off = [&](int32 g, int32 k) { return FMath::Abs(W.Yaw[k] + MoToesOut(g) - Yaw[g]) / 20.f + (float)FVector2D::Distance(At[g], MoFootAt(W.Pos[k], W.Yaw[k], g, 0.f)) / 9.f; };
				const float By = W.Yaw[Soon] - W.Yaw[i];
				const bool bStill = FMath::Abs(By) < 2.f;
				const float Mine = Off(f, Soon), Other = Off(1 - f, Soon), Much = bStill ? 0.6f : 1.35f;
				if (Mine < Much) { continue; }
				if (Other >= Much && T >= Free[1 - f] && (bStill || FMath::Abs(Mine - Other) < 0.6f ? (By > 0.f ? f == 0 : f == 1) && Other > 0.8f * Mine : Other > Mine)) { continue; }
				const int32 Down = i + (int32)FMath::Clamp(7.f + 2.f * Mine, 9.f, 12.f), Then = FMath::Min(Last, Down + 6);
				float ToYaw = W.Yaw[Then]; const int32 D = FMath::Min(Last, Down);
				ToYaw = W.Yaw[D] + FMath::Clamp(ToYaw - W.Yaw[D], -30.f, 30.f);
				Step(f, i, Down, MoFootAt(W.Pos[Then], ToYaw, f, 0.f), ToYaw + MoToesOut(f), 0.12f);
			}
		}
		// the rest of the body keeps time with the feet: a whole number when the left one comes down, and a half when it is the right one
		int32 Of[2] = { 1, 1 }, From = A;
		float Is = 0.f;
		for (bool bFirst = true; Of[0] < S.Steps[0].Num() || Of[1] < S.Steps[1].Num(); bFirst = false)
		{
			const int32 f = Of[1] >= S.Steps[1].Num() || (Of[0] < S.Steps[0].Num() && S.Steps[0][Of[0]].T1 <= S.Steps[1][Of[1]].T1) ? 0 : 1;
			const FMoStep& Q = S.Steps[f][Of[f]++];
			const int32 To = FMath::Clamp(FMath::RoundToInt32(Q.T1 * MoStepRate), From, Last);
			const float Half = f == 0 ? 0.f : 0.5f;
			float Then = FMath::FloorToFloat(Is - Half + 0.999f) + Half;
			if (Then < Is + 0.1f) { Then += 1.f; }
			if (bFirst) { Is = Then - (1.f - MoOnGround); const int32 Lift = FMath::Clamp(FMath::RoundToInt32(Q.T0 * MoStepRate), From, To); for (; From < Lift; ++From) { W.Phase[From] = Is; } }
			for (int32 i = From; i < To; ++i) { W.Phase[i] = FMath::Lerp(Is, Then, (float)(i - From) / (To - From)); }
			From = To; Is = Then;
		}
		// what is left of the way after the last step
		for (; From <= Last; ++From) { W.Phase[From] = Is; Is += FMath::Min(W.Speed[From] * Dt / Long(W.Speed[From]), 0.05f) * (W.Speed[From] > 9.f ? 1.f : 0.f); }
	}

	/** Where a foot is at a time, how high above where it stands, which way it points and how far the heel is up (degrees; below 0 the toes). */
	void MoFoot(const FMoStretch& S, int32 Foot, float T, FVector2D& At, float& Yaw, float& High, float& Heel, float& InAir, const FVector2D& Body)
	{
		const TArray<FMoStep>& Steps = S.Steps[Foot];
		int32 i = Steps.Num() - 1;
		while (i > 0 && Steps[i].T0 > T) { --i; }
		const FMoStep& Q = Steps[i];
		At = Q.To; Yaw = Q.YawTo; High = 0.f; Heel = 0.f; InAir = 0.f;
		if (T < Q.T1)
		{
			const float U = FMath::Clamp((T - Q.T0) / FMath::Max(0.01f, Q.T1 - Q.T0), 0.f, 1.f), E = U * U * (3.f - 2.f * U);
			At = Q.From + (Q.To - Q.From) * (double)E;
			Yaw = FMath::Lerp(Q.YawFrom, Q.YawTo, E);
			InAir = FMath::Sin(U * PI);
			// it peels off, heel first and still pointing down, swings through low and nearly level, and comes in with the toes up
			High = (2.6f + 2.6f * Q.Big) * FMath::Pow(FMath::Max(0.f, FMath::Sin(PI * FMath::Pow(U, 0.75f))), 1.2f);
			Heel = Q.Up * (1.f - FMath::SmoothStep(0.f, 0.6f, U)) - 17.f * Q.Big * FMath::SmoothStep(0.5f, 0.92f, U);
		}
		else { Heel = MoHeelUp((float)((Body - Q.To) | MoAhead(Q.YawTo))) - 17.f * Q.Big * (1.f - FMath::SmoothStep(0.f, 0.13f, T - Q.T1)); } // the heel first, then the rest of the sole
	}
}
