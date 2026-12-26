#include "WRAudio.h"
#include "WhiteoutRoad.h"
#include "WRJson.h"
#include "Components/AudioComponent.h"
#include "GameFramework/Actor.h"
#include "Misc/ConfigCacheIni.h"
#include "Misc/FileHelper.h"
#include "Sound/SoundWaveProcedural.h"

namespace
{
	/** What all channels are played at, in stereo, whatever rate a sound was made at. */
	const int32 MixRate = 32000;
	/** Sounds made in code by the intros and the moments (Add). */
	const int32 MadeRate = 22050;
	const TCHAR* BusKeys[] = { TEXT("VolumeMaster"), TEXT("VolumeMusic"), TEXT("VolumeEffects"), TEXT("VolumeVoice") };
	const TCHAR* Section = TEXT("WhiteoutRoad.Audio");

	/** One stereo moment of a channel. The files are mono: a wide loop is heard from three places in itself at once, which is as good as recorded wide and a third of the size. */
	bool Sample(const FWRSound& S, double& Pos, bool bLoop, float Side, float& L, float& R)
	{
		const int32 N = S.Pcm.Num();
		if (N < 2) { L = R = 0.f; return false; }
		if (Pos >= N - 1) { if (!bLoop) { L = R = 0.f; return false; } Pos = FMath::Fmod(Pos, (double)N); }
		const auto At = [&S, N, bLoop](double P)
		{
			if (bLoop) { P = FMath::Fmod(P, (double)N); if (P < 0.0) { P += N; } } // the far ear of a loop with a side asks for a little before the start
			int32 i = (int32)P; const float K = (float)(P - i);
			if (bLoop) { i %= N; } else if (i < 0 || i + 1 >= N) { return 0.f; }
			return FMath::Lerp((float)S.Pcm[i], (float)S.Pcm[(i + 1) % N], K);
		};
		if (bLoop && S.Wide > 0.f)
		{
			const float B = 0.7071f * S.Wide, A = FMath::Sqrt(FMath::Max(0.f, 1.f - B * B)), Mid = A * At(Pos);
			L = Mid + B * At(Pos + N / 3); R = Mid + B * At(Pos + 2 * (N / 3));
		}
		else
		{
			// from one side: the far ear gets it a little later and a little softer
			const float Near = At(Pos), Lean = FMath::Abs(Side), Far = Lean > 0.f ? At(Pos - Lean * 0.0007 * S.Rate) * (1.f - 0.6f * Lean) : Near;
			L = Side > 0.f ? Far : Near; R = Side < 0.f ? Far : Near;
		}
		L *= S.Gain; R *= S.Gain;
		Pos += (double)S.Rate / MixRate;
		return true;
	}

