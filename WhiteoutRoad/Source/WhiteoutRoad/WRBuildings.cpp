// Houses for the realistic scenes. No pack on this machine has any, so they are made here: a dark core that throws the
// shadow, and walls that are flat cards with one shader that draws logs, boards, brick or plaster, the windows, the
// frost on them and the snow at the foot of the wall, all in centimetres. The roof, the frames and the door are solid.
// Where they stand and what they look like is in data/scenes.json ("buildings", explained in docs/scenes.md).

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "StaticMeshAttributes.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#if WITH_EDITOR
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionTextureCoordinate.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#endif

namespace
{
	float BdNum(const FWRJ& J, const TCHAR* Key, float Default) { return J.Has(Key) ? (float)J[Key].N() : Default; }

	/** A card one metre wide and high that stands on its lower edge and faces +X; with bGable only the triangle under a roof. */
	UStaticMesh* BdCard(UObject* Outer, UMaterialInterface* Mat, bool bGable)
	{
		FMeshDescription Desc;
		FStaticMeshAttributes Attr(Desc);
		Attr.Register();
		const FPolygonGroupID Group = Desc.CreatePolygonGroup();
		const int32 Num = bGable ? 3 : 4;
		FVertexInstanceID I[4];
		for (int32 k = 0; k < Num; ++k)
		{
			const float U = k == 2 && bGable ? 0.5f : (float)(k % 2), V = (float)(k / 2);
			const FVertexID P = Desc.CreateVertex();
			Attr.GetVertexPositions()[P] = FVector3f(0, (U - 0.5f) * 100.f, V * 100.f);
			I[k] = Desc.CreateVertexInstance(P);
			Attr.GetVertexInstanceNormals()[I[k]] = FVector3f(1, 0, 0);
			Attr.GetVertexInstanceTangents()[I[k]] = FVector3f(0, 1, 0);
			Attr.GetVertexInstanceBinormalSigns()[I[k]] = 1.f;
			Attr.GetVertexInstanceUVs().Set(I[k], 0, FVector2f(U, V));
		}
		Desc.CreateTriangle(Group, { I[0], I[2], I[1] });
		if (!bGable) { Desc.CreateTriangle(Group, { I[1], I[2], I[3] }); }
		UStaticMesh* Mesh = NewObject<UStaticMesh>(Outer);
		Mesh->GetStaticMaterials().Add(FStaticMaterial(Mat));
		UStaticMesh::FBuildMeshDescriptionsParams Params;
		Params.bFastBuild = true;
		Params.bBuildSimpleCollision = false;
		Mesh->BuildFromMeshDescriptions({ &Desc }, Params);
		return Mesh;
	}

#if WITH_EDITOR
	// p is the place on the wall in cm, from its lower left corner. K: 0 logs, 1 boards, 2 brick, 3 plaster, 4 the lit room behind an open door
	const TCHAR* BdShared = TEXT(R"(
struct FWall
{
	float r(float2 c) { return frac(abs(sin(fmod(dot(c, float2(127.1, 311.7)), 6.28318))) * 43758.5453); }
	float n(float2 q) { float2 c = floor(q), f = q - c; f = f * f * (3.0 - 2.0 * f); return lerp(lerp(r(c), r(c + float2(1, 0)), f.x), lerp(r(c + float2(0, 1)), r(c + float2(1, 1)), f.x), f.y); }
	float h(float2 p, float K, float S)
	{
		if (K < 0.5) { float f = frac(p.y / 23.0) * 2.0 - 1.0; return 9.0 * sqrt(saturate(1.0 - f * f)) + 0.7 * n(float2(p.x / 30.0, p.y / 1.6) + S); }
		if (K < 1.5) { float f = frac(p.y / 13.0); return 2.2 * (1.0 - f) * saturate(f * 14.0) + 0.25 * n(float2(p.x / 26.0, p.y / 0.9) + S); }
		if (K < 2.5) { float w = floor(p.y / 7.5); float2 b = float2(frac(p.x / 21.5 + 0.5 * fmod(w, 2.0)) * 21.5, frac(p.y / 7.5) * 7.5); float e = min(min(b.x, 21.5 - b.x), min(b.y, 7.5 - b.y)); return 0.9 * saturate(e / 0.9) + 0.35 * n(p / 2.3 + S); }
		return 0.5 * n(p / 7.0 + S) + 0.2 * n(p / 1.7 + S);
	}
	// x, y inside the window, z which one, w 1 where there is a window at all
	float4 win(float2 p, float2 Sz, float4 G, float Sill)
	{
		if (G.x < 0.5 || G.y < 0.5) return float4(0, 0, 0, 0);
		float2 c = float2(Sz.x / G.x, Sz.y / G.y);
		float2 i = clamp(floor(p / c), float2(0, 0), G.xy - 1.0);
		float2 q = p - i * c - float2(c.x * 0.5, Sill);
		return float4(q.x, q.y, i.x + i.y * 17.0, (abs(q.x) < G.z * 0.5 && q.y > 0.0 && q.y < G.w) ? 1.0 : 0.0);
	}
};
FWall W;
float2 p = UV * float2(Wide, High);
float4 G = float4(Cols, Rows, WinW, WinH);
float4 w = W.win(p, float2(Wide, High), G, Sill);
float px = length(abs(DDX(p)) + abs(DDY(p)));
)");
	// rgb the colour, a how much of it glows
	const TCHAR* BdColor = TEXT(R"(
if (Kind > 3.5)
{
	// a room seen through its door: a back wall, a floor, a lamp somewhere to the left
	float2 q = UV;
	float l = exp(-dot((q - float2(0.32, 0.62)) * float2(1.6, 2.2), (q - float2(0.32, 0.62)) * float2(1.6, 2.2)) * 2.2);
	float3 c = lerp(float3(0.16, 0.06, 0.02), float3(1.0, 0.52, 0.20), l) * (q.y < 0.16 ? 0.45 : 1.0);
	c *= 0.8 + 0.2 * W.n(p / 9.0 + Seed);
	c *= (abs(q.x - 0.74) < 0.13 && q.y > 0.12 && q.y < 0.52) ? 0.25 : 1.0;
	return float4(c, 1.0);
}
float3 c = Tint.rgb;
float close = saturate(1.6 - px / 5.0);
if (Kind < 0.5) { float f = frac(p.y / 23.0) * 2.0 - 1.0; float s = W.r(float2(floor(p.y / 23.0), Seed)); c *= (0.65 + 0.6 * s) * lerp(0.72, 0.25 + 0.75 * sqrt(saturate(1.0 - f * f)), close) * (0.7 + 0.5 * W.n(float2(p.x / 55.0, p.y / 2.2) + Seed)); }
else if (Kind < 1.5) { float f = frac(p.y / 13.0); float s = W.r(float2(floor(p.y / 13.0), floor(p.x / 240.0 + W.r(float2(floor(p.y / 13.0), 3.0))) + Seed)); c *= (0.82 + 0.3 * s) * lerp(0.93, saturate(f * 9.0) * 0.75 + 0.25, close) * (0.75 + 0.4 * W.n(float2(p.x / 40.0, p.y / 3.0) + Seed)); }
else if (Kind < 2.5) { float t = floor(p.y / 7.5); float x = p.x / 21.5 + 0.5 * fmod(t, 2.0); float2 b = float2(frac(x) * 21.5, frac(p.y / 7.5) * 7.5); float e = min(min(b.x, 21.5 - b.x), min(b.y, 7.5 - b.y)); c *= 0.6 + 0.7 * W.r(float2(floor(x), t + Seed)); c = lerp(c, float3(0.16, 0.15, 0.14), (e < 0.6 ? 0.8 : 0.0) * close + 0.15 * (1.0 - close)); }
else { c *= 0.75 + 0.35 * W.n(p / 60.0 + Seed); }
// years of weather: streaks from above, damp from below
c *= 0.72 + 0.4 * W.n(float2(p.x / 17.0, p.y / 190.0) + Seed * 3.0);
c *= lerp(0.6, 1.0, saturate(p.y / 90.0));
float glow = 0.0;
float hw = WinW * 0.5;
// the frame around a window, and the shade it throws
if (G.x > 0.5 && G.y > 0.5 && abs(w.x) < hw + 9.0 && w.y > -7.0 && w.y < WinH + 9.0) { c = Trim.rgb * (0.7 + 0.3 * W.n(p / 5.0)); }
if (w.w > 0.5)
{
	float2 q = float2(abs(w.x), abs(w.y - WinH * 0.5));
	float in2 = min(hw - q.x, WinH * 0.5 - q.y);
	bool bar = in2 < 5.0 || q.x < 1.8 || abs(w.y - WinH * 0.55) < 1.8;
	float id = W.r(float2(w.z, Seed * 7.0 + 1.0));
	if (bar) { c = Trim.rgb * 0.8; }
	else
	{
		float frost = saturate((16.0 - in2) / 16.0) * W.n(p / 3.0) + 0.25 * saturate(1.0 - w.y / 40.0);
		if (id < Lit)
		{
			float cur = smoothstep(hw * 0.35, hw * 0.55, q.x + 5.0 * W.n(float2(w.y / 30.0, id * 9.0)));
			c = lerp(float3(1.0, 0.55, 0.22), float3(0.52, 0.20, 0.08) * (0.7 + 0.5 * sin(w.x * 0.9)), cur) * (0.55 + 0.45 * saturate(w.y / WinH));
			c = lerp(c, float3(0.75, 0.5, 0.35), frost * 0.5);
			glow = 1.0;
		}
		else { c = lerp(float3(0.010, 0.013, 0.018), float3(0.20, 0.23, 0.28), frost * 0.8); }
	}
}
// snow: on the sills, blown against the wall, and lying at its foot
float drift = 16.0 + 34.0 * W.n(float2(p.x / 95.0, Seed)) + 6.0 * W.n(p / 9.0);
float snow = saturate((drift - p.y) / 5.0);
if (G.x > 0.5 && abs(w.x) < hw + 8.0 && w.y > -7.0 && w.y < 4.0 + 5.0 * W.n(float2(p.x / 11.0, Seed))) { snow = 1.0; }
snow = max(snow, saturate((W.n(p / 34.0 + Seed) * 0.6 + W.n(p / 7.0) * 0.4 - 0.70) * 5.0) * 0.22 * (w.w > 0.5 ? 0.3 : 1.0));
if (glow > 0.5 && snow < 0.5) return float4(c, 1.0);
return float4(lerp(c, float3(0.62, 0.67, 0.75), snow), 0.0);
)");
	const TCHAR* BdNormal = TEXT(R"(
if (Kind > 3.5 || w.w > 0.5) return float3(0, 0, 1);
if (p.y < 16.0 + 34.0 * W.n(float2(p.x / 95.0, Seed)) + 6.0 * W.n(p / 9.0)) return float3(0, 0, 1); // under the drift
if (G.x > 0.5 && G.y > 0.5 && abs(w.x) < WinW * 0.5 + 9.0 && w.y > -7.0 && w.y < WinH + 9.0) return float3(0, 0, 1);
float e = max(0.6, px);
float a = W.h(p, Kind, Seed);
float2 d = float2(W.h(p + float2(e, 0), Kind, Seed) - a, W.h(p + float2(0, e), Kind, Seed) - a) / e;
d *= saturate(1.7 - px / 4.0);
return normalize(float3(-clamp(d, -1.6, 1.6) * 0.8, 1.0));
)");
#endif
}

