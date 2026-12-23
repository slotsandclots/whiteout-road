"""Records game lines in the fixed voices: VoiceDesign acts each line, then the Base model speaks it in the person's own voice.

  <Folder>\\env\\Scripts\\python.exe record.py --folder <Folder> --lines <jobs.json> --refs <Folder>\\refs --out <Folder>\\<name>

jobs.json: refs {person: file in --refs}; design {person: {voice, text, direction}} for voices to invent first;
blend {person: [first, second, share]} for a voice between two others, share 0 is the first and 1 the second;
jobs [{id, who, voice_text, text, direction, dbfs, every_take, direct}]. Files that already exist are kept, so it can be stopped and started again.
Writes dry mono WAV files:
  voices/  the invented voices
  acted/   the delivery, <id>_<take>.wav
  spoken/  the same in the person's voice, <id>_<take>.wav
  best/    the best take of each line, <id>.wav
  vectors.npz  the measured voice of every take and of every person, to compare takes with each other
  report.csv  every take: closeness to the own voice and to the nearest other one, letters per second, whether it was chosen
A take is good when it is closer to its own voice than to anybody else's and has a believable speed. Lines without a good take are
tried again, up to --takes. A job with every_take gets every take; --all-takes does that for the whole list.
A direct job skips the second step: the acted take itself is measured and used. It keeps more breath, but drifts more between lines.
"""
import argparse, csv, gc, json, os, shutil, time

