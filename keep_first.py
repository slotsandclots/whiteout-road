"""Third acting test: the voices and acting of the first try, with one fixed voice per character.

  <Folder>\\env\\Scripts\\python.exe keep_first.py --folder <Folder> --lines first-more-energy.json --picks <Folder>\\picks --out <Folder>\\first

Needs both models and the first-try files in --picks. Files that already exist are kept. Writes dry mono WAV files:
  acted/     the lines straight from VoiceDesign, directed with more energy than the first try
  kept/      the same lines, spoken in the person's first-try voice with that acting
  report.csv how close each file is to that voice, and the closest other person as a yardstick
"""
import argparse, csv, gc, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--lines", required=True)
ap.add_argument("--picks", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--takes", type=int, default=3)
a = ap.parse_args()
os.environ.update(HF_HOME=os.path.join(a.folder, "cache", "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  NUMBA_CACHE_DIR=os.path.join(a.folder, "cache", "numba"))

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

plan = json.load(open(a.lines, encoding="utf-8"))
takes = range(1, a.takes + 1)


def pick(file):
    return os.path.join(a.picks, file)


def out(kind, line, take):
    os.makedirs(os.path.join(a.out, kind), exist_ok=True)
    return os.path.join(a.out, kind, f"{line['id']}_{line['who']}_{take}.wav")


def save(path, s, rate, dbfs):
    """Sets the louder half of the samples to dbfs; quieter than asked if the peaks would clip."""
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    if not s.size or not np.any(s):
        raise ValueError("the tool returned silence for " + path)
    loud = np.sqrt(np.mean(np.sort(s ** 2)[s.size // 2:]))
    sf.write(path, s * min(10 ** (dbfs / 20) / loud, 0.97 / np.max(np.abs(s))), rate, subtype="PCM_16")


def load(which):
    return Qwen3TTSModel.from_pretrained(os.path.join(a.folder, "models", "Qwen3-TTS-12Hz-1.7B-" + which),
                                         device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")


model = load("VoiceDesign")
for t in takes:
    lines = [l for l in plan["new"] if not os.path.exists(out("acted", l, t))]
    if lines:
        torch.manual_seed(5000 + t)
        wavs, rate = model.generate_voice_design(text=[l["text"] for l in lines], language=["English"] * len(lines),
                                                 instruct=[f"{l['direction']} {plan['voices'][l['who']]}" for l in lines])
        for l, w in zip(lines, wavs):
            save(out("acted", l, t), w, rate, l["level_dbfs"])
del model
gc.collect()
torch.cuda.empty_cache()

model = load("Base")


def speaker(path):
    return model.create_voice_clone_prompt(path, x_vector_only_mode=True)[0].ref_spk_embedding


voices = {w: speaker(pick(v["file"])) for w, v in plan["voice_from"].items()}
everything = plan["again"] + plan["new"]
for t in takes:
    lines = [l for l in everything if not os.path.exists(out("kept", l, t))]
    if not lines:
        continue
    # the acted file gives the delivery, the first-try voice gives the speaker
    prompts = model.create_voice_clone_prompt([pick(l["file"]) if "file" in l else out("acted", l, t) for l in lines], [l["text"] for l in lines])
    for p, l in zip(prompts, lines):
        p.ref_spk_embedding = voices[l["who"]]
    torch.manual_seed(6000 + t)
    t0 = time.time()
    wavs, rate = model.generate_voice_clone(text=[l["text"] for l in lines], language=["English"] * len(lines), voice_clone_prompt=prompts)
    for l, w in zip(lines, wavs):
        save(out("kept", l, t), w, rate, l["level_dbfs"])
    print(f"take {t}: {len(lines)} files in {time.time() - t0:.0f} s", flush=True)


def close(x, y):
    return float(torch.nn.functional.cosine_similarity(x.float().flatten(), y.float().flatten(), dim=0))


with open(os.path.join(a.out, "report.csv"), "w", newline="") as f:
    rows = csv.writer(f)
    rows.writerow(["kind", "file", "own_voice", "closest_other", "other"])
    files = [("first", pick(l["file"]), l["who"]) for l in plan["again"]]
    files += [("acted", out("acted", l, t), l["who"]) for l in plan["new"] for t in takes]
    files += [("kept", out("kept", l, t), l["who"]) for l in everything for t in takes]
    for kind, path, who in files:
        e = speaker(path)
        c = {w: close(e, v) for w, v in voices.items()}
        other = max((w for w in c if w != who), key=c.get)
        rows.writerow([kind, os.path.basename(path), f"{c[who]:.3f}", f"{c[other]:.3f}", other])
print("done")
