// The new picture: light from a sky picture, contact shadows, soft shadow edges, light that bounces, reflections, detail on plain
// shapes, tone and motion blur. All of it hangs on one switch, "New picture" on the page Picture of the debug menu, which is OFF:
// without it nothing here is loaded, made or changed. What it is for, and what is still a guess: docs/rendering.md.

#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/TextureCube.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#ifdef LoadImage // Windows has a macro of that name
#undef LoadImage
#endif
#include "ImageUtils.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/Paths.h"
#include "RHI.h"
#if WITH_EDITOR
#include "Materials/MaterialExpressionCustom.h"
#include "Materials/MaterialExpressionScalarParameter.h"
#include "Materials/MaterialExpressionTransform.h"
#include "Materials/MaterialExpressionTransformPosition.h"
#include "Materials/MaterialExpressionTruncateLWC.h"
#include "Materials/MaterialExpressionVectorParameter.h"
#include "Materials/MaterialExpressionVertexNormalWS.h"
#include "Materials/MaterialExpressionWorldPosition.h"
#include "TextureCompiler.h"
#endif

namespace
{
	const float RnSoft = 3.01f; // the size of a lamp whose scene gave it none. An odd number, to know it again

	void RnSetVar(const TCHAR* Name, float Value)
	{
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name)) { Var->Set(Value, ECVF_SetByCode); }
	}
	float RnGetVar(const TCHAR* Name, float Default)
	{
		const IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(Name);
		return Var ? Var->GetFloat() : Default;
	}

	struct FRnFinish { const TCHAR* Name; float Kind; };
	const FRnFinish RnFinishes[] = { { TEXT("paint"), 0 }, { TEXT("metal"), 1 }, { TEXT("wood"), 2 }, { TEXT("snow"), 3 }, { TEXT("plaster"), 4 }, { TEXT("cloth"), 5 }, { TEXT("rubber"), 6 }, { TEXT("skin"), 7 }, { TEXT("tile"), 8 }, { TEXT("card"), 9 } };

	/** What a shape is probably made of, if nobody said. */
	float RnGuess(const FLinearColor& C, const FVector& Size)
	{
		const float Most = FMath::Max3(C.R, C.G, C.B), Least = FMath::Min3(C.R, C.G, C.B);
		if (Most > 0.72f && Least > 0.68f) { return 3.f; }
		if (C.R > 0.6f && C.G > 0.4f && C.B > 0.3f && C.R > C.B * 1.3f) { return 7.f; }
		if (Most < 0.045f) { return 6.f; }
		if (C.R > C.G * 1.25f && C.G > C.B * 1.25f && C.R < 0.4f) { return 2.f; }
		if (Most - Least < Most * 0.25f)
		{
			// grey: a wall if it is large both ways, else a post, a rail, a frame
			const float A = (float)FMath::Abs(Size.X), B = (float)FMath::Abs(Size.Y), D = (float)FMath::Abs(Size.Z);
			return A + B + D - FMath::Max3(A, B, D) - FMath::Min3(A, B, D) > 90.f ? 4.f : 1.f;
		}
		return 0.f;
	}

