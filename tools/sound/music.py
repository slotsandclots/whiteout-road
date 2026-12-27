"""The music, played by real sampled instruments.
    python3 music.py [names]
Writes into the same folder and index.json as make_sounds.py. Needs numpy, scipy, mido, fluidsynth and FluidR3_GM.sf2 (Debian and Ubuntu: fluidsynth fluid-soundfont-gm).

Everything grows out of the Sleeper's tune (sleeper.py): D A Bb F E, which never comes home to D before the dawn. Few instruments, close to the ear,
a lot of nothing between the notes: speech lies on top of it. Every player is a little early or late and leans into each note in their own way."""
import json, os, subprocess, sys, tempfile, wave
import numpy as np
import mido
from scipy.signal import resample_poly
from make_sounds import OUT, loud as heard
from synth import SR, db, fade, hp, lp, norm, rng, unit, wet_loop, wet, write_adpcm

FONT = os.environ.get('SOUNDFONT', '/usr/share/sounds/sf2/FluidR3_GM.sf2')
PLAYER = dict(piano=0, box=10, organ=19, harmonium=20, violin=40, viola=41, cello=42, bass=43, shiver=44, pluck=45, drum=47, strings=48, slow=49, choir=52, ooh=53, horn=60, horns=61, clarinet=71, flute=73)
HELD = {'organ', 'harmonium', 'violin', 'viola', 'cello', 'bass', 'shiver', 'strings', 'slow', 'choir', 'ooh', 'horn', 'horns', 'clarinet', 'flute'}
PIECES = {}


def piece(name, bpm, beats, level, loop=True, lid=9000, hall=.25):
    def keep(fn): PIECES[name] = dict(fn=fn, bpm=bpm, beats=beats, level=level, loop=loop, lid=lid, hall=hall); return fn
    return keep


def n(name):
    k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[name[0]]; r = name[1:]
    if r[0] in 'b#': k += -1 if r[0] == 'b' else 1; r = r[1:]
    return 12 * (int(r) + 1) + k


def seq(text, start=0., step=1.):
    """'D3:2 .:1 A3+F3:4' : notes with their length in steps, '.' is silence, '+' is together, '!' after the length is louder, '?' softer."""
    out, at = [], start
    for w in text.split():
        name, _, d = w.partition(':'); v = 1.25 if d.endswith('!') else .7 if d.endswith('?') else 1.; d = float(d.rstrip('!?') or 1) * step
        if name != '.': out += [(at, d, n(p), v) for p in name.split('+')]
        at += d
    return out


def render(name):
    p = PIECES[name]; parts = p['fn'](); beat = 60 / p['bpm']; turns = 2 if p['loop'] else 1; r = rng(sum(map(ord, name))); ev = []; T = p['beats'] * beat
    assert len(parts) <= 15, name
    for c, (who, notes, vol) in enumerate(parts):
        ch = c if c < 9 else c + 1; ev.append((0., 0, mido.Message('program_change', channel=ch, program=PLAYER[who])))
        ev.append((0., 0, mido.Message('control_change', channel=ch, control=10, value=int(r.uniform(44, 84)))))
        late = r.normal(0, .012); play = []
        for at, d, k, v in notes: play.append((max(0., at * beat + late + r.normal(0, .014 if who in HELD else .009)), d * beat * (1.03 if who in HELD else 1.), k, int(np.clip(84 * v * r.uniform(.88, 1.08), 1, 127)), at, d))
        for turn in range(turns):
            for at, d, k, v, _, _ in play:
                t0 = turn * T + at; ev += [(t0, 2, mido.Message('note_on', channel=ch, note=k, velocity=v)), (t0 + d - .01, 1, mido.Message('note_off', channel=ch, note=k, velocity=40))]
            if who in HELD:      # leaning into a note and letting it go again
                for at, d in sorted({(a, x) for _, _, _, _, a, x in play}):
                    top = r.uniform(.42, .62)
                    for u in np.arange(0, 1, max(.02, .06 / (d * beat))):
                        x = u / top if u < top else (1 - u) / (1 - top); ev.append((turn * T + at * beat + u * d * beat, 0, mido.Message('control_change', channel=ch, control=11, value=int(127 * vol * (.45 + .55 * np.sin(np.pi / 2 * min(1, x)) ** 1.2)))))
            else: ev.append((0., 0, mido.Message('control_change', channel=ch, control=11, value=int(127 * vol))))
    mid = mido.MidiFile(ticks_per_beat=1000); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); last = 0
    for t, _, m in sorted(ev, key=lambda e: (e[0], e[1])): k = int(round(t * 1000)); tr.append(m.copy(time=k - last)); last = k
    with tempfile.TemporaryDirectory() as d:
        mid.save(d + '/a.mid'); subprocess.run(['fluidsynth', '-ni', '-q', '-C', '0', '-R', '1', '-g', '0.4', '-r', str(SR), '-O', 's16', '-T', 'wav', '-F', d + '/a.wav', FONT, d + '/a.mid'], check=True, capture_output=True)
        with wave.open(d + '/a.wav') as w: y = np.frombuffer(w.readframes(-1), np.int16).reshape(-1, 2).mean(1) / 32768
    N = int(T * SR)
    if p['loop']:            # the second time round, so that the end of the first rings into its beginning
        y = np.pad(y, (0, max(0, 2 * N + SR - len(y)))); k = int(.05 * SR); u = np.linspace(0, 1, k); a = y[N:2 * N].copy(); a[-k:] = a[-k:] * (1 - u) + y[N - k:N] * u; y = wet_loop(lp(hp(a, 30), p['lid']), 'hall', p['hall'])
        y -= np.linspace(0, y[-1] - y[0], len(y)) * (abs(y[-1] - y[0]) < .02)
    else: y = fade(wet(lp(hp(y, 30), p['lid']), 'hall', p['hall'], 1.), .005, 2.)
    return y


