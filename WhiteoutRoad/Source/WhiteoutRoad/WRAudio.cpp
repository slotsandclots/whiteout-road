#include "WRAudio.h"
#include "WhiteoutRoad.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Actor.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Sound/SoundWaveProcedural.h"

namespace
{
	const int32 Rate = 22050;
	const TCHAR* BusKeys[] = { TEXT("VolumeMaster"), TEXT("VolumeMusic"), TEXT("VolumeEffects"), TEXT("VolumeVoice") };
	const TCHAR* Section = TEXT("WhiteoutRoad.Audio");

	/** A tiny deterministic noise source and a couple of filters: everything below is built from these and sines. */
	struct FSynth
	{
		uint32 Seed;
		explicit FSynth(uint32 InSeed) : Seed(InSeed) {}
		float Noise() { Seed = Seed * 1664525u + 1013904223u; return ((Seed >> 8) & 0xFFFF) / 32768.f - 1.f; }
		float Rand() { return Noise() * 0.5f + 0.5f; }
	};
	struct FLowPass
	{
		float Y = 0.f, A;
		explicit FLowPass(float Hz) : A(1.f - FMath::Exp(-2.f * PI * Hz / Rate)) {}
		float Run(float X) { Y += A * (X - Y); return Y; }
	};

	TArray<float> Make(float Seconds) { TArray<float> B; B.SetNumZeroed(FMath::RoundToInt32(Seconds * Rate)); return B; }
	float Tm(int32 i) { return (float)i / Rate; }

	/** Blends the tail into the head so a noise-based sound loops without a click. The result is shorter by the overlap. */
	void MakeLoop(TArray<float>& B, float OverlapSeconds)
	{
		const int32 X = FMath::Min(B.Num() / 3, FMath::RoundToInt32(OverlapSeconds * Rate));
		const int32 N = B.Num() - X;
		for (int32 i = 0; i < X; ++i)
		{
			const float A = (float)i / X;
			B[i] = B[i] * A + B[N + i] * (1.f - A);
		}
		B.SetNum(N);
	}

	/** A sine that fits the loop a whole number of times, so drones loop perfectly. */
	float LoopSine(float Hz, float Seconds, int32 i, float Phase = 0.f)
	{
		const float Fitted = FMath::RoundToFloat(Hz * Seconds) / Seconds;
		return FMath::Sin(2.f * PI * Fitted * Tm(i) + Phase);
	}

	void WindNoise(TArray<float>& B, uint32 Seed, float Low, float High, float Gust)
	{
		FSynth S(Seed);
		FLowPass A(High), C(Low), Slow(0.25f);
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float N = S.Noise();
			const float Band = A.Run(N) - C.Run(N);
			const float Swell = 0.55f + Gust * (0.5f * FMath::Sin(2.f * PI * Tm(i) / 5.3f) + 0.5f * FMath::Sin(2.f * PI * Tm(i) / 3.1f + 1.f)) + Slow.Run(S.Noise()) * 6.f * Gust;
			B[i] = Band * FMath::Clamp(Swell, 0.1f, 1.6f);
		}
	}

	void Note(TArray<float>& B, float At, float Hz, float Seconds, float Amp)
	{
		const int32 Start = FMath::RoundToInt32(At * Rate), Len = FMath::RoundToInt32(Seconds * Rate);
		for (int32 i = 0; i < Len; ++i)
		{
			const int32 At2 = (Start + i) % B.Num();
			const float T = Tm(i);
			const float Env = FMath::Min(1.f, T / 0.35f) * FMath::Exp(-T * 3.2f / Seconds);
			B[At2] += Amp * Env * (FMath::Sin(2.f * PI * Hz * T) + 0.25f * FMath::Sin(4.f * PI * Hz * T));
		}
	}

	void Drone(TArray<float>& B, float Seconds, const TArray<float>& Freqs, float Amp)
	{
		for (int32 i = 0; i < B.Num(); ++i)
		{
			float V = 0.f;
			for (int32 k = 0; k < Freqs.Num(); ++k)
			{
				const float Swell = 0.6f + 0.4f * LoopSine(1.f / Seconds * (k + 1), Seconds, i, k * 1.9f);
				V += Swell * (LoopSine(Freqs[k], Seconds, i) + 0.5f * LoopSine(Freqs[k] * 1.003f, Seconds, i, 1.f));
			}
			B[i] += Amp * V / FMath::Max(1, Freqs.Num());
		}
	}
}

