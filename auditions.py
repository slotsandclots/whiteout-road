"""Auditions: finds a voice for everyone who has none yet, and lets each of them act a second line in that voice.

  <Folder>\\env\\Scripts\\python.exe auditions.py --folder <Folder> --lines auditions.json --picks <Folder>\\picks --out <Folder>\\auditions

Needs both models and the approved first-try files in --picks. Files that already exist are kept. Writes dry mono WAV files:
  tries/      three different voices per person, each acting the first line
  acted/      the second line straight from VoiceDesign (delivery only)
  second/     the second line in the chosen voice, with that delivery
  chosen.json which try was chosen: the one least like everybody already cast, above all the people in the same car
  report.csv  closeness of every try to every other try and to the approved voices (1.0 = same speaker)
"""
import argparse, csv, gc, json, os, time

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--lines", required=True)
ap.add_argument("--picks", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--tries", type=int, default=3)
ap.add_argument("--takes", type=int, default=2)
ap.add_argument("--batch", type=int, default=16)
a = ap.parse_args()
os.environ.update(HF_HOME=os.path.join(a.folder, "cache", "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  NUMBA_CACHE_DIR=os.path.join(a.folder, "cache", "numba"))

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

plan = json.load(open(a.lines, encoding="utf-8"))
people = plan["people"]
two = [w for w, p in people.items() if len(p["lines"]) > 1]


def out(kind, who, n):
    os.makedirs(os.path.join(a.out, kind), exist_ok=True)
    return os.path.join(a.out, kind, f"{who}_{n}.wav")


def save(path, s, rate, dbfs=-17):
    """Sets the louder half of the samples to dbfs; quieter than asked if the peaks would clip."""
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    if not s.size or not np.any(s):
        raise ValueError("the tool returned silence for " + path)
    loud = np.sqrt(np.mean(np.sort(s ** 2)[s.size // 2:]))
    sf.write(path, s * min(10 ** (dbfs / 20) / loud, 0.97 / np.max(np.abs(s))), rate, subtype="PCM_16")


def load(which):
    return Qwen3TTSModel.from_pretrained(os.path.join(a.folder, "models", "Qwen3-TTS-12Hz-1.7B-" + which),
                                         device_map="cuda:0", dtype=torch.bfloat16, attn_implementation="sdpa")


def chunks(jobs):
    """Only what is missing, similar lengths together, a batch at a time."""
    jobs = sorted((j for j in jobs if not os.path.exists(j[0])), key=lambda j: len(j[2]["text"]))
    for i in range(0, len(jobs), a.batch):
        t0 = time.time()
        yield jobs[i:i + a.batch]
        print(f"  {min(i + a.batch, len(jobs))}/{len(jobs)}  {time.time() - t0:.0f} s", flush=True)


model = load("VoiceDesign")
for kind, line, who, count, seed in (("tries", 0, list(people), a.tries, 7000), ("acted", 1, two, a.takes, 8000)):
    for n in range(1, count + 1):
        print(kind, n, flush=True)
        torch.manual_seed(seed + n)
        for jobs in chunks([(out(kind, w, n), w, people[w]["lines"][line]) for w in who]):
            wavs, rate = model.generate_voice_design(text=[l["text"] for _, _, l in jobs], language=["English"] * len(jobs),
                                                     instruct=[f"{l['direction']} {people[w]['voice']}" for _, w, l in jobs])
            for (path, _, _), s in zip(jobs, wavs):
                save(path, s, rate)
del model
gc.collect()
torch.cuda.empty_cache()

model = load("Base")


def speaker(path):
    return model.create_voice_clone_prompt(path, x_vector_only_mode=True)[0].ref_spk_embedding


def close(x, y):
    return float(torch.nn.functional.cosine_similarity(x.float().flatten(), y.float().flatten(), dim=0))


voices = {w: speaker(os.path.join(a.picks, v["file"])) for w, v in plan["approved"].items()}
tries = {(w, n): speaker(out("tries", w, n)) for w in people for n in range(1, a.tries + 1)}
mates = {w: {m for car in plan["together"] if w in car for m in car if m != w} | {"player"} for w in people}
chosen = {}
for w in people:
    # sharing a car counts for more: 0.01 is about half the usual gap between two different people
    chosen[w] = min(range(1, a.tries + 1), key=lambda n: max(close(tries[w, n], v) + (0.01 if o in mates[w] else 0) for o, v in voices.items()))
    voices[w] = tries[w, chosen[w]]
json.dump(chosen, open(os.path.join(a.out, "chosen.json"), "w"), indent=1)

for n in range(1, a.takes + 1):
    print("second", n, flush=True)
    torch.manual_seed(9000 + n)
    for jobs in chunks([(out("second", w, n), w, people[w]["lines"][1]) for w in two]):
        prompts = model.create_voice_clone_prompt([out("acted", w, n) for _, w, _ in jobs], [l["text"] for _, _, l in jobs])
        for p, (_, w, _) in zip(prompts, jobs):
            p.ref_spk_embedding = voices[w]
        wavs, rate = model.generate_voice_clone(text=[l["text"] for _, _, l in jobs], language=["English"] * len(jobs), voice_clone_prompt=prompts)
        for (path, _, _), s in zip(jobs, wavs):
            save(path, s, rate)

rows = {w: v for w, v in voices.items() if w in plan["approved"]}
rows.update({f"{w}_{n}": v for (w, n), v in tries.items()})
rows.update({f"second_{w}_{n}": speaker(out("second", w, n)) for w in two for n in range(1, a.takes + 1)})
with open(os.path.join(a.out, "report.csv"), "w", newline="") as f:
    table = csv.writer(f)
    columns = [k for k in rows if not k.startswith("second_")]
    table.writerow(["file"] + columns)
    for k, v in rows.items():
        table.writerow([k] + [f"{close(v, rows[c]):.3f}" for c in columns])
print("done")
