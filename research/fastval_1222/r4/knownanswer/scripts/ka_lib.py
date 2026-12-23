"""KNOWNANSWER engine: the frozen TIMEMACHINE stack (FASTSIG v1.1 + capsule universe/flags + as-traded config + O2
frozen live book) made QUOTE-BLIND:
  KA_QUOTES=lfo_sip (default)  recorded decision quotes journaled by OTHER setup families only (leave-own-family-out:
                               the setup, its -FD / -WB<n> / -RQ* twins); where none exists for (symbol, decision second)
                               the Alpaca SIP NBBO as of the poll-clock decision time (GET only, cached on disk)
  KA_QUOTES=leak               every recorded quote (the round-3 setting; reference only)
  KA_QUOTES=model              no recorded quotes, the calibrated spread model only (TIMEMACHINE ablation A3)
Educational only - not financial advice. Research only (simulated broker; GET-only market data)."""
import glob
import gzip
import json
import os
import re
import sys
import time
from pathlib import Path

SP = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad")
os.environ.setdefault("MCF_REPLAY_STORE", str(SP / "rstore"))
os.environ.setdefault("TM_BREADTH", str(SP / "fastval/r2/fastsig/data"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tm_lib as T  # noqa: E402
F = T.F
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from mcf.replay import livecal  # noqa: E402

HERE = F.HERE
MODE = os.environ.get("KA_QUOTES", "lfo_sip")
NY = "America/New_York"


def root(name: str) -> str:
    s = str(name)
    while True:
        t = re.sub(r"-(FD|WB\d+|RQ[A-Za-z0-9]*(-\d+)?)$", "", s)
        if t == s:
            return s
        s = t


# ------------------------------------------------------------------ recorded quotes, attributed to their setup
_RAW: dict = {}


def raw_quotes(branch, day):
    k = (branch, str(day))
    if k not in _RAW:
        rows = []
        for txt in livecal._branch_chunks(branch, f"quotes/{day}"):
            for line in txt.splitlines():
                try:
                    x = json.loads(line)
                    bid, ask = x.get("bid"), x.get("ask")
                    if bid is None or ask is None or not (float(bid) > 0 and float(ask) >= float(bid)):
                        continue
                    t = pd.Timestamp(x["t"]).tz_convert(NY).floor("s")
                    qts = pd.Timestamp(x["qts"]) if x.get("qts") else None
                    bps = x.get("bps")
                    if bps is None:
                        mid = (float(bid) + float(ask)) / 2
                        bps = (float(ask) - float(bid)) / mid * 1e4
                    rows.append((str(x["sym"]), t.value, root(x.get("strat", "")),
                                 (float(bid), float(ask), qts, float(bps))))
                except (ValueError, KeyError, TypeError, AttributeError):
                    continue
        _RAW.clear()
        _RAW[k] = rows
    return _RAW[k]


CUR = {"fam": None, "stats": None}


def quote_log(branch, day):
    if MODE == "model":
        return {}
    out = {}
    for s, tv, fam, v in raw_quotes(branch, str(day)):
        if MODE == "lfo_sip" and fam == CUR["fam"]:
            CUR["stats"]["own_dropped"] += 1
            continue
        out.setdefault((s, tv), v)
    if MODE == "lfo_sip":
        out[("__force_install__", 0)] = (1.0, 1.0, None, 0.0)
    return out


livecal.quote_log = quote_log

# ------------------------------------------------------------------ SIP NBBO as of the decision time
SIPDIR = HERE / "data" / "sip"
SIPDIR.mkdir(parents=True, exist_ok=True)
_SIP: dict = {}
_SIPF = {"fh": None}


def _load_sip():
    for f in glob.glob(str(SIPDIR / "*.jsonl")):
        for line in open(f):
            try:
                s, tv, v = json.loads(line)
                _SIP[(s, tv)] = None if v is None else (v[0], v[1], pd.Timestamp(v[2]) if v[2] else None, v[3])
            except ValueError:
                continue


_load_sip()
_SESS = {"s": None}


def _get(sym, t):
    import requests
    if _SESS["s"] is None:
        s = requests.Session()
        s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
        _SESS["s"] = s
    S = _SESS["s"]
    tu = t.tz_convert("UTC")
    for w in (5, 120, 900):
        q = []
        for a in range(4):
            try:
                r = S.get(f"https://data.alpaca.markets/v2/stocks/{sym}/quotes",
                          params={"start": (tu - pd.Timedelta(seconds=w)).isoformat().replace("+00:00", "Z"),
                                  "end": tu.isoformat().replace("+00:00", "Z"), "feed": "sip", "limit": 20, "sort": "desc"},
                          timeout=30)
                if r.status_code == 429:
                    time.sleep(2 + a)
                    continue
                q = (r.json().get("quotes") or []) if r.ok else []
                break
            except Exception:
                time.sleep(1 + a)
        for x in q:
            if x["ap"] > 0 and x["bp"] > 0 and x["ap"] >= x["bp"]:
                mid = (x["ap"] + x["bp"]) / 2
                return (float(x["bp"]), float(x["ap"]), pd.Timestamp(x["t"]), (x["ap"] - x["bp"]) / mid * 1e4)
    return None


def sip_quote(sym, now_ny):
    k = (sym, int(now_ny.value))
    if k not in _SIP:
        v = _get(sym, now_ny)
        _SIP[k] = v
        if _SIPF["fh"] is None:
            _SIPF["fh"] = open(SIPDIR / f"{os.getpid()}.jsonl", "a")
        _SIPF["fh"].write(json.dumps([sym, k[1], None if v is None else [v[0], v[1], str(v[2]), v[3]]]) + "\n")
        _SIPF["fh"].flush()
        CUR["stats"]["sip_fetched"] += 1
    else:
        CUR["stats"]["sip_cached"] += 1
    return _SIP[k]


_orig_rec = livecal.Calibrator._recorded_at


def _recorded_at(self, r, sym):
    rec = _orig_rec(self, r, sym)
    if rec is not None:
        CUR["stats"]["other_family_quote"] += 1
        return rec
    if MODE != "lfo_sip":
        return None
    now = getattr(r, "_now", None)
    if now is None:
        return None
    now = pd.Timestamp(now)
    now = (now if now.tzinfo else now.tz_localize(NY)).tz_convert(NY).floor("s")
    return sip_quote(sym, now)


livecal.Calibrator._recorded_at = _recorded_at


def run_one(setup, account, day, out_dir, keep_from=None):
    CUR["fam"] = root(setup)
    CUR["stats"] = {"own_dropped": 0, "other_family_quote": 0, "sip_fetched": 0, "sip_cached": 0}
    st = T.run_one(setup, account, day, out_dir, book=True, keep_from=keep_from)
    st["keep_from"] = None if keep_from is None else str(keep_from)
    st["ka_quotes"] = {"mode": MODE, **CUR["stats"]}
    if out_dir is not None and st.get("enabled"):
        o = Path(out_dir) / account / str(pd.Timestamp(str(day)).date()) / f"{setup}.stats.json"
        d = {k: v for k, v in st.items() if k != "res"}
        o.write_text(json.dumps(d, default=str))
    return st