void UWRAudio::Add(FName Name, TArray<float>& Samples, float Peak)
{
	float Max = 0.0001f;
	for (float V : Samples) { Max = FMath::Max(Max, FMath::Abs(V)); }
	TSharedPtr<TArray<int16>> Pcm = MakeShared<TArray<int16>>();
	Pcm->SetNumUninitialized(Samples.Num());
	const float Gain = Peak / Max * 32000.f;
	for (int32 i = 0; i < Samples.Num(); ++i) { (*Pcm)[i] = (int16)FMath::Clamp(Samples[i] * Gain, -32767.f, 32767.f); }
	Sounds.Add(Name, Pcm);
}

float UWRAudio::GetTotalSeconds() const
{
	int64 N = 0;
	for (const TPair<FName, TSharedPtr<const TArray<int16>>>& S : Sounds) { N += S.Value->Num(); }
	return (float)N / Rate;
}

void UWRAudio::Generate()
{
	// ---------- weather
	{ TArray<float> B = Make(9); WindNoise(B, 11, 90, 420, 0.18f); MakeLoop(B, 1.5f); Add(TEXT("wind1"), B, 0.35f); }
	{ TArray<float> B = Make(9); WindNoise(B, 12, 110, 700, 0.3f); MakeLoop(B, 1.5f); Add(TEXT("wind2"), B, 0.6f); }
	{ TArray<float> B = Make(9); WindNoise(B, 13, 140, 1300, 0.42f); MakeLoop(B, 1.5f); Add(TEXT("wind3"), B, 0.9f); }

	// ---------- a radio with nobody on it: a narrow hiss that breathes, with crackles; and a burst of it
	for (int32 k = 0; k < 2; ++k)
	{
		TArray<float> B = Make(k ? 0.45f : 8.f);
		FSynth S(61 + k); FLowPass Hi(2900), Lo(650), Drift(0.8f);
		float Pop = 0.f;
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float N = S.Noise();
			if (S.Rand() > 0.9996f) { Pop = 1.f; }
			Pop *= 0.985f;
			const float Swell = FMath::Clamp(0.7f + Drift.Run(S.Noise()) * 9.f, 0.25f, 1.4f);
			B[i] = (Hi.Run(N) - Lo.Run(N)) * Swell + Pop * N * 0.7f;
			if (k) { B[i] *= FMath::Min(1.f, Tm(i) * 60.f) * (Tm(i) > 0.33f ? 0.15f : 1.f); }
		}
		if (!k) { MakeLoop(B, 1.f); }
		Add(k ? TEXT("static") : TEXT("radio"), B, k ? 0.3f : 0.2f);
	}

	// ---------- the car: engine, heater, tyres on packed snow
	auto Engine = [](TArray<float>& B, float Hz, float Rough, uint32 Seed)
	{
		FSynth S(Seed); FLowPass L(300);
		const float Seconds = (float)B.Num() / Rate;
		for (int32 i = 0; i < B.Num(); ++i)
		{
			float V = 0.f;
			for (int32 h = 1; h <= 6; ++h) { V += LoopSine(Hz * h, Seconds, i, h * 0.7f) / h; }
			const float Pulse = 0.75f + 0.25f * LoopSine(Hz * 0.5f, Seconds, i);
			B[i] = V * Pulse + L.Run(S.Noise()) * Rough;
		}
	};
	{ TArray<float> B = Make(4); Engine(B, 31, 1.2f, 21); Add(TEXT("idle"), B, 0.45f); }
	{
		TArray<float> B = Make(6); Engine(B, 52, 1.6f, 22);
		FSynth S(23); FLowPass Hi(2600), Lo(700), Heater(180);
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float N = S.Noise();
			const float Tyre = (Hi.Run(N) - Lo.Run(N)) * (0.8f + 0.2f * FMath::Sin(2.f * PI * 7.f * Tm(i)));
			B[i] = B[i] * 0.8f + Tyre * 1.1f + Heater.Run(S.Noise()) * 2.5f;
		}
		MakeLoop(B, 1.f); Add(TEXT("drive"), B, 0.55f);
	}
	{
		// the bus: heater on full, and a radio nobody is listening to
		TArray<float> B = Make(8);
		FSynth S(24); FLowPass Heater(240), VoiceHi(1700), VoiceLo(350);
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float T = Tm(i);
			const float Syllable = FMath::Max(0.f, FMath::Sin(2.f * PI * 3.1f * T) * FMath::Sin(2.f * PI * 0.37f * T + 1.f));
			const float N = S.Noise();
			const float Murmur = (VoiceHi.Run(N) - VoiceLo.Run(N)) * Syllable * (0.6f + 0.4f * FMath::Sin(2.f * PI * 180.f * T));
			B[i] = Heater.Run(S.Noise()) * 3.f + 0.15f * FMath::Sin(2.f * PI * 60.f * T) + Murmur * 0.9f;
		}
		MakeLoop(B, 1.f); Add(TEXT("bus"), B, 0.5f);
	}

	// ---------- fire
	{
		TArray<float> B = Make(7);
		FSynth S(31); FLowPass Low(260), Crack(3500);
		float Pop = 0.f;
		for (int32 i = 0; i < B.Num(); ++i)
		{
			if (S.Rand() < 0.0009f) { Pop = 0.5f + S.Rand(); }
			Pop *= 0.9965f;
			B[i] = Low.Run(S.Noise()) * 2.2f * (0.8f + 0.2f * FMath::Sin(2.f * PI * Tm(i) / 2.3f)) + Crack.Run(S.Noise()) * Pop;
		}
		MakeLoop(B, 1.f); Add(TEXT("fire"), B, 0.5f);
	}

	// ---------- short sounds
	auto Burst = [](float Seconds, float Low, float High, float Decay, uint32 Seed)
	{
		TArray<float> B = Make(Seconds);
		FSynth S(Seed); FLowPass A(High), C(Low);
		for (int32 i = 0; i < B.Num(); ++i) { const float N = S.Noise(); B[i] = (A.Run(N) - C.Run(N)) * FMath::Exp(-Tm(i) * Decay) * FMath::Min(1.f, Tm(i) / 0.004f); }
		return B;
	};
	{ TArray<float> B = Burst(0.28f, 500, 4200, 16, 41); Add(TEXT("step1"), B, 0.3f); }
	{ TArray<float> B = Burst(0.30f, 400, 3600, 14, 42); Add(TEXT("step2"), B, 0.3f); }
	{ TArray<float> B = Burst(0.5f, 20, 260, 9, 43); for (int32 i = 0; i < B.Num(); ++i) { B[i] += 0.6f * FMath::Sin(2.f * PI * 70.f * Tm(i)) * FMath::Exp(-Tm(i) * 14.f); } Add(TEXT("door"), B, 0.7f); }
	// a bus body folding: scraping steel with a few ringing tones in it; and every window going at once
	{
		TArray<float> B = Burst(1.9f, 700, 5200, 2.2f, 81); FSynth S(82); FLowPass Slow(14);
		const float Tone[] = { 411, 687, 1130, 1846, 2570 };
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float T = Tm(i), Grind = 0.35f + FMath::Abs(Slow.Run(S.Noise())) * 14.f; float Ring = 0.f;
			for (int32 k = 0; k < 5; ++k) { Ring += FMath::Sin(2.f * PI * Tone[k] * T * (1.f - 0.02f * T)) * FMath::Exp(-T * (3.f + k)) / (k + 2.f); }
			B[i] = B[i] * Grind + 0.35f * Ring;
		}
		Add(TEXT("metal"), B, 0.95f);
	}
	{
		TArray<float> B = Make(1.7f); FSynth S(83); FLowPass Lo(2200);
		for (int32 i = 0; i < B.Num(); ++i) { const float N = S.Noise(); B[i] = (N - Lo.Run(N)) * FMath::Exp(-Tm(i) * 9.f) * 0.8f; }
		for (int32 k = 0; k < 90; ++k)
		{
			const float At = FMath::Square(S.Rand()) * 1.3f, Hz = 2600.f + 5200.f * S.Rand(), Amp = (0.15f + 0.5f * S.Rand()) * FMath::Exp(-At * 1.6f);
			for (int32 i = (int32)(At * Rate), n = 0; n < Rate / 9 && i < B.Num(); ++i, ++n) { B[i] += Amp * FMath::Sin(2.f * PI * Hz * n / Rate) * FMath::Exp(-n * 42.f / Rate); }
		}
		Add(TEXT("glass"), B, 0.95f);
	}
	{ TArray<float> B = Burst(1.6f, 15, 180, 2.5f, 44); for (int32 i = 0; i < B.Num(); ++i) { B[i] += 0.8f * FMath::Sin(2.f * PI * 42.f * Tm(i)) * FMath::Exp(-Tm(i) * 3.f); } Add(TEXT("crash"), B, 0.95f); }
	// one breath in and one out, close to the ear
	{
		TArray<float> B = Make(2.7f); FSynth S(77); FLowPass A(1900), C(420), D(900);
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float T = Tm(i), N = S.Noise(), In = T < 0.95f ? FMath::Sin(PI * T / 0.95f) : 0.f, Out = T > 1.15f && T < 2.6f ? FMath::Sin(PI * FMath::Pow((T - 1.15f) / 1.45f, 0.6f)) : 0.f;
			B[i] = (A.Run(N) - C.Run(N)) * In * 0.6f + D.Run(N) * Out;
		}
		Add(TEXT("breath"), B, 0.3f);
	}
	{ TArray<float> B = Burst(0.9f, 200, 5000, 7, 45); for (int32 i = 0; i < B.Num(); ++i) { B[i] *= 1.f + 3.f * FMath::Exp(-Tm(i) * 60.f); } Add(TEXT("shot"), B, 0.95f); }
	{
		TArray<float> B = Make(0.14f);
		for (int32 i = 0; i < B.Num(); ++i) { B[i] = FMath::Sin(2.f * PI * 1320.f * Tm(i)) * FMath::Exp(-Tm(i) * 40.f); }
		Add(TEXT("tick"), B, 0.35f);
	}
	{
		TArray<float> B = Make(0.09f);
		for (int32 i = 0; i < B.Num(); ++i) { B[i] = FMath::Sin(2.f * PI * 520.f * Tm(i)) * FMath::Exp(-Tm(i) * 55.f); }
		Add(TEXT("click"), B, 0.3f);
	}
	{
		TArray<float> B = Make(0.05f);
		for (int32 i = 0; i < B.Num(); ++i) { B[i] = FMath::Sin(2.f * PI * 880.f * Tm(i)) * FMath::Exp(-Tm(i) * 90.f); }
		Add(TEXT("hover"), B, 0.12f);
	}
	{
		// engines a long way off, coming closer
		TArray<float> B = Make(9); Engine(B, 44, 1.f, 46);
		FLowPass Far(500);
		for (int32 i = 0; i < B.Num(); ++i) { const float T = Tm(i) / 9.f; B[i] = Far.Run(B[i]) * (0.15f + 0.85f * T * T) * FMath::Min(1.f, (1.f - T) * 8.f); }
		Add(TEXT("engines"), B, 0.6f);
	}
	{
		// wolves: two slow howls, far away
		TArray<float> B = Make(7);
		for (int32 Howl = 0; Howl < 2; ++Howl)
		{
			const float At = Howl * 2.6f, Len = 3.6f, Base = Howl ? 390.f : 330.f;
			float Phase = 0.f;
			for (int32 i = 0; i < Len * Rate; ++i)
			{
				const float T = Tm(i) / Len;
				const float Hz = Base * (0.75f + 0.35f * FMath::Min(1.f, T * 3.f) - 0.12f * FMath::Max(0.f, T - 0.6f) * 2.5f) * (1.f + 0.006f * FMath::Sin(2.f * PI * 5.f * Tm(i)));
				Phase += 2.f * PI * Hz / Rate;
				const float Env = FMath::Min(1.f, T * 5.f) * FMath::Min(1.f, (1.f - T) * 3.f);
				const int32 Dst = FMath::RoundToInt32(At * Rate) + i;
				if (Dst < B.Num()) { B[Dst] += Env * (FMath::Sin(Phase) + 0.35f * FMath::Sin(2.f * Phase) + 0.12f * FMath::Sin(3.f * Phase)) * (Howl ? 0.6f : 1.f); }
			}
		}
		FLowPass Far(900);
		for (float& V : B) { V = Far.Run(V); }
		Add(TEXT("wolves"), B, 0.4f);
	}
	{
		// the ringing after the crash
		TArray<float> B = Make(6);
		for (int32 i = 0; i < B.Num(); ++i)
		{
			const float T = Tm(i);
			B[i] = (FMath::Sin(2.f * PI * 4100.f * T) + 0.5f * FMath::Sin(2.f * PI * 4163.f * T)) * FMath::Min(1.f, T * 20.f) * FMath::Exp(-T * 0.55f);
		}
		Add(TEXT("ring"), B, 0.3f);
	}
	{
		// a heartbeat, one a second
		TArray<float> B = Make(2);
		for (int32 Beat = 0; Beat < 2; ++Beat)
		{
			for (int32 Thump = 0; Thump < 2; ++Thump)
			{
				const int32 Start = FMath::RoundToInt32((Beat + Thump * 0.22f) * Rate);
				for (int32 i = 0; i < 0.2f * Rate && Start + i < B.Num(); ++i) { B[Start + i] += (Thump ? 0.7f : 1.f) * FMath::Sin(2.f * PI * 52.f * Tm(i)) * FMath::Exp(-Tm(i) * 22.f); }
			}
		}
		Add(TEXT("heart"), B, 0.55f);
	}

	// ---------- music: drones and a few slow notes
	{ TArray<float> B = Make(24); Drone(B, 24, { 73.42f, 110.f, 146.83f }, 1.f); Note(B, 3, 293.66f, 7, 0.35f); Note(B, 11, 349.23f, 7, 0.3f); Note(B, 18, 220.f, 6, 0.3f); Add(TEXT("m_road"), B, 0.42f); }
	{
		TArray<float> B = Make(16); Drone(B, 16, { 73.42f, 77.78f, 155.56f }, 1.f);
		for (int32 i = 0; i < B.Num(); ++i) { B[i] *= 0.8f + 0.2f * LoopSine(1.f, 16, i); }
		Note(B, 6, 311.13f, 6, 0.2f);
		Add(TEXT("m_tense"), B, 0.45f);
	}
	{ TArray<float> B = Make(20); Drone(B, 20, { 87.31f, 130.81f, 220.f }, 1.f); Note(B, 2, 349.23f, 7, 0.4f); Note(B, 8, 440.f, 7, 0.32f); Note(B, 14, 523.25f, 6, 0.3f); Add(TEXT("m_warm"), B, 0.4f); }
	{ TArray<float> B = Make(16); Drone(B, 16, { 220.f }, 1.f); Add(TEXT("m_still"), B, 0.14f); }
	{ TArray<float> B = Make(24); Drone(B, 24, { 73.42f, 146.83f, 220.f, 369.99f }, 1.f); Note(B, 2, 293.66f, 8, 0.4f); Note(B, 7, 369.99f, 8, 0.4f); Note(B, 12, 440.f, 8, 0.4f); Note(B, 17, 587.33f, 7, 0.35f); Add(TEXT("m_arrival"), B, 0.45f); }
}