#if WITH_EDITOR
	// The code between the marks is also what tools/render/preview.js draws, so keep to what both languages know.
	// P is the place on the shape in cm and turns with it; Px is how many cm one point of the picture covers there.
	const TCHAR* RnShared = TEXT(R"(
struct FFinish
{
//<shared>
	float h(float3 p) { p = frac(p * 0.1031); p += dot(p, p.zyx + 31.32); return frac((p.x + p.y) * p.z); }
	// soft noise and how it rises: x the value, yzw the slope
	float4 nd(float3 q)
	{
		float3 i = floor(q), f = q - i;
		float3 u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0), du = 30.0 * f * f * (f * (f - 2.0) + 1.0);
		float a = h(i), b = h(i + float3(1.0, 0.0, 0.0)), c = h(i + float3(0.0, 1.0, 0.0)), d = h(i + float3(1.0, 1.0, 0.0));
		float e = h(i + float3(0.0, 0.0, 1.0)), f1 = h(i + float3(1.0, 0.0, 1.0)), g = h(i + float3(0.0, 1.0, 1.0)), h1 = h(i + float3(1.0, 1.0, 1.0));
		float k1 = b - a, k2 = c - a, k3 = e - a, k4 = a - b - c + d, k5 = a - c - e + g, k6 = a - b - e + f1, k7 = -a + b + c - d + e - f1 - g + h1;
		float v = a + k1 * u.x + k2 * u.y + k3 * u.z + k4 * u.x * u.y + k5 * u.y * u.z + k6 * u.z * u.x + k7 * u.x * u.y * u.z;
		return float4(v, du.x * (k1 + k4 * u.y + k6 * u.z + k7 * u.y * u.z), du.y * (k2 + k5 * u.z + k4 * u.x + k7 * u.z * u.x), du.z * (k3 + k6 * u.x + k5 * u.y + k7 * u.x * u.y));
	}
	// one layer: how fine (per cm, each way), how high (cm). Gone before it is finer than the picture, or it would flicker
	float4 lay(float3 p, float3 fine, float high, float px)
	{
		float w = 1.0 - smoothstep(0.25, 0.7, px * max(fine.x, max(fine.y, fine.z)));
		if (w <= 0.0) { return float4(0.5, 0.0, 0.0, 0.0); }
		float4 n = nd(p * fine);
		return float4(lerp(0.5, n.x, w), n.yzw * fine * (high * w));
	}
	float is(float kind, float k) { return abs(kind - k) < 0.5 ? 1.0 : 0.0; }
	// yzw the slope of the surface, x how rough it is
	float4 detail(float3 p, float3 size, float kind, float px)
	{
		float3 s = abs(size);
		float3 grain = s.x >= s.y && s.x >= s.z ? float3(0.05, 1.0, 1.0) : s.y >= s.z ? float3(1.0, 0.05, 1.0) : float3(1.0, 1.0, 0.05);
		float4 worn = lay(p + 150.0, float3(0.045, 0.045, 0.045), 1.0, px); // hand-sized patches, for every surface: nothing is equally rough everywhere
		float4 a = float4(0.5, 0.0, 0.0, 0.0), b = a;
		float rough = 0.5, much = 0.12;
		if (kind < 0.5) { a = lay(p, float3(2.6, 2.6, 2.6), 0.012, px); b = lay(p, float3(0.11, 0.11, 0.11), 0.10, px); rough = 0.48; much = 0.22; }
		else if (kind < 1.5) { a = lay(p, float3(3.4, 3.4, 3.4), 0.007, px); b = lay(p, float3(0.07, 0.07, 0.07), 0.16, px); rough = 0.38; much = 0.30; }
		else if (kind < 2.5) { a = lay(p, grain * 3.1, 0.045, px); b = lay(p, grain * 0.7, 0.13, px); rough = 0.74; much = 0.16; }
		else if (kind < 3.5) { a = lay(p, float3(1.9, 1.9, 1.9), 0.10, px); b = lay(p, float3(0.12, 0.12, 0.12), 1.0, px); rough = 0.84; much = 0.16; }
		else if (kind < 4.5) { a = lay(p, float3(2.4, 2.4, 2.4), 0.03, px); b = lay(p, float3(0.30, 0.30, 0.30), 0.09, px); rough = 0.86; much = 0.14; }
		else if (kind < 5.5) { a = lay(p, float3(4.2, 4.2, 4.2), 0.05, px); b = lay(p, float3(0.13, 0.13, 0.13), 0.9, px); rough = 0.92; much = 0.08; }
		else if (kind < 6.5) { a = lay(p, float3(2.2, 2.2, 2.2), 0.03, px); b = lay(p, float3(0.2, 0.2, 0.2), 0.08, px); rough = 0.68; much = 0.24; }
		else if (kind < 7.5) { a = lay(p, float3(3.0, 3.0, 3.0), 0.02, px); rough = 0.55; much = 0.12; }
		else if (kind < 8.5) { a = lay(p, float3(0.05, 0.05, 0.05), 0.12, px); b = lay(p, float3(2.0, 2.0, 2.0), 0.004, px); rough = 0.24; much = 0.30; }
		else { a = lay(p, float3(2.8, 2.8, 2.8), 0.012, px); b = lay(p, float3(0.16, 0.16, 0.16), 0.12, px); rough = 0.80; much = 0.10; }
		return float4(clamp(rough + much * (worn.x - 0.5) * 2.0 + 0.10 * (a.x - 0.5), 0.12, 1.0), a.yzw + b.yzw);
	}
	// how much lighter or darker the colour is here
	float tone(float3 p, float3 size, float kind, float px)
	{
		float3 s = abs(size);
		float3 grain = s.x >= s.y && s.x >= s.z ? float3(0.05, 1.0, 1.0) : s.y >= s.z ? float3(1.0, 0.05, 1.0) : float3(1.0, 1.0, 0.05);
		float dirt = lay(p + 150.0, float3(0.045, 0.045, 0.045), 1.0, px).x * 0.6 + lay(p + 20.0, float3(0.17, 0.17, 0.17), 1.0, px).x * 0.4;
		float t = 0.86 + 0.28 * dirt;
		if (kind > 1.5 && kind < 2.5) { t *= 0.62 + 0.45 * lay(p, grain * 0.7, 1.0, px).x + 0.32 * lay(p, grain * 3.1, 1.0, px).x; }
		else if (kind > 2.5 && kind < 3.5) { t = 0.95 + 0.08 * dirt; }
		return t;
	}
//</shared>
};
FFinish F;
)");
	const TCHAR* RnPlace = TEXT(R"(
float3 Size = float3(length(AX), length(AY), length(AZ));
float3 P = At * Size + float3(37.0, 53.0, 71.0) * Seed;
float Px = length(abs(DDX(P)) + abs(DDY(P)));
)");
	const TCHAR* RnDetail = TEXT(R"(
return F.detail(P, Size, Kind, Px);
)");
	const TCHAR* RnTone = TEXT(R"(
return Color.rgb * F.tone(P, Size, Kind, Px);
)");

	/** Still compiling, or it never will. The name of what it asks for has changed between engine versions. */
	template<class T> bool RnNotReady(T* Mat, bool& bAsked)
	{
		if constexpr (requires { Mat->IsCompilingOrHadCompileError(GMaxRHIFeatureLevel); }) { return Mat->IsCompilingOrHadCompileError(GMaxRHIFeatureLevel); }
		else if constexpr (requires { Mat->IsCompilingOrHadCompileError(GMaxRHIShaderPlatform); }) { return Mat->IsCompilingOrHadCompileError(GMaxRHIShaderPlatform); }
		else { bAsked = false; return false; }
	}

	struct FRnPlug { FName Name; UMaterialExpression* From; };

	/**
	 * The one material of all plain shapes. How large a shape is now, and how it is turned, is asked of its place in the world: props
	 * are hidden by making them tiny, and some grow, so nothing noted down when they were made would stay true.
	 */
	UMaterial* RnSurface(UObject* Outer)
	{
		UMaterial* M = NewObject<UMaterial>(Outer);
		M->MaterialDomain = MD_Surface;
		M->bTangentSpaceNormal = false;
		const auto Add = [M](UMaterialExpression* E) { E->Material = M; M->GetExpressionCollection().AddExpression(E); };
		const auto Node = [&](const FString& Code, ECustomMaterialOutputType Type, const TArray<FRnPlug>& From)
		{
			UMaterialExpressionCustom* C = NewObject<UMaterialExpressionCustom>(M); Add(C);
			C->OutputType = Type;
			C->Inputs.Reset();
			for (const FRnPlug& F : From) { FCustomInput I; I.InputName = F.Name; I.Input.Connect(0, F.From); C->Inputs.Add(I); }
			C->Code = Code;
			return C;
		};
		TArray<FRnPlug> In;
		UMaterialExpressionWorldPosition* World = NewObject<UMaterialExpressionWorldPosition>(M); Add(World);
		UMaterialExpressionTransformPosition* Local = NewObject<UMaterialExpressionTransformPosition>(M); Add(Local);
		Local->TransformSourceType = TRANSFORMPOSSOURCE_World;
		Local->TransformType = TRANSFORMPOSSOURCE_Local;
		Local->Input.Connect(0, World);
		UMaterialExpressionTruncateLWC* At = NewObject<UMaterialExpressionTruncateLWC>(M); Add(At);
		At->Input.Connect(0, Local);
		In.Add({ TEXT("At"), At });
		const auto Scalar = [&](const TCHAR* Name, float Value, int32 Own)
		{
			UMaterialExpressionScalarParameter* P = NewObject<UMaterialExpressionScalarParameter>(M);
			P->ParameterName = Name; P->DefaultValue = Value;
			if (Own >= 0) { P->bUseCustomPrimitiveData = true; P->PrimitiveDataIndex = (uint8)Own; }
			Add(P); In.Add({ Name, P });
		};
		TArray<FRnPlug> Axes;
		const auto Axis = [&](const TCHAR* Name, const TCHAR* Code)
		{
			UMaterialExpressionTransform* T = NewObject<UMaterialExpressionTransform>(M); Add(T);
			T->TransformSourceType = TRANSFORMSOURCE_Local;
			T->TransformType = TRANSFORM_World;
			T->Input.Connect(0, Node(Code, CMOT_Float3, {}));
			Axes.Add({ Name, T }); In.Add({ Name, T });
		};
		Axis(TEXT("AX"), TEXT("return float3(1.0, 0.0, 0.0);")); Axis(TEXT("AY"), TEXT("return float3(0.0, 1.0, 0.0);")); Axis(TEXT("AZ"), TEXT("return float3(0.0, 0.0, 1.0);"));
		Scalar(TEXT("Seed"), 0.f, 4);
		Scalar(TEXT("Kind"), 0.f, -1);
		UMaterialExpressionCustom* Drawn = Node(FString(RnShared) + RnPlace + RnDetail, CMOT_Float4, In);
		UMaterialExpressionVectorParameter* Color = NewObject<UMaterialExpressionVectorParameter>(M);
		Color->ParameterName = TEXT("Color"); Color->DefaultValue = FLinearColor(0.2f, 0.2f, 0.2f); Add(Color);
		TArray<FRnPlug> Tinted = In; Tinted.Add({ TEXT("Color"), Color });
		// the slope is measured along the shape's own axes
		Axes.Add({ TEXT("D"), Drawn });
		UMaterialExpressionCustom* Turned = Node(TEXT("return AX / max(length(AX), 0.000001) * D.y + AY / max(length(AY), 0.000001) * D.z + AZ / max(length(AZ), 0.000001) * D.w;"), CMOT_Float3, Axes);
		UMaterialExpressionVertexNormalWS* Flat = NewObject<UMaterialExpressionVertexNormalWS>(M); Add(Flat);
		UMaterialExpressionScalarParameter* Much = NewObject<UMaterialExpressionScalarParameter>(M);
		Much->ParameterName = TEXT("Much"); Much->DefaultValue = 1.f; Add(Much);
		UMaterialEditorOnlyData* Out = M->GetEditorOnlyData();
		Out->BaseColor.Connect(0, Node(FString(RnShared) + RnPlace + RnTone, CMOT_Float3, Tinted));
		Out->Roughness.Connect(0, Node(TEXT("return D.x;"), CMOT_Float1, { { TEXT("D"), Drawn } }));
		Out->Normal.Connect(0, Node(TEXT("float3 n = normalize(N); float3 g = G - n * dot(G, n); return normalize(n - g * Much);"), CMOT_Float3, { { TEXT("N"), Flat }, { TEXT("G"), Turned }, { TEXT("Much"), Much } }));
		M->PostEditChange();
		return M;
	}
