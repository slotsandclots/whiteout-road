// A run that plays a list of steps by itself, for checking many scenes in one launch: -WRScript=<file>. See docs/debug-menu.md.
// One step a line: the second it happens, a word, and what the word needs. Lines that start with # are left out.
#include "WRDirector.h"
#include "WhiteoutRoad.h"
#include "SWRDebug.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Animation/AnimInstance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"
#include "Widgets/SWindow.h"

namespace
{
	struct FStep { float At = 0.f; FString Word, Rest; };
	TArray<FStep> ScriptSteps;
	int32 NextStep = 0;
	float ScriptTime = 0.f, ScriptSlowSum = 0.f, ScriptSlowMost = 0.f;
	int32 ScriptFrames = 0;

	/** A click where the player would click: through the interface, not into the game's own functions. */
	void Click(const FVector2D& Part, int32 Wheel)
	{
		if (!GEngine || !GEngine->GameViewport || !GEngine->GameViewport->GetWindow().IsValid()) { return; }
		FVector2D Size; GEngine->GameViewport->GetViewportSize(Size);
		const TSharedPtr<SWindow> Window = GEngine->GameViewport->GetWindow();
		const FVector2D At = FVector2D(Window->GetClientRectInScreen().GetTopLeft()) + Part * Size;
		FSlateApplication& App = FSlateApplication::Get();
		const TSet<FKey> None, Down = { EKeys::LeftMouseButton };
		const uint32 User = App.GetUserIndexForMouse();
		App.ProcessMouseMoveEvent(FPointerEvent(User, FSlateApplication::CursorPointerIndex, At, At - FVector2D(1, 0), None, FKey(), 0, FModifierKeysState()));
		if (Wheel) { App.ProcessMouseWheelOrGestureEvent(FPointerEvent(User, FSlateApplication::CursorPointerIndex, At, At, None, FKey(), (float)Wheel, FModifierKeysState()), nullptr); return; }
		App.ProcessMouseButtonDownEvent(Window->GetNativeWindow(), FPointerEvent(User, FSlateApplication::CursorPointerIndex, At, At, Down, EKeys::LeftMouseButton, 0, FModifierKeysState()));
		App.ProcessMouseButtonUpEvent(FPointerEvent(User, FSlateApplication::CursorPointerIndex, At, At, None, EKeys::LeftMouseButton, 0, FModifierKeysState()));
	}
}

