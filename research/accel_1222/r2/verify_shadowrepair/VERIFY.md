# Skeptic re-run of accel/r2/shadowrepair (2026-12-22). Educational only - not financial advice.
Re-ran load.py/params.py/attrib.py/phase.py/scancost.py (paths redirected here; read-only journals + git objects).
Reproduced exactly: 930 Live trades/753 setup-sessions; match 32.4% all, 41.5% design (270/651), 11.1% held-out (31/279);
extras 31.4% / 50%; scan-proven match 79.2% (19/24, CI 64.7-92.0) held-out, 93.2% design, 90.8% all; throttle-likely 0/123;
repaired extra 13.9% / 10.6%; bias day-mean +0.006 (t 0.09) held-out; params 17/753 differ; tol 5 = tol 2; dec-poll scan share 17.6% -> 6.0%.
Problems: see StructuredOutput. Key: 50% of held-out Live trades (140/279) fall on days with ~3 polls/5-min cycle where the
parity phase-lock cannot hold, yet match 5.7% there -> the dominant cause on those days is not the throttle phase-lock;
12-11 alone = 104/279 held-out trades. Scan cost per setup 1.81 s uses >=2 overrun polls (9 days); the script as
pre-registered (>=3) gives 2.675 s on 7 days.
