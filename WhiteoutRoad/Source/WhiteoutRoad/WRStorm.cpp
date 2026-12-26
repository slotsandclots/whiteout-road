// The weather of the realistic look: falling flakes at four depths, banks of fog that drift with the wind, loose snow that
// streams over the ground, snow that settles on people, gusts, and the calm that comes when something is wrong.
// Everything is drawn by small shaders made here, no pack and no download. What it costs hardly depends on how much it snows:
// the graphics card moves the flakes, this file only tells it how far the wind has blown.
// Sliders: page "Weather" of the debug menu. How it fits together: docs/storm.md.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "WRAudio.h"
#include "StaticMeshAttributes.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/LocalLightComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RHI.h"
#if WITH_EDITOR
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionDepthFade.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionTruncateLWC.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#include "Materials/MaterialExpressionVertexNormalWS.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#endif

namespace
{
	const int32 StBoxes = 4;       // rooms the snow keeps out of, straight ones
	const int32 StTurned = 2;      // and ones that move and lean: the bus, the party's car
	const float StSheets = 7000.f; // how wide the loose snow on the ground reaches, the lens in the middle
	const int32 StSheetNum = 4;

	/** One depth of falling snow. Num: twice what falls in a whiteout, so that there is more to be had from the slider. */
	struct FStLayer { int32 Num; FVector Box; float Size, Opacity, Near0, Near1; };
	const FStLayer StLayers[] = {
		{ 220, FVector(300, 300, 220), 1.3f, 0.22f, 45.f, 110.f },       // right before the lens: large, soft, hardly there
		{ 9000, FVector(1200, 1200, 700), 0.55f, 0.9f, 90.f, 200.f },
		{ 36000, FVector(3400, 3400, 1500), 1.1f, 0.8f, 350.f, 700.f },
		{ 30000, FVector(8500, 8500, 2400), 2.6f, 0.5f, 1400.f, 2400.f } };

#if WITH_EDITOR
	// The code between the marks is also what tools/storm/preview.py draws, so keep to what both languages know: no implicit numbers, no static.
	const TCHAR* StShared = TEXT(R"(
struct FStorm
{
//<shared>
	float h(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
	float n(float3 q)
	{
		float3 c = floor(q), f = q - c;
		f = f * f * (3.0 - 2.0 * f);
		float a = lerp(lerp(h(c), h(c + float3(1.0, 0.0, 0.0)), f.x), lerp(h(c + float3(0.0, 1.0, 0.0)), h(c + float3(1.0, 1.0, 0.0)), f.x), f.y);
		float b = lerp(lerp(h(c + float3(0.0, 0.0, 1.0)), h(c + float3(1.0, 0.0, 1.0)), f.x), lerp(h(c + float3(0.0, 1.0, 1.0)), h(c + float3(1.0, 1.0, 1.0)), f.x), f.y);
		return lerp(a, b, f.z);
	}
	// 0 inside a room, 1 outside it. P, and the middle of the room, are measured from the lens
	float dry(float3 P, float3 C, float3 H, float soft) { float3 d = abs(P - C) - H; return saturate(max(d.x, max(d.y, d.z)) / soft); }
	float turned(float3 P, float3 C, float3 X, float3 Y, float3 Z, float3 H, float soft) { float3 q = P - C; return dry(float3(dot(q, X), dot(q, Y), dot(q, Z)), float3(0.0, 0.0, 0.0), H, soft); }
//</shared>
};
FStorm W;
)");
	const TCHAR* StOutside = TEXT(R"(
float air = W.dry(R, B0, H0, Soft) * W.dry(R, B1, H1, Soft) * W.dry(R, B2, H2, Soft) * W.dry(R, B3, H3, Soft) * W.turned(R, B4, X4, Y4, Z4, H4, Soft) * W.turned(R, B5, X5, Y5, Z5, H5, Soft);
)");
	// Where the corner of a flake goes. UV1.xy, UV2.x: which flake; UV2.y: a number of its own
	const TCHAR* StFlakeA = TEXT(R"(
//<flake>
float3 s = float3(UV1.x, UV1.y, UV2.x);
float k = UV2.y, k2 = frac(k * 7.31 + s.x * 3.7);
float3 q = frac(s + float3(Blow.xy * (0.82 + 0.36 * k), -Fall * (0.7 + 0.6 * k2)) / Box - Eye);
float3 R = (q - 0.5) * Box;
float t = T * (0.6 + k);
R += float3(sin(t * 1.3 + k * 40.0), cos(t * 1.7 + k * 71.0), 0.4 * sin(t * 2.1 + k * 23.0)) * Sway;
float d = max(length(R), 1.0);
float3 e = abs(q - 0.5) * 2.0;
float Soft = 1.0;
//</flake>
)");
	const TCHAR* StFlakeB = TEXT(R"(
//<flakeb>
float size = max(Size * (0.6 + 0.8 * k2), d * Pixel);
size *= saturate((1.0 - max(e.x, max(e.y, e.z))) * 6.0) * smoothstep(Edge.x, Edge.y, d) * step(frac(s.y * 13.7 + s.z * 5.3), Much * (0.3 + 1.7 * smoothstep(0.35, 0.7, W.n(float3((R.xy + Front.xy) / 1300.0, 3.0))))) * step(0.5, air);
float3 to = R * (-1.0 / d);
float3 v = Go - to * dot(Go, to);
float l = length(v);
float3 ax = l > 2.0 ? v / l : normalize(cross(to, float3(0.03, 0.1, 1.0)));
float3 ay = cross(to, ax);
float drawn = 1.0 + min(l * Shutter / max(size * 2.0, 0.05), 28.0);
float3 to2 = R + (ax * ((UV.x * 2.0 - 1.0) * drawn) + ay * (UV.y * 2.0 - 1.0)) * size;
//</flakeb>
return to2 - ((s - 0.5) * Box + float3(0.0, UV.x - 0.5, UV.y - 0.5));
)");
	const TCHAR* StFlakeAlpha = TEXT(R"(
float2 c = UV * 2.0 - 1.0;
float a = saturate(1.0 - dot(c, c));
return a * a * (0.55 + 0.45 * UV2.y) * Opacity;
)");
	// Loose snow over the ground: thin sheets one above the other, torn into streaks that run with the wind
	const TCHAR* StSheetA = TEXT(R"(
float3 R = float3((UV - 0.5) * Wide, Floor + 3.0 + UV1.x * UV1.x * 44.0);
float Soft = 25.0;
)");
	const TCHAR* StSheetB = TEXT(R"(
//<sheet>
float2 p = R.xy + Eye.xy - Blow.xy;
float a = dot(p, Dir.xy), b = dot(p, float2(-Dir.y, Dir.x));
float up = UV1.x;
float patch0 = W.n(float3(a / 1100.0, b / 520.0, 1.5));
float bend = W.n(float3(a / 420.0, b / 300.0, 7.5)) * 90.0;
float s1 = W.n(float3(a / 260.0, (b + bend) / 34.0, 3.0 + up * 1.4));
float s2 = W.n(float3(a / 90.0, (b + bend) / 11.0, 9.0 + up * 2.2));
float dens = smoothstep(0.50 - 0.16 * Gust + 0.16 * up, 0.86, patch0 * 0.42 + s1 * 0.42 + s2 * 0.22);
float away = length(R.xy);
// torn, and made of grains: without them it is water
float grain = W.n(float3(p / 5.5, up * 9.0)) * 0.6 + W.n(float3(p / 2.3, up * 9.0 + 4.0)) * 0.4;
dens *= lerp(1.0, smoothstep(0.32, 0.68, grain) * 1.35, 1.0 - smoothstep(500.0, 1500.0, away));
dens *= smoothstep(0.30, 0.55, W.n(float3(a / 170.0, b / 120.0, 21.0 + up)));
dens *= (1.0 - 0.75 * up) * smoothstep(60.0, 260.0, away) * (1.0 - smoothstep(Wide * 0.3, Wide * 0.49, away));
//</sheet>
return min(dens * Much * air, 0.55);
)");
	// Snow that the wind takes off a roof. UV.x runs down the wind from the ridge; UV1.x is 1 on the upright cards
	const TCHAR* StPlume = TEXT(R"(
//<plume>
float2 p = At.xy - Blow.xy * 1.15;
float a = dot(p, Dir.xy), b = dot(p, float2(-Dir.y, Dir.x)), z = At.z + UV.x * 90.0;
float s1 = W.n(float3(a / 210.0, b / 70.0, z / 48.0)), s2 = W.n(float3(a / 80.0, b / 26.0, z / 17.0 + 4.0));
float dens = smoothstep(0.58 - 0.22 * Gust, 0.95, s1 * 0.62 + s2 * 0.38 + 0.12 * (1.0 - UV.x));
float side = smoothstep(0.0, 0.2, min(UV.y, 1.0 - UV.y));
// upright it clings to the ridge and only lifts off further down the wind
float lift = 1.0 - smoothstep(0.08 + 0.2 * UV.x, 0.35 + 0.6 * UV.x, abs(UV.y - 0.12 - 0.25 * UV.x));
dens *= pow(1.0 - UV.x, 1.3) * smoothstep(0.0, 0.22, UV.x + 0.2 * s2 - 0.08) * lerp(side, lift, UV1.x);
//</plume>
return saturate(dens * Much);
)");
	// Banks of fog. At is a place in the world, the answer how thick the air is there, for each metre
	const TCHAR* StFogA = TEXT(R"(
float3 R = At - Eye;
float Soft = 60.0;
)");
	const TCHAR* StFogB = TEXT(R"(
//<fog>
float2 p = At.xy - Blow.xy;
float a = dot(p, Dir.xy), b = dot(p, float2(-Dir.y, Dir.x)), z = At.z - Floor;
float big = W.n(float3(a / 2600.0, b / 1500.0, z / 900.0));
float mid = W.n(float3(a / 900.0 + big * 1.7, b / 520.0, z / 330.0));
float fine = W.n(float3(a / 330.0, b / 170.0 + mid, z / 130.0 + 3.1));
float bank = smoothstep(0.40, 0.80, big * 0.5 + mid * 0.3 + fine * 0.2);
float low = exp(-max(z, 0.0) / 80.0) * smoothstep(0.35, 0.8, mid * 0.5 + fine * 0.5);
float dist = length(R);
float thick = (bank * Banks + low * Low) * (1.0 - smoothstep(700.0, 1200.0, z)) * lerp(0.2, 1.0, smoothstep(200.0, 900.0, dist));
//</fog>
return thick * air;
)");
	// Snow on shoulders, hats and hoods. Much comes from the part itself: everybody has their own
	const TCHAR* StSettled = TEXT(R"(
//<settled>
float3 q = float3(UV * 46.0, 2.0);
float g = W.n(q) * 0.5 + W.n(q * 3.1 + 5.0) * 0.32 + W.n(q * 8.7) * 0.18;
float lies = smoothstep(0.30, 0.95, Up.z + (g - 0.5) * 0.9 - (1.0 - Much) * 0.55);
//</settled>
return lies * smoothstep(0.0, 0.12, Much) * 0.93;
)");

	/** Still compiling, or it never will. The name of what it asks for has changed between engine versions. */
	template<class T> bool StNotReady(T* Mat, bool& bAsked)
	{
		if constexpr (requires { Mat->IsCompilingOrHadCompileError(GMaxRHIFeatureLevel); }) { return Mat->IsCompilingOrHadCompileError(GMaxRHIFeatureLevel); }
		else if constexpr (requires { Mat->IsCompilingOrHadCompileError(GMaxRHIShaderPlatform); }) { return Mat->IsCompilingOrHadCompileError(GMaxRHIShaderPlatform); }
		else { bAsked = false; return false; }
	}

	struct FStPlug { FName Name; UMaterialExpression* From; };

	/** A material under construction. */
	struct FStGraph
	{
		UMaterial* M;
		TArray<FStPlug> In;
		explicit FStGraph(UObject* Outer) { M = NewObject<UMaterial>(Outer); M->MaterialDomain = MD_Surface; }
		template<class T> T* Add(const TCHAR* Name = nullptr) { T* E = NewObject<T>(M); E->Material = M; M->GetExpressionCollection().AddExpression(E); if (Name) { In.Add({ Name, E }); } return E; }
		void UV(const TCHAR* Name, int32 Channel) { Add<UMaterialExpressionTextureCoordinate>(Name)->CoordinateIndex = Channel; }
		UMaterialExpressionScalarParameter* Num(const TCHAR* Name, float Value) { UMaterialExpressionScalarParameter* P = Add<UMaterialExpressionScalarParameter>(Name); P->ParameterName = Name; P->DefaultValue = Value; return P; }
		void Vec(const TCHAR* Name, const FLinearColor& Value = FLinearColor(0, 0, 0)) { UMaterialExpressionVectorParameter* P = Add<UMaterialExpressionVectorParameter>(Name); P->ParameterName = Name; P->DefaultValue = Value; }
		UMaterialExpressionCustom* Node(const FString& Code, ECustomMaterialOutputType Type, const TArray<FStPlug>& From)
		{
			UMaterialExpressionCustom* C = Add<UMaterialExpressionCustom>();
			C->OutputType = Type;
			C->Inputs.Reset();
			for (const FStPlug& F : From) { FCustomInput I; I.InputName = F.Name; I.Input.Connect(0, F.From); C->Inputs.Add(I); }
			C->Code = Code;
			return C;
		}
		TArray<FStPlug> Only(std::initializer_list<const TCHAR*> Names) const { TArray<FStPlug> Out; for (const TCHAR* N : Names) { if (const FStPlug* F = In.FindByPredicate([N](const FStPlug& X) { return X.Name == FName(N); })) { Out.Add(*F); } } return Out; }
		void Rooms()
		{
			for (int32 i = 0; i < StBoxes + StTurned; ++i)
			{
				Vec(*FString::Printf(TEXT("B%d"), i), FLinearColor(0, 0, -1.e6f)); Vec(*FString::Printf(TEXT("H%d"), i), FLinearColor(1, 1, 1));
				if (i < StBoxes) { continue; }
				Vec(*FString::Printf(TEXT("X%d"), i), FLinearColor(1, 0, 0)); Vec(*FString::Printf(TEXT("Y%d"), i), FLinearColor(0, 1, 0)); Vec(*FString::Printf(TEXT("Z%d"), i), FLinearColor(0, 0, 1));
			}
		}
		/** Snow in the air takes the light of the lamps around it, wherever it is, without knowing which way it faces. */
		UMaterialEditorOnlyData* Snow(ETranslucencyLightingMode Lit)
		{
			M->BlendMode = BLEND_Translucent;
			M->SetShadingModel(MSM_DefaultLit);
			M->TranslucencyLightingMode = Lit;
			M->TwoSided = true;
			UMaterialEditorOnlyData* Out = M->GetEditorOnlyData();
			Out->BaseColor.Connect(0, Node(TEXT("return float3(0.80, 0.86, 0.96);"), CMOT_Float3, {}));
			Out->Roughness.Connect(0, Node(TEXT("return 0.95;"), CMOT_Float1, {}));
			Out->Specular.Connect(0, Node(TEXT("return 0.1;"), CMOT_Float1, {}));
			return Out;
		}
	};

	UMaterial* StFlakeMaterial(UObject* Outer)
	{
		FStGraph G(Outer);
		G.UV(TEXT("UV"), 0); G.UV(TEXT("UV1"), 1); G.UV(TEXT("UV2"), 2);
		G.Vec(TEXT("Blow")); G.Vec(TEXT("Box"), FLinearColor(1000, 1000, 1000)); G.Vec(TEXT("Eye")); G.Vec(TEXT("Go")); G.Vec(TEXT("Edge")); G.Vec(TEXT("Front"));
		G.Num(TEXT("Fall"), 0.f); G.Num(TEXT("T"), 0.f); G.Num(TEXT("Sway"), 6.f); G.Num(TEXT("Size"), 0.5f); G.Num(TEXT("Pixel"), 0.0004f); G.Num(TEXT("Much"), 0.5f); G.Num(TEXT("Shutter"), 0.016f);
		G.Rooms();
		const TArray<FStPlug> Where = G.In;
		G.Num(TEXT("Opacity"), 0.5f); G.Vec(TEXT("Glow"));
		UMaterialEditorOnlyData* Out = G.Snow(TLM_VolumetricNonDirectional);
		Out->WorldPositionOffset.Connect(0, G.Node(FString(StShared) + StFlakeA + StOutside + StFlakeB, CMOT_Float3, Where));
		Out->Opacity.Connect(0, G.Node(StFlakeAlpha, CMOT_Float1, G.Only({ TEXT("UV"), TEXT("UV2"), TEXT("Opacity") })));
		Out->EmissiveColor.Connect(0, G.Node(TEXT("return Glow;"), CMOT_Float3, G.Only({ TEXT("Glow") })));
		G.M->bEnableResponsiveAA = true;
		G.M->PostEditChange();
		return G.M;
	}

	UMaterial* StSheetMaterial(UObject* Outer)
	{
		FStGraph G(Outer);
		G.UV(TEXT("UV"), 0); G.UV(TEXT("UV1"), 1);
		G.Vec(TEXT("Blow")); G.Vec(TEXT("Eye")); G.Vec(TEXT("Dir"), FLinearColor(-1, 0, 0));
		G.Num(TEXT("Wide"), StSheets); G.Num(TEXT("Floor"), -160.f); G.Num(TEXT("Gust"), 0.f); G.Num(TEXT("Much"), 0.f);
		G.Rooms();
		UMaterialExpressionCustom* Drawn = G.Node(FString(StShared) + StSheetA + StOutside + StSheetB, CMOT_Float1, G.In);
		G.Vec(TEXT("Glow"));
		UMaterialExpressionDepthFade* Meets = G.Add<UMaterialExpressionDepthFade>(); // no hard line where a sheet runs into a drift or a boot
		Meets->InOpacity.Connect(0, Drawn);
		Meets->FadeDistanceDefault = 14.f;
		UMaterialEditorOnlyData* Out = G.Snow(TLM_VolumetricNonDirectional);
		Out->Opacity.Connect(0, Meets);
		Out->EmissiveColor.Connect(0, G.Node(TEXT("return Glow;"), CMOT_Float3, G.Only({ TEXT("Glow") })));
		G.M->bComputeFogPerPixel = true;
		G.M->bEnableResponsiveAA = true;
		G.M->PostEditChange();
		return G.M;
	}

	UMaterial* StFogMaterial(UObject* Outer)
	{
		FStGraph G(Outer);
		G.M->MaterialDomain = MD_Volume;
		G.M->BlendMode = BLEND_Additive;
		UMaterialExpressionWorldPosition* Place = G.Add<UMaterialExpressionWorldPosition>();
		G.Add<UMaterialExpressionTruncateLWC>(TEXT("At"))->Input.Connect(0, Place);
		G.Vec(TEXT("Blow")); G.Vec(TEXT("Eye")); G.Vec(TEXT("Dir"), FLinearColor(-1, 0, 0));
		G.Num(TEXT("Floor"), 0.f); G.Num(TEXT("Banks"), 0.f); G.Num(TEXT("Low"), 0.f);
		G.Rooms();
		UMaterialExpressionCustom* Thick = G.Node(FString(StShared) + StFogA + StOutside + StFogB, CMOT_Float1, G.In);
		G.Vec(TEXT("Glow"));
		UMaterialEditorOnlyData* Out = G.M->GetEditorOnlyData();
		Out->BaseColor.Connect(0, G.Node(TEXT("return float3(0.84, 0.89, 0.98);"), CMOT_Float3, {}));
		// in a volume the extinction goes in where the subsurface colour of a surface does
		Out->SubsurfaceColor.Connect(0, G.Node(TEXT("return D.xxx;"), CMOT_Float3, { { TEXT("D"), Thick } }));
		TArray<FStPlug> Lit = G.Only({ TEXT("Glow") }); Lit.Add({ TEXT("D"), Thick });
		Out->EmissiveColor.Connect(0, G.Node(TEXT("return Glow * D;"), CMOT_Float3, Lit));
		G.M->PostEditChange();
		return G.M;
	}

	UMaterial* StPlumeMaterial(UObject* Outer)
	{
		FStGraph G(Outer);
		G.UV(TEXT("UV"), 0); G.UV(TEXT("UV1"), 1);
		UMaterialExpressionWorldPosition* Place = G.Add<UMaterialExpressionWorldPosition>();
		G.Add<UMaterialExpressionTruncateLWC>(TEXT("At"))->Input.Connect(0, Place);
		G.Vec(TEXT("Blow")); G.Vec(TEXT("Dir"), FLinearColor(-1, 0, 0));
		G.Num(TEXT("Gust"), 0.f); G.Num(TEXT("Much"), 0.f);
		UMaterialExpressionCustom* Drawn = G.Node(FString(StShared) + StPlume, CMOT_Float1, G.In);
		G.Vec(TEXT("Glow"));
		UMaterialExpressionDepthFade* Meets = G.Add<UMaterialExpressionDepthFade>();
		Meets->InOpacity.Connect(0, Drawn);
		Meets->FadeDistanceDefault = 20.f;
		UMaterialEditorOnlyData* Out = G.Snow(TLM_VolumetricNonDirectional);
		Out->Opacity.Connect(0, Meets);
		Out->EmissiveColor.Connect(0, G.Node(TEXT("return Glow;"), CMOT_Float3, G.Only({ TEXT("Glow") })));
		G.M->bComputeFogPerPixel = true;
		G.M->bEnableResponsiveAA = true;
		G.M->PostEditChange();
		return G.M;
	}

	UMaterial* StSettledMaterial(UObject* Outer)
	{
		FStGraph G(Outer);
		G.UV(TEXT("UV"), 0);
		G.Add<UMaterialExpressionVertexNormalWS>(TEXT("Up"));
		UMaterialExpressionScalarParameter* Own = G.Num(TEXT("Much"), 0.f);
		Own->bUseCustomPrimitiveData = true;
		Own->PrimitiveDataIndex = 0;
		UMaterialExpressionCustom* Lies = G.Node(FString(StShared) + StSettled, CMOT_Float1, G.In);
		UMaterialEditorOnlyData* Out = G.Snow(TLM_Surface);
		Out->Opacity.Connect(0, Lies);
		G.M->TwoSided = false;
		G.M->bUsedWithSkeletalMesh = true;
		G.M->PostEditChange();
		return G.M;
	}
#endif

	/** Many cards in one mesh. Each: where its middle is, and what goes into the second and third set of coordinates. */
	struct FStCard { FVector3f At, U, V; FVector2f One, Two; };
	UStaticMesh* StCards(UObject* Outer, UMaterialInterface* Mat, const TArray<FStCard>& Cards)
	{
		FMeshDescription Desc;
		FStaticMeshAttributes Attr(Desc);
		Attr.Register();
		Attr.GetVertexInstanceUVs().SetNumChannels(3);
		const FPolygonGroupID Group = Desc.CreatePolygonGroup();
		Desc.ReserveNewVertices(Cards.Num() * 4); Desc.ReserveNewVertexInstances(Cards.Num() * 4); Desc.ReserveNewTriangles(Cards.Num() * 2);
		for (const FStCard& Card : Cards)
		{
			const FVector3f Face = Card.U.Cross(Card.V).GetSafeNormal(), Along = Card.U.GetSafeNormal();
			FVertexInstanceID I[4];
			for (int32 k = 0; k < 4; ++k)
			{
				const FVector2f C((float)(k % 2), (float)(k / 2));
				const FVertexID P = Desc.CreateVertex();
				Attr.GetVertexPositions()[P] = Card.At + Card.U * (C.X - 0.5f) + Card.V * (C.Y - 0.5f);
				I[k] = Desc.CreateVertexInstance(P);
				Attr.GetVertexInstanceNormals()[I[k]] = Face;
				Attr.GetVertexInstanceTangents()[I[k]] = Along;
				Attr.GetVertexInstanceBinormalSigns()[I[k]] = 1.f;
				Attr.GetVertexInstanceUVs().Set(I[k], 0, C);
				Attr.GetVertexInstanceUVs().Set(I[k], 1, Card.One);
				Attr.GetVertexInstanceUVs().Set(I[k], 2, Card.Two);
			}
			Desc.CreateTriangle(Group, { I[0], I[2], I[1] });
			Desc.CreateTriangle(Group, { I[1], I[2], I[3] });
		}
		UStaticMesh* Mesh = NewObject<UStaticMesh>(Outer);
		Mesh->GetStaticMaterials().Add(FStaticMaterial(Mat));
		UStaticMesh::FBuildMeshDescriptionsParams Params;
		Params.bFastBuild = true;
		Params.bBuildSimpleCollision = false;
		Mesh->BuildFromMeshDescriptions({ &Desc }, Params);
		return Mesh;
	}
}

/** The way the wind blows, everywhere in the world. Trees, drifts and everything modelled with snow on one side are turned to agree with it. */
FVector AWRDirector::StormWind() { return FVector(-0.88, 0.475, 0.0); }

void AWRDirector::BuildStorm()
{
#if WITH_EDITOR
	if (!bRealWreck) { return; }
	const auto Place = [this](UStaticMesh* Mesh, UMaterialInterface* Mat, int32 Order)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(Root);
		C->SetStaticMesh(Mesh);
		C->bDisallowNanite = true;
		UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Mat, this);
		C->SetMaterial(0, Mid);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false);
		C->SetTranslucentSortPriority(Order);
		C->SetVisibility(false);
		C->RegisterComponent();
		StormParts.Add(C);
		StormMids.Add(Mid);
		return Mid;
	};
	FRandomStream Rng(4127);
	UMaterial* Flake = StFlakeMaterial(this);
	for (const FStLayer& L : StLayers)
	{
		TArray<FStCard> Cards;
		Cards.Reserve(L.Num);
		for (int32 i = 0; i < L.Num; ++i)
		{
			const FVector3f S(Rng.FRand(), Rng.FRand(), Rng.FRand());
			Cards.Add({ (S - FVector3f(0.5f)) * FVector3f(L.Box), FVector3f(0, 1, 0), FVector3f(0, 0, 1), FVector2f(S.X, S.Y), FVector2f(S.Z, Rng.FRand()) });
		}
		UMaterialInstanceDynamic* Mid = Place(StCards(this, Flake, Cards), Flake, 2);
		Mid->SetVectorParameterValue(TEXT("Box"), FLinearColor(L.Box.X, L.Box.Y, L.Box.Z));
		Mid->SetVectorParameterValue(TEXT("Edge"), FLinearColor(L.Near0, L.Near1, 0));
	}
	// the sheets lie at the height the shader gives them; here only their order, the lowest first
	UMaterial* Sheet = StSheetMaterial(this);
	TArray<FStCard> Sheets;
	for (int32 i = 0; i < StSheetNum; ++i)
	{
		const float Up = (float)i / (StSheetNum - 1);
		Sheets.Add({ FVector3f(0, 0, 3.f + Up * Up * 44.f), FVector3f(StSheets, 0, 0), FVector3f(0, StSheets, 0), FVector2f(Up, 0), FVector2f(0, 0) });
	}
	StormSheets = StormParts.Num();
	Place(StCards(this, Sheet, Sheets), Sheet, 1);
	StormFog = StormParts.Num();
	UMaterial* Banks = StFogMaterial(this);
	Place(Cube, Banks, 0);
	StormParts[StormFog]->SetRelativeScale3D(FVector(190, 190, 14));
	SettledMat = StSettledMaterial(this);
	UE_LOG(LogWhiteout, Display, TEXT("Storm: ready, %d parts."), StormParts.Num());
