cd /tmp/cab; python3 - <<'P'
t=open('stage.cpp').read(); i=t.index('// The people in the car') if '// The people in the car' in t else len(t); t=t[:i]
S='/home/claude/whiteout-road/WhiteoutRoad/Source/WhiteoutRoad/WRCabinStage.cpp'
b='\n'.join(l for l in open(S).read().split('\n') if '#include' not in l)
if 'CabinPlace' not in t:
    t=t.replace('float CabinRide=0;','float CabinRide=0;TWeakObjectPtr<USceneComponent>CabinWheelsOf;TArray<TWeakObjectPtr<USceneComponent>>CabinWheels;FVector CabinPlace;int32 CabinFear=0;FString CabinPage;void CabinScreen();bool IsTenseChoice()const;')
    t=t.replace('struct SkM:','struct UStaticMesh{FString GetName()const;};struct UStaticMeshComponent:USceneComponent{UStaticMesh*GetStaticMesh()const;};struct FWRScreen{FString Title;TArray<FString>Paras;};struct SkM:')
    t=t.replace('void SetRelativeTransform(const FTransform&){}','void SetRelativeTransform(const FTransform&){} FVector GetComponentLocation()const{return{};} TArray<USceneComponent*>GetAttachChildren()const{return{};}')
    t=t.replace('bool IsAsleep(const FString&)const;','bool IsAsleep(const FString&)const;const FWRScreen&GetScreen()const;')
open('stage.cpp','w').write(t+b)
P
g++ -std=c++20 -Wall -Wshadow -fsyntax-only -Iover -Iinc stage.cpp 2>&1 | grep -E "error|warning"
