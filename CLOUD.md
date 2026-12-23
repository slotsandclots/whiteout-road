# Recording voices in the cloud

For a thread on the cloud environment `whiteout-road`, which allows Hugging Face. Read README.md first for what Noble approved. No GPU is needed.

What is known: with stand-in weights of the same size, 4 cores took about 0.34 s for each second of speech in batches of 16 (bfloat16), without turning the codes into sound. **The real model has not run in the cloud yet.** Check its speed and memory (15 GB) on one batch first.

## Set up

    git worktree add /tmp/voices origin/voice-tool      # from a clone of whiteout-road
    python3 -m venv /tmp/uv && /tmp/uv/bin/pip install -q uv
    /tmp/uv/bin/uv venv --python 3.12 /tmp/qwen
    /tmp/uv/bin/uv pip install --python /tmp/qwen/bin/python qwen-tts==0.1.1 'huggingface_hub<1' torch==2.8.0 torchaudio==2.8.0
    for m in VoiceDesign Base; do /tmp/qwen/bin/python -c "import sys; from huggingface_hub import snapshot_download as d; d('Qwen/'+sys.argv[1], local_dir='/tmp/qwen-tool/models/'+sys.argv[1])" Qwen3-TTS-12Hz-1.7B-$m; done

The install was tested here (12 s, 7 GB). The model download (about 12 GB) was not: the site was blocked.

## 1. Samples

`story.json` has 102 lines of the new story: the opening, what the six people say when you choose who gets a seat, and the harbor's radio warning. Ten are marked as samples.

    cd /tmp/voices && /tmp/qwen/bin/python record.py --device cpu --folder /tmp/qwen-tool --lines story.json --refs refs --out /tmp/story --takes 6 --all-takes --samples

Choose the takes with the right words that sound like the same person, and send Noble one short numbered file. Walt's "Hold on" should be hoarser than take 1 (`shout/acted/hold_on__plain_crack_8.wav`). Toby must sound like `refs/toby.wav`.

## 2. The rest

Wait until "Playtest and review five-night runs" has passed the text and Noble has heard the samples. Then run the same command without `--samples`: it keeps what exists.

- A job's `line` is the exact text in the game and gives the file its name; `text` is what is said, with small stumbles. If a line has changed since 4d0c4b3, its `id` is wrong: make it again (`measure/mkstory.py`).
- `<who>_<id>` goes to `WhiteoutRoad/Content/Audio/VO/<who>/<id>.wav` as mono ADPCM (`measure/enc.js` shows how).
- Own branch from `wip/roguelike-test`, PR into it. Never into `main`. Don't regenerate `data/voice_*.csv`.
- Left out: lines with a `{name}`, lines anybody can say (`@other`), `recalls`, `secret`, `stayed`, epilogues, and the older crash film in `radio_lines.json` (Mara's count, "There were eleven of us", "what is your count?" are dropped from the story).