void UWRAudio::Init(AActor* Owner)
{
	Generate();
	for (int32 Bus = 0; Bus < 4; ++Bus) { GConfig->GetFloat(Section, BusKeys[Bus], BusVolume[Bus], GGameUserSettingsIni); }

	for (int32 i = 0; i < NumChannels; ++i)
	{
		TSharedPtr<FWRChannelFeed> Feed = MakeShared<FWRChannelFeed>();
		Feeds.Add(Feed);
		USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(this);
		Wave->SetSampleRate(Rate);
		Wave->NumChannels = 1;
		Wave->Duration = INDEFINITELY_LOOPING_DURATION;
		Wave->SoundGroup = SOUNDGROUP_Default;
		Wave->bLooping = false;
		// Called on the audio thread whenever the wave runs dry: hand it the next stretch of the current sound, or silence.
		Wave->OnSoundWaveProceduralUnderflow = FOnSoundWaveProceduralUnderflow::CreateLambda([Feed](USoundWaveProcedural* W, int32 SamplesNeeded)
		{
			TArray<int16> Out;
			Out.SetNumZeroed(FMath::Max(SamplesNeeded, 512));
			{
				FScopeLock Guard(&Feed->Lock);
				if (Feed->Data.IsValid() && Feed->Data->Num() > 0)
				{
					const TArray<int16>& Src = *Feed->Data;
					for (int32 k = 0; k < Out.Num(); ++k)
					{
						if (Feed->Pos >= Src.Num()) { if (!Feed->bLoop) { break; } Feed->Pos = 0; }
						Out[k] = Src[Feed->Pos++];
					}
				}
			}
			W->QueueAudio((const uint8*)Out.GetData(), Out.Num() * sizeof(int16));
		});
		Waves.Add(Wave);

		UAudioComponent* C = NewObject<UAudioComponent>(Owner);
		C->bAllowSpatialization = false;
		C->bIsUISound = true;
		C->bAutoDestroy = false;
		C->SetSound(Wave);
		C->RegisterComponent();
		C->SetVolumeMultiplier(0.001f);
		C->Play();
		Components.Add(C);
		Level[i] = i >= Sfx0 ? 1.f : 0.f;
		Fade[i] = i >= Sfx0 ? 1.f : 0.f;
	}

	VoiceComponent = NewObject<UAudioComponent>(Owner);
	VoiceComponent->bAllowSpatialization = false;
	VoiceComponent->bIsUISound = true;
	VoiceComponent->bAutoDestroy = false;
	VoiceComponent->RegisterComponent();
	FString TrackFile;
	if (FParse::Value(FCommandLine::Get(), TEXT("-WRSoundTrack="), TrackFile)) { Track = MakeShared<FTrack>(); Track->File = TrackFile; }
	UE_LOG(LogWhiteout, Display, TEXT("Sound ready: %d sounds synthesised, %.0f seconds in memory."), Sounds.Num(), GetTotalSeconds());
}

