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
 *  - Speaker is "narrator", "player", a companion id, or "unknown" when the text does not say who is talking.
 */
struct FWRLine
{
	FString Speaker;
	FString Text;
	FString Id;
	FString Variant;
	/** A companion the line is about, when there is exactly one; empty otherwise. Used to aim the camera. */
	FString About;
	bool bDialogue = false;
	bool bTokens = false;
};

namespace WRLines
{
	/** Eight hex digits, the same on every machine. */
	FString Hash(const FString& Text);

	/** Cuts a paragraph into pieces: quoted speech on its own, narration a sentence or two at a time. */
	void Cut(const FString& Paragraph, TArray<FString>& OutPieces, TArray<bool>& OutQuoted);

	/**
	 * Final: the paragraph as shown. Template: the same paragraph from the data file with its {tokens}, or empty.
	 * Names: lower-case short name -> companion id.
	 */
	TArray<FWRLine> Split(const FString& Final, const FString& Template, const TMap<FString, FString>& Names);

	/** For the export: who speaks the quotes of a paragraph still holding its {tokens}. May return "actor". */
	FString TemplateSpeaker(const FString& Template, const TMap<FString, FString>& Names);

	/** <ProjectContent>/Audio/VO/<speaker>/<id>[_variant].wav if one exists, else empty. */
	FString FindVoiceFile(const FWRLine& Line);
}
