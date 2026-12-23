#pragma once

#include "CoreMinimal.h"

/**
 * One subtitle line: a sentence or two of narration, or one piece of quoted speech.
 *
 * Voice files live at Content/Audio/VO/<Speaker>/<Id>.wav.
 *  - Id is a hash of the line as written in the data files, BEFORE names are filled in, so it stays the same
 *    whoever the line is about. Narration and dialogue with the same words get different ids.
 *  - A line whose words change at runtime ({actor}, {names}, ...) also has a Variant: a hash of the final words.
 *    The game looks for <Id>_<Variant>.wav first, then <Id>.wav.
 *  - Speaker is "narrator", "player", a companion id, a stranger from config.json "speakers", or "unknown" when the text does not say who is talking.
 *  - A paragraph marked "@walt Words." is one line, spoken by that person, with the id of the words alone. "# Words." is silent.
 */
struct FWRScreen;

struct FWRLine
{
	FString Speaker;
	FString Text;
	FString Id;
	FString Variant;
	/** The same line as written in the data file, names not yet filled in; empty if it could not be traced. */
	FString Source;
	/** A companion the line is about, when there is exactly one; empty otherwise. Used to aim the camera. */
	FString About;
	bool bDialogue = false;
	bool bTokens = false;
	/** A status read-out ("You: hungry", "Weather: Storm.", "[+4 fuel]"): shown as text, never voiced, no id. */
	bool bReadout = false;
};

namespace WRLines
{
	/** Place names from the map, so a line that only differs by where you are keeps one id. Set once at startup. */
	void SetPlaces(const TArray<FString>& Names);

	/** The words of a paragraph without its mark. OutSpeaker: who says it, "#" if it is silent, empty if it had no mark. */
	FString Unmark(const FString& Paragraph, FString& OutSpeaker);

	/** Eight hex digits, the same on every machine. */
	FString Hash(const FString& Text);

	/** Cuts a paragraph into pieces: quoted speech on its own, narration a sentence or two at a time. */
	void Cut(const FString& Paragraph, TArray<FString>& OutPieces, TArray<bool>& OutQuoted);

	/**
	 * Final: the paragraph as shown. Template: the same paragraph from the data file with its {tokens}, or empty.
	 * Names: lower-case short name -> companion id.
	 */
	TArray<FWRLine> Split(const FString& Final, const FString& Template, const TMap<FString, FString>& Names);

	/**
	 * What the ending reads aloud at each step: 0 is the opening paragraphs, then one step per piece that the
	 * ending screen brings in (each epilogue, the last word). Empty for a step with no words: the ledger is read, not heard.
	 */
	TArray<FString> EndingParas(const FWRScreen& S, int32 Step);
	int32 EndingSteps(const FWRScreen& S);

	/** <ProjectContent>/Audio/VO/<speaker>/<id>[_variant].wav if one exists, else empty. */
	FString FindVoiceFile(const FWRLine& Line);
}