void UWRAudio::SetBus(int32 Bus, float Volume)
{
	BusVolume[Bus] = FMath::Clamp(Volume, 0.f, 1.f);
	GConfig->SetFloat(Section, BusKeys[Bus], BusVolume[Bus], GGameUserSettingsIni);
	GConfig->Flush(false, GGameUserSettingsIni);
}

void UWRAudio::SetLoop(int32 Channel, FName Sound, float Volume)
{
	if (Channel < 0 || Channel >= Sfx0) { return; }
	Wanted[Channel] = Sounds.Contains(Sound) ? Sound : NAME_None;
	WantedVolume[Channel] = Volume;
}

void UWRAudio::PlayOnce(FName Sound, float Volume)
{
	const TSharedPtr<const TArray<int16>>* Found = Sounds.Find(Sound);
	if (!Found || Feeds.Num() < NumChannels) { return; }
	const int32 Channel = Sfx0 + (NextSfx++ % 3);
	FScopeLock Guard(&Feeds[Channel]->Lock);
	Feeds[Channel]->Data = *Found;
	Feeds[Channel]->Pos = 0;
	Feeds[Channel]->bLoop = false;
	Level[Channel] = Volume;
	if (Track.IsValid()) { Track->Pos[Channel] = 0; }
}

void UWRAudio::StopOnce()
{
	for (int32 Channel = Sfx0; Channel < Feeds.Num(); ++Channel)
	{
		FScopeLock Guard(&Feeds[Channel]->Lock);
		Feeds[Channel]->Data.Reset();
		Feeds[Channel]->Pos = 0;
	}
}

