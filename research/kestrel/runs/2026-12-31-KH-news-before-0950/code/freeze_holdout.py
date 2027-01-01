# Educational only — not financial advice
"""KH-10 freeze + the single HOLDOUT run (PREREG section 9).

  PY=/home/user/kh10-scratch/venv/bin/python
  $PY code/freeze_holdout.py freeze    # opens ONLY universe10_dev.parquet: own full-DEV fit of every DEV-fitted weight
                                       # (S1, DA1 x2, DA2, DA3, the 8 DA5 forms, DA8), compared with analyst A's
                                       # candidate fits and analyst C's independent S1 fit; writes frozen/coefs.json and
                                       # frozen/manifest.json (sha256 of every frozen script / artefact; the data files
                                       # are hashed as BYTES, no row of a locked file is parsed).
  $PY code/freeze_holdout.py holdout   # ONCE, after FROZEN.md is committed and pushed: verifies the manifest, takes an
                                       # exclusive run marker, runs code/holdout.py --block holdout, log in holdout/.

Bar study on Live session bars with live-ingested news stamps. No trade, no R, no simulator.
"""
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
DATA = "/home/user/kh10-scratch"
PY = os.path.join(DATA, "venv", "bin", "python")
FROZEN_FILES = ["PREREG.md", "code/holdout.py", "code/analyst_a_recall.py", "code/analyst_b_match.py", "code/analyst_c_anatomy.py",
                "code/build_kh10.py", "code/check_build10.py", "frozen/coefs.json", "analyst_a/candidate_coefs.json",
                "analyst_a/lane_a_dev_rows.csv", "analyst_b/dev_cells.csv", "analyst_c/dev_cells.csv", "build/sessions.csv",
                "build/build_counts.json", "build/check_build.json",
                "../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_holdout.csv",
                "../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json"]
