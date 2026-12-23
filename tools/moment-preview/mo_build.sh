#!/bin/sh
# build in a scratch copy of this folder
S=/home/claude/whiteout-road/WhiteoutRoad/Source/WhiteoutRoad
F="-std=c++20 -include clocale -Iinc -I. -I$S -O1 -w"
[ rt -nt rt.cpp ] || g++ -O3 -march=native -ffast-math -w -pthread rt.cpp -o rt
F="$F"; [ json.o -nt $S/WRJson.cpp ] || g++ $F -c $S/WRJson.cpp -o json.o
# the harness is compiled together with WRMoments.cpp, whose types it looks into
printf '#include "Stub.h"\n#define private public\n#define protected public\n#include "WRDirector.h"\n#include "WRAudio.h"\n#include "WRPoseAnim.h"\n#include "WRLines.h"\n#undef private\n#undef protected\n' > unity.cpp; echo "#include \"$S/WRMoments.cpp\"" >> unity.cpp; echo "#include \"$S/WRTalk.cpp\"" >> unity.cpp; cat mo_main.cpp >> unity.cpp
g++ $F -c unity.cpp -o mo_main.o && g++ json.o mo_main.o -o moprev