bool UWRAudio::LoadWav(const FString& WavPath, TArray<uint8>& Pcm16, int32& SampleRate, int32& Channels)
{
	TArray<uint8> File;
	if (!FFileHelper::LoadFileToArray(File, *WavPath) || File.Num() < 44) { return false; }
	// walk the RIFF chunks: we need "fmt " (16-bit PCM, or mono IMA ADPCM which is a quarter of the size) and "data"
	Channels = 0; SampleRate = 0;
	int32 Bits = 0, Format = 0, DataAt = 0, DataLen = 0, BlockAlign = 0, Samples = 0;
	for (int32 At = 12; At + 8 <= File.Num();)
	{
		const uint32 Size = *(const uint32*)&File[At + 4];
		if (FMemory::Memcmp(&File[At], "fmt ", 4) == 0 && At + 24 <= File.Num())
		{
			Format = *(const uint16*)&File[At + 8]; Channels = *(const uint16*)&File[At + 10];
			SampleRate = *(const int32*)&File[At + 12]; BlockAlign = *(const uint16*)&File[At + 20]; Bits = *(const uint16*)&File[At + 22];
		}
		else if (FMemory::Memcmp(&File[At], "fact", 4) == 0 && At + 12 <= File.Num()) { Samples = *(const int32*)&File[At + 8]; }
		else if (FMemory::Memcmp(&File[At], "data", 4) == 0) { DataAt = At + 8; DataLen = FMath::Min<int64>(Size, File.Num() - DataAt); break; }
		At += 8 + Size + (Size & 1);
	}
	TArray<uint8> Decoded;
	if (Format == 0x11 && Channels == 1 && BlockAlign > 4 && DataLen > 0)
	{
		static const int32 StepTable[89] = { 7, 8, 9, 10, 11, 12, 13, 14, 16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118, 130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658, 724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552, 1707, 1878, 2066, 2272, 2499, 2749, 3024, 3327, 3660, 4026, 4428, 4871, 5358, 5894, 6484, 7132, 7845, 8630, 9493, 10442, 11487, 12635, 13899, 15289, 16818, 18500, 20350, 22385, 24623, 27086, 29794, 32767 };
		static const int32 IndexTable[8] = { -1, -1, -1, -1, 2, 4, 6, 8 };
		const int32 PerBlock = (BlockAlign - 4) * 2 + 1;
		const int32 Blocks = DataLen / BlockAlign;
		TArray<int16> Pcm;
		Pcm.Reserve(Blocks * PerBlock);
		for (int32 b = 0; b < Blocks; ++b)
		{
			const uint8* P = &File[DataAt + b * BlockAlign];
			int32 Pred = *(const int16*)P;
			int32 Index = FMath::Clamp<int32>(P[2], 0, 88);
			Pcm.Add((int16)Pred);
			for (int32 k = 0; k < PerBlock - 1; ++k)
			{
				const int32 Code = (P[4 + (k >> 1)] >> ((k & 1) * 4)) & 15;
				const int32 Step = StepTable[Index];
				int32 D = Step >> 3;
				if (Code & 4) { D += Step; }
				if (Code & 2) { D += Step >> 1; }
				if (Code & 1) { D += Step >> 2; }
				Pred = FMath::Clamp(Pred + ((Code & 8) ? -D : D), -32768, 32767);
				Index = FMath::Clamp(Index + IndexTable[Code & 7], 0, 88);
				Pcm.Add((int16)Pred);
			}
		}
		if (Samples > 0 && Samples < Pcm.Num()) { Pcm.SetNum(Samples); }
		Decoded.SetNumUninitialized(Pcm.Num() * 2);
		FMemory::Memcpy(Decoded.GetData(), Pcm.GetData(), Decoded.Num());
		File = MoveTemp(Decoded);
		DataAt = 0; DataLen = File.Num(); Format = 1; Bits = 16;
	}
	if (Format != 1 || Bits != 16 || Channels < 1 || Channels > 2 || SampleRate < 8000 || DataLen <= 0)
	{
		UE_LOG(LogWhiteout, Warning, TEXT("Voice file is not 16-bit PCM or mono IMA ADPCM WAV, skipped: %s"), *WavPath);
		return false;
	}
	Pcm16.SetNumUninitialized(DataLen);
	FMemory::Memcpy(Pcm16.GetData(), &File[DataAt], DataLen);
	return true;
}