#endif

	/** A picture of the whole sky, twice as wide as high, onto the six sides of a cube. Its middle is turned to look along Yaw. */
	UTextureCube* RnSky(UObject* Outer, const FString& Name, int32 Yaw)
	{
#if WITH_EDITOR
		const FString File = FPaths::Combine(UWRGame::DefaultDataDir(), TEXT("sky"), Name + TEXT(".hdr"));
		FImage Picture;
		if (!FPaths::FileExists(File) || !FImageUtils::LoadImage(*File, Picture)) { UE_LOG(LogWhiteout, Warning, TEXT("Picture: cannot read %s. Run CopyData.bat. There is no light from the sky."), *File); return nullptr; }
		Picture.ChangeFormat(ERawImageFormat::RGBA32F, EGammaSpace::Linear);
		const TArrayView64<FLinearColor> Px = Picture.AsRGBA32F();
		const int32 Wide = Picture.SizeX, High = Picture.SizeY, N = 64;
		if (Wide < 8 || High < 4) { return nullptr; }
		const auto Look = [&](const FVector& Way)
		{
			const double U = ((FMath::Atan2(Way.Y, Way.X) - FMath::DegreesToRadians((double)Yaw)) / (2.0 * UE_DOUBLE_PI) + 0.5) * Wide - 0.5, V = FMath::Clamp(FMath::Acos(FMath::Clamp(Way.Z, -1.0, 1.0)) / UE_DOUBLE_PI * High - 0.5, 0.0, High - 1.0);
			const int32 X0 = FMath::FloorToInt32(U), Y0 = FMath::FloorToInt32(V), Y1 = FMath::Min(Y0 + 1, High - 1);
			const float FX = (float)(U - X0), FY = (float)(V - Y0);
			const auto Dot = [&](int32 X, int32 Y) { return Px[(int64)Y * Wide + (X % Wide + Wide) % Wide]; };
			return FMath::Lerp(FMath::Lerp(Dot(X0, Y0), Dot(X0 + 1, Y0), FX), FMath::Lerp(Dot(X0, Y1), Dot(X0 + 1, Y1), FX), FY);
		};
		TArray<FFloat16Color> Sides; Sides.SetNum(N * N * 6);
		for (int32 Side = 0; Side < 6; ++Side)
		{
			for (int32 Y = 0; Y < N; ++Y)
			{
				for (int32 X = 0; X < N; ++X)
				{
					const double A = (X + 0.5) / N * 2.0 - 1.0, B = (Y + 0.5) / N * 2.0 - 1.0;
					// which way a point of each side looks: the order and the turn in which a graphics card reads a cube
					const FVector Ways[6] = { FVector(1, -B, -A), FVector(-1, -B, A), FVector(A, 1, B), FVector(A, -1, -B), FVector(A, -B, 1), FVector(-A, -B, -1) };
					Sides[(Side * N + Y) * N + X] = FFloat16Color(Look(Ways[Side].GetSafeNormal()));
				}
			}
		}
		UTextureCube* Cubed = NewObject<UTextureCube>(Outer);
		Cubed->Source.Init(N, N, 6, 1, TSF_RGBA16F, reinterpret_cast<const uint8*>(Sides.GetData()));
		Cubed->SRGB = false;
		Cubed->CompressionSettings = TC_HDR;
		Cubed->MipGenSettings = TMGS_NoMipmaps;
		Cubed->NeverStream = true;
		Cubed->PostEditChange();
		UTexture* Waiting[] = { Cubed };
		FTextureCompilingManager::Get().FinishCompilation(Waiting);
		UE_LOG(LogWhiteout, Display, TEXT("Picture: sky '%s' turned %d, %d x %d."), *Name, Yaw, Wide, High);
		return Cubed;
#else
		return nullptr;
#endif
	}
}