ap = argparse.ArgumentParser()
ap.add_argument("--folder", required=True)
ap.add_argument("--lines", required=True)
ap.add_argument("--refs", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--takes", type=int, default=3)
ap.add_argument("--all-takes", action="store_true")
ap.add_argument("--batch", type=int, default=16)
ap.add_argument("--device", default="cuda:0", help="cpu for the cloud")
ap.add_argument("--samples", action="store_true", help="only the jobs marked as a sample")
a = ap.parse_args()
os.environ.update(HF_HOME=os.path.join(a.folder, "cache", "hf"), HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1",
                  NUMBA_CACHE_DIR=os.path.join(a.folder, "cache", "numba"))

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

plan = json.load(open(a.lines, encoding="utf-8"))
jobs = [j for j in plan["jobs"] if j.get("sample") or not a.samples]
for folder in ("voices", "acted", "spoken", "best"):
    os.makedirs(os.path.join(a.out, folder), exist_ok=True)


def out(kind, name):
    return os.path.join(a.out, kind, name + ".wav")


def kind(job):
    return "acted" if job.get("direct") else "spoken"


def save(path, s, rate, dbfs=-17):
    """Sets the louder half of the samples to dbfs; quieter than asked if the peaks would clip."""
    s = np.asarray(s, dtype=np.float64).reshape(-1)
    if not s.size or not np.any(s):
        s = np.zeros(max(s.size, rate // 10))  # silence: kept, so the run goes on, and never chosen
    else:
        loud = np.sqrt(np.mean(np.sort(s ** 2)[s.size // 2:]))
        s = s * min(10 ** (dbfs / 20) / loud, 0.97 / np.max(np.abs(s)))
    sf.write(path + ".part", s, rate, subtype="PCM_16", format="WAV")
    os.replace(path + ".part", path)


def load(which):
    return Qwen3TTSModel.from_pretrained(os.path.join(a.folder, "models", "Qwen3-TTS-12Hz-1.7B-" + which),
                                         device_map=a.device, dtype=torch.bfloat16, attn_implementation="sdpa")


def free():
    gc.collect()
    if a.device != "cpu":
        torch.cuda.empty_cache()


def run(label, todo, make):
    """Only what is missing, similar lengths together, a batch at a time. todo: (path, job)"""
    todo = sorted((t for t in todo if not os.path.exists(t[0])), key=lambda t: len(t[1]["text"]))
    for i in range(0, len(todo), a.batch):
        t0, part = time.time(), todo[i:i + a.batch]
        torch.manual_seed(abs(hash_text(part[0][0])) % 2 ** 31)
        # nobody needs more than a third of a second a letter; without a limit one runaway line holds up its whole batch
        limit = int(12.5 * (3 + max(len(j["text"]) for _, j in part) / 3))
        wavs, rate = make([j for _, j in part], [p for p, _ in part], limit)
        for (path, j), s in zip(part, wavs):
            save(path, s, rate, j.get("dbfs", -17))
        print(f"{label} {i + len(part)}/{len(todo)}  {time.time() - t0:.0f} s", flush=True)


def hash_text(text):
    h = 2166136261
    for c in os.path.basename(text).encode():
        h = (h ^ c) * 16777619 % 2 ** 32
    return h


def close(x, y):
    return float(torch.nn.functional.cosine_similarity(x.float().flatten(), y.float().flatten(), dim=0))


def plain(x):
    return x.float().flatten().cpu().numpy()


def act(model, batch, _, limit):
    return model.generate_voice_design(text=[j["text"] for j in batch], language=["English"] * len(batch),
                                       instruct=[f"{j['direction']} {j['voice_text']}" for j in batch], max_new_tokens=limit)


design = {w: dict(d, voice_text=d["voice"]) for w, d in plan.get("design", {}).items()}
rows, best, left, vectors = {}, {}, jobs, {}
for take in range(1, a.takes + 1):
    if not left:
        break
    acted = [(out("acted", f"{j['id']}_{take}"), j) for j in left]
    wanted = [(out("voices", w), d) for w, d in design.items()]
    if any(not os.path.exists(p) for p, _ in acted + wanted):
        model = load("VoiceDesign")
        for w, d in design.items():  # one at a time, so that every voice really is a different try
            run("voice", [(out("voices", w), d)], lambda *x: act(model, *x))
        run(f"acted {take}", acted, lambda *x: act(model, *x))
        del model
        free()
    model = load("Base")

    def speaker(path):
        return model.create_voice_clone_prompt(path, x_vector_only_mode=True)[0].ref_spk_embedding

    voices = {w: speaker(os.path.join(a.refs, f)) for w, f in plan["refs"].items()}
    voices.update({w: speaker(out("voices", w)) for w in design})
    voices.update({w: voices[x] * (1 - share) + voices[y] * share for w, (x, y, share) in plan.get("blend", {}).items()})

    def speak(batch, paths, limit):
        prompts = model.create_voice_clone_prompt([p.replace(os.sep + "spoken" + os.sep, os.sep + "acted" + os.sep) for p in paths], [j["text"] for j in batch])
        for p, j in zip(prompts, batch):
            p.ref_spk_embedding = voices[j["who"]]
        return model.generate_voice_clone(text=[j["text"] for j in batch], language=["English"] * len(batch), voice_clone_prompt=prompts, max_new_tokens=limit)

    run(f"spoken {take}", [(out("spoken", f"{j['id']}_{take}"), j) for j in left if not j.get("direct")], speak)
    vectors.update({"voice:" + w: plain(v) for w, v in voices.items()})
    again = []
    for j in left:
        path = out(kind(j), f"{j['id']}_{take}")
        info = sf.info(path)
        speed = len(j["text"]) / (info.frames / info.samplerate)
        e = speaker(path)
        vectors[f"{j['id']}_{take}"] = plain(e)
        own = close(e, voices[j["who"]])
        # tries for the same person are not rivals of each other
        rivals = {w: close(e, v) for w, v in voices.items() if w.split("_")[0] != j["who"].split("_")[0]}
        near = max(rivals, key=rivals.get)
        good = own > rivals[near] and 5 <= speed <= 22
        score = own - rivals[near] - (0 if 5 <= speed <= 22 else 1)
        rows[j["id"], take] = [f"{own:.3f}", f"{rivals[near]:.3f}", near, f"{speed:.1f}", "yes" if good else "no"]
        if j["id"] not in best or score > best[j["id"]][0]:
            best[j["id"]] = (score, take)
        if not good:
            again.append(j)
    del model
    free()
    print(f"take {take}: {len(left) - len(again)} of {len(left)} lines are good", flush=True)
    left = [j for j in left if a.all_takes or j.get("every_take") or j in again]

for j in jobs:
    shutil.copyfile(out(kind(j), f"{j['id']}_{best[j['id']][1]}"), out("best", j["id"]))
np.savez_compressed(os.path.join(a.out, "vectors.npz"), **vectors)
with open(os.path.join(a.out, "report.csv"), "w", newline="", encoding="utf-8") as f:
    table = csv.writer(f)
    table.writerow(["id", "take", "own_voice", "closest_other", "other", "letters_per_second", "good", "chosen"])
    for (i, take), r in sorted(rows.items()):
        table.writerow([i, take] + r + ["yes" if best[i][1] == take else ""])
print("done")