float UWRAudio::PlayVoice(const FString& WavPath, float Gain, float Pan)
{
	VoiceGain = Gain;
	TArray<uint8> File;
	int32 Channels = 0, SampleRate = 0;
	if (!VoiceComponent || !LoadWav(WavPath, File, SampleRate, Channels)) { return 0.f; }
	const float Turned = (FMath::Clamp(Pan, -1.f, 1.f) + 1.f) * PI / 4.f, Left = FMath::Cos(Turned) * UE_SQRT_2, Right = FMath::Sin(Turned) * UE_SQRT_2;
	if (Track.IsValid())
	{
		const int16* Pcm = (const int16*)File.GetData();
		Track->Voice.Reset(); Track->VoicePos = 0.0; Track->VoiceRate = SampleRate; Track->VoiceL = Left; Track->VoiceR = Right;
		for (int32 k = 0; k + Channels <= File.Num() / 2; k += Channels) { Track->Voice.Add(Pcm[k] / 32768.f); }
	}
	if (Channels == 1 && FMath::Abs(Pan) > 0.02f)
	{
		// from where the speaker is
		TArray<uint8> Wide; Wide.SetNumUninitialized(File.Num() * 2);
		const int16* From = (const int16*)File.GetData(); int16* To = (int16*)Wide.GetData();
		for (int32 k = 0; k < File.Num() / 2; ++k) { To[k * 2] = (int16)FMath::Clamp(From[k] * Left, -32767.f, 32767.f); To[k * 2 + 1] = (int16)FMath::Clamp(From[k] * Right, -32767.f, 32767.f); }
		File = MoveTemp(Wide); Channels = 2;
	}
	const int32 DataAt = 0, DataLen = File.Num();
	VoiceComponent->Stop();
	VoiceWave = NewObject<USoundWaveProcedural>(this);
	VoiceWave->SetSampleRate(SampleRate);
	VoiceWave->NumChannels = Channels;
	VoiceWave->Duration = INDEFINITELY_LOOPING_DURATION;
	VoiceWave->SoundGroup = SOUNDGROUP_Voice;
	VoiceWave->bLooping = false;
	VoiceWave->QueueAudio(&File[DataAt], DataLen);
	VoiceComponent->SetSound(VoiceWave);
	VoiceComponent->SetVolumeMultiplier(FMath::Max(0.001f, BusVolume[BusMaster] * BusVolume[BusVoice] * VoiceGain));
	VoiceComponent->Play();
	VoiceLeft = (float)DataLen / (SampleRate * Channels * 2);
	UE_LOG(LogWhiteout, Display, TEXT("Voice: %s/%s, %.1f s"), *FPaths::GetCleanFilename(FPaths::GetPath(WavPath)), *FPaths::GetCleanFilename(WavPath), VoiceLeft);
	return VoiceLeft;
}

