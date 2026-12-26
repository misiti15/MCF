"""Where each fault is aimed. Written before any fault run. Names of fault 6: lowest sha256 of "A12|fault6|symbol", context funds and TQQQ out."""
import hashlib, json
from pathlib import Path
H = Path(__file__).resolve().parent
N = (H / "names.txt").read_text().split()
o = sorted((s for s in N if s not in ("SPY", "QQQ", "IWM", "DIA", "TQQQ", "OKLO", "TEM")), key=lambda s: hashlib.sha256(f"A12|fault6|{s}".encode()).hexdigest())[:48]
LD1, LAM = "LD1-ns1-breadthup-t05s1-long", "GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long-WB2"
aim = {
 "run_kind": ["paper", "MCF Update (live paper)"],
 "1": {"seat": LD1}, "2": {"seat": "IDX1-qqq100-0955-TQQQ-hold"},
 "4": {"from_to_cut": ["10:30", "11:15", "10:25"]}, "5": {"at": "11:00"},
 "6": {"groups": [{"bars": ["10:49", "10:50"], "names": ["OKLO", *o[0::2]]}, {"bars": ["11:29", "11:30"], "names": ["TEM", *o[1::2]]}],
       "why": "ULT-09 (2 rows: OKLO 10:49, TEM 11:29) is the only seat whose every trigger still exists in the bars left after the hole; with both names holed it falls silent"},
 "7": {"batch": 50, "polls": ["10:50:35", "10:54:18"], "must_hold": "OKLO", "lost_bars": ["10:49", "10:51"],
       "first": ["SPY", "QQQ", "IWM", "DIA", "TQQQ", "XLB", "XLC", "XLE", "XLF", "XLI", "XLK", "XLP", "XLRE", "XLU", "XLV", "XLY"],
       "why": "last good poll 10:49:26; the next good one, 10:55:37, asks from 10:52. No seat falls silent (ULT-09 keeps TEM), so the lost trigger is read from the file's list"},
 "8": {"first_poll": "10:03:13"},
 "9": {"seat": "GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1"},
 "10": {"seat": "ULT-09-failed-vwap-reclaim-short"}, "11": {"seat": LAM}, "13": {"seat": "ST8-volspikedn-long-pm-t1s1-FD"}}
(H / "aim.json").write_text(json.dumps(aim, indent=1))
