#include "WRLines.h"
#include "WRScreen.h"
#include "HAL/FileManager.h"
#include "Misc/Paths.h"

namespace
{
	bool IsWordChar(TCHAR C) { return FChar::IsAlnum(C) || C == TEXT('_'); }

	bool HasWord(const FString& Lower, const FString& Word)
	{
		int32 From = 0;
		while (true)
		{
			const int32 At = Lower.Find(Word, ESearchCase::CaseSensitive, ESearchDir::FromStart, From);
			if (At == INDEX_NONE) { return false; }
			const bool bLeft = At == 0 || !IsWordChar(Lower[At - 1]);
			const bool bRight = At + Word.Len() >= Lower.Len() || !IsWordChar(Lower[At + Word.Len()]);
			if (bLeft && bRight) { return true; }
			From = At + 1;
		}
	}

	/** Companion ids named in the text. */
	TArray<FString> Mentioned(const FString& Text, const TMap<FString, FString>& Names)
	{
		const FString Lower = Text.ToLower();
		TArray<FString> Out;
		for (const TPair<FString, FString>& N : Names) { if (HasWord(Lower, N.Key)) { Out.AddUnique(N.Value); } }
		return Out;
	}

	TArray<FString> GPlaces;

	/** Replaces whole-word occurrences. Returns true if anything was replaced. */
	bool ReplaceWord(FString& Text, const FString& Word, const TCHAR* With)
	{
		bool bAny = false;
		int32 From = 0;
		while (true)
		{
			const int32 At = Text.Find(Word, ESearchCase::CaseSensitive, ESearchDir::FromStart, From);
			if (At == INDEX_NONE) { return bAny; }
			const bool bLeft = At == 0 || !IsWordChar(Text[At - 1]);
			const bool bRight = At + Word.Len() >= Text.Len() || !IsWordChar(Text[At + Word.Len()]);
			if (bLeft && bRight) { Text = Text.Left(At) + With + Text.Mid(At + Word.Len()); bAny = true; From = At + 1; }
			else { From = At + 1; }
		}
	}

	/**
	 * A line the game put together itself (not one paragraph of a data file): take out what changes from run to
	 * run, so "Dale is worse this morning." and "Mara is worse this morning." are one line with two wordings.
	 */
	FString Pattern(const FString& Line, const TMap<FString, FString>& Names, bool& bOutChanged)
	{
		FString P = Line;
		bOutChanged = false;
		for (const FString& Place : GPlaces) { bOutChanged |= ReplaceWord(P, Place, TEXT("{place}")); }
		for (const TPair<FString, FString>& N : Names) { bOutChanged |= ReplaceWord(P, N.Key.Left(1).ToUpper() + N.Key.Mid(1), TEXT("{name}")); }
		FString Out;
		for (int32 i = 0; i < P.Len(); ++i)
		{
			if (FChar::IsDigit(P[i]) && (i == 0 || !FChar::IsAlpha(P[i - 1])))
			{
				while (i + 1 < P.Len() && FChar::IsDigit(P[i + 1])) { ++i; }
				Out += TEXT("{n}"); bOutChanged = true;
			}
			else { Out.AppendChar(P[i]); }
		}
		return Out;
	}

	/** "You: hurt, hungry", "Weather: Storm.", "Seats left: 2. Still on the slope: ...", "[+4 fuel]" */
	bool IsReadout(const FString& Line)
	{
		if (Line.StartsWith(TEXT("["))) { return true; }
		if (Line.Contains(TEXT(" \u00B7 "))) { return true; }
		const int32 Colon = Line.Find(TEXT(": "));
		if (Colon == INDEX_NONE || Colon > 22) { return false; }
		int32 Spaces = 0;
		for (int32 i = 0; i < Colon; ++i)
		{
			if (Line[i] == TEXT(' ')) { ++Spaces; }
			else if (!FChar::IsAlpha(Line[i])) { return false; }
		}
		return Spaces <= 2;
	}

	/** "you say" in the narration. Looks outside the quotes only: a stranger may well say "I'd rather you asked." */
	bool PlayerSpeaks(const TArray<FString>& Pieces, const TArray<bool>& Quoted)
	{
		static const TCHAR* Verbs[] = { TEXT("you say"), TEXT("you tell"), TEXT("you ask"), TEXT("you call"), TEXT("you shout"), TEXT("you whisper"), TEXT("you answer") };
		for (int32 i = 0; i < Pieces.Num(); ++i)
		{
			if (Quoted[i]) { continue; }
			const FString Lower = Pieces[i].ToLower();
			for (const TCHAR* V : Verbs) { if (Lower.Contains(V)) { return true; } }
		}
		return false;
	}