# ------------------------------------------------------------------ what the game plays by itself
@piece('m_road', 58, 40, -39, lid=5200)
def _():
    """On the road: a low string that keeps going, and a piano that has nearly forgotten something."""
    return [('bass', seq('D2:10 D2:10 Bb1:10 A1:10'), .55), ('cello', seq('.:4 A2:8 .:2 A2:7 .:3 F2:8 .:2 E2:6'), .5),
            ('piano', seq('D4:3? A4:2 .:6 D4:2? Bb4:3 .:5 F4:2 E4:5? .:4 A3:2? .:6'), .62), ('piano', seq('.:20 D3+A3:6? .:4 E3:4? .:6'), .5), ('ooh', seq('.:28 E4:7? .:5'), .3)]

@piece('m_warm', 54, 32, -39, lid=5500)
def _():
    """At the fire. The only music that is kind: the tune in F, where its notes belong to somebody."""
    return [('harmonium', seq('F3+C4:8 D3+A3:8 Bb2+F3:8 C3+G3:8'), .36), ('piano', seq('A3:1.5 C4:1.5 F4:3 .:2 D4:1.5 F4:1.5 A4:3 .:2 Bb3:1.5 D4:1.5 F4:3 E4:2 G3:1.5 C4:1.5 E4:3 .:2'), .6),
            ('cello', seq('.:8 A3:5 G3:3 F3:8 E3:5 .:3'), .48), ('clarinet', seq('.:18 D4:3? F4:3? .:8'), .3)]

@piece('m_still', 46, 24, -45, lid=4200)
def _():
    """Somebody is gone. Three notes and the room they leave."""
    return [('piano', seq('D3:4 A3:4 Bb3:6? .:2 F3:3 E3:5?'), .62), ('bass', seq('.:4 D2:9 .:3 A1:7 .:1'), .4), ('viola', seq('.:10 D4:5? .:3 C4:4? .:2'), .3)]

@piece('m_arrival', 56, 40, -36, lid=6000)
def _():
    """The coast. Slow, wide, and it still does not come home."""
    return [('slow', seq('D3+A3:8 Bb2+F3:8 G2+D3:8 F3+A3:8 A2+E3:8'), .55), ('cello', seq('D3:3 A3:5 Bb3:3 F3:5 .:2 G3:3 Bb3:3 A3:6 .:2 E3:7 .:1'), .7), ('horn', seq('.:12 F3:4? .:2 D3:4? .:6 A3:4? .:8'), .42), ('piano', seq('.:4 D5:2? .:6 F4:2? .:8 G4:2? .:6 A4:2? .:8'), .5)]

