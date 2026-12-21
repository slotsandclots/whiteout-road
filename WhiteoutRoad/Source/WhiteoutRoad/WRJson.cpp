#include "WRJson.h"
#include "Misc/FileHelper.h"

const FWRJ& FWRJ::Null()
{
	static const FWRJ NullValue;
	return NullValue;
}

namespace
{
	struct FWRJsonParser
	{
		const TCHAR* P;
		const TCHAR* End;
		bool bOk = true;

		void SkipWs() { while (P < End && (*P == ' ' || *P == '\t' || *P == '\n' || *P == '\r' || *P == 0xFEFF)) { ++P; } }
		bool Eat(TCHAR C) { SkipWs(); if (P < End && *P == C) { ++P; return true; } return false; }
		bool Lit(const TCHAR* Word)
		{
			const int32 L = FCString::Strlen(Word);
			if (End - P >= L && FCString::Strncmp(P, Word, L) == 0) { P += L; return true; }
			return false;
		}

		FString ParseString()
		{
			FString Out;
			if (!Eat('"')) { bOk = false; return Out; }
			while (P < End && *P != '"')
			{
				TCHAR C = *P++;
				if (C == '\\' && P < End)
				{
					const TCHAR E = *P++;
					switch (E)
					{
					case 'n': Out.AppendChar('\n'); break;
					case 't': Out.AppendChar('\t'); break;
					case 'r': Out.AppendChar('\r'); break;
					case 'b': Out.AppendChar('\b'); break;
					case 'f': Out.AppendChar('\f'); break;
					case 'u':
					{
						uint32 Code = 0;
						for (int32 i = 0; i < 4 && P < End; ++i)
						{
							Code = Code * 16 + (uint32)FParse::HexDigit(*P++);
						}
						Out.AppendChar((TCHAR)Code);
						break;
					}
					default: Out.AppendChar(E); break;
					}
				}
				else
				{
					Out.AppendChar(C);
				}
			}
			if (P >= End) { bOk = false; return Out; }
			++P;
			return Out;
		}

		void ParseValue(FWRJ& V)
		{
			SkipWs();
			if (P >= End) { bOk = false; return; }
			const TCHAR C = *P;
			if (C == '{')
			{
				++P; V.Type = FWRJ::EType::Obj;
				if (Eat('}')) { return; }
				while (bOk)
				{
					SkipWs();
					FString Key = ParseString();
					if (!bOk || !Eat(':')) { bOk = false; return; }
					V.Keys.Add(MoveTemp(Key));
					ParseValue(V.Vals.AddDefaulted_GetRef());
					if (Eat(',')) { continue; }
					if (Eat('}')) { return; }
					bOk = false;
				}
			}
			else if (C == '[')
			{
				++P; V.Type = FWRJ::EType::Arr;
				if (Eat(']')) { return; }
				while (bOk)
				{
					ParseValue(V.Arr.AddDefaulted_GetRef());
					if (Eat(',')) { continue; }
					if (Eat(']')) { return; }
					bOk = false;
				}
			}
			else if (C == '"')
			{
				V.Type = FWRJ::EType::Str; V.Str = ParseString();
			}
			else if (Lit(TEXT("true"))) { V.Type = FWRJ::EType::Bool; V.bVal = true; }
			else if (Lit(TEXT("false"))) { V.Type = FWRJ::EType::Bool; V.bVal = false; }
			else if (Lit(TEXT("null"))) { V.Type = FWRJ::EType::Null; }
			else
			{
				const TCHAR* Start = P;
				while (P < End && (FChar::IsDigit(*P) || *P == '-' || *P == '+' || *P == '.' || *P == 'e' || *P == 'E')) { ++P; }
				if (P == Start) { bOk = false; return; }
				V.Type = FWRJ::EType::Num;
				V.Num = FCString::Atod(*FString::ConstructFromPtrSize(Start, (int32)(P - Start)));
			}
		}
	};
}

bool FWRJ::Parse(const FString& Text, FWRJ& Out)
{
	Out = FWRJ();
	FWRJsonParser Parser{ *Text, *Text + Text.Len() };
	Parser.ParseValue(Out);
	Parser.SkipWs();
	if (!Parser.bOk || Parser.P != Parser.End)
	{
		Out = FWRJ();
		return false;
	}
	return true;
}

bool FWRJ::Load(const FString& Path, FWRJ& Out)
{
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		Out = FWRJ();
		return false;
	}
	return Parse(Text, Out);
}

const FWRJ& FWRJ::operator[](const TCHAR* Key) const
{
	for (int32 i = 0; i < Keys.Num(); ++i)
	{
		if (Keys[i].Equals(Key, ESearchCase::CaseSensitive)) { return Vals[i]; }
	}
	return Null();
}

bool FWRJ::Has(const TCHAR* Key) const
{
	for (const FString& K : Keys)
	{
		if (K.Equals(Key, ESearchCase::CaseSensitive)) { return true; }
	}
	return false;
}

bool FWRJ::Truthy() const
{
	switch (Type)
	{
	case EType::Null: return false;
	case EType::Bool: return bVal;
	case EType::Num: return Num != 0.0;
	case EType::Str: return !Str.IsEmpty();
	default: return true;
	}
}

bool FWRJ::Includes(const FString& Value) const
{
	for (const FWRJ& V : Arr)
	{
		if (V.Type == EType::Str && V.Str.Equals(Value, ESearchCase::CaseSensitive)) { return true; }
	}
	return false;
}

const FWRJ& FWRJ::FindId(const FString& Id) const
{
	for (const FWRJ& V : Arr)
	{
		if (V[TEXT("id")].Str.Equals(Id, ESearchCase::CaseSensitive)) { return V; }
	}
	return Null();
}

TArray<FString> FWRJ::Strings() const
{
	TArray<FString> Out;
	for (const FWRJ& V : Arr) { Out.Add(V.Str); }
	return Out;
}