	/** "All right," you say. {actor} nods: the words right after the quote say it is yours, whoever else is named. */
	bool PlayerTag(const FString& Next)
	{
		static const TCHAR* Verbs[] = { TEXT("you say"), TEXT("you tell"), TEXT("you ask"), TEXT("you call"), TEXT("you shout"), TEXT("you whisper"), TEXT("you answer") };
		for (const TCHAR* V : Verbs) { if (Next.StartsWith(V, ESearchCase::CaseSensitive)) { return true; } }
		return false;
	}

	void CutSentences(const FString& Text, int32 MaxLen, TArray<FString>& Out)
	{
		TArray<FString> Sentences;
		int32 Start = 0;
		for (int32 i = 0; i < Text.Len(); ++i)
		{
			const TCHAR C = Text[i];
			const bool bEnd = (C == TEXT('.') || C == TEXT('!') || C == TEXT('?')) && (i + 1 >= Text.Len() || (Text[i + 1] == TEXT(' ') && (i + 2 >= Text.Len() || !FChar::IsLower(Text[i + 2]))));
			if (bEnd)
			{
				Sentences.Add(Text.Mid(Start, i + 1 - Start).TrimStartAndEnd());
				Start = i + 1;
			}
		}
		if (Start < Text.Len()) { Sentences.Add(Text.Mid(Start).TrimStartAndEnd()); }
		FString Cur;
		for (const FString& S : Sentences)
		{
			if (S.IsEmpty()) { continue; }
			if (!Cur.IsEmpty() && Cur.Len() + 1 + S.Len() > MaxLen) { Out.Add(Cur); Cur.Reset(); }
			Cur = Cur.IsEmpty() ? S : Cur + TEXT(" ") + S;
		}
		if (!Cur.IsEmpty()) { Out.Add(Cur); }
	}
}

void WRLines::SetPlaces(const TArray<FString>& Names)
{
	GPlaces = Names;
	// longest first, so "Harlow Farm Road" is taken before any shorter name inside it
	GPlaces.Sort([](const FString& A, const FString& B) { return A.Len() > B.Len(); });
}

FString WRLines::Unmark(const FString& Paragraph, FString& OutSpeaker)
{
	OutSpeaker.Reset();
	if (Paragraph.StartsWith(TEXT("# "))) { OutSpeaker = TEXT("#"); return Paragraph.Mid(2); }
	const int32 Space = Paragraph.StartsWith(TEXT("@")) ? Paragraph.Find(TEXT(" ")) : INDEX_NONE;
	if (Space == INDEX_NONE) { return Paragraph; }
	OutSpeaker = Paragraph.Mid(1, Space - 1);
	return Paragraph.Mid(Space + 1);
}

FString WRLines::Hash(const FString& Text)
{
	// FNV-1a over UTF-8, so a script in any language can produce the same ids.
	const FTCHARToUTF8 Utf8(*Text);
	uint32 H = 2166136261u;
	for (int32 i = 0; i < Utf8.Length(); ++i) { H ^= (uint8)Utf8.Get()[i]; H *= 16777619u; }
	return FString::Printf(TEXT("%08x"), H);
}

void WRLines::Cut(const FString& Paragraph, TArray<FString>& OutPieces, TArray<bool>& OutQuoted)
{
	int32 Start = 0;
	bool bIn = false;
	auto Flush = [&](int32 End, bool bQuoted)
	{
		const FString Piece = Paragraph.Mid(Start, End - Start).TrimStartAndEnd();
		if (Piece.IsEmpty()) { return; }
		if (bQuoted) { OutPieces.Add(TEXT("\"") + Piece + TEXT("\"")); OutQuoted.Add(true); }
		else
		{
			TArray<FString> Parts;
			CutSentences(Piece, 150, Parts);
			for (const FString& P : Parts) { OutPieces.Add(P); OutQuoted.Add(false); }
		}
	};
	for (int32 i = 0; i < Paragraph.Len(); ++i)
	{
		if (Paragraph[i] != TEXT('"')) { continue; }
		Flush(i, bIn);
		Start = i + 1;
		bIn = !bIn;
	}
	Flush(Paragraph.Len(), false);
}

