from vlib import *
mn = lambda s: int(s[:2]) * 60 + int(s[3:5]); A = [0, 0, 0, 0]; B = {}; f = {}
for a in ACC:
    k = [0, 0]; 
    for d in DAYS:
        s = {mn(q["lm"]) for q in polls(a, d)}; end = 770 if d == "2026-12-24" else 899; f0 = min(s)
        for m in range(590, end + 1):
            if m < f0: continue
            A[1] += 1; A[0] += m not in s
            if m % 5 == 4:
                A[3] += 1; A[2] += m not in s
                if m not in s: B[a, d] = B.get((a, d), 0) + 1
            if m % 5 == 0 and m - 1 in s: k[1] += 1; k[0] += m not in s
    f[a] = round(k[0] / k[1] * 100, 1)
print("skipped", A[:2], "bucket-closing", A[2:]); print(B); print("first minute of next bucket skipped %", f)