#endif
}

/** The wind takes snow off a roof. At is the middle of its ridge or of its flat top, Wide how long it is across the wind. */
void AWRDirector::AddRoofSnow(USceneComponent* Parent, const FVector& At, const FVector2D& Size)
{
#if WITH_EDITOR
	if (!bRealWreck || !Parent) { return; }
	if (!PlumeMid)
	{
		UMaterial* Mat = StPlumeMaterial(this);
		PlumeMid = UMaterialInstanceDynamic::Create(Mat, this);
		// three sheets that lie on the wind and sink a little, and three that stand in it. One metre wide, stretched to the roof
		TArray<FStCard> Cards;
		for (int32 i = 0; i < 3; ++i) { Cards.Add({ FVector3f(240, 0, i * 14.f - 38.f), FVector3f(480, 0, -90), FVector3f(0, 100, 0), FVector2f(0, 0), FVector2f(0, 0) }); }
		for (int32 i = 0; i < 3; ++i) { Cards.Add({ FVector3f(240, (i - 1) * 34.f, 4), FVector3f(480, 0, -90), FVector3f(0, 0, 130), FVector2f(1, 0), FVector2f(0, 0) }); }
		PlumeMesh = StCards(this, Mat, Cards);
	}
	// how wide the roof is as the wind sees it
	const FVector Out = Parent->GetComponentTransform().InverseTransformVectorNoScale(StormWind()).GetSafeNormal2D();
	const float Wide = FMath::Abs((float)Out.Y) * (float)Size.X + FMath::Abs((float)Out.X) * (float)Size.Y;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetMobility(EComponentMobility::Movable);
	C->SetupAttachment(Parent);
	C->SetStaticMesh(PlumeMesh);
	C->bDisallowNanite = true;
	C->SetMaterial(0, PlumeMid);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetCastShadow(false);
	C->SetRelativeLocationAndRotation(At, FRotator(0, Out.Rotation().Yaw, 0));
	C->SetRelativeScale3D(FVector(1.0, FMath::Max(1.f, Wide * 0.0088f), 1.0));
	C->RegisterComponent();
	C->SetVisibility(bStormOn);
	Plumes.Add(C);
	if (bCaptureParts) { WalkParts.Add(C); }
	if (bCaptureSeq) { SeqParts.Add(C); }
#endif
}