void AWRDirector::MakeWalls()
{
	if (WallMat) { return; }
#if WITH_EDITOR
	UMaterial* M = NewObject<UMaterial>(this);
	M->MaterialDomain = MD_Surface;
	M->TwoSided = true;
	const auto Add = [M](UMaterialExpression* E) { E->Material = M; M->GetExpressionCollection().AddExpression(E); };
	UMaterialExpressionTextureCoordinate* UV = NewObject<UMaterialExpressionTextureCoordinate>(M); Add(UV);
	struct FPlug { FName Name; UMaterialExpression* From; };
	TArray<FPlug> In;
	In.Add({ TEXT("UV"), UV });
	const auto Scalar = [&](const TCHAR* Name, float Value) { UMaterialExpressionScalarParameter* P = NewObject<UMaterialExpressionScalarParameter>(M); P->ParameterName = Name; P->DefaultValue = Value; Add(P); In.Add({ Name, P }); };
	const auto Vector = [&](const TCHAR* Name) { UMaterialExpressionVectorParameter* P = NewObject<UMaterialExpressionVectorParameter>(M); P->ParameterName = Name; P->DefaultValue = FLinearColor(0.2f, 0.2f, 0.2f); Add(P); In.Add({ Name, P }); };
	Scalar(TEXT("Kind"), 0.f); Scalar(TEXT("Wide"), 100.f); Scalar(TEXT("High"), 100.f); Scalar(TEXT("Seed"), 1.f); Scalar(TEXT("Lit"), 0.f);
	Scalar(TEXT("Cols"), 0.f); Scalar(TEXT("Rows"), 0.f); Scalar(TEXT("WinW"), 90.f); Scalar(TEXT("WinH"), 120.f); Scalar(TEXT("Sill"), 95.f);
	Vector(TEXT("Tint")); Vector(TEXT("Trim"));
	const auto Node = [&](const FString& Code, ECustomMaterialOutputType Type, const TArray<FPlug>& From)
	{
		UMaterialExpressionCustom* C = NewObject<UMaterialExpressionCustom>(M); Add(C);
		C->OutputType = Type;
		C->Inputs.Reset();
		for (const FPlug& F : From) { FCustomInput I; I.InputName = F.Name; I.Input.Connect(0, F.From); C->Inputs.Add(I); }
		C->Code = Code;
		return C;
	};
	UMaterialExpressionCustom* Drawn = Node(FString(BdShared) + BdColor, CMOT_Float4, In);
	UMaterialExpressionScalarParameter* Glow = NewObject<UMaterialExpressionScalarParameter>(M); Glow->ParameterName = TEXT("Glow"); Glow->DefaultValue = 1.f; Add(Glow);
	UMaterialEditorOnlyData* Out = M->GetEditorOnlyData();
	Out->BaseColor.Connect(0, Node(TEXT("return D.rgb * (1.0 - D.a);"), CMOT_Float3, { { TEXT("D"), Drawn } }));
	Out->EmissiveColor.Connect(0, Node(TEXT("return D.rgb * D.a * Glow;"), CMOT_Float3, { { TEXT("D"), Drawn }, { TEXT("Glow"), Glow } }));
	Out->Roughness.Connect(0, Node(TEXT("return 0.86;"), CMOT_Float1, {}));
	Out->Normal.Connect(0, Node(FString(BdShared) + BdNormal, CMOT_Float3, In));
	M->PostEditChange();
	WallMat = M;
	WallCard = BdCard(this, M, false);
	GableCard = BdCard(this, M, true);
#endif
}