// ------------------------------------------------------------------ what is on

/** One part of the new picture. Key 0: the picture as it always was. */
float AWRDirector::Pic(const TCHAR* Key, float Default) const
{
	return Tune(TEXT("pic.on"), 0.f) > 0.5f ? Tune(Key, Default) : 0.f;
}

/** Everything of the new picture that is set once and stays, whenever a slider moves. After ApplyTuning has set the old values. */
void AWRDirector::ApplyPicture()
{
	const bool bOn = Pic(TEXT("pic.on"), 0.f) > 0.5f;
	if (!bOn && !bPicture) { return; } // never been on: nothing to take back
	const bool bSwitched = bOn != bPicture;
	bPicture = bOn;

	// ----- the camera
	const bool bTone = Pic(TEXT("pic.tone"), 1.f) > 0.5f;
	const bool bBounce = Pic(TEXT("pic.bounce"), 1.f) > 0.5f && CanBounce();
	const int32 Level = bOn ? FMath::Clamp(FMath::RoundToInt32(Tune(TEXT("pic.quality"), 3.f)), 1, 4) : 0;
	bBounceOn = bBounce && Level > 1;
	if (UCameraComponent* Cam = Camera ? Camera->GetCameraComponent() : nullptr)
	{
		FPostProcessSettings& PP = Cam->PostProcessSettings;
		if (bOn) { PP.BloomIntensity = Tune(TEXT("pic.glow"), 0.4f); }
		PP.bOverride_MotionBlurTargetFPS = bOn; PP.MotionBlurTargetFPS = 30;
		// a softer shoulder keeps the colour of fires and lamps; the local part takes the brightest spots down without darkening the rest
		PP.bOverride_FilmShoulder = bTone; PP.FilmShoulder = 0.32f;
		PP.bOverride_LocalExposureHighlightContrastScale = bTone; PP.LocalExposureHighlightContrastScale = 0.75f;
		PP.bOverride_LocalExposureShadowContrastScale = bTone; PP.LocalExposureShadowContrastScale = 0.9f;
		PP.bOverride_DynamicGlobalIlluminationMethod = bOn; PP.DynamicGlobalIlluminationMethod = bBounceOn ? EDynamicGlobalIlluminationMethod::Lumen : EDynamicGlobalIlluminationMethod::None;
		PP.bOverride_ReflectionMethod = bOn; PP.ReflectionMethod = bBounceOn ? EReflectionMethod::Lumen : EReflectionMethod::ScreenSpace;
		PP.bOverride_LumenSceneLightingUpdateSpeed = bBounceOn; PP.LumenSceneLightingUpdateSpeed = 2.f; // or light creeps in after a cut
		PP.bOverride_LumenFinalGatherLightingUpdateSpeed = bBounceOn; PP.LumenFinalGatherLightingUpdateSpeed = 2.f;
		PP.bOverride_LumenSkylightLeaking = bBounceOn; PP.LumenSkylightLeaking = 0.02f;
	}

	// ----- how much work the card is given
	if (Level != PictureLevel)
	{
		static const TCHAR* Names[] = { TEXT("sg.GlobalIlluminationQuality"), TEXT("sg.ReflectionQuality"), TEXT("sg.ShadowQuality"), TEXT("r.ScreenPercentage") };
		// the last one is how many of the pixels are drawn, in percent; 0 leaves it as it was
		static const float Levels[4][4] = { { 0, 2, 2, 75 }, { 1, 1, 2, 85 }, { 2, 2, 3, 0 }, { 3, 3, 3, 0 } };
		if (PictureLevel == 0) { for (int32 i = 0; i < 4; ++i) { LevelWas[i] = RnGetVar(Names[i], i < 3 ? 3.f : 100.f); } }
		for (int32 i = 0; i < 4; ++i) { RnSetVar(Names[i], Level && Levels[Level - 1][i] + (i < 3 ? 1.f : 0.f) > 0.f ? Levels[Level - 1][i] : LevelWas[i]); }
		PictureLevel = Level;
	}

	SoftWait = 0.f;
	TickSoftLights(0.f);
	const float Much = Pic(TEXT("pic.surface"), 1.f);
#if WITH_EDITOR
	if (Much > 0.f && !SurfaceMat) { SurfaceMat = RnSurface(this); SurfaceAsk = 0.0; }
#endif
	for (const TPair<FString, TObjectPtr<UMaterialInstanceDynamic>>& M : SurfaceMids) { if (M.Value) { M.Value->SetScalarParameterValue(TEXT("Much"), Much); } }
	ShowSurfaces(Much > 0.f && bSurfaceReady);
	if (bSwitched) { UE_LOG(LogWhiteout, Display, TEXT("Picture: %s, level %d, bounced light %d, surfaces %d."), bOn ? TEXT("new") : TEXT("old"), Level, bBounceOn, bSurfaceOn); }
}