/** A piece of clothing that snow can lie on. */
void AWRDirector::LetSettle(UMeshComponent* Cloth)
{
	if (Cloth) { Settled.Add({ Cloth }); }
}

/** Snow gathers on whoever stands outside, and melts on whoever is not. bCut: the picture has changed, nobody saw it happen. */
void AWRDirector::TickSettled(float Dt, const TArray<FBox>& Rooms, bool bCut)
{
	SettledWait -= Dt;
	if (!SettledMat || !bStormReady) { return; }
	const bool bTime = bCut || SettledWait <= 0.f; // in between only for whoever has just come into the picture
	const float Step = bCut ? 0.f : 0.25f - SettledWait;
	if (bTime) { SettledWait = 0.25f; }
	const float Full = FMath::Clamp(Tune(TEXT("look.settled"), 0.75f), 0.f, 1.5f);
	const FTransform Bus = SnowBus.IsValid() ? SnowBus->GetComponentTransform() : FTransform::Identity;
	for (int32 i = Settled.Num() - 1; i >= 0; --i)
	{
		FSettled& S = Settled[i];
		UMeshComponent* C = S.Cloth.Get();
		if (!C) { Settled.RemoveAtSwap(i); continue; }
		if (!C->IsVisible()) { S.bSeen = false; continue; }
		const bool bNew = bCut || !S.bSeen;
		if (!bNew && !bTime) { continue; }
		S.bSeen = true;
		const FVector At = C->Bounds.Origin;
		bool bIn = !bLookReal || (RealCar && C->IsAttachedTo(RealCar->GetAttachParent())) || (RealBus && C->IsAttachedTo(RealBus));
		for (const FBox& B : Rooms) { bIn = bIn || B.IsInside(At); }
		if (SnowBus.IsValid()) { const FVector In = Bus.InverseTransformPosition(At); bIn = bIn || (FMath::Abs(In.X) < 575.0 && FMath::Abs(In.Y) < 140.0 && In.Z > 0.0 && In.Z < 300.0); }
		if (RealBus && RealBus->IsVisible()) { const FVector In = RealBus->GetComponentTransform().InverseTransformPosition(At); bIn = bIn || (FMath::Abs(In.X) < 600.0 && FMath::Abs(In.Y) < 165.0 && In.Z > -40.0 && In.Z < 320.0); }
		const float Most = bIn ? 0.f : Full * FMath::Clamp(SnowAmount * 1.2f, 0.f, 1.f);
		const float Was = S.Much;
		// whoever is already out there when the picture opens has been for a while, and nobody loses snow at a cut
		S.Much = bNew ? FMath::Clamp(S.Much, Most * 0.7f, Most) : FMath::FInterpConstantTo(S.Much, Most, Step, S.Much < Most ? 0.002f : 0.03f);
		if (S.Much > 0.f && !S.bOn) { S.bOn = true; C->SetOverlayMaterial(SettledMat); }
		if (S.bOn && S.Much != Was) { C->SetCustomPrimitiveDataFloat(0, S.Much); }
	}
}

