"""Second acting test: softer directions, and one fixed voice per character.

  <Folder>\\env\\Scripts\\python.exe fixed_voices.py --folder <Folder> --lines acting-soft.json --out <Folder>\\soft

Needs both models (install-qwen.ps1 -WithBase). Files that already exist are kept. Writes dry mono WAV files:
  refs/      each person speaking calmly; <who>_1 is the voice that is kept
  acted/     the lines straight from VoiceDesign, softer directions, voice not fixed
  fixed/     the lines spoken by the kept voice, with its own calm delivery
  mixed/     the lines spoken by the kept voice, following the acting of the take in acted/
  report.csv how close each file is to the kept voice (1.0 = same speaker)
"""
import argparse, csv, gc, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--lines", required=True)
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


def out(kind, name):
    os.makedirs(os.path.join(a.out, kind), exist_ok=True)
    return os.path.join(a.out, kind, name + ".wav")


def name(line, take):
    return f"{line['id']}_{line['who']}_{take}"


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


def design(model, jobs, seed):
    """jobs: (path, text, instruction, level)"""
    jobs = [j for j in jobs if not os.path.exists(j[0])]
    if not jobs:
        return
    torch.manual_seed(seed)
    t0 = time.time()
    wavs, rate = model.generate_voice_design(text=[j[1] for j in jobs], language=["English"] * len(jobs), instruct=[j[2] for j in jobs])
    for j, w in zip(jobs, wavs):
        save(j[0], w, rate, j[3])
    print(f"designed {len(jobs)} files in {time.time() - t0:.0f} s", flush=True)


style = plan["style"]
model = load("VoiceDesign")
for t in takes:
    design(model, [(out("refs", f"{w}_{t}"), text, f"Calm and at ease. {style} {plan['voices'][w]}", -17) for w, text in plan["references"].items()], 2000 + t)
    # "soft" would fight with a shout, so those lines get only their own direction
    design(model, [(out("acted", name(l, t)), l["text"], f"{l['direction']} {'' if l['mode'] == 'shout' else style} {plan['voices'][l['who']]}", l["level_dbfs"]) for l in plan["lines"]], 3000 + t)
del model
gc.collect()
torch.cuda.empty_cache()

model = load("Base")
people = list(plan["references"])
kept = dict(zip(people, model.create_voice_clone_prompt([out("refs", w + "_1") for w in people], [plan["references"][w] for w in people])))
for t in takes:
    for kind in ("fixed", "mixed"):
        lines = [l for l in plan["lines"] if not os.path.exists(out(kind, name(l, t)))]
        if not lines:
            continue
        prompts = [kept[l["who"]] for l in lines]
        if kind == "mixed":
            # the acted take gives the delivery, the kept voice gives the speaker
            prompts = model.create_voice_clone_prompt([out("acted", name(l, t)) for l in lines], [l["text"] for l in lines])
            for p, l in zip(prompts, lines):
                p.ref_spk_embedding = kept[l["who"]].ref_spk_embedding
        torch.manual_seed(4000 + t)
        t0 = time.time()
        wavs, rate = model.generate_voice_clone(text=[l["text"] for l in lines], language=["English"] * len(lines), voice_clone_prompt=prompts)
        for l, w in zip(lines, wavs):
            save(out(kind, name(l, t)), w, rate, l["level_dbfs"])
        print(f"{kind} {t}: {len(lines)} files in {time.time() - t0:.0f} s", flush=True)

with open(os.path.join(a.out, "report.csv"), "w", newline="") as f:
    rows = csv.writer(f)
    rows.writerow(["kind", "file", "closeness"])
    for kind in ("acted", "fixed", "mixed"):
        for t in takes:
            for l in plan["lines"]:
                p = out(kind, name(l, t))
                e = model.create_voice_clone_prompt(p, x_vector_only_mode=True)[0].ref_spk_embedding
                c = torch.nn.functional.cosine_similarity(e.float().flatten(), kept[l["who"]].ref_spk_embedding.float().flatten(), dim=0)
                rows.writerow([kind, os.path.basename(p), f"{float(c):.3f}"])
print("done")
