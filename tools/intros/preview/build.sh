#!/bin/sh
# Compiles the game's own WRIntro.cpp against stand-in Unreal types (Stub.h) and the blocky renderer, into preview/build (git-ignored).
# Linux, g++ with C++20; Python needs Pillow. Run again after WRIntro.cpp or WRJson.cpp changed.
set -e
cd "$(dirname "$0")"; ROOT=$(cd ../../.. && pwd); S=$ROOT/WhiteoutRoad/Source/WhiteoutRoad
mkdir -p build/inc build/sounds
for h in WRGame.generated WRPoseAnim.generated WRAudio.generated WRScreen.generated WRDirector.generated CoreMinimal Animation/AnimInstance Animation/AnimSequence \
  Animation/AnimInstanceProxy UObject/Object Components/PointLightComponent Components/SkeletalMeshComponent Components/SpotLightComponent \
  Components/StaticMeshComponent Materials/MaterialInstanceDynamic GameFramework/Actor GameFramework/PlayerController GameFramework/GameModeBase \
  Engine/StaticMesh Engine/SkeletalMesh Misc/PackageName Misc/Paths Misc/FileHelper; do
  mkdir -p "build/inc/$(dirname $h)"; echo '#include "Stub.h"' > build/inc/$h.h
done
for f in "$S/WRIntro" "$S/WRJson" main; do g++ -std=c++20 -include clocale "-DWR_ROOT=L\"$ROOT\"" -Ibuild/inc -I. -I"$S" -O1 -w -c "$f.cpp" -o "build/$(basename "$f").o"; done
g++ build/*.o -o build/prev; g++ -O2 -w rt.cpp -o build/rt
