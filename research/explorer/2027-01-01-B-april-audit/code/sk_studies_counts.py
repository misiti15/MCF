# Educational only - not financial advice
"""B25 skeptic (studies side): label counts under different counting choices, from results/sk_studies.csv
(the skeptic's own rebuild). Description only; changes no label. Families = rows that share most of their
trades (see results/sk_studies_overlap.csv). Engines are never added: this only counts labels.
Run after sk_studies.py."""
import os, json, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results")
T = pd.read_csv(os.path.join(OUT, "sk_studies.csv"))
g = lambda item, rule, sample: T[(T["item"] == item) & (T["rule"].str.startswith(rule)) & (T["sample"] == sample)].iloc[0]
# (item, rule prefix, analysts' label sample, window-holding split, whole record or None, group, family, after-cost trade result?)
L = [("ULT-23", "23e", "FIT", "FIT", None, "a", "ULT-23", 1),
     ("SW17-ETF-LATE-DIP-DI", "DI", "TRAIN", "TRAIN", None, "a", "ETF late dip DI", 1),
     ("GUILD-LATEDIP", "NM", "TRAIN", "TRAIN", None, "a", "ETF late dip DI", 1),
     ("BDI-LATCH-CLOSE", "d per", "TRAIN", "TRAIN", None, "a", "LATCH-CLOSE", 1),
     ("BDI-ST7-DAYS", "P0 parent", "ALL", "TRAIN", "ALL", "a", "ST7-FD parent", 1),
     ("EB1-S1-CLIMAX", "0.5R", "ALL", "FIT", "ALL", "b", "EB1 S1 CLIMAX", 1),
     ("EB1-S1-CLIMAX", "trailing", "ALL", "FIT", "ALL", "b", "EB1 S1 CLIMAX", 1),
     ("EB1-S1-CLIMAX", "1R", "ALL", "FIT", "ALL", "b", "EB1 S1 CLIMAX", 1),
     ("EB5-FINALISTS", "F1", "FIT", "FIT", "FIT+TEST", "b", "EB5", 1), ("EB5-FINALISTS", "F2", "FIT", "FIT", "FIT+TEST", "b", "EB5", 1),
     ("EB12-PILEUP-SPY-RECENT", "P1", "RECENT", "RECENT", None, "b", "EB12", 0), ("EB12-PILEUP-SPY-RECENT", "P2", "RECENT matched", "RECENT matched", None, "b", "EB12", 0),
     ("KH04-REPEAT-MOVERS-WHO", "A5", "DEV", "DEV", None, "b", "KH04", 0), ("KH04-REPEAT-MOVERS-WHO", "A6", "DEV", "DEV", None, "b", "KH04", 0),
     ("ULT-R6-BOOK-EM", "BOOK", "pooled W1-W3", "W2 fit", "pooled W1-W3", "b", "BOOK-EM", 1),
     ("ULT-R6-ST7", "ST7", "pooled W1-W3", "W2 fit", "pooled W1-W3", "b", "ST7-FD parent", 1),
     ("SW17-ETF-LATE-DIP-ADX", "ADX", "TRAIN", "TRAIN", None, "b", "SW17 ADX", 1),
     ("SW17-PM-NEARMISS", "pass 1", "TRAIN", "TRAIN", None, "b", "SW17 PM 1+3", 1), ("SW17-PM-NEARMISS", "pass 3", "TRAIN", "TRAIN", None, "b", "SW17 PM 1+3", 1),
     ("SW17-PM-NEARMISS", "pass 2", "TRAIN", "TRAIN", None, "b", "SW17 PM 2", 1)]
L += [("SEAT-LD", k, "TRAIN", "TRAIN", None, "b", "SEAT-LD index dip", 1) for k in ("LD2", "LD6", "LD8")]
L += [("BDI-IDXDIP1015", k, "DEV", "DEV", None, "b", f, 1) for k, f in (("IDX1 trail", "IDX1"), ("IDX1 hold", "IDX1"), ("IDX2", "IDX2/3/5"), ("IDX3", "IDX2/3/5"), ("IDX5", "IDX2/3/5"))]
L += [("BDI-1015-PCDIP", k, "DEV", "DEV", None, "b", f, 1) for k, f in (("GL", "PCDIP GL"), ("PC SPY 0.5 09:45", "PCDIP PC SPY"), ("PC SPY 0.5 09:55", "PCDIP PC SPY"),
                                                                    ("PC SPY 0.75", "PCDIP PC SPY"), ("PC SPY 1.0 09:45 TRAIL", "PCDIP PC SPY"), ("PC SPY 1.0 09:45 HOLD", "PCDIP PC SPY"))]