	/** Reads 16-bit PCM, or mono IMA ADPCM, which is a quarter of the size. */
	bool ReadWav(const TArray<uint8>& File, TArray<int16>& Out, int32& Channels, int32& SampleRate)
	{
		if (File.Num() < 44) { return false; }
		// walk the RIFF chunks: we need "fmt " (16-bit PCM, or mono IMA ADPCM which is a quarter of the size) and "data"
		Channels = SampleRate = 0;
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
			Out = MoveTemp(Pcm);
			return Out.Num() > 0 && SampleRate >= 8000;
		}
		if (Format != 1 || Bits != 16 || Channels < 1 || Channels > 2 || SampleRate < 8000 || DataLen < 2) { return false; }
		Out.SetNumUninitialized(DataLen / 2);
		FMemory::Memcpy(Out.GetData(), &File[DataAt], Out.Num() * 2);
		return true;
	}

	/**
	 * The place somebody speaks in. The recordings are dry and close to the mouth; this puts the walls round them and stands them where the speaker is.
	 * Far: metres from the camera. Much: 1 as it was made, 0 leaves the recording alone. Returns how much longer the line rings on, in seconds.
	 */
	float PutInRoom(TArray<int16>& Pcm, int32 SampleRate, FName Room, float Far, float Much)
	{
		// Wet: how loud the ringing is. Early, First, Spread: the first echoes, how loud, after how many seconds and over how many. Soft: what the walls swallow (Hz). Top: what is left of the highs at two metres (Hz)
		struct FRoom { const TCHAR* Name; float Wet, Tail, Size, Damp, Early, First, Spread, Soft, Top; };
		static const FRoom Rooms[] = {
			{ TEXT("car"), 0.10f, 0.14f, 0.25f, 0.60f, 0.42f, 0.0011f, 0.0085f, 3800.f, 9500.f },
			{ TEXT("bus"), 0.22f, 0.32f, 0.50f, 0.50f, 0.54f, 0.0018f, 0.0220f, 3600.f, 6400.f },
			{ TEXT("room"), 0.15f, 0.42f, 0.70f, 0.45f, 0.34f, 0.0031f, 0.0260f, 4800.f, 9000.f },
			{ TEXT("hall"), 0.24f, 2.2f, 1.9f, 0.55f, 0.24f, 0.0090f, 0.0700f, 4200.f, 8000.f },
			{ TEXT("out"), 0.f, 0.22f, 1.f, 0.6f, 0.16f, 0.0042f, 0.1500f, 1500.f, 7500.f } }; // snow swallows nearly everything: the ground, and a little from the trees
		const FRoom* Here = nullptr;
		for (const FRoom& R : Rooms) { if (Room == R.Name) { Here = &R; } }
		if (!Here || Pcm.Num() == 0 || Much <= 0.f) { return 0.f; }
		const float Away = FMath::Clamp(Far, 0.7f, 14.f), Depth = FMath::Sqrt(Away / 2.f); // twice as far: half as loud against its own echo, but the picture is still near
		const float Top = FMath::Clamp(Here->Top / FMath::Pow(Depth, 0.8f), 3200.f, 0.45f * SampleRate);
		const int32 Dry = Pcm.Num(), Total = Dry + (int32)(Here->Tail * SampleRate);
		const auto Pole = [SampleRate](float Hz) { return 1.f - FMath::Exp(-2.f * PI * Hz / SampleRate); };

		// not a microphone at the lips: less of the chest and of the air between the teeth
		TArray<float> In; In.SetNumZeroed(Total);
		{
			const float Lift = Pole(Room == TEXT("car") ? 110.f : 140.f), Fall = Pole(Top);
			float Low = 0.f, High = 0.f;
			for (int32 i = 0; i < Dry; ++i)
			{
				const float X = Pcm[i];
				Low += Lift * (X - Low);
				High += Fall * (X - 0.7f * Low - High);
				In[i] = FMath::Lerp(X, High, FMath::Min(1.f, Much));
			}
		}
		// what the walls give back has lost its top
		TArray<float> Dull; Dull.SetNumZeroed(Total);
		{
			const float Fall = Pole(Here->Soft);
			float A = 0.f, B = 0.f;
			for (int32 i = 0; i < Total; ++i) { A += Fall * (In[i] - A); B += Fall * (A - B); Dull[i] = B; }
		}
		TArray<float> Wet; Wet.SetNumZeroed(Total);
		if (Here->Wet > 0.f)
		{
			// six echoes that feed themselves and lose their top each time round (Schroeder), then two that smear them
			const float Combs[] = { 0.0253f, 0.0297f, 0.0337f, 0.0371f, 0.0411f, 0.0437f }, Passes[] = { 0.0050f, 0.0017f };
			for (const float C : Combs)
			{
				const int32 D = FMath::Max(8, (int32)(C * Here->Size * SampleRate));
				const float Feed = FMath::Pow(0.001f, C * Here->Size / Here->Tail);
				TArray<float> Line; Line.SetNumZeroed(D);
				float Low = 0.f;
				for (int32 i = 0; i < Total; ++i) { const int32 k = i % D; const float Y = Line[k]; Low += (1.f - Here->Damp) * (Y - Low); Line[k] = Dull[i] + Low * Feed; Wet[i] += Y / 6.f; }
			}
			for (const float P : Passes)
			{
				const int32 D = FMath::Max(4, (int32)(P * SampleRate));
				TArray<float> Line; Line.SetNumZeroed(D);
				for (int32 i = 0; i < Total; ++i) { const int32 k = i % D; const float Y = Line[k], X = Wet[i] + 0.6f * Y; Line[k] = X; Wet[i] = Y - 0.6f * X; }
			}
		}
		// the first echoes: nine, never evenly spaced, each weaker, some turned over so that they don't ring on one note
		const float When[] = { 0.f, 0.071f, 0.137f, 0.223f, 0.307f, 0.439f, 0.571f, 0.773f, 1.f }, Give[] = { 1.f, 0.72f, -0.66f, 0.58f, 0.47f, -0.42f, 0.33f, -0.26f, 0.2f };
		int32 Late[9];
		for (int32 k = 0; k < 9; ++k) { Late[k] = (int32)((Here->First + When[k] * Here->Spread) * SampleRate); }
		const float Early = Here->Early * Depth * Much, Ring = Here->Wet * 2.4f * Depth * Much;
		TArray<float> Sum; Sum.SetNumUninitialized(Total);
		double Was = 0.0, Is = 0.0;
		for (int32 i = 0; i < Total; ++i)
		{
			float V = In[i] + Ring * Wet[i];
			for (int32 k = 0; k < 9; ++k) { const int32 j = i - Late[k]; if (j >= 0) { V += Early * Give[k] * Dull[j]; } }
			Sum[i] = V * (i < Dry ? 1.f : (float)(Total - i) / (Total - Dry));
			if (i < Dry) { Was += FMath::Square((double)Pcm[i]); Is += FMath::Square((double)V); }
		}
		// the place must not make a line louder; the distance makes it a little quieter
		const float Level = (Is > 0.0 ? (float)FMath::Sqrt(Was / Is) : 1.f) * FMath::Pow(FMath::Max(1.f, Depth), -0.6f * FMath::Min(1.f, Much));
		Pcm.SetNumUninitialized(Total);
		for (int32 i = 0; i < Total; ++i)
		{
			const float X = Sum[i] * Level / 32768.f, A = FMath::Abs(X);
			Pcm[i] = (int16)((A > 0.8f ? FMath::Sign(X) * (0.8f + 0.19f * FMath::Tanh((A - 0.8f) / 0.19f)) : X) * 32767.f);
		}
		return Here->Tail;
	}

}