void UWRAudio::StopVoice()
{
	if (VoiceComponent && VoiceLeft > 0.f) { VoiceComponent->Stop(); }
	if (Track.IsValid()) { Track->Voice.Reset(); }
	VoiceLeft = 0.f;
}

void UWRAudio::Tick(float Dt)
{
	if (Components.Num() < NumChannels) { return; }
	if (VoiceLeft > 0.f)
	{
		VoiceLeft -= Dt;
		if (VoiceLeft <= 0.f && VoiceComponent) { VoiceComponent->Stop(); }
	}
	Duck = FMath::FInterpTo(Duck, VoiceLeft > 0.f ? DuckTo : 1.f, Dt, 6.f);

	for (int32 i = 0; i < NumChannels; ++i)
	{
		if (i < Sfx0)
		{
			// loops: fade out, swap, fade in
			if (Wanted[i] != Current[i])
			{
				Fade[i] = FMath::Max(0.f, Fade[i] - Dt / 0.7f);
				if (Fade[i] <= 0.f)
				{
					FScopeLock Guard(&Feeds[i]->Lock);
					const TSharedPtr<const TArray<int16>>* Found = Sounds.Find(Wanted[i]);
					Feeds[i]->Data = Found ? *Found : nullptr;
					Feeds[i]->Pos = 0;
					Feeds[i]->bLoop = true;
					Current[i] = Wanted[i];
					if (Track.IsValid()) { Track->Pos[i] = 0; }
				}
			}
			else { Fade[i] = FMath::Min(1.f, Fade[i] + Dt / 1.2f); }
			Level[i] = FMath::FInterpTo(Level[i], WantedVolume[i], Dt, 2.f);
		}
		const float Bus = i == Music ? BusVolume[BusMusic] : BusVolume[BusEffects];
		Components[i]->SetVolumeMultiplier(FMath::Max(0.001f, BusVolume[BusMaster] * Bus * Duck * Level[i] * Fade[i] * Trim[i]));
	}
	if (Track.IsValid()) { RecordTrack(Dt); }
}