/** How much a lamp shows in the air. Whatever a scene has set is taken as it is and multiplied. */
void AWRDirector::TickBeams(float Dt)
{
	BeamWait -= Dt;
	const float Times = Tune(TEXT("look.beams"), 1.f);
	if (BeamWait > 0.f || (Times == 1.f && !LampBeams.Num())) { return; }
	BeamWait = 0.5f;
	TInlineComponentArray<ULocalLightComponent*> Lamps(this);
	for (ULocalLightComponent* L : Lamps)
	{
		FHeld& Was = LampBeams.FindOrAdd(L);
		if (L->VolumetricScatteringIntensity != Was.Applied) { Was.Base = L->VolumetricScatteringIntensity; }
		const float Want = Was.Base * Times;
		if (Want != L->VolumetricScatteringIntensity) { L->SetVolumetricScatteringIntensity(Want); }
		Was.Applied = Want;
	}
	if (Times == 1.f) { LampBeams.Reset(); }
}

/** The weather for this frame. False if the old flakes have to do. bRoom: the lens is inside. Air: the colour of the haze outside. */
bool AWRDirector::TickStorm(float Dt, bool bRoom, const FLinearColor& Air)
{
	// a shader that did not compile is drawn as grey checks, seventy-five thousand of them: until all are known to be good it is the old snow
	if (!bStormReady && StormParts.Num() && Clock > StormAsk)
	{
		StormAsk = Clock + 1.f;
		bool bWait = false, bAsked = true;
#if WITH_EDITOR
		TArray<UMaterial*> Mats;
		for (UMaterialInstanceDynamic* Mid : StormMids) { Mats.AddUnique(Mid->GetMaterial()); }
		if (PlumeMid) { Mats.AddUnique(PlumeMid->GetMaterial()); }
		if (SettledMat) { Mats.AddUnique(SettledMat->GetMaterial()); }
		for (UMaterial* Mat : Mats) { bWait = bWait || StNotReady(Mat, bAsked); }
#endif
		if (!bWait)
		{
			bStormReady = true;
			if (bAsked) { UE_LOG(LogWhiteout, Display, TEXT("Storm: the shaders are good.")); }
			else { UE_LOG(LogWhiteout, Warning, TEXT("Storm: this engine cannot be asked whether the shaders compiled. The new snow is on, unchecked.")); }
		}
		else if (Clock > 60.f && !bStormTold) { bStormTold = true; UE_LOG(LogWhiteout, Warning, TEXT("Storm: a shader is missing or did not compile. The old snow stays.")); }
	}
	const bool bOn = bStormReady && bLookReal && StormParts.Num() > 0 && Camera && Tune(TEXT("look.newstorm"), 1.f) > 0.5f;
	if (bOn != bStormOn)
	{
		bStormOn = bOn;
		for (UStaticMeshComponent* C : StormParts) { C->SetVisibility(bOn); }
		Plumes.RemoveAll([](const TWeakObjectPtr<UStaticMeshComponent>& P) { return !P.IsValid(); });
		for (const TWeakObjectPtr<UStaticMeshComponent>& P : Plumes) { P->SetVisibility(bOn); }
	}

	// gusts: never regular, with lulls between them. When something is wrong the wind goes, and the air thickens and stands still
	const bool bCalm = bHush && !bWalking;
	Calm = FMath::FInterpTo(Calm, bCalm ? FMath::Clamp(Tune(TEXT("look.calm"), 1.f) * HushDepth, 0.f, 1.f) : 0.f, Dt, bCalm ? 1.1f : 0.5f);
	GustTime += Dt;
	const float Slow = 0.5f + 0.5f * FMath::Sin(GustTime * 0.37f + 1.6f * FMath::Sin(GustTime * 0.13f)), Quick = 0.5f + 0.5f * FMath::Sin(GustTime * 1.03f + 2.1f * FMath::Sin(GustTime * 0.29f));
	Gust = FMath::SmoothStep(0.25f, 0.95f, Slow * (0.55f + 0.45f * Quick)) * (1.f - Calm);
	SwayPines(Tune(TEXT("look.sway"), 1.f) * (0.35f + 0.9f * Gust * Tune(TEXT("look.gusts"), 1.f)) * (0.3f + 0.7f * FMath::Clamp(SnowAmount, 0.f, 1.f)) * (1.f - Calm));
	if (Audio) { Audio->SetTrim(UWRAudio::Wind, Tune(TEXT("sound.wind"), 1.f) * (0.88f + 0.3f * Gust * FMath::Min(1.f, Tune(TEXT("look.gusts"), 1.f)))); } // what is seen is heard
	const FString Now = Seq.IsValid() ? CurStage + TEXT("/film") : bWalking ? FString(TEXT("walk")) : CurStage;
	const bool bCut = Now != StormStage;
	StormStage = Now;

	TArray<FBox> Rooms;
	if (bWalking) { Rooms = WalkDry; }
	else if (const FSceneLook* Within = !bRealIntro && IsRealStage(CurStage) ? SceneLooks.Find(CurStage) : nullptr) { Rooms = Within->Dry; }
	if (Seq.IsValid() || ShowsEnding()) { Rooms.Append(SnowDry); }
	TickSettled(Dt, Rooms, bCut);
	TickBeams(Dt);
	if (!bOn) { if (PlumeMid) { PlumeMid->SetScalarParameterValue(TEXT("Much"), 0.f); } return false; }

	const FVector Eye = Camera->GetActorLocation();
	const float Snow = FMath::Clamp(SnowAmount, 0.f, 1.f), Gusts = Tune(TEXT("look.gusts"), 1.f);
	// what goes by because the lens is in something that drives while the world is rolled past it
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	const bool bRolls = CurStage == TEXT("car_interior") && IsRealStage(CurStage) && !bRealIntro ? bSeqScroll || (!Seq.IsValid() && !IsParked()) : bSeqScroll;
	const FVector Ride(bRolls ? -(Look && Look->ScrollSpeed > 0.f && !bRealIntro ? Look->ScrollSpeed : 1300.f) : 0.f, 0, 0);
	const float Speed = (110.f + 330.f * Snow) * (1.f + 1.5f * Gust * Gusts) * (1.f - 0.94f * Calm) * Tune(TEXT("look.blow"), 1.f);
	const FVector Go = StormWind() * Speed + Ride;
	if (bCut && StormBlow.SizeSquared() > 1.e10) { StormBlow = FVector::ZeroVector; StormFall = 0.f; } // numbers that grow for hours get coarse
	StormBlow += Go * Dt;
	const float Sink = (105.f + 30.f * Snow) * (1.f - 0.55f * Calm);
	StormFall += Sink * Dt;

	// ----- rooms the snow keeps out of: the nearest four, and the two that move
	Rooms.Sort([&Eye](const FBox& A, const FBox& B) { return A.ComputeSquaredDistanceToPoint(Eye) < B.ComputeSquaredDistanceToPoint(Eye); });
	const auto All = [this](const TCHAR* Name, const FVector& V) { for (UMaterialInstanceDynamic* Mid : StormMids) { Mid->SetVectorParameterValue(Name, FLinearColor((float)V.X, (float)V.Y, (float)V.Z)); } };
	const auto Every = [this](const TCHAR* Name, float V) { for (UMaterialInstanceDynamic* Mid : StormMids) { Mid->SetScalarParameterValue(Name, V); } };
	static const TCHAR* BName[] = { TEXT("B0"), TEXT("B1"), TEXT("B2"), TEXT("B3"), TEXT("B4"), TEXT("B5") };
	static const TCHAR* HName[] = { TEXT("H0"), TEXT("H1"), TEXT("H2"), TEXT("H3"), TEXT("H4"), TEXT("H5") };
	static const TCHAR* AName[2][3] = { { TEXT("X4"), TEXT("Y4"), TEXT("Z4") }, { TEXT("X5"), TEXT("Y5"), TEXT("Z5") } };
	const FVector Nowhere(0, 0, -1.e6);
	for (int32 i = 0; i < StBoxes; ++i)
	{
		if (i < Rooms.Num()) { All(BName[i], Rooms[i].GetCenter() - Eye); All(HName[i], Rooms[i].GetExtent()); }
		else if (i < StormRooms) { All(BName[i], Nowhere); }
	}
	StormRooms = Rooms.Num();
	const auto Turned = [&](int32 k, const USceneComponent* By, const FVector& Mid, const FVector& Half)
	{
		if (!By) { All(BName[StBoxes + k], Nowhere); return; }
		const FTransform X = By->GetComponentTransform();
		All(BName[StBoxes + k], X.TransformPosition(Mid) - Eye); All(HName[StBoxes + k], Half);
		All(AName[k][0], X.GetUnitAxis(EAxis::X)); All(AName[k][1], X.GetUnitAxis(EAxis::Y)); All(AName[k][2], X.GetUnitAxis(EAxis::Z));
	};
	Turned(0, Seq.IsValid() ? SnowBus.Get() : nullptr, FVector(0, 0, 150), FVector(575, 140, 150));
	// the inside of the party's car, from behind the last seat to the windscreen
	FBox Cabin(ForceInit);
	for (const FVector& Seat : RealSeats) { Cabin += Seat; }
	const bool bCar = RealCar && Cabin.IsValid && RealCar->IsVisible() && !RealCar->bHiddenInGame;
	if (bCar) { Cabin.Min += FVector(-45, 0, -30); Cabin.Max += FVector(75, 0, 85); Cabin.Min.Y = FMath::Min(Cabin.Min.Y - 40.0, -78.0); Cabin.Max.Y = FMath::Max(Cabin.Max.Y + 40.0, 78.0); }
	Turned(1, bCar ? RealCar.Get() : nullptr, bCar ? Cabin.GetCenter() : FVector::ZeroVector, bCar ? Cabin.GetExtent() : FVector::OneVector);
	const bool bInCar = bCar && Cabin.IsInside(RealCar->GetComponentTransform().InverseTransformPosition(Eye));

	// ----- the falling snow
	const float Many = Snow * Tune(TEXT("look.snow"), 1.f) * (0.75f + 1.1f * FMath::Min(1.f, Gust * Gusts)) * (1.f - 0.45f * Calm), Clock1 = FMath::Fmod(Clock, 3600.f);
	const float FOV = Camera->GetCameraComponent()->FieldOfView, Pixel = 1.1f * FMath::Tan(FMath::DegreesToRadians(FOV * 0.5f)) / 1920.f;
	const FVector Past = Go + (Seq.IsValid() ? SnowRun : FVector::ZeroVector) + FVector(0, 0, -Sink);
	All(TEXT("Blow"), StormBlow);
	All(TEXT("Dir"), StormWind());
	All(TEXT("Go"), Past);
	All(TEXT("Front"), Eye - StormBlow);
	const float Shutter = FMath::Clamp(Dt * 0.5f, 0.008f, 0.021f); // open for half of every frame, like a film camera
	Every(TEXT("Shutter"), Shutter);
	Every(TEXT("Fall"), StormFall); Every(TEXT("T"), Clock1); Every(TEXT("Pixel"), Pixel); Every(TEXT("Gust"), Gust * Gusts);
	// what little light there is everywhere at night; the lamps do the rest
	const FLinearColor Dim = Air * FMath::Lerp(3.6f, 1.6f, DayNow); // by day a flake is hardly paler than the sky behind it
	for (int32 i = 0; i < UE_ARRAY_COUNT(StLayers); ++i)
	{
		const FStLayer& L = StLayers[i];
		UMaterialInstanceDynamic* Mid = StormMids[i];
		const bool bShow = i > 0 || !(bRoom || bInCar || bWalking || (!Seq.IsValid() && CurStage == TEXT("car_interior")));
		const float Big = i == 0 ? Tune(TEXT("look.flakes"), 1.f) : 1.f;
		StormParts[i]->SetVisibility(bShow && Many > 0.f && Big > 0.f);
		StormParts[i]->SetWorldLocation(Eye);
		const auto Part = [](double V, double Of) { const double F = V / Of; return (float)(F - FMath::FloorToDouble(F)); };
		Mid->SetVectorParameterValue(TEXT("Eye"), FLinearColor(Part(Eye.X, L.Box.X), Part(Eye.Y, L.Box.Y), Part(Eye.Z, L.Box.Z)));
		Mid->SetVectorParameterValue(TEXT("Glow"), Dim);
		Mid->SetScalarParameterValue(TEXT("Much"), FMath::Clamp(Many * 0.5f, 0.f, 1.f));
		Mid->SetScalarParameterValue(TEXT("Size"), L.Size * (i == 0 ? Big : 1.f + 0.35f * Calm)); // without wind it comes down in big flakes
		Mid->SetScalarParameterValue(TEXT("Sway"), 5.f + 9.f * Calm);
		// drawn out by its speed, a flake covers more of the picture and is as much thinner
		Mid->SetScalarParameterValue(TEXT("Opacity"), L.Opacity / FMath::Sqrt(1.f + FMath::Min((float)Past.Size() * Shutter / (L.Size * 2.f), 28.f) * 0.06f));
	}

	// ----- the ground, and the fog
	const FVector Home = bWalking ? SiteOrigin() : Stages.Contains(CurStage) ? Stages[CurStage].Origin : FVector::ZeroVector;
	const float Floor = (float)Home.Z, Power = Snow * FMath::Clamp(FogDensity / 0.055f, 0.2f, 1.6f);
	UMaterialInstanceDynamic* Sheets = StormMids[StormSheets];
	StormParts[StormSheets]->SetWorldLocation(FVector(Eye.X, Eye.Y, Floor));
	Sheets->SetVectorParameterValue(TEXT("Eye"), FLinearColor((float)Eye.X, (float)Eye.Y, (float)Eye.Z));
	Sheets->SetScalarParameterValue(TEXT("Floor"), Floor - (float)Eye.Z);
	Sheets->SetVectorParameterValue(TEXT("Glow"), Dim);
	const float Loose = 0.42f * Snow * (0.35f + 0.65f * FMath::Min(1.5f, Gust * Gusts)) * (1.f - 0.95f * Calm) * Tune(TEXT("look.drift"), 1.f);
	Sheets->SetScalarParameterValue(TEXT("Much"), Loose);
	StormParts[StormSheets]->SetVisibility(Loose > 0.01f);

	if (PlumeMid)
	{
		PlumeMid->SetVectorParameterValue(TEXT("Blow"), FLinearColor((float)StormBlow.X, (float)StormBlow.Y, 0));
		PlumeMid->SetVectorParameterValue(TEXT("Dir"), FLinearColor((float)StormWind().X, (float)StormWind().Y, 0));
		PlumeMid->SetVectorParameterValue(TEXT("Glow"), Dim);
		PlumeMid->SetScalarParameterValue(TEXT("Gust"), Gust * Gusts);
		PlumeMid->SetScalarParameterValue(TEXT("Much"), 1.3f * Loose);
	}

	UMaterialInstanceDynamic* Banks = StormMids[StormFog];
	StormParts[StormFog]->SetWorldLocation(FVector(Eye.X, Eye.Y, Floor + 600.f));
	Banks->SetVectorParameterValue(TEXT("Eye"), FLinearColor((float)Eye.X, (float)Eye.Y, (float)Eye.Z));
	Banks->SetScalarParameterValue(TEXT("Floor"), Floor);
	Banks->SetVectorParameterValue(TEXT("Glow"), Air);
	// a value for each metre: at 0.05 a third is left after twenty metres
	const float Thick = Power * Tune(TEXT("look.storm"), 1.f) * Tune(TEXT("look.fog"), 1.f) * Tune(TEXT("look.banks"), 1.f);
	Banks->SetScalarParameterValue(TEXT("Banks"), 0.11f * Thick * (1.f + 0.4f * Gust + 0.9f * Calm));
	Banks->SetScalarParameterValue(TEXT("Low"), 0.05f * Thick * (1.f + 0.8f * Gust));
	StormParts[StormFog]->SetVisibility(Thick > 0.01f);
	return true;
}