void UWRAudio::Add(FName Name, TArray<float>& Samples, float Peak)
{
	if (Sounds.Contains(Name)) { return; } // a file of that name is better than one made in code
	float Max = 0.0001f;
	for (float V : Samples) { Max = FMath::Max(Max, FMath::Abs(V)); }
	TSharedPtr<FWRSound> S = MakeShared<FWRSound>();
	S->Rate = MadeRate;
	S->Pcm.SetNumUninitialized(Samples.Num());
	const float Gain = Peak / Max * 32000.f;
	for (int32 i = 0; i < Samples.Num(); ++i) { S->Pcm[i] = (int16)FMath::Clamp(Samples[i] * Gain, -32767.f, 32767.f); }
	Sounds.Add(Name, S);
}

float UWRAudio::GetTotalSeconds() const
{
	float N = 0.f;
	for (const auto& S : Sounds) { N += (float)S.Value->Pcm.Num() / S.Value->Rate; }
	return N;
}

/** Content/Audio/Sfx/index.json names the files, how loud they are and how wide. tools/sound makes both. */
void UWRAudio::LoadSounds()
{
	const FString Dir = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("Sfx"));
	FWRJ Index;
	if (!FWRJ::Load(FPaths::Combine(Dir, TEXT("index.json")), Index)) { UE_LOG(LogWhiteout, Error, TEXT("No sounds: %s/index.json is missing."), *Dir); return; }
	for (int32 i = 0; i < Index.Keys.Num(); ++i)
	{
		TArray<uint8> File;
		TSharedPtr<FWRSound> S = MakeShared<FWRSound>();
		int32 Channels = 0;
		if (!FFileHelper::LoadFileToArray(File, *FPaths::Combine(Dir, Index.Keys[i] + TEXT(".wav"))) || !ReadWav(File, S->Pcm, Channels, S->Rate) || Channels != 1)
		{
			UE_LOG(LogWhiteout, Warning, TEXT("Sound '%s' could not be read."), *Index.Keys[i]);
			continue;
		}
		S->Gain = (float)Index.Vals[i][TEXT("gain")].N();
		S->Wide = (float)Index.Vals[i][TEXT("wide")].N();
		S->Over = FMath::Clamp((float)Index.Vals[i][TEXT("over")].N(), 0.f, 1.f);
		Sounds.Add(FName(*Index.Keys[i]), S);
	}
}

