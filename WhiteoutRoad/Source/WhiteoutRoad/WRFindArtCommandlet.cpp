#include "WRFindArtCommandlet.h"
#include "WRJson.h"
#include "WhiteoutRoad.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

UWRFindArtCommandlet::UWRFindArtCommandlet()
{
	LogToConsole = true;
}

namespace
{
	struct FSlotRule { const TCHAR* Slot; const TCHAR* Kind; TArray<FString> Words; };

	bool HasAny(const FString& Lower, const TArray<FString>& Words)
	{
		// whole words only: "fir" must not match "firewood", nor "log" match "catalog"
		TArray<FString> Parts;
		Lower.ParseIntoArray(Parts, TEXT("/"), true);
		FString Padded = TEXT("_");
		for (const FString& P : Parts) { Padded += P + TEXT("_"); }
		Padded.ReplaceInline(TEXT("."), TEXT("_"));
		for (const FString& W : Words)
		{
			if (Padded.Contains(TEXT("_") + W + TEXT("_")) || Padded.Contains(TEXT("_") + W + TEXT("s_")) || Padded.Contains(TEXT("_") + W + TEXT("y_"))) { return true; }
		}
		return false;
	}
}

int32 UWRFindArtCommandlet::Main(const FString& Params)
{
	const bool bWrite = Params.Contains(TEXT("-write"));
	const FString JsonPath = FPaths::ConvertRelativePathToFull(FPaths::Combine(FPaths::ProjectDir(), TEXT(".."), TEXT("data"), TEXT("art.json")));
	FWRJ Json;
	if (!FWRJ::Load(JsonPath, Json)) { UE_LOG(LogWhiteout, Error, TEXT("WRFindArt: could not read %s"), *JsonPath); return 1; }

	IAssetRegistry& Registry = FModuleManager::LoadModuleChecked<FAssetRegistryModule>(TEXT("AssetRegistry")).Get();
	Registry.SearchAllAssets(true);
	TArray<FAssetData> Assets;
	Registry.GetAssetsByPath(TEXT("/Game"), Assets, true);

	// what is there
	struct FFound { FString Path, Lower, Class; };
	TArray<FFound> Found;
	int32 Humans = 0, Meshes = 0, Surfaces = 0;
	for (const FAssetData& A : Assets)
	{
		const FString Package = A.PackageName.ToString();
		if (!Package.StartsWith(TEXT("/Game/MetaHumans")) && !Package.StartsWith(TEXT("/Game/Fab"))) { continue; }
		const FString Class = A.AssetClassPath.GetAssetName().ToString();
		const bool bHuman = Class == TEXT("Blueprint") && Package.StartsWith(TEXT("/Game/MetaHumans")) && A.AssetName.ToString().StartsWith(TEXT("BP_"));
		const bool bMesh = Class == TEXT("StaticMesh");
		const bool bSurface = Class == TEXT("MaterialInstanceConstant") || Class == TEXT("Material");
		if (!bHuman && !bMesh && !bSurface) { continue; }
		Found.Add({ Package, Package.ToLower(), bHuman ? FString(TEXT("character")) : (bMesh ? FString(TEXT("mesh")) : FString(TEXT("surface"))) });
		if (bHuman) { ++Humans; } else if (bMesh) { ++Meshes; } else { ++Surfaces; }
		UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: found %-9s %s"), *Found.Last().Class, *Package);
	}
	UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: %d MetaHuman characters, %d meshes and %d surfaces under /Game/MetaHumans and /Game/Fab"), Humans, Meshes, Surfaces);

	// which slot would take what
	const TArray<FSlotRule> Rules = {
		{ TEXT("snow_ground"), TEXT("surface"), { TEXT("snow") } },
		{ TEXT("road_surface"), TEXT("surface"), { TEXT("asphalt"), TEXT("road"), TEXT("tarmac") } },
		{ TEXT("pine_tree_a"), TEXT("mesh"), { TEXT("pine"), TEXT("spruce"), TEXT("fir"), TEXT("conifer") } },
		{ TEXT("pine_tree_b"), TEXT("mesh"), { TEXT("pine"), TEXT("spruce"), TEXT("fir"), TEXT("conifer") } },
		{ TEXT("pine_tree_c"), TEXT("mesh"), { TEXT("pine"), TEXT("spruce"), TEXT("fir"), TEXT("conifer") } },
		{ TEXT("rock_a"), TEXT("mesh"), { TEXT("rock"), TEXT("boulder"), TEXT("stone") } },
		{ TEXT("rock_b"), TEXT("mesh"), { TEXT("rock"), TEXT("boulder"), TEXT("stone") } },
		{ TEXT("snowbank"), TEXT("mesh"), { TEXT("snowbank"), TEXT("snow_pile"), TEXT("snowdrift"), TEXT("snow_embankment") } },
		{ TEXT("guardrail"), TEXT("mesh"), { TEXT("guardrail"), TEXT("guard_rail"), TEXT("barrier") } },
		{ TEXT("cabin_wall"), TEXT("mesh"), { TEXT("cabin"), TEXT("wooden_wall"), TEXT("wood_wall"), TEXT("plank_wall") } },
		{ TEXT("cabin_kit"), TEXT("mesh"), { TEXT("cabin"), TEXT("shack"), TEXT("hut") } },
		{ TEXT("campfire_logs"), TEXT("mesh"), { TEXT("log"), TEXT("firewood"), TEXT("campfire") } },
		{ TEXT("fuel_can"), TEXT("mesh"), { TEXT("jerry"), TEXT("fuel"), TEXT("gas_can"), TEXT("canister") } },
		{ TEXT("crate"), TEXT("mesh"), { TEXT("crate"), TEXT("wooden_box") } },
		{ TEXT("tin"), TEXT("mesh"), { TEXT("tin_can"), TEXT("canned"), TEXT("food_can") } },
		{ TEXT("bottle"), TEXT("mesh"), { TEXT("bottle") } },
		{ TEXT("medkit"), TEXT("mesh"), { TEXT("medkit"), TEXT("first_aid"), TEXT("medical") } },
		{ TEXT("scrap"), TEXT("mesh"), { TEXT("scrap"), TEXT("metal_debris"), TEXT("junk") } },
	};
	TMap<FString, FString> Fill;
	TSet<FString> Taken;
	for (const TCHAR* Name : { TEXT("walt"), TEXT("mara"), TEXT("dale"), TEXT("irene"), TEXT("toby"), TEXT("vivian") })
	{
		for (const FFound& F : Found)
		{
			if (F.Class == TEXT("character") && F.Lower.EndsWith(FString(TEXT("/bp_")) + Name)) { Fill.Add(Name, F.Path); Taken.Add(F.Path); break; }
		}
	}
	// any other MetaHumans, in order, for the strangers and the raiders
	for (const TCHAR* Slot : { TEXT("stranger_male"), TEXT("stranger_female"), TEXT("raider") })
	{
		for (const FFound& F : Found) { if (F.Class == TEXT("character") && !Taken.Contains(F.Path)) { Fill.Add(Slot, F.Path); Taken.Add(F.Path); break; } }
	}
	for (const FSlotRule& R : Rules)
	{
		for (const FFound& F : Found)
		{
			// the smallest level of detail and collision helpers are not what a slot wants
			if (R.Kind == FString(TEXT("surface")) && !F.Lower.Contains(TEXT("/surfaces/"))) { continue; }
			if (F.Class != R.Kind || Taken.Contains(F.Path) || !HasAny(F.Lower, R.Words) || F.Lower.Contains(TEXT("_lod")) || F.Lower.Contains(TEXT("billboard"))) { continue; }
			Fill.Add(R.Slot, F.Path); Taken.Add(F.Path); break;
		}
	}

	// report, and write if asked
	FString Out = TEXT("{\n  \"note\": \"") + Json[TEXT("note")].S().ReplaceCharWithEscapedChar() + TEXT("\",\n");
	int32 Filled = 0, Suggested = 0, Empty = 0;
	const TCHAR* Groups[] = { TEXT("characters"), TEXT("environment") };
	for (int32 g = 0; g < 2; ++g)
	{
		const FWRJ& G = Json[Groups[g]];
		Out += FString::Printf(TEXT("  \"%s\": {\n"), Groups[g]);
		for (int32 i = 0; i < G.Keys.Num(); ++i)
		{
			FString Value = G.Vals[i].S();
			const FString* Match = Fill.Find(G.Keys[i]);
			if (!Value.IsEmpty()) { ++Filled; UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: slot %-16s already set: %s"), *G.Keys[i], *Value); }
			else if (Match) { ++Suggested; UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: slot %-16s %s %s"), *G.Keys[i], bWrite ? TEXT("filled with") : TEXT("could use"), **Match); if (bWrite) { Value = *Match; } }
			else { ++Empty; UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: slot %-16s nothing found, keeps its stand-in"), *G.Keys[i]); }
			Out += FString::Printf(TEXT("    \"%s\": \"%s\"%s\n"), *G.Keys[i], *Value, i + 1 < G.Keys.Num() ? TEXT(",") : TEXT(""));
		}
		Out += g == 0 ? TEXT("  },\n") : TEXT("  }\n");
	}
	{
		// the "wreck" section (the realistic opening scene) is set by hand: carry it over exactly as it is
		FString Old;
		FFileHelper::LoadFileToString(Old, *JsonPath);
		const int32 At = Old.Find(TEXT("\"wreck\":"));
		if (At != INDEX_NONE) { Out.RemoveFromEnd(TEXT("\n")); Out += TEXT(",\n  ") + Old.Mid(At).TrimEnd().Replace(TEXT("\r\n"), TEXT("\n")); Out.RemoveFromEnd(TEXT("}")); }
	}
	Out += TEXT("}\n");
	UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: %d slots already set, %d %s, %d with nothing to use"), Filled, Suggested, bWrite ? TEXT("filled in now") : TEXT("could be filled (run FindArt.bat write)"), Empty);
	if (bWrite && Suggested > 0)
	{
		if (!FFileHelper::SaveStringToFile(Out, *JsonPath, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) { UE_LOG(LogWhiteout, Error, TEXT("WRFindArt: could not write %s"), *JsonPath); return 1; }
		UE_LOG(LogWhiteout, Display, TEXT("WRFindArt: wrote %s. Run CopyData.bat (or Build.bat) so the game sees it."), *JsonPath);
	}
	return 0;
}
