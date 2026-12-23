# builds the preview against the code in $REPO (default: the clone it was written in)
cd /tmp/cab; export REPO=${REPO:-/home/claude/whiteout-road}
echo "#include \"$REPO/WhiteoutRoad/Source/WhiteoutRoad/WRJson.cpp\"" > j.cpp; cp "$REPO/WhiteoutRoad/Source/WhiteoutRoad/WRJson.h" over/
python3 - <<'P'
import os
S=os.environ['REPO']+'/WhiteoutRoad/Source/WhiteoutRoad/'
t=open(S+'WRPoseAnim.cpp').read()
a=t.index('bool FWRSpeech::Load'); b=t.index('FWRMouth FWRSpeech::At'); t=t[:a]+t[b:]; t=t[:t.index('void UWRMoveAnim::Setup')]
open('over/WRPoseAnim.cpp','w').write(t)
for f in('WRPoseAnim.h','WRCabin.h'): open('over/'+f,'w').write(open(S+f).read())
o="for (auto It = Minds.CreateIterator(); It; ++It) { if (!It.Value().bSeen) { It.RemoveCurrent(); } }"
c=open(S+'WRCabin.cpp').read(); assert o in c
open('over/WRCabin.cpp','w').write(c.replace(o,"for (auto It = Minds.m.begin(); It != Minds.m.end();) { if (!It->Value.bSeen) { It = Minds.m.erase(It); } else { ++It; } }"))
P
g++ -std=c++20 -O3 -march=native -ffast-math -DEYES=${E:-1.73} -Iover -Iinc prev.cpp j.cpp -o prev -lpthread 2>&1 | grep -E "error|undefined" | head -20