DATA_FILES = ["universe10_dev.parquet", "locked/universe10_holdout.parquet", "locked/movers10_holdout.parquet",
              "locked/news10_holdout.parquet", "locked/universe10_repro1019.parquet"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def freeze():
    sys.path.insert(0, HERE)
    import pandas as pd
    import analyst_a_recall as AA
    U = pd.read_parquet(os.path.join(DATA, "universe10_dev.parquet"))
    assert set(U.block10.unique()) == {"dev"} and U.session.nunique() == 16 and len(U) == 18607
    U = U.sort_values(["session", "symbol"]).reset_index(drop=True)
    for c in ["hl_any", "hl_strict", "hl_on", "hl_pm", "hl_open", "hl_res", "hl_other", "hl_fresh", "hl_any_shift5", "hl_n", "y"]:
        U[c] = U[c].astype(float)
    U["hlxs9"] = U.hl_any * U.s9
    F = {"S1": AA.full_fit(U, ["s9", "hl_any"]), "DA1_nine": AA.full_fit(U, AA.NINE),
         "DA1_nine_plus_hl": AA.full_fit(U, AA.NINE + ["hl_any"]), "DA2_t9": AA.full_fit(U, ["t9", "hl_any"]),
         "DA3": AA.full_fit(U, ["s9", "hl_any", "hlxs9"]), "DA5": {}}
    for f in ["hl_strict", "hl_on", "hl_pm", "hl_open", "hl_n", "hl_res", "hl_other", "hl_fresh"]:
        D = U[U.fresh_defined.astype(bool)] if f == "hl_fresh" else U
        F["DA5"][f] = AA.full_fit(D, ["s9", f])
    F["DA8"] = AA.full_fit(U[U.shift5_defined.astype(bool)], ["s9", "hl_any_shift5"])
    # cross-checks: analyst A's candidate fits (same fit), analyst C's independent S1 fit
    cand = json.load(open(os.path.join(RUN, "analyst_a", "candidate_coefs.json")))
    gaps = []

    def cmp(a, b):
        gaps.append(abs(a["intercept"] - b["intercept"]))
        assert set(a["coef"]) == set(b["coef"])
        gaps.extend(abs(a["coef"][k] - b["coef"][k]) for k in a["coef"])
    for k in ("S1", "DA1_nine", "DA1_nine_plus_hl", "DA2_t9", "DA3", "DA8"):
        cmp(F[k], cand[k])
    for k in F["DA5"]:
        cmp(F["DA5"][k], cand["DA5"][k])
    csum = json.load(open(os.path.join(RUN, "analyst_c", "dev_summary.json")))["A1"]
    gap_c = max(abs(F["S1"]["coef"]["s9"] - csum["b_full"]), abs(F["S1"]["coef"]["hl_any"] - csum["c_full"]))
    assert max(gaps) < 1e-6 and gap_c < 1e-4, (max(gaps), gap_c)
    ratio = F["S1"]["coef"]["hl_any"] / F["S1"]["coef"]["s9"]
    os.makedirs(os.path.join(RUN, "frozen"), exist_ok=True)
    out = {"note": "Educational only - not financial advice. KH-10 frozen DEV-fitted weights (16 DEV sessions 2026-10-20..2026-11-10; "
                   "11 sessions from 2026-10-27 for hl_fresh and DA8). Bar study on Live session bars with live-ingested news stamps.",
           "fit": "sklearn LogisticRegression(C=1.0, max_iter=2000, tol=1e-8), target y, raw s9 / t9 (logit) and the flag; no search",
           "S1_ratio_c_over_b": ratio, "largest_gap_vs_analyst_A": max(gaps), "largest_S1_gap_vs_analyst_C": gap_c, "fits": F}
    p = os.path.join(RUN, "frozen", "coefs.json")
    json.dump(out, open(p, "w"), indent=1)
    man = {"note": "Educational only - not financial advice. sha256 of every frozen file; data files hashed as bytes (not parsed).",
           "written": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
           "files": {f: sha(os.path.join(RUN, f)) for f in FROZEN_FILES},
           "data": {f: sha(os.path.join(DATA, f)) for f in DATA_FILES}}
    json.dump(man, open(os.path.join(RUN, "frozen", "manifest.json"), "w"), indent=1)
    print("S1", json.dumps(F["S1"]), "ratio c/b", round(ratio, 6))
    print("largest gap vs analyst A", max(gaps), "; S1 gap vs analyst C", gap_c)
    print("coefs.json sha256", sha(p)[:16], " holdout.py sha256", man["files"]["code/holdout.py"][:16])
    for f in ("DA2_t9", "DA3", "DA8"):
        print(f, json.dumps(F[f]["coef"]))
    for f, v in F["DA5"].items():
        print("DA5", f, json.dumps(v["coef"]), "sessions", v["sessions"])


def holdout():
    man = json.load(open(os.path.join(RUN, "frozen", "manifest.json")))
    bad = [f for f, h in man["files"].items() if sha(os.path.join(RUN, f)) != h]
    bad += [f for f, h in man["data"].items() if sha(os.path.join(DATA, f)) != h]
    assert not bad, f"changed since the freeze: {bad}"
    st = subprocess.run(["git", "status", "--porcelain", "--", "FROZEN.md", "frozen", "code/holdout.py", "code/freeze_holdout.py", "PREREG.md"],
                        cwd=RUN, capture_output=True, text=True).stdout.strip()
    assert not st, f"freeze not committed: {st}"
    ahead = subprocess.run(["git", "rev-list", "--count", "origin/claude/charming-mccarthy-i3rhhr..HEAD"], cwd=RUN, capture_output=True,
                           text=True).stdout.strip()
    assert ahead == "0", f"freeze not pushed ({ahead} commits ahead of the remote branch)"
    os.makedirs(os.path.join(RUN, "holdout"), exist_ok=True)
    marker = os.path.join(RUN, "holdout", "RUN_MARKER.json")
    fd = os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY)      # a second run cannot start
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=RUN, capture_output=True, text=True).stdout.strip()
    os.write(fd, json.dumps({"note": "Educational only - not financial advice", "started": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
                             "git_head": head}).encode())
    os.close(fd)
    env = dict(os.environ, KH10_FREEZE_TOKEN="frozen-and-pushed")
    r = subprocess.run([PY, os.path.join(HERE, "holdout.py"), "--block", "holdout", "--confirm-holdout"], cwd=RUN, env=env,
                       capture_output=True, text=True)
    open(os.path.join(RUN, "holdout", "run_log.txt"), "w").write(
        "Educational only — not financial advice\n" + r.stdout + ("\nSTDERR\n" + r.stderr if r.returncode else ""))
    print(r.stdout)
    if r.returncode:
        print(r.stderr[-4000:])
    sys.exit(r.returncode)


if __name__ == "__main__":
    {"freeze": freeze, "holdout": holdout}[sys.argv[1]]()