/** Light that bounces needs a distance field of every model, and those are only made if the game was started for it. */
bool AWRDirector::CanBounce()
{
	const bool bFields = RnGetVar(TEXT("r.GenerateMeshDistanceFields"), 0.f) > 0.5f;
	if (!bFields && !bBounceTold) { bBounceTold = true; UE_LOG(LogWhiteout, Display, TEXT("Picture: no bounced light, the game was started without r.GenerateMeshDistanceFields (docs/rendering.md).")); }
	return bFields;
}

/** How much the picture blurs along what moves. */
float AWRDirector::PictureBlur() const
{
	const float Old = Seq.IsValid() ? 0.18f : 0.f;
	return bPicture ? Tune(TEXT("pic.blur"), 0.3f) * (bWalking ? 0.8f : 1.f) : Old;
}

/** How much of the old flat light on people is left, now that the sky lights them too. */
float AWRDirector::FlatLeft() const
{
	return FMath::Lerp(1.f, Tune(TEXT("pic.flat"), 0.6f), SkyPart);
}

/** The moon, likewise: the sky has part of its light. */
float AWRDirector::MoonLeft() const
{
	return FMath::Lerp(1.f, Tune(TEXT("pic.moon"), 0.7f), SkyPart);
}

// ------------------------------------------------------------------ lamps

