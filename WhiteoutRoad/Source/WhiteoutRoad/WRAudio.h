#pragma once

#include "CoreMinimal.h"
#include "UObject/Object.h"
#include "WRAudio.generated.h"

class UAudioComponent;
class USoundWaveProcedural;

/** One sound in memory: mono, with how loud and how wide it is played. */
struct FWRSound
{
	TArray<int16> Pcm;
	int32 Rate = 22050;
	float Gain = 1.f, Wide = 0.f;
	/** How far everything else gives way while this is heard: 0 not at all, 1 to silence. */
	float Over = 0.f;
};

/** What one channel is playing. Shared with the audio thread, so it is only swapped under the lock. */
struct FWRChannelFeed
{
	FCriticalSection Lock;
	TSharedPtr<const FWRSound> Data;
	double Pos = 0.0;
	bool bLoop = false;
	/** -1 from the left, 1 from the right. */
	float Side = 0.f;
	/** Being stopped: what is left of it. */
	bool bStop = false;
	float Cut = 1.f;
};

/**
 * All sound in the game. The storm, the engines, the steps, the crash and the music are small mono files in Content/Audio/Sfx,
 * made by tools/sound; a few more are made in code by the intros and the moments (Add). Which sound belongs to which place is data/sound.json.
 *
 * Four buses (master, music, effects, voice). Music and effects duck while a voice line plays.
 */
UCLASS()
class WHITEOUTROAD_API UWRAudio : public UObject
{
	GENERATED_BODY()

public:
	enum { Wind = 0, Bed = 1, Extra = 2, Music = 3, Sfx0 = 4, NumChannels = 10 };
	enum { BusMaster = 0, BusMusic = 1, BusEffects = 2, BusVoice = 3 };

	void Init(AActor* Owner);
	void Tick(float Dt);

	/** Cross-fades the channel to a looping sound. An empty name fades it out. */
	void SetLoop(int32 Channel, FName Sound, float Volume);
	/** Where a loop is heard from: -1 from the left, 1 from the right. */
	void SetSide(int32 Channel, float Side);
	/** Plays a sound once on the next free effects channel. Side: -1 from the left, 1 from the right. */
	void PlayOnce(FName Sound, float Volume = 1.f, float Side = 0.f);
	/** Plays a 16-bit PCM WAV from disk as a voice line. Far: metres from the camera. Returns its length in seconds, 0 if it could not be played. */
	float PlayVoice(const FString& WavPath, float Gain = 1.f, float Pan = 0.f, float Far = 1.6f);
	/** The place voices are heard in from the next line on: "car", "bus", "room", "hall", "out", or none to leave the recordings as they are. */
	void SetVoiceRoom(FName Room) { VoiceRoom = Room; }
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
	/** Adds a sound made elsewhere, 22 kHz mono, scaled so that its loudest moment is Peak. Ignored if there is a file of that name. */
	void Add(FName Name, TArray<float>& Samples, float Peak);

	/** The debug menu: how loud one channel is, 1 as it was made, and what is left of everything else while somebody speaks. */
	void SetTrim(int32 Channel, float Volume) { Trim[Channel] = Volume; }
	float DuckTo = 0.55f;
	/** The debug menu: how loud the Sleeper's call is, and with it every sound that others give way to. */
	float CallLoud = 1.f;
	/** How much of the place is heard on voices: 1 as it was made, 0 the recordings as they are. */
	float PlaceMuch = 1.f;
	/** Everything back at full strength at once, for a blow that lands right after a line. */
	void LiftDuck() { Duck = 1.f; }

private:
	UPROPERTY(Transient) TArray<TObjectPtr<UAudioComponent>> Components;
	UPROPERTY(Transient) TArray<TObjectPtr<USoundWaveProcedural>> Waves;
	UPROPERTY(Transient) TObjectPtr<UAudioComponent> VoiceComponent;
	UPROPERTY(Transient) TObjectPtr<USoundWaveProcedural> VoiceWave;

	TMap<FName, TSharedPtr<const FWRSound>> Sounds;
	TArray<TSharedPtr<FWRChannelFeed>> Feeds;
	FName Current[NumChannels];
	FName Wanted[NumChannels];
	float WantedVolume[NumChannels] = {};
	float Level[NumChannels] = {};
	float Fade[NumChannels] = {};
	float BusVolume[4] = { 0.9f, 0.7f, 0.8f, 1.f };
	float Trim[NumChannels] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f };
	float Duck = 1.f;
	/** What a sound that is over the others leaves of each channel, and of all but itself. */
	float Way[NumChannels] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f };
	float Give = 1.f;
	float VoiceLeft = 0.f;
	/** How long the place goes on ringing after the line. */
	float TailLeft = 0.f;
	FName VoiceRoom;
	float VoiceGain = 1.f;

	/** -WRSoundTrack=<file.wav>: writes everything that is played to a file, on the game's own clock. For videos recorded with -dumpmovie. */
	struct FTrack { FString File; TArray<float> Mix; double Clock = 0.0; double Pos[NumChannels] = {}; TArray<float> Voice; float VoiceRate = 1.f, VoiceL = 1.f, VoiceR = 1.f; double VoicePos = 0.0; int32 Saved = 0; };
	TSharedPtr<FTrack> Track;
	void RecordTrack(float Dt);

	void LoadSounds();
};
