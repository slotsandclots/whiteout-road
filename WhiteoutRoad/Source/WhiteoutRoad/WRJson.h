#pragma once

#include "CoreMinimal.h"

/**
 * A small read-only JSON tree that keeps object keys in file order.
 * The rules are a port of reference/engine.js, which reads the data as plain JS objects;
 * this type lets the C++ read the same data the same way (D["config"]["rations"]["weakAt"].I()).
 * Missing keys and out-of-range indices return a shared Null node, like `undefined` in JS.
 */
struct FWRJ
{
	enum class EType : uint8 { Null, Bool, Num, Str, Arr, Obj };

	EType Type = EType::Null;
	bool bVal = false;
	double Num = 0.0;
	FString Str;
	TArray<FWRJ> Arr;
	TArray<FString> Keys;
	TArray<FWRJ> Vals;

	static const FWRJ& Null();

	/** Parses a JSON text. Returns false and leaves Out as Null on a syntax error. */
	static bool Parse(const FString& Text, FWRJ& Out);
	/** Loads and parses a UTF-8 JSON file. */
	static bool Load(const FString& Path, FWRJ& Out);

	const FWRJ& operator[](const TCHAR* Key) const;
	const FWRJ& operator[](const FString& Key) const { return (*this)[*Key]; }
	const FWRJ& operator[](int32 Index) const { return Arr.IsValidIndex(Index) ? Arr[Index] : Null(); }

	bool Has(const TCHAR* Key) const;
	bool IsNull() const { return Type == EType::Null; }
	bool IsObj() const { return Type == EType::Obj; }
	bool IsArr() const { return Type == EType::Arr; }
	/** JS truthiness. */
	bool Truthy() const;
	int32 Len() const { return Type == EType::Arr ? Arr.Num() : (Type == EType::Obj ? Keys.Num() : 0); }
	double N() const { return Num; }
	int32 I() const { return (int32)Num; }
	bool B() const { return Truthy(); }
	const FString& S() const { return Str; }
	/** True if this is an array holding the given string. */
	bool Includes(const FString& Value) const;
	/** Finds the array element whose "id" equals Id. */
	const FWRJ& FindId(const FString& Id) const;
	/** Array of strings as a TArray. */
	TArray<FString> Strings() const;
};
