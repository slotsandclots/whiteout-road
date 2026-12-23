Builds the game's rules, profile and commandlets without Unreal, using stand-in types (`ue.h`), and compares them with `reference/engine.js`.

    bash tools/check/cpp-check/run.sh 600

Good result: six times `MATCH` and `PASS exit 0`. It proves the rules only; it says nothing about the Unreal build, pictures or sound.
