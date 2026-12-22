"""The diner's laugh: five takes of the voice tool (Qwen3-TTS), all cut off at the same moment.

    python tools/sound/mix_laugh.py <folder with the takes>

Writes Sfx/di_laugh.wav. The takes are not in the repository; WRMoments.cpp stops the people in the picture at the same 4.7 seconds.
"""
import json, os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
from synth import *

STOP = 4.7
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'WhiteoutRoad', 'Content', 'Audio', 'Sfx')
# the take, where in it to begin, how loud: the stretch of each person that a sound classifier heard most as laughter
TAKES = (('L1a_waitress_take2', 1., 1.), ('L2a_man_a_take2', 0., .9), ('L3b_man_b_take1', 1., .75), ('L4b_man_old_take3', 1., .7), ('L5b_woman_take3', 2.4, .85))


def main():
    end = int(STOP * SR); y = np.zeros(int((STOP + .7) * SR))
    for name, at, loud in TAKES:
        rate, x = wavfile.read(os.path.join(sys.argv[1], name + '.wav')); g = np.gcd(rate, SR)
        x = resample_poly(x / 32768., SR // g, rate // g)[int(at * SR):][:end]
        level = np.sqrt(np.convolve(x ** 2, np.ones(1600) / 1600, 'same')); y[:len(x)] += x * loud / rms(x[level > level.max() * .15])
    n = int(.012 * SR); y[end - n:end] *= np.linspace(1, 0, n); y = norm(fade(wet(y, 'room', .2, .1)[:len(y)], .03, .15), .95)
    write_adpcm(os.path.join(OUT, 'di_laugh.wav'), y, SR)
    path = os.path.join(OUT, 'index.json'); index = json.load(open(path)); index['di_laugh'] = dict(gain=.55, wide=0)
    with open(path, 'w', newline='\n') as f: json.dump(index, f, indent=0); f.write('\n')


if __name__ == '__main__': main()