/** A lamp has a size, so its shadows get softer further off; and what stands on something throws a small dark edge on it. */
void AWRDirector::SoftenLight(ULightComponent* L) const
{
	if (!L) { return; }
	const float Much = Pic(TEXT("pic.contact"), 0.7f);
	const bool bSoft = Pic(TEXT("pic.soft"), 1.f) > 0.5f, bSun = L->IsA<UDirectionalLightComponent>();
	const float Long = L->CastShadows && Much > 0.f ? (bSun ? 20.f : 14.f) : 0.f, Dark = Long > 0.f ? Much : 1.f;
	bool bDirty = false;
	if (L->ContactShadowLength != Long || L->ContactShadowCastingIntensity != Dark)
	{
		L->ContactShadowLength = Long;
		L->ContactShadowLengthInWS = Long > 0.f;
		L->ContactShadowCastingIntensity = Dark;
		bDirty = true;
	}
	// a light that is only for people must not light the walls around them by way of the bounce
	const bool bBounces = !bPicture || L->LightingChannels.bChannel0;
	if ((L->bAffectGlobalIllumination != 0) != bBounces) { L->bAffectGlobalIllumination = bBounces; bDirty = true; }
	if (bDirty) { L->MarkRenderStateDirty(); }
	if (UPointLightComponent* P = Cast<UPointLightComponent>(L))
	{
		if (bSoft && P->SourceRadius <= 0.f) { P->SetSourceRadius(RnSoft); }
		else if (!bSoft && P->SourceRadius == RnSoft) { P->SetSourceRadius(0.f); }
	}
	else if (UDirectionalLightComponent* D = Cast<UDirectionalLightComponent>(L))
	{
		const float Wide = bSoft && D == Moon.Get() ? 4.f : 0.5357f; // 0.5357 is the engine's own; behind this much snow the moon is a smear
		if (D->LightSourceAngle != Wide) { D->SetLightSourceAngle(Wide); }
	}
}

/** Scenes hang up lamps at any time and in many places: those are looked for twice a second. */
void AWRDirector::TickSoftLights(float Dt)
{
	SoftWait -= Dt;
	if (SoftWait > 0.f) { return; }
	SoftWait = 0.5f;
	TInlineComponentArray<ULightComponent*> Lamps(this);
	for (ULightComponent* L : Lamps) { SoftenLight(L); }
}

// ------------------------------------------------------------------ the sky

/** Once a frame. Air: the colour of the haze outside; the sky has the same, so that ground, air and sky belong together. */
void AWRDirector::TickPicture(float Dt, bool bRoom, const FLinearColor& Air)
{
	SkyPart = 0.f;
	if (bPicture)
	{
		TickSoftLights(Dt);
		TickSurfaces();
	}

	// by day there is light from the whole sky in the old picture too, or every side away from the moon would be black
	const float Power = FMath::Lerp(Pic(TEXT("pic.sky"), 0.55f), Tune(TEXT("look.daysky"), 0.8f), DayNow);
	const bool bShow = Power > 0.f && bLookReal;
	if (bShow)
	{
		const FString Want = (bWalking && !IsVigil()) || !bPicture || DayNow > 0.3f ? TEXT("overcast_day") : CurStage == TEXT("coast") && !bRealIntro ? TEXT("dawn") : TEXT("storm_night");
		// the pale part of the clouds stands where the moon is
		const int32 Turn = Moon ? FMath::RoundToInt32(FRotator::ClampAxis(Moon->GetComponentRotation().Yaw + 180.0) / 15.0) % 24 * 15 : 0;
		const FString Which = FString::Printf(TEXT("%s_%d"), *Want, Turn);
		if (!Skies.Contains(Which)) { Skies.Add(Which, RnSky(this, Want, Turn)); }
		UTextureCube* Seen = Skies.FindRef(Which);
		if (!Sky && Seen)
		{
			Sky = NewObject<USkyLightComponent>(this);
			Sky->SetMobility(EComponentMobility::Movable);
			Sky->SetupAttachment(Root);
			Sky->SourceType = SLS_SpecifiedCubemap;
			Sky->Cubemap = Seen;
			Sky->bLowerHemisphereIsBlack = false; // the pictures have snow down there
			Sky->SetVolumetricScatteringIntensity(0.f); // the storm lets the air shine by itself
			Sky->SetIntensity(0.f);
			Sky->RegisterComponent();
		}
		if (Sky && Seen)
		{
			if (!Sky->IsVisible()) { Sky->SetVisibility(true); } // first: a hidden one may not take in a new picture
			if (Sky->Cubemap.Get() != Seen) { Sky->SetCubemap(Seen); }
			const float Bright = FMath::Max3(Air.R, Air.G, Air.B);
			if (Bright > 0.f) { Sky->SetLightColor(FLinearColor(Air.R / Bright, Air.G / Bright, Air.B / Bright)); }
			// Indoors walls keep it out only where light is traced; without that it has to be taken away by hand
			const float Comes = bRoom ? (bBounceOn ? 0.5f : 0.15f) : 1.f;
			Sky->SetIntensity(Bright * Power * Comes);
			if (bPicture) { SkyPart = Comes * FMath::Min(1.f, Power / 0.55f); } // the other lights give way only as far as this one has come
		}
	}
	else if (Sky && Sky->IsVisible()) { Sky->SetVisibility(false); }
}

// ------------------------------------------------------------------ day and night

