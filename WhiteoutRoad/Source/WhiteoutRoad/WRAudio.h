#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WRAudio.generated.h"

class UAudioComponent;
class USoundWaveProcedural;

/** What one channel is playing. Shared with the audio thread, so it is only swapped under the lock. */
struct FWRChannelFeed
{
	FCriticalSection Lock;
	TSharedPtr<const TArray<int16>> Data;
	int32 Pos = 0;
	bool bLoop = false;
};

/**
 * All sound in the game. Nothing is loaded from disk except voice lines: every effect and every piece of
 * music is synthesised into memory when the game starts (about 4 MB of 22 kHz mono), so the project ships no audio assets.
 *
 * Four buses (master, music, effects, voice). Music and effects duck while a voice line plays.
 */
UCLASS()
class WHITEOUTROAD_API UWRAudio : public UObject
{
	GENERATED_BODY()

public:
	enum { Wind = 0, Bed = 1, Extra = 2, Music = 3, Sfx0 = 4, Sfx1 = 5, Sfx2 = 6, NumChannels = 7 };
	enum { BusMaster = 0, BusMusic = 1, BusEffects = 2, BusVoice = 3 };

	void Init(AActor* Owner);
	void Tick(float Dt);

	/** Cross-fades the channel to a looping sound. An empty name fades it out. */
	void SetLoop(int32 Channel, FName Sound, float Volume);
	/** Plays a sound once on the next free effects channel. */
	void PlayOnce(FName Sound, float Volume = 1.f);
	/** Plays a 16-bit PCM WAV from disk as a voice line. Returns its length in seconds, 0 if it could not be played. */
	float PlayVoice(const FString& WavPath, float Gain = 1.f, float Pan = 0.f);
	/** Reads a voice file (16-bit PCM or mono IMA ADPCM) as 16-bit samples. */
	static bool LoadWav(const FString& WavPath, TArray<uint8>& Pcm16, int32& SampleRate, int32& Channels);
	void StopVoice();
	/** Cuts off whatever PlayOnce is still playing. */
	void StopOnce();
	bool IsVoicePlaying() const { return VoiceLeft > 0.f; }

	float GetBus(int32 Bus) const { return BusVolume[Bus]; }
	void SetBus(int32 Bus, float Volume);
	int32 GetSoundCount() const { return Sounds.Num(); }
	float GetTotalSeconds() const;
	bool HasSound(FName Name) const { return Sounds.Contains(Name); }
	/** Adds a sound made elsewhere, 22 kHz mono, scaled so that its loudest moment is Peak. */
	void Add(FName Name, TArray<float>& Samples, float Peak);

	/** The debug menu: how loud one channel is, 1 as it was made, and what is left of everything else while somebody speaks. */
	void SetTrim(int32 Channel, float Volume) { Trim[Channel] = Volume; }
	float DuckTo = 0.4f;

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Components;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundWaveProcedural>> Waves;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> VoiceComponent;
	UPROPERTY(Transient) TObjectPtr<USoundWaveProcedural> VoiceWave;

	TMap<FName, TSharedPtr<const TArray<int16>>> Sounds;
	TArray<TSharedPtr<FWRChannelFeed>> Feeds;
	FName Current[NumChannels];
	FName Wanted[NumChannels];
	float WantedVolume[NumChannels] = {};
	float Level[NumChannels] = {};
	float Fade[NumChannels] = {};
	float BusVolume[4] = { 0.9f, 0.7f, 0.8f, 1.f };
	float Trim[NumChannels] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f };
	float Duck = 1.f;
	float VoiceLeft = 0.f;
	float VoiceGain = 1.f;
	int32 NextSfx = 0;

	/** -WRSoundTrack=<file.wav>: writes everything that is played to a file, on the game's own clock. For videos recorded with -dumpmovie. */
	struct FTrack { FString File; TArray<float> Mix; double Clock = 0.0; int32 Pos[NumChannels] = {}; TArray<float> Voice; float VoiceRate = 1.f, VoiceL = 1.f, VoiceR = 1.f; double VoicePos = 0.0; int32 Saved = 0; };
	TSharedPtr<FTrack> Track;
	void RecordTrack(float Dt);

	void Generate();
};
