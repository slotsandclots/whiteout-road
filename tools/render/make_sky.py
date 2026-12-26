"""Makes three sky pictures (data/sky/*.hdr) that light the new picture of the game, so that nothing has to be downloaded.

WRRender.cpp reads them from WhiteoutRoad/Content/Data/sky (CopyData.bat puts them there). See docs/rendering.md.

    python3 tools/render/make_sky.py            writes data/sky
    python3 tools/render/make_sky.py --look DIR also writes a .png of each, to look at

A picture is the whole sky and ground around the camera, as wide as twice its height: the middle of the top edge is straight up.
The brightest part of the clouds is in the middle, at azimuth 0, to be turned to where the moon of the scene stands.
Only what is bright and dark in which direction matters: the average is 1, to be multiplied with the colour of the air
of the scene, so that ground, air and sky always belong together.
Needs numpy, for --look Pillow too.
"""
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
W, H = 256, 128


def noise(d, scale, seed, octaves=5):
    """Soft noise on the sphere, without a seam: value noise in space, looked up along the direction."""
    rng = np.random.default_rng(seed)
    grid = rng.random((32, 32, 32))
    out, amp, total = 0.0, 1.0, 0.0
    for _ in range(octaves):
        p = d * scale + 100.0
        i = np.floor(p).astype(int)
        f = p - i
        f = f * f * (3 - 2 * f)
        v = 0.0
        for c in range(8):
            o = [(c >> k) & 1 for k in range(3)]
            w = np.prod([f[..., k] if o[k] else 1 - f[..., k] for k in range(3)], axis=0)
            v = v + w * grid[tuple((i[..., k] + o[k]) % 32 for k in range(3))]
        out, total = out + amp * v, total + amp
        amp, scale = amp * 0.5, scale * 2.03
    return out / total


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def sky(sun_up, glow, wide, clouds, tint, warm, wood, ground, seed):
    """sun_up: height of the moon or sun in degrees; glow: how much brighter the clouds are in front of it; wide: how far that reaches."""
    lon = (np.arange(W) + 0.5) / W * 2 * np.pi - np.pi
    lat = np.pi / 2 - (np.arange(H) + 0.5) / H * np.pi
    lon, lat = np.meshgrid(lon, lat)
    d = np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], -1)
    up = d[..., 2]
    s = np.radians(sun_up)
    toward = d @ np.array([np.cos(s), 0.0, np.sin(s)])
    # a closed sky is brighter overhead than at the horizon; driving snow evens that out
    base = (1 + 1.1 * np.clip(up, 0, 1)) / 1.7
    c = noise(d * np.array([1, 1, 2.2]), 2.6, seed)
    base = base * (1 + clouds * 2.2 * (c - 0.5))
    halo = glow * np.exp((toward - 1) / wide) + glow * 0.35 * np.exp((toward - 1) / (wide * 5))
    img = base[..., None] * np.array(tint) + (halo * (0.6 + 0.8 * c))[..., None] * np.array(warm)
    # trees and hills all round: dark, ragged, already half lost in the snow
    ragged = noise(np.stack([d[..., 0], d[..., 1], up * 0.05], -1) / np.cos(lat)[..., None].clip(0.2), 9.0, seed + 1, 4)
    top = np.radians(3.0 + 13.0 * ragged)
    tree = wood * smooth(0.02, -0.02, lat - top)
    img = img * (1 - tree)[..., None]
    # below the horizon there is snow, and it gives back most of what falls on it
    fall = (img * np.clip(up, 0, 1)[..., None] * np.cos(lat)[..., None]).sum((0, 1)) / (np.clip(up, 0, 1) * np.cos(lat)).sum()
    snow = fall * ground * (0.85 + 0.3 * noise(d, 7.0, seed + 2))[..., None]
    k = smooth(0.015, -0.015, lat)[..., None]
    img = img * (1 - k) + snow * k
    area = np.cos(lat)[..., None]
    mean = (img * area).sum((0, 1)) / area.sum((0, 1))
    return (img / (mean @ np.array([0.2126, 0.7152, 0.0722]))).astype(np.float32)


def rgbe(img):
    """The .hdr format of Radiance, each line packed as the format wants it."""
    most = img.max(-1)
    m, e = np.frexp(most)
    scale = np.where(most > 1e-32, m * 256.0 / np.maximum(most, 1e-32), 0)
    px = np.zeros(img.shape[:2] + (4,), np.uint8)
    px[..., :3] = np.clip(img * scale[..., None], 0, 255)
    px[..., 3] = np.where(most > 1e-32, e + 128, 0)
    out = bytearray(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n" + f"-Y {H} +X {W}\n".encode())
    for row in px:
        out += bytes([2, 2, W >> 8, W & 255])
        for ch in range(4):
            line = row[:, ch].tobytes()
            for a in range(0, W, 128):
                part = line[a:a + 128]
                out += bytes([len(part)]) + part
    return bytes(out)


SKIES = {
    # a storm at night: the moon is somewhere behind it, the clouds in front of it are a little paler
    "storm_night": dict(sun_up=38, glow=1.1, wide=0.10, clouds=0.35, tint=(0.96, 1.0, 1.05), warm=(0.95, 1.0, 1.08), wood=0.72, ground=0.62, seed=11),
    # short winter days without a sun
    "overcast_day": dict(sun_up=24, glow=0.8, wide=0.16, clouds=0.25, tint=(0.98, 1.0, 1.03), warm=(1.05, 1.0, 0.93), wood=0.6, ground=0.72, seed=23),
    # the first light at the harbor, low over the water
    "dawn": dict(sun_up=3, glow=2.6, wide=0.05, clouds=0.45, tint=(0.94, 1.0, 1.09), warm=(1.25, 0.96, 0.74), wood=0.25, ground=0.5, seed=37),
}

if __name__ == "__main__":
    look = pathlib.Path(sys.argv[sys.argv.index("--look") + 1]) if "--look" in sys.argv else None
    for name, how in SKIES.items():
        img = sky(**how)
        folder = ROOT / "data/sky"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{name}.hdr").write_bytes(rgbe(img))
        print(f"{name}: brightest {img.max():.2f}, darkest {img.min():.2f}, top {img[0].mean():.2f}, ground {img[-1].mean():.2f}")
        if look:
            from PIL import Image
            look.mkdir(parents=True, exist_ok=True)
            Image.fromarray((np.clip(img / 2.5, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((W * 3, H * 3)).save(look / f"{name}.png")
