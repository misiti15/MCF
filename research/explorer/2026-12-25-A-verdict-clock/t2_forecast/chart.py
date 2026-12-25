"""calibration.png from results.json + holdout.csv (PIL: matplotlib is not installed here). Educational only - not financial advice."""
import json, math, os
import pandas as pd
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); S = 2
r = json.load(open(f"{H}/results.json")); f3 = f"F3k{r['k']}"
d = pd.read_csv(f"{H}/holdout.csv").sort_values([f3 + "_mean", "setup"]).reset_index(drop=True)
ink, mut, grid, base, blue, light, orange, bg = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7", "#2a78d6", "#9ec5f4", "#eb6834", "#fcfcfb"
im = Image.new("RGB", (1400 * S, 660 * S), bg); g = ImageDraw.Draw(im)
F = lambda z, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", z * S)
T = lambda x, y, t, z=13, c=mut, a="lm", b=False: g.text((x * S, y * S), t, font=F(z, b), fill=c, anchor=a)
L = lambda x1, y1, x2, y2, c, w=1: g.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=c, width=int(w * S))
def dot(x, y, rad, c, ring=2):
    for q, k in ((rad + ring, bg), (rad, c)): g.ellipse([(x - q) * S, (y - q) * S, (x + q) * S, (y + q) * S], fill=k)
def dia(x, y, q, c): g.polygon([((x + a * q) * S, (y + b * q) * S) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))], fill=c)
T(24, 30, f"Hold-out check: {len(d)} setups under 30 trades on 12-11, scored 12-14 to 12-24", 19, ink, b=True)
top, bot = 120, 575
# left: chance calibration
x0, w = 80, 440; X = lambda p: x0 + p * w; Y = lambda p: bot - p * (bot - top)
T(x0, 82, "Chance of reaching 30 trades: a bit too hopeful", 14, ink)
for p in (0, .25, .5, .75, 1):
    L(x0, Y(p), x0 + w, Y(p), grid); T(x0 - 8, Y(p), f"{p:.0%}", 12, a="rm"); T(X(p), bot + 16, f"{p:.0%}", 12, a="mm")
L(X(0), Y(0), X(1), Y(1), base, 1.5); T(X(.44), Y(.53), "perfect forecast", 12, a="rm")
c = [z for z in r["calibration_F3"] if z["n"]]
g.line([v * S for z in c for v in (X(z["forecast"]), Y(z["actual"]))], fill=blue, width=2 * S)
for z in c:
    dot(X(z["forecast"]), Y(z["actual"]), 6, blue); low = z["actual"] == 0
    T(X(z["forecast"]) + ((-8 if z["forecast"] < .05 else 32) if low else 12), Y(z["actual"]) - (22 if z["forecast"] < .05 else 12) if low else Y(z["actual"]) + 12, f"{z['crossed']} of {z['n']}", 12, ink, "mm" if low else "lm")
T(x0 + w / 2, bot + 40, "FORECAST chance", a="mm"); T(24, 103, "Live share that did", 12)
# right: ranges
x0, w = 620, 750; tr = lambda v: math.log1p(v / 3); M = tr(max(d.actual.max(), d[f3 + "_q90"].max()) * 1.05)
X = lambda i: x0 + 8 + i * (w - 16) / (len(d) - 1); Y = lambda v: bot - tr(v) / M * (bot - top)
T(x0, 82, "Trades per setup, slowest to busiest by forecast", 14, ink); T(x0 - 36, 103, "Trades in the 9 sessions (compressed scale)", 12)
for v in (0, 2, 5, 10, 20, 50, 100):
    if tr(v) <= M: L(x0, Y(v), x0 + w, Y(v), grid); T(x0 - 8, Y(v), str(v), 12, a="rm")
for i, z in d.iterrows(): L(X(i), Y(z[f3 + "_q10"]) + 1.5, X(i), Y(z[f3 + "_q90"]) - 1.5, light, 4)
for i, z in d.iterrows():
    if z[f3 + "_q10"] <= z.actual <= z[f3 + "_q90"]: dot(X(i), Y(z.actual), 3.2, blue, 1)
    else: dia(X(i), Y(z.actual), 6, orange)
y = bot + 24; L(x0 + 4, y - 7, x0 + 4, y + 7, light, 4); T(x0 + 14, y, "FORECAST 80% range"); dot(x0 + 190, y, 4, blue); T(x0 + 200, y, "Live, inside range")
dia(x0 + 354, y, 6, orange); hit = ((d.actual >= d[f3 + "_q10"]) & (d.actual <= d[f3 + "_q90"])).sum(); T(x0 + 366, y, f"Live, outside range ({len(d) - hit} of {len(d)})")
T(24, 642, "FORECAST if the setup stays seated; Live trade counts. Educational only — not financial advice", 12)
im.save(f"{H}/../charts/calibration.png")