TArray<FWRLine> WRLines::Split(const FString& Final, const FString& Template, const TMap<FString, FString>& Names)
{
	FString Marked;
	const FString Words = Unmark(Final, Marked);
	if (!Marked.IsEmpty())
	{
		FWRLine L;
		L.Text = Words;
		L.bReadout = Marked == TEXT("#");
		if (!L.bReadout)
		{
			// one line, one recording: whole, in the voice of whoever it is marked with
			L.Speaker = Marked;
			L.bDialogue = true;
			L.Source = Template.IsEmpty() ? Words : Template;
			L.bTokens = L.Source.Contains(TEXT("{"));
			L.Id = Hash(TEXT("D|") + L.Source);
			if (L.bTokens) { L.Variant = Hash(L.Text); }
			const TArray<FString> Of = Mentioned(L.Text, Names);
			if (Names.FindKey(Marked)) { L.About = Marked; }
			else if (Of.Num() == 1) { L.About = Of[0]; }
		}
		return { L };
	}
	TArray<FString> Pieces, TPieces;
	TArray<bool> Quoted, TQuoted;
	Cut(Final, Pieces, Quoted);
	if (!Template.IsEmpty()) { Cut(Template, TPieces, TQuoted); }
	const bool bAligned = TPieces.Num() == Pieces.Num();

	const TArray<FString> Who = Mentioned(Final, Names);
	FString QuoteSpeaker = TEXT("unknown");
	if (Who.Num() == 1) { QuoteSpeaker = Who[0]; }
	else if (Who.Num() == 0 && PlayerSpeaks(Pieces, Quoted)) { QuoteSpeaker = TEXT("player"); }

	TArray<FWRLine> Out;
	for (int32 i = 0; i < Pieces.Num(); ++i)
	{
		FWRLine L;
		L.Text = Pieces[i];
		L.bDialogue = Quoted[i];
		L.Speaker = L.bDialogue ? QuoteSpeaker : FString(TEXT("narrator"));
		if (L.bDialogue && i + 1 < Pieces.Num() && !Quoted[i + 1] && PlayerTag(Pieces[i + 1])) { L.Speaker = TEXT("player"); }
		L.bReadout = !L.bDialogue && IsReadout(L.Text);
		if (!L.bReadout)
		{
			bool bChanged = false;
			const FString Source = bAligned ? TPieces[i] : Pattern(Pieces[i], Names, bChanged);
			L.bTokens = bAligned ? Source.Contains(TEXT("{")) : bChanged;
			L.Id = Hash((L.bDialogue ? TEXT("D|") : TEXT("N|")) + Source);
			L.Source = Source;
			if (L.bTokens) { L.Variant = Hash(L.Text); }
		}
		const TArray<FString> LineWho = Mentioned(L.Text, Names);
		if (L.bDialogue && Names.FindKey(L.Speaker)) { L.About = L.Speaker; }
		else if (LineWho.Num() == 1) { L.About = LineWho[0]; }
		Out.Add(L);
	}
	return Out;
}

int32 WRLines::EndingSteps(const FWRScreen& S)
{
	return 1 + 1 + S.Ledger.Num() + (S.Epilogues.Num() ? 1 + S.Epilogues.Num() : 0) + (S.PlayerText.IsEmpty() ? 0 : 1) + (S.Road.Num() ? 1 + S.Road.Num() : 0) + 1;
}

TArray<FString> WRLines::EndingParas(const FWRScreen& S, int32 Step)
{
	TArray<FString> Out;
	if (Step == 0) { Out.Append(S.Paras); Out.Append(S.BadParas); return Out; }
	int32 i = Step - 2 - S.Ledger.Num();
	if (i < 0) { return Out; } // the ledger: names on the page, nobody says them
	auto Take = [&Out](const FString& Text) { TArray<FString> Parts; Text.ParseIntoArray(Parts, TEXT("\n")); Out.Append(Parts); };
	if (S.Epilogues.Num())
	{
		if (i == 0) { return Out; }
		--i;
		if (i < S.Epilogues.Num()) { Take(S.Epilogues[i].Text); return Out; }
		i -= S.Epilogues.Num();
	}
	if (!S.PlayerText.IsEmpty() && i == 0) { Take(S.PlayerText); }
	return Out;
}

FString WRLines::FindVoiceFile(const FWRLine& Line)
{
	if (Line.Id.IsEmpty()) { return FString(); }
	const FString Dir = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("VO"), Line.Speaker);
	if (!Line.Variant.IsEmpty())
	{
		const FString WithVariant = FPaths::Combine(Dir, Line.Id + TEXT("_") + Line.Variant + TEXT(".wav"));
		if (IFileManager::Get().FileExists(*WithVariant)) { return WithVariant; }
	}
	const FString Plain = FPaths::Combine(Dir, Line.Id + TEXT(".wav"));
	return IFileManager::Get().FileExists(*Plain) ? Plain : FString();
}