L += [("MOVEHUNT1209-LEADS", k, "FIT", "FIT", "FIT+VALIDATE", "b", f, 1) for k, f in (("SX4-K1.0-V2.5", "MH SX4"), ("SX4-K1.0-V1.5", "MH SX4"), ("SX1", "MH SX1"), ("EARN S1", "MH S1S"),
      ("EARN S3", "MH S3L"), ("EARN S4", "MH S4S"), ("SE-4", "MH SE-4"), ("LATE-DAY LD2", "MH LD2+LD4"), ("LATE-DAY LD4", "MH LD2+LD4"), ("LATE-DAY LD3", "MH LD3"))]
L += [("SEAT-L3-FROMOPEN", k, "ALL", "ALL", None, "neg", "L3 " + k, 1) for k in ("X1", "X2")]
rows = []
for it, ru, s0, s1, s2, grp, fam, trade in L:
    a, b = g(it, ru, s0), g(it, ru, s1); c = g(it, ru, s2) if s2 else b
    rows.append(dict(item=it, rule=a["rule"], group=grp, family=fam, aftercost_trade_result=trade, analyst_sample=s0, label_analyst_sample=a["label"],
                     window_split=s1, label_window_split=b["label"], whole_record=s2 or s1, label_whole_record=c["label"], label_eqday=a["label_eqday"],
                     avg_with=a["avg_with"], avg_wo=a["avg_wo"], day_t_wo=a["day_t_wo"], wo_win_wo_best=a["wo_win_wo_best"], wo_win_wo_top2=a["wo_win_wo_top2"]))
D = pd.DataFrame(rows); D.round(4).to_csv(os.path.join(OUT, "sk_studies_counts.csv"), index=False)
def cnt(d, col):
    v = d[col].value_counts().to_dict(); k, s, f = v.get("KEEPS", 0), v.get("SHRINKS", 0), v.get("FLIPS", 0)
    return dict(KEEPS=k, SHRINKS=s, FLIPS=f, NEVER_POSITIVE=v.get("NEVER POSITIVE", 0), scored=k + s + f, keep_rate=round(100 * k / max(k + s + f, 1), 1))
def fam(d, col):   # one label per family: the first listed row (the headline rule), worst label beside it
    order = {"FLIPS": 0, "SHRINKS": 1, "KEEPS": 2}
    x = d[d[col].isin(order)]
    head = x.groupby("family", sort=False)[col].first(); worst = x.groupby("family", sort=False)[col].agg(lambda s: min(s, key=order.get))
    return dict(head=cnt(head.to_frame(col), col), worst=cnt(worst.to_frame(col), col), families=len(head))
ab = D[D.group != "neg"]; R = {}
for nm, d in (("a", D[D.group == "a"]), ("b", D[D.group == "b"]), ("a+b", ab), ("a+b+L3 X1/X2", D)):
    R[nm] = dict(rows_analyst_sample=cnt(d, "label_analyst_sample"), rows_window_split=cnt(d, "label_window_split"), rows_whole_record=cnt(d, "label_whole_record"),
                 rows_eqday=cnt(d, "label_eqday"), families_analyst_sample=fam(d, "label_analyst_sample"), families_window_split=fam(d, "label_window_split"),
                 trade_results_only_window_split=cnt(d[d.aftercost_trade_result == 1], "label_window_split"),
                 trade_results_only_whole_record=cnt(d[d.aftercost_trade_result == 1], "label_whole_record"),
                 trade_results_only_families_window_split=fam(d[d.aftercost_trade_result == 1], "label_window_split"))
K = ab[ab.label_analyst_sample == "KEEPS"]
R["robustness_of_the_28_KEEPS_rows_without_window"] = dict(rows=len(K), wo_best_day_gt0=int((K.wo_win_wo_best > 0).sum()), wo_top2_gt0=int((K.wo_win_wo_top2 > 0).sum()),
    day_t_ge2=int((K.day_t_wo >= 2).sum()), day_t_ge2_rules=list(K[K.day_t_wo >= 2].item + " / " + K[K.day_t_wo >= 2].rule), kept_by_rising=int((K.avg_wo > K.avg_with).sum()))
json.dump(R, open(os.path.join(OUT, "sk_studies_counts.json"), "w"), indent=1)
for k, v in R.items():
    print(k)
    for kk, vv in (v.items() if isinstance(v, dict) else []): print("   ", kk, vv)
