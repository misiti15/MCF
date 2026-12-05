"""Round 6 census: writes the 29 pre-registered lab modules (PREREG.md section 3) + blocks.json (lab settings format).
Educational only - not financial advice."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
REL = "research/pyramid_1124/round6_1205/modules"
ETFS = "SPY QQQ IWM DIA MDY XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH SOXX XBI KRE IGV ITB XRT XME XOP".split()
# id: (side, geom, window, min_adv, time_stop_min, conditions as python expr over arrays named in NEEDS / df columns)
C = {
 "A1-D2-CONT-L": ("long", "holdtr", (1000, 1100), 2e7, 0, "(pd_ret_atr>=1.5)&(pd_rvol>=2)&(pd_clpos>=0.75)&(fromOpen>0)&(vwap_atr>0)"),
 "A2-D2-CONT-S": ("short", "holdtr", (1000, 1100), 2e7, 0, "(pd_ret_atr<=-1.5)&(pd_rvol>=2)&(pd_clpos<=0.25)&(fromOpen<0)&(vwap_atr<0)"),
 "A3-D2-FADE-S": ("short", "hold", (1000, 1100), 2e7, 0, "(pd_ret_atr>=1.5)&(pd_rvol>=2)&(gap>0)&(fromOpen<0)&(vwap_atr<0)"),
 "A4-D2-FADE-L": ("long", "hold", (1000, 1100), 2e7, 0, "(pd_ret_atr<=-1.5)&(pd_rvol>=2)&(gap<0)&(fromOpen>0)&(vwap_atr>0)"),
 "B1-LL-L05": ("long", "t1s1", (1000, 1430), 2e7, 30, "(sec_ret3>=0.5)&(ret3-sec_ret3<=-0.4)"),
 "B2-LL-S05": ("short", "t1s1", (1000, 1430), 2e7, 30, "(sec_ret3<=-0.5)&(ret3-sec_ret3>=0.4)"),
 "B3-LL-L08": ("long", "t1s1", (1000, 1430), 2e7, 30, "(sec_ret3>=0.8)&(ret3-sec_ret3<=-0.6)"),
 "B4-LL-S08": ("short", "t1s1", (1000, 1430), 2e7, 30, "(sec_ret3<=-0.8)&(ret3-sec_ret3>=0.6)"),
 "C1-VWB-L05": ("long", "t1s1", (1100, 1430), 1.5e9, 0, "(np.abs(spy_fo)<=0.4)&(vwap_atr<=-0.5)"),
 "C2-VWB-S05": ("short", "t1s1", (1100, 1430), 1.5e9, 0, "(np.abs(spy_fo)<=0.4)&(vwap_atr>=0.5)"),
 "C3-VWB-L08": ("long", "t1s1", (1100, 1430), 1.5e9, 0, "(np.abs(spy_fo)<=0.4)&(vwap_atr<=-0.8)"),
 "C4-VWB-S08": ("short", "t1s1", (1100, 1430), 1.5e9, 0, "(np.abs(spy_fo)<=0.4)&(vwap_atr>=0.8)"),
 "D1-LHM-L": ("long", "hold", (1500, 1500), 2e7, 0, "(fromOpen_atr>=1.0)&(day_pos>=0.85)&(rv15>=1.5)"),
 "D2-LHM-S": ("short", "hold", (1500, 1500), 2e7, 0, "(fromOpen_atr<=-1.0)&(day_pos<=0.15)&(rv15>=1.5)"),
 "D3-FHP-L": ("long", "hold", (1500, 1500), 2e7, 0, "(fp10>=1.0)&(from_pc_atr>=1.0)"),
 "D4-FHP-S": ("short", "hold", (1500, 1500), 2e7, 0, "(fp10<=-1.0)&(from_pc_atr<=-1.0)"),
 "E1-LETF-L": ("long", "hold", (1500, 1500), 2e7, 0, "is_etf&(spy_fo>=1.0)&(fromOpen>=0.8)"),
 "E2-LETF-S": ("short", "hold", (1500, 1500), 2e7, 0, "is_etf&(spy_fo<=-1.0)&(fromOpen<=-0.8)"),
 "F1-GAPCAT-L": ("long", "holdtr", (1000, 1045), 2e7, 0, "(gap_atr>=1.0)&(pd_range_atr<=1.0)&(np.abs(pd_ret_atr)<=0.7)&(rv10>=3)&(new_hod==1)&(vwap_atr>0)"),
 "G1-SHK-FADE-S": ("short", "t1s1", (1015, 1430), 2e7, 60, "(bar_range_atr>=0.6)&(volumeRatio>=4)&(ret1>0)"),
 "G2-SHK-FADE-L": ("long", "t1s1", (1015, 1430), 2e7, 60, "(bar_range_atr>=0.6)&(volumeRatio>=4)&(ret1<0)"),
 "G3-SHK-CONT-L": ("long", "t1s1", (1015, 1430), 2e7, 60, "(bar_range_atr>=0.6)&(volumeRatio>=4)&(ret1>0)"),
 "G4-SHK-CONT-S": ("short", "t1s1", (1015, 1430), 2e7, 60, "(bar_range_atr>=0.6)&(volumeRatio>=4)&(ret1<0)"),
 "H1-NR7-L": ("long", "holdtr", (1030, 1430), 2e7, 0, "(nr7==1)&(dist_pdh_atr<=0)&(volumeRatio>=1.5)"),
 "H2-NR7-S": ("short", "holdtr", (1030, 1430), 2e7, 0, "(nr7==1)&(dist_pdl_atr<=0)&(volumeRatio>=1.5)"),
 "I1-GFILL-S": ("short", "t1s1", (1000, 1030), 1.5e9, 120, "(gap_atr>=0.2)&(gap_atr<=0.8)&(fromOpen<0)&(vwap_atr<0)"),
 "I2-GFILL-L": ("long", "t1s1", (1000, 1030), 1.5e9, 120, "(gap_atr<=-0.2)&(gap_atr>=-0.8)&(fromOpen>0)&(vwap_atr>0)"),
 "J1-FPB-L": ("long", "t1s1", (1030, 1330), 2e7, 0, "(bo_seen==1)&(vwap_atr>=0)&(vwap_atr<=0.3)&(dist_hod_atr>=0.4)"),
 "K1-TOW-S": ("short", "hold", (1000, 1030), 2e7, 0, "(gap_atr>=1.0)&(rv10<=1.5)&(fromOpen<0)&(vwap_atr<0)"),
 "K2-TOW-L": ("long", "hold", (1000, 1030), 2e7, 0, "(gap_atr<=-1.0)&(rv10<=1.5)&(fromOpen>0)&(vwap_atr>0)"),
 "N1-REV3-L": ("long", "hold", (1000, 1130), 2e7, 0, "(pd3_ret_atr<=-3.0)&(fromOpen>0)&(vwap_atr>0)"),
 "N2-REV3-S": ("short", "hold", (1000, 1130), 2e7, 0, "(pd3_ret_atr>=3.0)&(fromOpen<0)&(vwap_atr<0)"),
 "O1-IXMOM-L": ("long", "hold", (1500, 1500), 2e7, 0, "is_ix&(fp10>=0.5)&(from_pc_atr>0)"),
 "O2-IXMOM-S": ("short", "hold", (1500, 1500), 2e7, 0, "is_ix&(fp10<=-0.5)&(from_pc_atr<0)"),
 "E1a-LETF-L-spy15": ("long", "hold", (1500, 1500), 2e7, 0, "is_etf&(spy_fo>=1.5)&(fromOpen>=0.8)"),
 "E1b-LETF-L-lev": ("long", "hold", (1500, 1500), 2e7, 0, "is_lev&(spy_fo>=1.0)&(fromOpen>=0.8)"),
 "K1a-TOW-S-rv10": ("short", "hold", (1000, 1030), 2e7, 0, "(gap_atr>=1.0)&(rv10<=1.0)&(fromOpen<0)&(vwap_atr<0)"),
 "K1b-TOW-S-gap15": ("short", "hold", (1000, 1030), 2e7, 0, "(gap_atr>=1.5)&(rv10<=1.5)&(fromOpen<0)&(vwap_atr<0)"),
 "A2a-D2-CONT-S-pd2": ("short", "holdtr", (1000, 1100), 2e7, 0, "(pd_ret_atr<=-2.0)&(pd_rvol>=2)&(pd_clpos<=0.25)&(fromOpen<0)&(vwap_atr<0)"),
 "A2b-D2-CONT-S-rv3": ("short", "holdtr", (1000, 1100), 2e7, 0, "(pd_ret_atr<=-1.5)&(pd_rvol>=3)&(pd_clpos<=0.25)&(fromOpen<0)&(vwap_atr<0)"),
 "I1a-GFILL-S-gap": ("short", "t1s1", (1000, 1030), 1.5e9, 120, "(gap_atr>=0.4)&(gap_atr<=1.0)&(fromOpen<0)&(vwap_atr<0)"),
 "I1b-GFILL-S-spy": ("short", "t1s1", (1000, 1030), 1.5e9, 120, "(gap_atr>=0.2)&(gap_atr<=0.8)&(fromOpen<0)&(vwap_atr<0)&(spy_fo<0)"),
 "S1-IDIO-S": ("short", "hold", (1100, 1430), 2e7, 0, "((fromOpen-sec_fo)/(atr_d/close*100)>=1.5)&(rvol_day<=1.0)"),
 "S2-IDIO-L": ("long", "hold", (1100, 1430), 2e7, 0, "((fromOpen-sec_fo)/(atr_d/close*100)<=-1.5)&(rvol_day<=1.0)"),
 "T1-TOM-IX": ("long", "hold", (1000, 1000), 2e7, 0, "is_ix&(tom==1)"),
 "T2-TOM-MEGA": ("long", "hold", (1000, 1000), 1.5e9, 0, "(is_etf==0)&(tom==1)"),
 "U1-HI120-L": ("long", "holdtr", (1000, 1400), 2e7, 0, "(close>hi120)&(close/(1+fromOpen/100)<hi120)&(volumeRatio>=2)"),
 "U2-LO120-S": ("short", "holdtr", (1000, 1400), 2e7, 0, "(close<lo120)&(close/(1+fromOpen/100)>lo120)&(volumeRatio>=2)"),
 "V1-FOMC-IX": ("long", "hold", (1000, 1000), 2e7, 235, "is_ix&(fomc==1)"),
 "V2-FOMC-MEGA": ("long", "hold", (1000, 1000), 1.5e9, 235, "(is_etf==0)&(fomc==1)"),
 "W1-INPLAY-L": ("long", "holdtr", (950, 950), 2e7, 0, "(rv950>=3)&(fromOpen>0)&(vwap_atr>0)"),
 "W2-INPLAY-S": ("short", "holdtr", (950, 950), 2e7, 0, "(rv950>=3)&(fromOpen<0)&(vwap_atr<0)"),
 "X1-EXT3-S": ("short", "hold", (1000, 1100), 2e7, 0, "(fromOpen_atr>=3.0)"),
 "X2-EXT3-L": ("long", "hold", (1000, 1100), 2e7, 0, "(fromOpen_atr<=-3.0)"),
 "Y1-GAPIDIO-L": ("long", "holdtr", (1000, 1030), 2e7, 0, "(gap_atr>=1.0)&(sec_gap<=0)&(rv10>=2)&(fromOpen>0)&(vwap_atr>0)"),
 "Y2-GAPIDIO-S": ("short", "holdtr", (1000, 1030), 2e7, 0, "(gap_atr<=-1.0)&(sec_gap>=0)&(rv10>=2)&(fromOpen<0)&(vwap_atr<0)"),
 "X1a-EXT2-S": ("short", "hold", (1000, 1100), 2e7, 0, "(fromOpen_atr>=2.0)"),
 "X1b-EXT25-S-noon": ("short", "hold", (1000, 1200), 2e7, 0, "(fromOpen_atr>=2.5)"),
 "Y2a-GAPIDIO-S-rv3": ("short", "holdtr", (1000, 1030), 2e7, 0, "(gap_atr<=-1.0)&(sec_gap>=0)&(rv10>=3)&(fromOpen<0)&(vwap_atr<0)"),
 "Y2b-GAPIDIO-S-gap15": ("short", "holdtr", (1000, 1030), 2e7, 0, "(gap_atr<=-1.5)&(sec_gap>=0)&(rv10>=2)&(fromOpen<0)&(vwap_atr<0)"),
 "X1c-EXT25-S-r05": ("short", "hold", (1000, 1200), 2e7, 0, "(fromOpen_atr>=2.5)"),
 "X1d-EXT25-S-r05-adv100": ("short", "hold", (1000, 1200), 1e8, 0, "(fromOpen_atr>=2.5)"),
 "Z1-PREHOL-IX": ("long", "hold", (1000, 1000), 2e7, 0, "is_ix&(prehol==1)"),
 "Z2-PREHOL-MEGA": ("long", "hold", (1000, 1000), 1.5e9, 0, "(is_etf==0)&(prehol==1)"),
 "P1-PERSMOM-L": ("long", "hold", (1030, 1030), 2e7, 0, "(pcorr60>=0.2)&(fromOpen_atr>=0.5)"),
 "P2-PERSMOM-S": ("short", "hold", (1030, 1030), 2e7, 0, "(pcorr60>=0.2)&(fromOpen_atr<=-0.5)"),
 "P3-PERSREV-S": ("short", "hold", (1030, 1030), 2e7, 0, "(pcorr60<=-0.2)&(fromOpen_atr>=0.5)"),
 "P4-PERSREV-L": ("long", "hold", (1030, 1030), 2e7, 0, "(pcorr60<=-0.2)&(fromOpen_atr<=-0.5)"),
 "Q1-ORC-L": ("long", "holdtr", (1000, 1200), 2e7, 0, "((or_low_dist_atr-or_high_dist_atr)<=0.35)&(or_high_dist_atr>0)&(volumeRatio>=1.5)"),
 "Q2-ORC-S": ("short", "holdtr", (1000, 1200), 2e7, 0, "((or_low_dist_atr-or_high_dist_atr)<=0.35)&(or_low_dist_atr<0)&(volumeRatio>=1.5)"),
 "Q3-VWT-L": ("long", "hold", (1130, 1300), 2e7, 0, "(vwap_side_bars>=18)&(new_hod==1)"),
 "Q4-VWT-S": ("short", "hold", (1130, 1300), 2e7, 0, "(vwap_side_bars<=-18)&(new_lod==1)"),
 "J2-FPB-S": ("short", "t1s1", (1030, 1330), 2e7, 0, "(bd_seen==1)&(vwap_atr<=0)&(vwap_atr>=-0.3)&(dist_lod_atr>=0.4)"),
}
IND = ["or_high_dist_atr", "or_low_dist_atr", "vwap_side_bars", "new_lod", "rvol_day", "vwap_atr", "fromOpen_atr", "day_pos", "from_pc_atr", "gap_atr", "new_hod", "bar_range_atr", "ret1", "ret3", "dist_hod_atr", "dist_lod_atr"]
TPL = '''"""Pyramid round 6 census config {sid} ({side}) - PREREG.md section 3. Research module (lab format): mask over the 5-minute
lab frame + the round-6 census helper columns (r6lib.add_cols: pd_*, nr7, sec_ret3, fp10, rv10, rv15, bo_seen, bd_seen,
is_etf). Educational only - not financial advice."""
import numpy as np
from mcf.research.arena.indicators import compute

SIDE = {side!r}
GEOM = {geom!r}
WINDOW = {win!r}
COND = {cond!r}
IND = {ind!r}
FRAME = ["atr_d", "close", "sec_fo", "gap", "fromOpen", "volumeRatio", "dist_pdh_atr", "dist_pdl_atr", "spy_fo"]
CENSUS = ["pcorr60", "prehol", "sec_gap", "hi120", "lo120", "fomc", "rv950", "tom", "pd3_ret_atr", "is_ix", "is_lev", "pd_ret_atr", "pd_range_atr", "pd_rvol", "pd_clpos", "nr7", "sec_ret3", "fp10", "rv10", "rv15", "bo_seen", "bd_seen", "is_etf"]


def mask(df) -> np.ndarray:
    need = [n for n in IND if n in COND]
    x = compute(df, names=need, context=False) if need else None
    env = {{"np": np}}
    for n in need:
        env[n] = x[n].to_numpy(dtype=float)
    for n in FRAME + CENSUS:
        if n in COND and n not in env:
            env[n] = df[n].to_numpy(dtype=float) if n in df.columns else np.full(len(df), np.nan)
    if "is_lev" in env:
        env["is_lev"] = env["is_lev"] > 0.5
    if "is_ix" in env:
        env["is_ix"] = env["is_ix"] > 0.5
    if "is_etf" in env and "is_etf==0" not in COND:
        env["is_etf"] = env["is_etf"] > 0.5
    tod = df["tod"].to_numpy(dtype=float)
    with np.errstate(invalid="ignore"):
        m = (tod >= WINDOW[0]) & (tod <= WINDOW[1]) & eval(COND, env)
    return np.asarray(m, dtype=bool)
'''
if __name__ == "__main__":
    blocks = {}
    for sid, (side, geom, win, adv, ts, cond) in C.items():
        p = HERE / "modules" / f"R6-{sid}.py"
        p.write_text(TPL.format(sid=sid, side=side, geom=geom, win=win, cond=cond, ind=IND))
        b = {"enabled": True, "type": "lab", "module": f"{REL}/R6-{sid}.py", "min_adv": adv, "window": list(win),
             "refire": False, "geom": geom, "tags": ["pyramid-r6-census", "research-only"]}
        if ts:
            b["time_stop_min"] = ts
        if "-r05" in sid:
            b["r_atr_frac"] = 0.5
        blocks[f"R6-{sid}"] = b
    json.dump(blocks, open(HERE / "blocks.json", "w"), indent=1)
    json.dump({"ETFS": ETFS}, open(HERE / "etfs.json", "w"))
    print(len(blocks))
