"""Records the acting test: each line of acting-test.json, several takes, with Qwen3-TTS VoiceDesign.

  <Folder>\\env\\Scripts\\python.exe acting_test.py --folder <Folder> --lines acting-test.json --out <Folder>\\takes

Writes dry mono WAV files at the level each line asks for. Takes that already exist are kept.
"""
import argparse, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--lines", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--takes", type=int, default=3)
a = ap.parse_args()
# set before the libraries load, so nothing is cached outside the folder or fetched from the internet
os.environ.update(HF_HOME=os.path.join(a.folder, "cache", "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  NUMBA_CACHE_DIR=os.path.join(a.folder, "cache", "numba"))

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel


def level(s, dbfs):
    """Sets the louder half of the samples to dbfs; quieter than asked if the peaks would clip."""
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    if not s.size or not np.any(s):
        raise ValueError("the tool returned silence")
    loud = np.sqrt(np.mean(np.sort(s ** 2)[s.size // 2:]))
    return s * min(10 ** (dbfs / 20) / loud, 0.97 / np.max(np.abs(s)))


plan = json.load(open(a.lines, encoding="utf-8"))
os.makedirs(a.out, exist_ok=True)
model = Qwen3TTSModel.from_pretrained(os.path.join(a.folder, "models", "Qwen3-TTS-12Hz-1.7B-VoiceDesign"),
                                      device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")
for take in range(1, a.takes + 1):
    jobs = [(l, os.path.join(a.out, f"{l['id']}_{l['who']}_take{take}.wav")) for l in plan["lines"]]
    jobs = [j for j in jobs if not os.path.exists(j[1])]
    if not jobs:
        continue
    torch.manual_seed(1000 + take)
    t0 = time.time()
    wavs, rate = model.generate_voice_design(
        text=[l["text"] for l, _ in jobs], language=["English"] * len(jobs),
        instruct=[f"{l['direction']} {plan['voices'][l['who']]}" for l, _ in jobs])
    for (l, path), w in zip(jobs, wavs):
        sf.write(path, level(w, l["level_dbfs"]), rate, subtype="PCM_16")
        print(f"{os.path.basename(path)}  {len(w) / rate:.1f} s")
    print(f"take {take}: {time.time() - t0:.0f} s", flush=True)