void UWRAudio::RecordTrack(float Dt)
{
	FTrack& R = *Track;
	R.Clock += Dt;
	const int32 From = R.Mix.Num() / 2, Count = (int32)(R.Clock * Rate) - From;
	if (Count <= 0) { return; }
	R.Mix.AddZeroed(Count * 2);
	for (int32 i = 0; i < NumChannels; ++i)
	{
		const TSharedPtr<const TArray<int16>> Data = Feeds[i]->Data;
		if (!Data.IsValid() || Data->Num() == 0) { continue; }
		const float Gain = BusVolume[BusMaster] * BusVolume[i == Music ? BusMusic : BusEffects] * Duck * Level[i] * Fade[i] * Trim[i] / 32768.f;
		for (int32 k = 0; k < Count; ++k)
		{
			if (R.Pos[i] >= Data->Num()) { if (i >= Sfx0) { break; } R.Pos[i] = 0; }
			const float V = Gain * (*Data)[R.Pos[i]++]; R.Mix[(From + k) * 2] += V; R.Mix[(From + k) * 2 + 1] += V;
		}
	}
	for (int32 k = 0; k < Count && R.VoicePos + 1.0 < R.Voice.Num(); ++k, R.VoicePos += R.VoiceRate / Rate)
	{
		const int32 At = (int32)R.VoicePos;
		const float V = BusVolume[BusMaster] * BusVolume[BusVoice] * VoiceGain * FMath::Lerp(R.Voice[At], R.Voice[At + 1], (float)(R.VoicePos - At));
		R.Mix[(From + k) * 2] += V * R.VoiceL; R.Mix[(From + k) * 2 + 1] += V * R.VoiceR;
	}
	// saved every second, so it is whole however the game ends
	if (R.Mix.Num() - R.Saved < Rate * 2) { return; }
	R.Saved = R.Mix.Num();
	TArray<uint8> Out;
	const auto Put = [&Out](uint32 V, int32 Bytes) { for (int32 b = 0; b < Bytes; ++b) { Out.Add((uint8)(V >> (8 * b))); } };
	const uint32 Bytes = R.Mix.Num() * 2;
	Put(0x46464952, 4); Put(36 + Bytes, 4); Put(0x45564157, 4); Put(0x20746D66, 4); Put(16, 4); Put(1, 2); Put(2, 2); Put(Rate, 4); Put(Rate * 4, 4); Put(4, 2); Put(16, 2); Put(0x61746164, 4); Put(Bytes, 4);
	for (const float V : R.Mix) { Put((uint16)(int16)(FMath::Clamp(V, -1.f, 1.f) * 32000.f), 2); }
	FFileHelper::SaveArrayToFile(Out, *R.File);
}