/**
 * Every place is lit for the night. The mornings, the road and the stops are by day: a dark winter day under thick cloud, first
 * light in the morning and late afternoon at a stop. The openings, the nights, the last leg and the endings stay as they are.
 */
float AWRDirector::DayWanted() const
{
	if (!Game || bWalking || bRealIntro || !bLookReal || Game->IsLastLeg()) { return 0.f; } // a walk has a daylight of its own
	const FString Phase = Game->GetPhase();
	float Day = Phase == TEXT("morning") ? 0.55f : Phase == TEXT("road") ? 1.f : Phase == TEXT("stop") ? 0.7f : 0.f;
	if (Game->GetDay() == DuskDay) { Day = FMath::Min(Day, 0.7f * DuskLeft); }
	const FSceneLook* Look = SceneLooks.Find(CurStage);
	return FMath::Clamp(Day * (Look ? Look->Day : 1.f) * Tune(TEXT("look.day"), 1.f), 0.f, 1.f);
}

void AWRDirector::TickDay(float Dt)
{
	const float Want = DayWanted();
	// another place is another picture, and so is the end of a walk or of a film: only where the picture stays does the light change slowly. Never into the night: an ending can begin where the event was
	const FString Place = bWalking ? FString(TEXT("walk")) : bRealIntro ? FString(TEXT("intro")) : CurStage;
	DayNow = Place != DayStage || Want <= 0.f ? Want : FMath::FInterpConstantTo(DayNow, Want, Dt, 0.15f);
	DayStage = Place;
	if (!Moon) { return; }
	Moon->SetLightColor(FMath::Lerp(MoonTintNow, FLinearColor(0.86f, 0.93f, 1.f), DayNow));
	if (!bPicture) { const float Wide = DayNow > 0.05f ? 8.f : 0.5357f; if (Moon->LightSourceAngle != Wide) { Moon->SetLightSourceAngle(Wide); } } // no sharp shadows under cloud. In one step: every change makes all shadows anew
}

// ------------------------------------------------------------------ cuts

/**
 * Smoothing, bounced light and motion blur all remember the last pictures. When the view jumps they have to forget them, or
 * the last shot shines through for a moment. Films say so themselves; this is for everything between them, and for where they begin and end.
 */
void AWRDirector::NoteCut(const FVector& Pos, const FRotator& Rot, float FOV)
{
	const bool bFilm = Seq.IsValid();
	if (bPicture && LastFOV > 0.f && (bFilm != bLastFilm || (!bFilm && BlendT >= 1.f)))
	{
		const bool bOnFoot = bWalking && bLastWalk; // the player may turn and run as fast as they like
		const double Moved = FVector::Dist(Pos, LastPos), Turned = FMath::RadiansToDegrees(Rot.Quaternion().AngularDistance(LastRot.Quaternion()));
		const float Lens = FMath::Max(FOV, LastFOV) / FMath::Max(1.f, FMath::Min(FOV, LastFOV));
		if (bFilm != bLastFilm || (bOnFoot ? Moved > 300.0 : Moved > 40.0 || Turned > 6.0 || Lens > 1.12f))
		{
			APlayerController* PC = GetWorld()->GetFirstPlayerController();
			if (PC && PC->PlayerCameraManager) { PC->PlayerCameraManager->SetGameCameraCutThisFrame(); }
		}
	}
	LastPos = Pos; LastRot = Rot; LastFOV = FOV; bLastWalk = bWalking; bLastFilm = bFilm;
}

// ------------------------------------------------------------------ surfaces of plain shapes

/** Whether the shader is good. Until then, and if it never is, the shapes keep their flat colour. */
void AWRDirector::TickSurfaces()
{
	const double Now = FPlatformTime::Seconds(); // not the clock of the game, which can be frozen
	if (!SurfaceMat || bSurfaceReady || Now < SurfaceAsk) { return; }
	if (SurfaceAsk <= 0.0) { SurfaceFrom = Now; }
	SurfaceAsk = Now + 0.5;
	bool bAsked = true, bWait = false;
#if WITH_EDITOR
	bWait = RnNotReady(SurfaceMat.Get(), bAsked);
#endif
	if (bWait)
	{
		if (Now > SurfaceFrom + 90.0 && !bSurfaceTold) { bSurfaceTold = true; UE_LOG(LogWhiteout, Warning, TEXT("Picture: the shader for surfaces is not ready or did not compile. Shapes stay flat.")); }
		return;
	}
	bSurfaceReady = true;
	if (bAsked) { UE_LOG(LogWhiteout, Display, TEXT("Picture: the shader for surfaces is good.")); }
	else { UE_LOG(LogWhiteout, Warning, TEXT("Picture: this engine cannot be asked whether the shader for surfaces compiled. It is on, unchecked.")); }
	ShowSurfaces(Pic(TEXT("pic.surface"), 1.f) > 0.f);
}

/** What a shape is made of: "wood", "metal" ... (docs/intro-format.md). Without this it is guessed from its colour and size. */
void AWRDirector::SetFinish(UStaticMeshComponent* C, const FString& Finish)
{
	if (!C || Finish.IsEmpty()) { return; }
	for (const FRnFinish& F : RnFinishes)
	{
		if (Finish != F.Name) { continue; }
		C->ComponentTags.Add(FName(*(TEXT("finish_") + Finish)));
		if (bSurfaceOn) { Resurface(C); }
		return;
	}
	UE_LOG(LogWhiteout, Warning, TEXT("Picture: no finish '%s'."), *Finish);
}