@piece('m_tense', 60, 32, -44, lid=4600)
def _():
    """Somebody here is not telling you something."""
    return [('bass', seq('D2:7 .:1 D2:7 .:1 Eb2:7 .:1 D2:6 .:2'), .62), ('shiver', seq('.:3 A3+Bb3:9 .:4 A3+E4:7 .:1 Bb3+E4:6 .:2'), .38), ('pluck', seq('.:6 D3:1 .:1 D3:1? .:9 Eb3:1 .:4 D3:1? .:8'), .55), ('piano', seq('.:14 D2:2? .:14 A1:2?'), .5)]

# ------------------------------------------------------------------ the big scenes
@piece('m_seats', 66, 32, -38, lid=5200)
def _():
    """Who gets a seat. A clock, and one string under it that goes up a half tone every time nobody has answered."""
    tick = ' '.join('D3:1 D3:1? D3:1? .:1' for _ in range(8))
    return [('pluck', seq(tick), .5), ('bass', seq('D2:8 Eb2:8 E2:8 F2:8'), .62), ('viola', seq('A3:8 Bb3:8 B3:8 C4:8'), .5), ('violin', seq('.:4 E4:4? .:4 F4:4? .:4 F#4:4 .:4 A4:4'), .36), ('piano', seq('D1:4 .:4 D1:4 .:4 D1:4 .:4 D1:3 .:1 A1:3 .:1'), .55)]

@piece('m_walkoff', 50, 32, -38, lid=5200)
def _():
    """Somebody walks off at night. The tune, hummed; the cello knows it already."""
    return [('ooh', seq('D4:3 A4:4 Bb4:1.5 F4:4 E4:5 .:14.5'), .5), ('cello', seq('.:16 D3:3 A3:4 Bb3:1.5 F3:3.5 E3:4'), .56), ('bass', seq('D2:14 .:2 D2:9 Bb1:7'), .46), ('box', seq('.:12.5 D5:1? .:5 A5:1? .:8 E5:1? .:3.5'), .3), ('shiver', seq('.:20 E5:10? .:2'), .16)]

@piece('m_return', 48, 32, -38, lid=4600)
def _():
    """Somebody you left comes back. The same tune with a note missing, and the wrong one where it was."""
    return [('piano', seq('D4:2 A4:3 .:3 F4:2 Eb4:6! .:2 D4:2? A4:2 .:4 E4:4 .:2'), .66), ('piano', seq('.:8 D1+Eb1:7 .:5 A0+Bb0:8 .:4'), .5), ('shiver', seq('.:6 Bb3+B3:9 .:5 A3+Bb3+E4:9 .:3'), .36), ('ooh', seq('.:15 Eb4:5? .:7 E4:4? .:1'), .34), ('bass', seq('D2:12 .:2 Db2:8 D2:9 .:1'), .5)]

@piece('m_bridge', 92, 48, -34, lid=6500)
def _():
    """The last bridge. It pulls forward and somebody has to stay behind."""
    pull = ' '.join(f'{a}:.5! {a}:.5? {a}:.5? {a}:.5? {b}:.5 {a}:.5? {a}:.5? {b}:.5?' for a, b in [('D2', 'A2')] * 4 + [('Bb1', 'F2')] * 3 + [('A1', 'E2')] * 2 + [('G1', 'D2')] * 2 + [('A1', 'E2')])
    return [('bass', seq(pull), .85), ('cello', seq(pull.replace('2', '3').replace('1', '2')), .6), ('drum', seq('D2:4! .:3 D2:1? D2:4 .:3 D2:1? D2:4! .:3 Bb1:1? Bb1:4 .:3 A1:1 A1:4! .:3 G1:1? G1:4 .:1 A1:1 A1:1 A1:1!'), .7),
            ('horns', seq('.:8 D3:3 A3:5 Bb3:3 F3:5 .:4 E3:8 .:4 A3:4 Bb3:4'), .6), ('strings', seq('D4+A4:8 D4+A4:8 D4+Bb4:12 E4+A4:8 D4+G4:8 E4+A4:4'), .46), ('violin', seq('.:16 D5:4 F5:4 E5:4 C5:8 D5:4 Bb4:4 A4:4'), .42)]

