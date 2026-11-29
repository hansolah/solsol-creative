"""Pop Hill teaser stills: one animal peeking over the horizon, drawn from main.gd's pixel art.
python3 make_pophill.py /path/to/pophill/main.gd outdir
24x32 pixel picture scaled 45x with nearest neighbour = 1080x1440 (3:4)."""
import re, sys
from PIL import Image

SRC = open(sys.argv[1]).read()
OUT = sys.argv[2]

def block(name):
    start = SRC.index(f"const {name} := {{"); depth = 0
    for i in range(start, len(SRC)):
        depth += SRC[i] == "{"; depth -= SRC[i] == "}"
        if SRC[i] == "}" and depth == 0:
            return SRC[start:i + 1]

def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

PAL = {k: (int(r), int(g), int(b)) for k, r, g, b in re.findall(r'"(\w)": Color8\((\d+), (\d+), (\d+)\)', block("PAL"))}
SPR = {n: re.findall(r'"([^"]+)"', b) for n, b in re.findall(r'"(\w+)": \[(.*?)\]', block("SPRITES"), re.S)}
THEMES = {}
for m in re.finditer(r'\{"name": "(\w+)", "ink": "(#\w+)", "sky": \[(.*?)\],\s*"far": "(#?\w*)", "ground": \[(.*?)\]', SRC, re.S):
    THEMES[m.group(1)] = dict(ink=hexc(m.group(2)), sky=[hexc(c) for c in re.findall(r'#\w+', m.group(3))],
                              far=hexc(m.group(4)) if m.group(4) else None, ground=[hexc(c) for c in re.findall(r'#\w+', m.group(5))])

W, H, S, HORIZON = 24, 32, 45, 21

def scene(theme, animal, rows, extras=()):
    t = THEMES[theme]
    im = Image.new("RGB", (W, H)); px = im.load()
    sky_h = HORIZON - (1 if t["far"] else 0)
    for y in range(H):
        if y < sky_h:
            c = t["sky"][min(len(t["sky"]) - 1, y * len(t["sky"]) // sky_h)]
        elif y < HORIZON:
            c = t["far"]
        else:
            c = t["ground"][min(len(t["ground"]) - 1, (y - HORIZON) * len(t["ground"]) // (H - HORIZON))]
        for x in range(W):
            px[x, y] = c
    for (x, y, c) in extras:
        px[x, y] = c
    spr = SPR[animal]; x0 = 6; y0 = HORIZON - rows
    for r in range(rows):
        for i, ch in enumerate(spr[r]):
            if ch != ".":
                px[x0 + i, y0 + r] = t["ink"] if ch == "k" else PAL[ch]
    return im.resize((W * S, H * S), Image.NEAREST)

W1 = (255, 252, 236)
stars = [(3, 3, W1), (19, 2, W1), (14, 6, W1), (21, 9, W1), (2, 11, W1), (9, 2, W1)]
moon = [(x, y, (250, 236, 190)) for x in range(17, 20) for y in range(4, 7)] + [(17, 4, (124, 90, 140))]
cloud = [(x, 5, W1) for x in range(2, 7)] + [(x, 4, W1) for x in range(3, 5)] + [(x, 9, W1) for x in range(16, 21)] + [(x, 8, W1) for x in range(17, 19)]
scene("meadow", "bunny", 8, cloud).save(f"{OUT}/pophill_1_bunny.png")
scene("sea", "seal", 6, cloud[7:]).save(f"{OUT}/pophill_2_seal.png")
scene("dusk", "cat", 7, stars + moon).save(f"{OUT}/pophill_3_cat.png")