/** Gives one plain shape its new surface, or its old one back. Anything that has a material of its own is left alone. */
void AWRDirector::Resurface(UStaticMeshComponent* C)
{
	UMaterialInstanceDynamic* Now = C ? Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) : nullptr;
	if (!Now || !SurfaceMat || (Now->Parent.Get() != BasicMat.Get() && Now->Parent.Get() != SurfaceMat.Get())) { return; }
	const FLinearColor Color = Now->K2_GetVectorParameterValue(TEXT("Color"));
	if (!bSurfaceOn) { if (Now->Parent.Get() == SurfaceMat.Get()) { C->SetMaterial(0, GetMid(Color, false)); } return; }
	// its size as it is meant: a group it hangs in may be tiny for now, because it is hidden
	FVector Scale = C->GetRelativeScale3D();
	for (const USceneComponent* Up = C->GetAttachParent(); Up; Up = Up->GetAttachParent()) { if (Up->GetRelativeScale3D().GetAbsMax() > 0.01) { Scale *= Up->GetRelativeScale3D(); } }
	float Kind = -1.f;
	for (const FRnFinish& F : RnFinishes) { if (C->ComponentHasTag(FName(*(FString(TEXT("finish_")) + F.Name)))) { Kind = F.Kind; } }
	if (Kind < 0.f) { Kind = RnGuess(Color, Scale * 100.0); }
	TObjectPtr<UMaterialInstanceDynamic>& Mid = SurfaceMids.FindOrAdd(FString::Printf(TEXT("%.0f_%.3f_%.3f_%.3f"), Kind, Color.R, Color.G, Color.B));
	if (!Mid)
	{
		Mid = UMaterialInstanceDynamic::Create(SurfaceMat, this);
		Mid->SetVectorParameterValue(TEXT("Color"), Color);
		Mid->SetScalarParameterValue(TEXT("Kind"), Kind);
		Mid->SetScalarParameterValue(TEXT("Much"), Pic(TEXT("pic.surface"), 1.f));
	}
	// where it stood when it was made decides its pattern, so that two planks beside each other are not the same plank
	const FVector At = C->GetRelativeLocation();
	const float Seed = (float)(HashCombine(GetTypeHash(FMath::RoundToInt32(At.X)), HashCombine(GetTypeHash(FMath::RoundToInt32(At.Y)), GetTypeHash(FMath::RoundToInt32(At.Z)))) % 97u);
	C->SetCustomPrimitiveDataFloat(4, Seed);
	C->SetMaterial(0, Mid);
}

void AWRDirector::ShowSurfaces(bool bShow)
{
	if (bShow == bSurfaceOn) { return; }
	bSurfaceOn = bShow;
	TInlineComponentArray<UStaticMeshComponent*> Shapes(this);
	for (UStaticMeshComponent* C : Shapes) { Resurface(C); }
}

// ------------------------------------------------------------------ checking models against the standard

/** Writes down every material in use that has no normal or no roughness, with one thing that wears it (script word "audit"). */
void AWRDirector::AuditMaterials() const
{
#if WITH_EDITOR
	TMap<const UMaterial*, FString> Seen;
	TArray<const AActor*> All = { this };
	for (const AActor* A : ArtActors) { if (A) { All.Add(A); } }
	for (const AActor* A : All)
	{
		TInlineComponentArray<UMeshComponent*> Meshes(A);
		for (const UMeshComponent* C : Meshes)
		{
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
			{
				const UMaterialInterface* M = C->GetMaterial(i);
				const UMaterial* Base = M ? M->GetMaterial() : nullptr;
				if (!Base || Seen.Contains(Base)) { continue; }
				const UStaticMeshComponent* Still = Cast<UStaticMeshComponent>(C);
				Seen.Add(Base, Still && Still->GetStaticMesh() ? Still->GetStaticMesh()->GetName() : C->GetName());
			}
		}
	}
	int32 Bad = 0;
	for (const TPair<const UMaterial*, FString>& S : Seen)
	{
		const UMaterialEditorOnlyData* D = const_cast<UMaterial*>(S.Key)->GetEditorOnlyData();
		if (!D || S.Key->MaterialDomain != MD_Surface || D->MaterialAttributes.Expression || S.Key->BlendMode == BLEND_Additive || S.Key->GetShadingModels().IsUnlit()) { continue; } // made elsewhere, or nothing light falls on
		const bool bNormal = D->Normal.Expression != nullptr, bRough = D->Roughness.Expression != nullptr;
		if (bNormal && bRough) { continue; }
		++Bad;
		UE_LOG(LogWhiteout, Display, TEXT("Audit: %s has %s%s%s, on %s"), *S.Key->GetPathName(), bNormal ? TEXT("") : TEXT("no normal"), !bNormal && !bRough ? TEXT(" and ") : TEXT(""), bRough ? TEXT("") : TEXT("no roughness"), *S.Value);
	}
	UE_LOG(LogWhiteout, Display, TEXT("Audit: %d materials in use, %d below the standard."), Seen.Num(), Bad);
#endif
}