void AWRDirector::TickScript(float RealDt)
{
	static bool bRead = false;
	if (!bRead)
	{
		bRead = true;
		FString File, Text;
		if (FParse::Value(FCommandLine::Get(), TEXT("WRScript="), File) && !FFileHelper::LoadFileToString(Text, *File)) { UE_LOG(LogWhiteout, Warning, TEXT("Script: cannot read %s."), *File); }
		TArray<FString> Lines; Text.ParseIntoArrayLines(Lines);
		for (FString& L : Lines)
		{
			L.TrimStartAndEndInline();
			FStep S; FString At, Tail;
			if (L.StartsWith(TEXT("#")) || !L.Split(TEXT(" "), &At, &Tail)) { continue; }
			S.At = FCString::Atof(*At);
			if (!Tail.Split(TEXT(" "), &S.Word, &S.Rest)) { S.Word = Tail; }
			ScriptSteps.Add(S);
		}
		if (ScriptSteps.Num()) { UE_LOG(LogWhiteout, Display, TEXT("Script: %d steps."), ScriptSteps.Num()); }
	}
	if (!ScriptSteps.Num()) { return; }
	ScriptTime += RealDt; ++ScriptFrames; ScriptSlowSum += RealDt; ScriptSlowMost = FMath::Max(ScriptSlowMost, RealDt);
	while (ScriptSteps.IsValidIndex(NextStep) && ScriptTime >= ScriptSteps[NextStep].At)
	{
		const FStep S = ScriptSteps[NextStep++];
		TArray<FString> A; S.Rest.ParseIntoArray(A, TEXT(" "));
		const auto Num = [&A](int32 i) { return A.IsValidIndex(i) ? FCString::Atod(*A[i]) : 0.0; };
		UE_LOG(LogWhiteout, Display, TEXT("Script %.1f s: %s %s"), ScriptTime, *S.Word, *S.Rest);
		if (S.Word == TEXT("shot"))
		{
			FScreenshotRequest::RequestScreenshot(FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("Screenshots"), S.Rest + TEXT(".png")), true, false);
		}
		else if (S.Word == TEXT("go")) { DebugGo(S.Rest); }
		else if (S.Word == TEXT("event")) { DebugEvent(S.Rest); }
		else if (S.Word == TEXT("opening") && A.Num()) { DebugOpening(A[0], !A.IsValidIndex(1)); }
		else if (S.Word == TEXT("skip")) { SkipSequence(); }
		else if (S.Word == TEXT("choose")) { Choose(S.Rest); }
		else if (S.Word == TEXT("vigil")) { bVigilBot = true; if (!bWalking) { BeginVigil(); } } // stands the night watch by itself
		else if (S.Word == TEXT("f8")) { ToggleDebug(); }
		else if (S.Word == TEXT("tab")) { SWRDebug::ShowTab((int32)Num(0)); }
		else if (S.Word == TEXT("click")) { Click(FVector2D(Num(0), Num(1)), 0); }
		else if (S.Word == TEXT("wheel")) { Click(FVector2D(Num(0), Num(1)), (int32)Num(2)); }
		else if (S.Word == TEXT("tune") && A.Num() == 3) { SetTuned(A[0], Num(1), Num(2)); }
		else if (S.Word == TEXT("undo")) { ResetTuned(S.Rest); }
		else if (S.Word == TEXT("console")) { if (GEngine) { GEngine->Exec(GetWorld(), *S.Rest); } } // a word of the engine's own, such as "stat gpu"
		else if (S.Word == TEXT("audit")) { AuditMaterials(); }
		else if (S.Word == TEXT("freeze")) { SetFrozen(!IsFrozen()); }
		else if (S.Word == TEXT("car")) { Game->DebugCar(S.Rest); DebugChanged(); }
		else if (S.Word == TEXT("weather")) { Game->DebugWeather(S.Rest); DebugChanged(); }
		else if (S.Word == TEXT("leave")) { Game->DebugLeave(S.Rest); DebugChanged(); }
		else if (S.Word == TEXT("join")) { Game->DebugJoin(S.Rest); DebugChanged(); }
		else if (S.Word == TEXT("state"))
		{
			// where the game is, and how fast it ran since the last time
			const FWRScreen& Now = Game->GetScreen();
			FString Can; for (const FWRChoice& C : Now.Choices) { Can += C.Id + (C.bLocked ? TEXT("(locked) ") : TEXT(" ")); }
			FString In; for (const FString& Id : Game->GetPartyIds()) { In += Id + TEXT(" "); }
			UE_LOG(LogWhiteout, Display, TEXT("Script state: '%s' at %s, day %d, car %s, in it: %s; choices: %s; walking %d, cinematic %s, menu %d, frozen %d, test run %d, debug open %d, mouse shown %d; %.0f frames a second, slowest %.0f ms"),
				*Now.Title, *CurStage, Game->GetDay(), *Game->GetCarId(), *In, *Can, bWalking, Seq.IsValid() ? *Seq->Name : TEXT("none"), bMenu, bFrozen, bTestRun, DebugPanel.IsValid(),
				GetWorld()->GetFirstPlayerController()->bShowMouseCursor, ScriptFrames / FMath::Max(ScriptSlowSum, 0.001f), ScriptSlowMost * 1000.f);
			for (const auto& P : RealBase)
			{
				const USceneComponent* Fig = Figures.FindRef(P.Key);
				if (!P.Value || !Fig || !Fig->IsVisible()) { continue; }
				UE_LOG(LogWhiteout, Display, TEXT("Script who: %s at %s, under %s, sits %d, plays %s, moves %d, paused %d, hips %.0f"), *P.Key, *Fig->GetComponentLocation().ToCompactString(), *GetNameSafe(Fig->GetAttachParent()), RealSitting.Contains(P.Key),
					*GetNameSafe(P.Value->GetAnimInstance() ? P.Value->GetAnimInstance()->GetClass() : nullptr), P.Value->IsComponentTickEnabled(), P.Value->bPauseAnims, P.Value->GetBoneLocation(TEXT("pelvis")).Z - Fig->GetComponentLocation().Z);
			}
			ScriptFrames = 0; ScriptSlowSum = ScriptSlowMost = 0.f;
		}
		else if (S.Word == TEXT("quit")) { FPlatformMisc::RequestExit(false); }
		else { UE_LOG(LogWhiteout, Warning, TEXT("Script: no such step '%s %s'."), *S.Word, *S.Rest); }
	}
}