void UWRAudio::Init(AActor* Owner)
{
	LoadSounds();
	for (int32 Bus = 0; Bus < 4; ++Bus) { GConfig->GetFloat(Section, BusKeys[Bus], BusVolume[Bus], GGameUserSettingsIni); }

	for (int32 i = 0; i < NumChannels; ++i)
	{
		TSharedPtr<FWRChannelFeed> Feed = MakeShared<FWRChannelFeed>();
		Feeds.Add(Feed);
		USoundWaveProcedural* Wave = NewObject<USoundWaveProcedural>(this);
		Wave->SetSampleRate(MixRate);
		Wave->NumChannels = 2;
		Wave->Duration = INDEFINITELY_LOOPING_DURATION;
		Wave->SoundGroup = SOUNDGROUP_Default;
		Wave->bLooping = false;
		// Called on the audio thread whenever the wave runs dry: hand it the next stretch of the current sound, or silence.
		Wave->OnSoundWaveProceduralUnderflow = FOnSoundWaveProceduralUnderflow::CreateLambda([Feed](USoundWaveProcedural* W, int32 SamplesNeeded)
		{
			TArray<int16> Out;
			Out.SetNumZeroed(FMath::Max(SamplesNeeded + (SamplesNeeded & 1), 1024));
			{
				FScopeLock Guard(&Feed->Lock);
				float L = 0.f, R = 0.f;
				for (int32 k = 0; Feed->Data.IsValid() && k + 1 < Out.Num(); k += 2)
				{
					if (!Sample(*Feed->Data, Feed->Pos, Feed->bLoop, Feed->Side, L, R)) { break; }
					if (Feed->bStop)
					{
						Feed->Cut -= 100.f / MixRate;
						if (Feed->Cut <= 0.f) { Feed->Data.Reset(); break; }
						L *= Feed->Cut; R *= Feed->Cut;
					}
					Out[k] = (int16)FMath::Clamp(L, -32767.f, 32767.f); Out[k + 1] = (int16)FMath::Clamp(R, -32767.f, 32767.f);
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
	UE_LOG(LogWhiteout, Display, TEXT("Sound ready: %d sounds, %.0f seconds in memory."), Sounds.Num(), GetTotalSeconds());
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

void UWRAudio::SetSide(int32 Channel, float Side)
{
	if (!Feeds.IsValidIndex(Channel)) { return; }
	FScopeLock Guard(&Feeds[Channel]->Lock);
	Feeds[Channel]->Side = FMath::Clamp(Side, -1.f, 1.f);
}

void UWRAudio::PlayOnce(FName Sound, float Volume, float Side)
{
	const TSharedPtr<const FWRSound>* Found = Sounds.Find(Sound);
	if (!Found) { UE_LOG(LogWhiteout, Warning, TEXT("There is no sound '%s'."), *Sound.ToString()); }
	if (!Found || Feeds.Num() < NumChannels) { return; }
	// a free channel, or else the one that is nearest its end
	int32 Channel = Sfx0;
	float Least = MAX_flt;
	for (int32 i = Sfx0; i < NumChannels; ++i)
	{
		FScopeLock Look(&Feeds[i]->Lock);
		const FWRSound* Now = Feeds[i]->Data.Get();
		const float Left = Now ? FMath::Max(0.f, (float)(Now->Pcm.Num() - Feeds[i]->Pos) / Now->Rate) : 0.f;
		if (Left < Least) { Least = Left; Channel = i; }
	}
	FScopeLock Guard(&Feeds[Channel]->Lock);
	Feeds[Channel]->Data = *Found;
	Feeds[Channel]->Pos = 0;
	Feeds[Channel]->bLoop = false;
	Feeds[Channel]->Cut = 1.f; Feeds[Channel]->bStop = false;
	Feeds[Channel]->Side = FMath::Clamp(Side, -1.f, 1.f);
	Level[Channel] = Volume;
	if (Track.IsValid()) { Track->Pos[Channel] = 0.0; }
}

void UWRAudio::StopOnce()
{
	for (int32 Channel = Sfx0; Channel < Feeds.Num(); ++Channel)
	{
		FScopeLock Guard(&Feeds[Channel]->Lock);
		Feeds[Channel]->bStop = true; // in a hundredth of a second, so that it does not click
		if (Track.IsValid()) { Track->Pos[Channel] = 1.e9; }
	}
}

bool UWRAudio::LoadWav(const FString& WavPath, TArray<uint8>& Pcm16, int32& SampleRate, int32& Channels)
{
	TArray<uint8> File;
	if (!FFileHelper::LoadFileToArray(File, *WavPath)) { return false; }
	TArray<int16> Pcm;
	if (!ReadWav(File, Pcm, Channels, SampleRate))
	{
		UE_LOG(LogWhiteout, Warning, TEXT("Voice file is not 16-bit PCM or mono IMA ADPCM WAV, skipped: %s"), *WavPath);
		return false;
	}
	Pcm16.SetNumUninitialized(Pcm.Num() * 2);
	FMemory::Memcpy(Pcm16.GetData(), Pcm.GetData(), Pcm16.Num());
	return true;
}

float UWRAudio::PlayVoice(const FString& WavPath, float Gain, float Pan, float Far)
{
	VoiceGain = Gain;
	TArray<uint8> File;
	int32 Channels = 0, SampleRate = 0;
	if (!VoiceComponent || !LoadWav(WavPath, File, SampleRate, Channels)) { return 0.f; }
	TArray<int16> Pcm;
	Pcm.SetNumUninitialized(File.Num() / 2);
	FMemory::Memcpy(Pcm.GetData(), File.GetData(), Pcm.Num() * 2);
	const float Length = (float)Pcm.Num() / (SampleRate * Channels);
	// a radio, a loudspeaker or somebody behind glass has its own sound already
	const bool bTreated = WavPath.Contains(TEXT("/Radio/")) && !FPaths::GetCleanFilename(WavPath).StartsWith(TEXT("talk_"));
	TailLeft = Channels == 1 && !bTreated ? PutInRoom(Pcm, SampleRate, VoiceRoom, Far, PlaceMuch) : 0.f;
	if (Gain > 1.f)
	{
		// made louder than it was recorded: the peaks are rounded off instead of cut
		for (int16& V : Pcm)
		{
			const float X = V * Gain / 32768.f, A = FMath::Abs(X);
			if (A > 0.6f) { V = (int16)(FMath::Sign(X) * (0.6f + 0.35f * FMath::Tanh((A - 0.6f) / 0.35f)) * 32768.f / Gain); }
		}
	}
	const float Turned = (FMath::Clamp(Pan, -1.f, 1.f) + 1.f) * PI / 4.f, Left = FMath::Cos(Turned) * UE_SQRT_2, Right = FMath::Sin(Turned) * UE_SQRT_2;
	if (Track.IsValid())
	{
		Track->Voice.Reset(); Track->VoicePos = 0.0; Track->VoiceRate = SampleRate; Track->VoiceL = Left; Track->VoiceR = Right;
		for (int32 k = 0; k + Channels <= Pcm.Num(); k += Channels) { Track->Voice.Add(Pcm[k] / 32768.f); }
	}
	if (Channels == 1 && FMath::Abs(Pan) > 0.02f)
	{
		// from where the speaker is
		TArray<int16> Wide; Wide.SetNumUninitialized(Pcm.Num() * 2);
		for (int32 k = 0; k < Pcm.Num(); ++k) { Wide[k * 2] = (int16)FMath::Clamp(Pcm[k] * Left, -32767.f, 32767.f); Wide[k * 2 + 1] = (int16)FMath::Clamp(Pcm[k] * Right, -32767.f, 32767.f); }
		Pcm = MoveTemp(Wide); Channels = 2;
	}
	VoiceComponent->Stop();
	VoiceWave = NewObject<USoundWaveProcedural>(this);
	VoiceWave->SetSampleRate(SampleRate);
	VoiceWave->NumChannels = Channels;
	VoiceWave->Duration = INDEFINITELY_LOOPING_DURATION;
	VoiceWave->SoundGroup = SOUNDGROUP_Voice;
	VoiceWave->bLooping = false;
	VoiceWave->QueueAudio((const uint8*)Pcm.GetData(), Pcm.Num() * sizeof(int16));
	VoiceComponent->SetSound(VoiceWave);
	VoiceComponent->SetVolumeMultiplier(FMath::Max(0.001f, BusVolume[BusMaster] * BusVolume[BusVoice] * VoiceGain));
	VoiceComponent->Play();
	VoiceLeft = Length;
	UE_LOG(LogWhiteout, Display, TEXT("Voice: %s/%s, %.1f s"), *FPaths::GetCleanFilename(FPaths::GetPath(WavPath)), *FPaths::GetCleanFilename(WavPath), VoiceLeft);
	return VoiceLeft;
}

void UWRAudio::StopVoice()
{
	if (VoiceComponent && VoiceLeft + TailLeft > 0.f) { VoiceComponent->Stop(); }
	if (Track.IsValid()) { Track->Voice.Reset(); }
	VoiceLeft = TailLeft = 0.f;
}

void UWRAudio::Tick(float Dt)
{
	if (Components.Num() < NumChannels) { return; }
	if (VoiceLeft > 0.f) { VoiceLeft -= Dt; }
	else if (TailLeft > 0.f) { TailLeft -= Dt; }
	else if (VoiceComponent && VoiceComponent->IsPlaying()) { VoiceComponent->Stop(); }
	Duck = FMath::FInterpTo(Duck, VoiceLeft > 0.f ? DuckTo : 1.f, Dt, VoiceLeft > 0.f ? 5.f : 1.5f); // slowly: a storm that jumps out of the way of every line is a studio

	// the Sleeper's call: the storm, the music and every other sound give way to it at once, and come back slowly
	float Push = 0.f;
	bool bOver[NumChannels] = {};
	for (int32 i = Sfx0; i < NumChannels; ++i)
	{
		FScopeLock Look(&Feeds[i]->Lock);
		const FWRSound* Now = Feeds[i]->Data.Get();
		if (!Now || Now->Over <= 0.f) { continue; }
		bOver[i] = true;
		if (!Feeds[i]->bStop && Feeds[i]->Pos < Now->Pcm.Num()) { Push = FMath::Max(Push, Now->Over * FMath::Min(1.f, Level[i])); }
	}
	Give = FMath::FInterpTo(Give, 1.f - Push, Dt, Push > 0.f ? 6.f : 0.8f);
	for (int32 i = 0; i < NumChannels; ++i) { Way[i] = bOver[i] ? CallLoud : Give; }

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
					const TSharedPtr<const FWRSound>* Found = Sounds.Find(Wanted[i]);
					Feeds[i]->Data = Found ? *Found : nullptr;
					Feeds[i]->Pos = 0;
					Feeds[i]->bLoop = true;
					Current[i] = Wanted[i];
					if (Track.IsValid()) { Track->Pos[i] = 0.0; }
				}
			}
			else { Fade[i] = FMath::Min(1.f, Fade[i] + Dt / 1.2f); }
			Level[i] = FMath::FInterpTo(Level[i], WantedVolume[i], Dt, 2.f);
		}
		const float Bus = i == Music ? BusVolume[BusMusic] : BusVolume[BusEffects];
		Components[i]->SetVolumeMultiplier(FMath::Max(0.001f, BusVolume[BusMaster] * Bus * Duck * Way[i] * Level[i] * Fade[i] * Trim[i]));
	}
	if (Track.IsValid()) { RecordTrack(Dt); }
}

void UWRAudio::RecordTrack(float Dt)
{
	FTrack& R = *Track;
	R.Clock += Dt;
	const int32 From = R.Mix.Num() / 2, Count = (int32)(R.Clock * MixRate) - From;
	if (Count <= 0) { return; }
	R.Mix.AddZeroed(Count * 2);
	for (int32 i = 0; i < NumChannels; ++i)
	{
		const TSharedPtr<const FWRSound> Data = Feeds[i]->Data;
		if (!Data.IsValid()) { continue; }
		const float Gain = BusVolume[BusMaster] * BusVolume[i == Music ? BusMusic : BusEffects] * Duck * Way[i] * Level[i] * Fade[i] * Trim[i] / 32768.f;
		float Left = 0.f, Right = 0.f;
		for (int32 k = 0; k < Count && Sample(*Data, R.Pos[i], i < Sfx0, Feeds[i]->Side, Left, Right); ++k) { R.Mix[2 * (From + k)] += Gain * Left; R.Mix[2 * (From + k) + 1] += Gain * Right; }
	}
	for (int32 k = 0; k < Count && R.VoicePos + 1.0 < R.Voice.Num(); ++k, R.VoicePos += R.VoiceRate / MixRate)
	{
		const int32 At = (int32)R.VoicePos;
		const float V = BusVolume[BusMaster] * BusVolume[BusVoice] * VoiceGain * FMath::Lerp(R.Voice[At], R.Voice[At + 1], (float)(R.VoicePos - At));
		R.Mix[2 * (From + k)] += V * R.VoiceL; R.Mix[2 * (From + k) + 1] += V * R.VoiceR;
	}
	// saved every second, so it is whole however the game ends
	if (R.Mix.Num() - R.Saved < MixRate * 2) { return; }
	R.Saved = R.Mix.Num();
	TArray<uint8> Out;
	const auto Put = [&Out](uint32 V, int32 Bytes) { for (int32 b = 0; b < Bytes; ++b) { Out.Add((uint8)(V >> (8 * b))); } };
	const uint32 Bytes = R.Mix.Num() * 2;
	Put(0x46464952, 4); Put(36 + Bytes, 4); Put(0x45564157, 4); Put(0x20746D66, 4); Put(16, 4); Put(1, 2); Put(2, 2); Put(MixRate, 4); Put(MixRate * 4, 4); Put(4, 2); Put(16, 2); Put(0x61746164, 4); Put(Bytes, 4);
	// a film must not crackle: if anything goes over, the whole of it is turned down
	float Peak = 0.f;
	for (const float V : R.Mix) { Peak = FMath::Max(Peak, FMath::Abs(V)); }
	const float Room = Peak > 0.86f ? 0.86f / Peak : 1.f;
	for (const float V : R.Mix) { Put((uint16)(int16)(FMath::Clamp(V * Room, -1.f, 1.f) * 32000.f), 2); }
	FFileHelper::SaveArrayToFile(Out, *R.File);
}