void AWRDirector::BuildHouse(USceneComponent* Parent, const FWRJ& J)
{
	MakeWalls();
	if (!WallMat || !WallCard || !GableCard) { return; }
	// X is the way the house faces, Y along its front; it stands on Z 0
	USceneComponent* G = AddGroup(Parent, FVector(J[TEXT("at")][0].N(), J[TEXT("at")][1].N(), 0), FRotator(0, BdNum(J, TEXT("yaw"), 0.f), 0));
	const float W = J[TEXT("size")][0].N(), D = J[TEXT("size")][1].N(), H = J[TEXT("size")][2].N();
	const FString& Of = J[TEXT("of")].S();
	const float Kind = Of == TEXT("logs") ? 0.f : Of == TEXT("boards") ? 1.f : Of == TEXT("brick") ? 2.f : 3.f;
	const FWRJ& Tint = J[TEXT("color")]; const FWRJ& Trim = J[TEXT("trim")]; const FWRJ& Win = J[TEXT("windows")];
	const FLinearColor Wood = Trim.Len() == 3 ? FLinearColor(Trim[0].N(), Trim[1].N(), Trim[2].N()) : FLinearColor(0.10f, 0.09f, 0.08f);
	const float Seed = BdNum(J, TEXT("seed"), 1.f), Glow = BdNum(J, TEXT("glow"), 0.9f);

	const auto Wall = [&](const FVector& At, float Yaw, float Wide, float High, bool bWindows, float Shift, float OfKind, UStaticMesh* Mesh)
	{
		UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
		C->SetMobility(EComponentMobility::Movable);
		C->SetupAttachment(G);
		C->SetStaticMesh(Mesh);
		C->bDisallowNanite = true;
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetCastShadow(false); // the core does
		C->SetRelativeLocationAndRotation(At, FRotator(0, Yaw, 0));
		C->SetRelativeScale3D(FVector(1.0, Wide / 100.0, High / 100.0));
		UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(WallMat, this);
		Mid->SetScalarParameterValue(TEXT("Kind"), OfKind);
		Mid->SetScalarParameterValue(TEXT("Wide"), Wide);
		Mid->SetScalarParameterValue(TEXT("High"), High);
		Mid->SetScalarParameterValue(TEXT("Seed"), Seed + Shift);
		Mid->SetScalarParameterValue(TEXT("Lit"), BdNum(J, TEXT("lit"), 0.f));
		Mid->SetScalarParameterValue(TEXT("Glow"), Glow);
		if (bWindows && Win.Len() >= 5)
		{
			Mid->SetScalarParameterValue(TEXT("Cols"), Win[0].N());
			Mid->SetScalarParameterValue(TEXT("Rows"), Win[1].N());
			Mid->SetScalarParameterValue(TEXT("WinW"), Win[2].N());
			Mid->SetScalarParameterValue(TEXT("WinH"), Win[3].N());
			Mid->SetScalarParameterValue(TEXT("Sill"), Win[4].N());
		}
		Mid->SetVectorParameterValue(TEXT("Tint"), FLinearColor(Tint[0].N(), Tint[1].N(), Tint[2].N()));
		Mid->SetVectorParameterValue(TEXT("Trim"), Wood);
		C->SetMaterial(0, Mid);
		C->RegisterComponent();
	};
	const auto Beam = [&](const FVector& At, const FVector& Size, const FRotator& Rot = FRotator::ZeroRotator) { Box(G, At, Size, Wood, Rot); };
	const auto Snowed = [&](const FVector& At, const FVector& Size, const FRotator& Rot = FRotator::ZeroRotator) { ApplyArtSurface(Box(G, At, Size, FLinearColor(0.8f, 0.84f, 0.92f), Rot), TEXT("snow_ground"), 2.f); };

	Box(G, FVector(0, 0, H * 0.5f - 2.f), FVector(D - 6.f, W - 6.f, H), FLinearColor(0.02f, 0.02f, 0.02f));
	Wall(FVector(D * 0.5f, 0, 0), 0.f, W, H, true, 0.f, Kind, WallCard);
	Wall(FVector(-D * 0.5f, 0, 0), 180.f, W, H, false, 1.3f, Kind, WallCard);
	Wall(FVector(0, W * 0.5f, 0), 90.f, D, H, false, 2.6f, Kind, WallCard);
	Wall(FVector(0, -W * 0.5f, 0), -90.f, D, H, false, 3.9f, Kind, WallCard);
	for (int32 sx = -1; sx <= 1; sx += 2) { for (int32 sy = -1; sy <= 1; sy += 2) { Beam(FVector(sx * D * 0.5f, sy * W * 0.5f, H * 0.5f), Kind < 0.5f ? FVector(24, 24, H) : FVector(12, 12, H)); } }

	const float Rise = BdNum(J, TEXT("gable"), 0.f);
	if (Rise > 0.f)
	{
		// the ridge runs along the front, so the front looks at the eaves
		const float Half = D * 0.5f + 55.f, Slope = FMath::RadiansToDegrees(FMath::Atan2(Rise, D * 0.5f));
		const float Long = Half / FMath::Cos(FMath::DegreesToRadians(Slope));
		for (int32 s = -1; s <= 1; s += 2)
		{
			const FVector Mid(s * Half * 0.5f, 0, H + Rise - Rise / (D * 0.5f) * Half * 0.5f);
			Beam(Mid + FVector(0, 0, 4), FVector(Long, W + 90.f, 9), FRotator(-s * Slope, 0, 0));
			Snowed(Mid + FVector(0, 0, 22), FVector(Long + 8.f, W + 98.f, 28), FRotator(-s * Slope, 0, 0));
			Wall(FVector(0, s * W * 0.5f, H), s * 90.f, D, Rise, false, 5.f + s, Kind, GableCard);
		}
		if (J.Has(TEXT("chimney"))) { Box(G, FVector(-D * 0.18f, W * 0.28f, H + Rise + 20.f), FVector(62, 62, 150), FLinearColor(0.09f, 0.07f, 0.06f)); Snowed(FVector(-D * 0.18f, W * 0.28f, H + Rise + 100.f), FVector(70, 70, 14)); }
	}
	else
	{
		Beam(FVector(0, 0, H + 14.f), FVector(D + 26.f, W + 26.f, 28));
		Snowed(FVector(0, 0, H + 38.f), FVector(D + 20.f, W + 20.f, 24));
	}

	if (J.Has(TEXT("door")))
	{
		const FWRJ& Door = J[TEXT("door")];
		const float Y = BdNum(Door, TEXT("y"), 0.f), Dw = 104.f, Dh = 212.f, X = D * 0.5f;
		const bool bOpen = Door[TEXT("open")].B();
		if (bOpen) { Wall(FVector(X + 2.f, Y, 6), 0.f, Dw, Dh, false, 7.f, 4.f, WallCard); }
		else { Box(G, FVector(X + 1.f, Y, 6 + Dh * 0.5f), FVector(5, Dw, Dh), Wood * 0.8f); }
		for (int32 s = -1; s <= 1; s += 2) { Beam(FVector(X + 4.f, Y + s * (Dw * 0.5f + 6.f), Dh * 0.5f + 6.f), FVector(16, 12, Dh + 12.f)); }
		Beam(FVector(X + 4.f, Y, Dh + 12.f), FVector(16, Dw + 36.f, 14));
		Snowed(FVector(X + 8.f, Y, Dh + 21.f), FVector(20, Dw + 36.f, 6));
		if (bOpen)
		{
			// the leaf stands open against the wall; the light of the room falls out, low, warm, with everybody's shadow in it
			Box(G, FVector(X + 46.f, Y + Dw * 0.5f + 10.f, 6 + Dh * 0.5f), FVector(96, 5, Dh), Wood * 0.8f, FRotator(0, 18, 0));
			const FVector At(X + 14.f, Y, 128.f);
			USpotLightComponent* L = AddSpotLight(G, At, FRotator(BdNum(Door, TEXT("pitch"), -7.f), BdNum(Door, TEXT("aim"), 0.f), 0), FLinearColor(1.f, 0.56f, 0.24f), BdNum(Door, TEXT("cd"), 120.f), 2600.f, BdNum(Door, TEXT("cone"), 40.f), true);
			L->SetSourceRadius(22.f);
			L->SetVolumetricScatteringIntensity(1.2f);
		}
	}
	if (J.Has(TEXT("porch")))
	{
		const float Out = J[TEXT("porch")].N(), Top = FMath::Min(H - 12.f, 268.f), X = D * 0.5f;
		for (int32 k = 0; k < 4; ++k) { Beam(FVector(X + Out - 10.f, W * (-0.5f + k / 3.f) * 0.96f, Top * 0.5f), FVector(15, 15, Top)); }
		Beam(FVector(X + Out * 0.5f, 0, Top + 5.f), FVector(Out + 30.f, W + 30.f, 10), FRotator(-7, 0, 0));
		Snowed(FVector(X + Out * 0.5f, 0, Top + 21.f), FVector(Out + 38.f, W + 38.f, 22), FRotator(-7, 0, 0));
	}
}
