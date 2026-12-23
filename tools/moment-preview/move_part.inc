bool FWRMove::Read(const FWRJ& J)
{
	static const TCHAR* Names[Count] = { TEXT("hips"), TEXT("lean"), TEXT("turn"), TEXT("tilt"), TEXT("bend"), TEXT("twist"), TEXT("head"), TEXT("handL"), TEXT("handR"), TEXT("elbowL"), TEXT("elbowR"), TEXT("palmL"), TEXT("palmR"), TEXT("armL"), TEXT("armR"), TEXT("footL"), TEXT("footR"), TEXT("kneeL"), TEXT("kneeR"), TEXT("legL"), TEXT("legR"), TEXT("soleL"), TEXT("soleR"), TEXT("chestL"), TEXT("chestR"), TEXT("toeL"), TEXT("toeR") };
	Length = J[TEXT("length")].N();
	for (int32 i = 0; i < Count; ++i)
	{
		for (const FWRJ& K : J[TEXT("tracks")][Names[i]].Arr)
		{
			Tracks[i].T.Add(K[0].N());
			Tracks[i].V.Add(FVector(K[1].N(), K[2].N(), K[3].N()));
		}
		// which way the feet point is only written down for somebody who steps round
		if (Tracks[i].T.Num() == 0 && i >= ToeL) { Tracks[i].T.Add(0.f); Tracks[i].V.Add(FVector::ZeroVector); }
		if (Tracks[i].T.Num() == 0) { return false; }
	}
	return Length > 0.f;
}
FVector FWRMove::At(ETrack Track, float Time) const
{
	const TArray<float>& T = Tracks[Track].T;
	const TArray<FVector>& V = Tracks[Track].V;
	if (Time <= T[0]) { return V[0]; }
	if (Time >= T.Last()) { return V.Last(); }
	int32 i = 0;
	while (T[i + 1] < Time) { ++i; }
	const float H = T[i + 1] - T[i], U = (Time - T[i]) / H, U2 = U * U, U3 = U2 * U;
	FVector Out;
	for (int32 c = 0; c < 3; ++c)
	{
		// monotone cubic: no overshoot, so a hand set down on the snow never dips through it
		const auto Slope = [&](int32 k) { return (V[k + 1][c] - V[k][c]) / (T[k + 1] - T[k]); };
		const auto Tangent = [&](int32 k) -> double
		{
			if (k <= 0 || k >= T.Num() - 1) { return 0.0; }
			if (T[k] - T[k - 1] < 1e-4f || T[k + 1] - T[k] < 1e-4f) { return 0.0; } // two keys at one time: a jump on purpose, see swap() in leave_bus.js
			const double A = Slope(k - 1), B = Slope(k);
			if (A * B <= 0.0) { return 0.0; }
			const double H0 = T[k] - T[k - 1], H1 = T[k + 1] - T[k], W1 = 2 * H1 + H0, W2 = H1 + 2 * H0;
			return (W1 + W2) / (W1 / A + W2 / B);
		};
		Out[c] = (2 * U3 - 3 * U2 + 1) * V[i][c] + (U3 - 2 * U2 + U) * Tangent(i) * H + (-2 * U3 + 3 * U2) * V[i + 1][c] + (U3 - U2) * Tangent(i + 1) * H;
	}
	return Out;
}