@piece('m_sleeper', 44, 24, -34, lid=2600, hall=.6)
def _():
    """It is awake. Not evil: far too big."""
    return [('organ', seq('D1+D2:11 .:1 D1+Eb2:11 .:1'), .62), ('choir', seq('.:2 D3:3 A3:3 Bb3:2 F3:4 E3:6 .:4'), .72), ('choir', seq('.:6 D3+Eb3:7 .:2 A2+Bb2:7 .:2'), .46), ('horns', seq('.:8 D2:6 .:3 E2:6 .:1'), .6), ('drum', seq('D2:6! .:6 D2:6 .:4 D2:1? D2:1?'), .72), ('bass', seq('D1:12 Eb1:12'), .7)]

@piece('m_dawn', 52, 48, -34, lid=7500, hall=.4)
def _():
    """The dawn. D A Bb F E, and then, for the first time, D. The third is major when it comes."""
    return [('slow', seq('D3+A3:8 Bb2+F3:8 A2+E3:6 A2+C#3:2 D3+A3:8 G2+D3:6 A2+E3:2 D3+F#3+A3:8'), .56), ('cello', seq('D3:2 A3:4 Bb3:2 F3:4 E3:8 .:2 .:2 D3:8 .:2 B3:4 A3:2 F#3:8'), .7), ('choir', seq('.:22 D4:2 D4+A4:8 D4+G4:6 E4+A4:2 F#4+A4:7 .:1'), .42),
            ('piano', seq('.:24 D4:1 A4:1 D5:2 .:4 G4:1 B4:1 D5:4 .:2 D4:1 F#4:1 A4:2 D5:3 .:1'), .5), ('bass', seq('D2:8 Bb1:8 A1:8 D2:8 G1:6 A1:2 D2:8'), .56), ('horn', seq('.:32 B3:4 A3:4 F#3:7 .:1'), .42), ('violin', seq('.:24 A4:4 D5:4 B4:4 C#5:4 D5:7 .:1'), .36)]

# ------------------------------------------------------------------ short ones, played once
@piece('m_taken', 50, 12, .34, loop=False)
def _():
    """A seat is empty."""
    return [('piano', seq('A4:1.5 Bb4:1.5 F4:2 E4:4'), .66), ('cello', seq('.:3 D3:6 .:1'), .5), ('bass', seq('.:3 D2:7'), .4)]

@piece('m_named', 56, 10, .32, loop=False)
def _():
    """Somebody said their name, and they turned round. The tune is broken off and lands somewhere else."""
    return [('piano', seq('D4:1? A4:1? .:1 C5:1.5 A4:1 F4:4'), .62), ('harmonium', seq('.:3 F3+C4:6'), .34), ('viola', seq('.:4 A3:5'), .4)]

@piece('m_hit', 60, 6, .62, loop=False, lid=4500)
def _():
    """Something is standing there."""
    return [('shiver', seq('D4+Eb4+A4+Bb4:3!'), .7), ('bass', seq('D1+D2:4!'), .9), ('drum', seq('D2:4!'), .9), ('piano', seq('D1+Eb1+A1:5!'), .8)]

@piece('m_secret', 52, 12, .3, loop=False)
def _():
    """A page of the 1911 papers. It was a lullaby once."""
    return [('box', seq('D5:1 A5:1.5 Bb5:.5 F5:1.5 E5:4'), .7), ('harmonium', seq('.:2 D3+A3:7'), .28)]


def make(name):
    p = PIECES[name]; y = render(name); gain = (db(p['level']) / heard(y) * np.abs(y).max() if p['loop'] else p['level']) / .95
    rate = 16000 if p['lid'] <= 6500 else 24000     # nothing is lost above the lid, and the file is half as big
    write_adpcm(os.path.join(OUT, name + '.wav'), norm(resample_poly(y, rate // 8000, 4), .95), rate); return name, len(y) / SR, round(float(gain), 4)


if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[1:] or list(PIECES); path = os.path.join(OUT, 'index.json')
    for k in names:
        for who, notes, _ in PIECES[k]['fn'](): end = max(a + d for a, d, _, _ in notes); assert end <= PIECES[k]['beats'] + .01, (k, who, end)
    with ProcessPoolExecutor(4) as pool: done = list(pool.map(make, names))
    index = json.load(open(path))
    for name, sec, gain in done: index[name] = dict(gain=gain, wide=.8 if PIECES[name]['loop'] else .6); print(f"{name:12s} {sec:5.1f} s  gain {gain:.3f}{'  TOO LOUD' if gain > 1.06 else ''}")
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')
