"""verdict_clock.png from results.json (PIL). Educational only - not financial advice."""
import json, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); S = 2; r = json.load(open(f"{H}/results.json")); W = r["weekly"]
ink, mut, grid, blue, bg = "#0b0b0b", "#52514e", "#e1e0d9", "#2a78d6", "#fcfcfb"; band = "#dbe8fa"
im = Image.new("RGB", (1300 * S, 620 * S), bg); g = ImageDraw.Draw(im)
F = lambda z, b=False: ImageFont.truetype(f"/usr/share/fonts/truetype/dejavu/DejaVuSans{'-Bold' if b else ''}.ttf", z * S)
T = lambda x, y, t, z=13, c=mut, a="lm", b=False: g.text((x * S, y * S), t, font=F(z, b), fill=c, anchor=a)
L = lambda p, c, w: g.line([v * S for v in p], fill=c, width=int(w * S))
c = r["class_counts"]["base"]; N = sum(c.values()); w = {a: W[i] for a, i in (("0108", 1), ("0129", 4), ("0331", -1))}
T(24, 30, f"{c['READY']} of {N} seated setups have enough data for a verdict; {c['STUCK']} look too slow to get there by April", 19, ink, b=True)
T(24, 58, "Needed: 15 seated days and 30 trades. FORECAST only if every setup keeps its seat, and many do not. The method failed its test (too many trades forecast).", 13)
T(24, 104, "Setups by likely date of enough data", 14, ink)
name = {"READY": ("Ready now", "Live count, 12-24"), "SOON": ("Soon", "by 01-08"), "ON THE WAY": ("On the way", "by 01-29"), "SLOW": ("Slow", "by 03-31"), "STUCK": ("Stuck", "after 03-31")}
for i, (k, n) in enumerate(c.items()):
    y = 160 + i * 78; T(24, y - 9, name[k][0], 14, ink); T(24, y + 10, name[k][1], 12)
    x2 = 160 + n / 68 * 250; g.rounded_rectangle([160 * S, (y - 12) * S, x2 * S, (y + 12) * S], 4 * S, fill=blue); g.rectangle([160 * S, (y - 12) * S, 166 * S, (y + 12) * S], fill=blue)
    T(x2 + 9, y, str(n), 14, ink, b=True)
x0, x1, top, bot = 560, 1180, 135, 520; X = lambda s: x0 + s / 64 * (x1 - x0); Y = lambda v: bot - v / 200 * (bot - top)
T(x0 - 36, 104, "Setups past the minimum, expected number at each week's end", 14, ink)
sess = [0]; [sess.append(sess[-1] + q["sessions"]) for q in W]; V = [k[11:] for k in W[0] if k.startswith("past_clock_")]
lo, hi = [[68] + [f(q["past_clock_" + v] for v in V) for q in W] for f in (min, max)]; m = [68] + [q["past_clock_base"] for q in W]
g.polygon([(X(s) * S, Y(v) * S) for s, v in list(zip(sess, hi)) + list(zip(sess, lo))[::-1]], fill=band)
for v in (0, 50, 100, 150): L((x0, Y(v), x1, Y(v)), grid, 1); T(x0 - 8, Y(v), str(v), 12, a="rm")
L((x0, Y(N), x1, Y(N)), mut, 1); T(x0, Y(N) - 11, f"all {N} seated setups", 12)
L([z for s, v in zip(sess, m) for z in (X(s), Y(v))], blue, 2)
for i, t in ((0, "12-24"), (2, "01-08"), (5, "01-29"), (9, "02-26"), (14, "03-31")):
    T(X(sess[i]), bot + 16, t, 12, a="mm")
    for q, k in ((7, bg), (5, blue)): g.ellipse([(X(sess[i]) - q) * S, (Y(m[i]) - q) * S, (X(sess[i]) + q) * S, (Y(m[i]) + q) * S], fill=k)
    T(X(sess[i]) + (12 if i in (0, 14) else 0), Y(m[i]) + (4 if i == 0 else 0 if i == 14 else -17), f"{m[i]:.0f}", 13, ink, "lm" if i in (0, 14) else "mm", True)
g.rectangle([x0 * S, 556 * S, (x0 + 22) * S, 568 * S], fill=band); T(x0 + 30, 562, "lowest to highest of the 4 versions tried (not an error range)", 12)
T(24, 598, "Setups past the minimum are ready to be judged, not proven good. Live data 10-06 to 12-24. Educational only — not financial advice", 12)
im.save(f"{H}/../charts/verdict_clock.png")
