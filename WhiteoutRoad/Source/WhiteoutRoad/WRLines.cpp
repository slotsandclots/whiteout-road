#include "WRLines.h"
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

	bool PlayerSpeaks(const FString& Text)
	{
		const FString Lower = Text.ToLower();
		static const TCHAR* Verbs[] = { TEXT("you say"), TEXT("you tell"), TEXT("you ask"), TEXT("you call"), TEXT("you shout"), TEXT("you whisper"), TEXT("you answer") };
		for (const TCHAR* V : Verbs) { if (Lower.Contains(V)) { return true; } }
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

FString WRLines::TemplateSpeaker(const FString& Template, const TMap<FString, FString>& Names)
{
	const TArray<FString> Who = Mentioned(Template, Names);
	static const TCHAR* Tokens[] = { TEXT("{actor}"), TEXT("{other}"), TEXT("{random}"), TEXT("{medic}"), TEXT("{dead}") };
	int32 People = 0;
	for (const TCHAR* T : Tokens) { if (Template.Contains(T)) { ++People; } }
	if (Who.Num() == 1 && People == 0) { return Who[0]; }
	if (Who.Num() == 0 && People == 1 && Template.Contains(TEXT("{actor}"))) { return TEXT("actor"); }
	if (Who.Num() == 0 && People == 0 && PlayerSpeaks(Template)) { return TEXT("player"); }
	return TEXT("unknown");
}

TArray<FWRLine> WRLines::Split(const FString& Final, const FString& Template, const TMap<FString, FString>& Names)
{
	TArray<FString> Pieces, TPieces;
	TArray<bool> Quoted, TQuoted;
	Cut(Final, Pieces, Quoted);
	if (!Template.IsEmpty()) { Cut(Template, TPieces, TQuoted); }
	const bool bAligned = TPieces.Num() == Pieces.Num();

	const TArray<FString> Who = Mentioned(Final, Names);
	FString QuoteSpeaker = TEXT("unknown");
	if (Who.Num() == 1) { QuoteSpeaker = Who[0]; }
	else if (Who.Num() == 0 && PlayerSpeaks(Final)) { QuoteSpeaker = TEXT("player"); }

	TArray<FWRLine> Out;
	for (int32 i = 0; i < Pieces.Num(); ++i)
	{
		FWRLine L;
		L.Text = Pieces[i];
		L.bDialogue = Quoted[i];
		L.Speaker = L.bDialogue ? QuoteSpeaker : FString(TEXT("narrator"));
		const FString& Source = bAligned ? TPieces[i] : Pieces[i];
		L.bTokens = bAligned && Source.Contains(TEXT("{"));
		L.Id = Hash((L.bDialogue ? TEXT("D|") : TEXT("N|")) + Source);
		if (L.bTokens) { L.Variant = Hash(L.Text); }
		const TArray<FString> LineWho = Mentioned(L.Text, Names);
		if (L.bDialogue && Names.FindKey(L.Speaker)) { L.About = L.Speaker; }
		else if (LineWho.Num() == 1) { L.About = LineWho[0]; }
		Out.Add(L);
	}
	return Out;
}

FString WRLines::FindVoiceFile(const FWRLine& Line)
{
	const FString Dir = FPaths::Combine(FPaths::ProjectContentDir(), TEXT("Audio"), TEXT("VO"), Line.Speaker);
	if (!Line.Variant.IsEmpty())
	{
		const FString WithVariant = FPaths::Combine(Dir, Line.Id + TEXT("_") + Line.Variant + TEXT(".wav"));
		if (IFileManager::Get().FileExists(*WithVariant)) { return WithVariant; }
	}
	const FString Plain = FPaths::Combine(Dir, Line.Id + TEXT(".wav"));
	return IFileManager::Get().FileExists(*Plain) ? Plain : FString();
}
