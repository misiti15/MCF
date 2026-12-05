"""Pre-registered condition grid (PREREG.md). Educational only - not financial advice."""
import numpy as np, pandas as pd
inf = np.inf
BINS = {
 "tod":   ("k", [-inf, 30, 60, 120, 240, 330, inf], ["0930-1000","1000-1030","1030-1130","1130-1330","1330-1500","1500+"]),
 "spy":   ("spyret", [-inf,-.005,-.0015,.0015,.005,inf], ["<-0.5","-0.5..-0.15","-0.15..0.15","0.15..0.5",">0.5"]),
 "spyal": ("spyal", [-inf,-.005,-.0015,.0015,.005,inf], ["<-0.5","-0.5..-0.15","-0.15..0.15","0.15..0.5",">0.5"]),
 "spy30": ("spy30al", [-inf,-.002,-.0005,.0005,.002,inf], ["<-0.2","-0.2..-0.05","-0.05..0.05","0.05..0.2",">0.2"]),
 "px":    ("entry", [0,10,20,50,100,200,inf], ["<10","10-20","20-50","50-100","100-200","200+"]),
 "rvol":  ("rvol", [-inf,.7,1,1.5,2.5,inf], ["<0.7","0.7-1","1-1.5","1.5-2.5","2.5+"]),
 "gapal": ("gapal", [-inf,-.02,-.005,.005,.02,inf], ["<-2","-2..-0.5","-0.5..0.5","0.5..2",">2"]),
 "vwapal":("vwapal", [-inf,-.01,-.003,.003,.01,inf], ["<-1","-1..-0.3","-0.3..0.3","0.3..1",">1"]),
 "atrp":  ("atrp", [-inf,.02,.03,.045,.07,inf], ["<2","2-3","3-4.5","4.5-7","7+"]),
 "sprd":  ("spread_bps", [-inf,3,8,15,inf], ["<3","3-8","8-15","15+"]),
 "secal": ("secal", [-inf,-.005,0,.005,inf], ["<-0.5","-0.5..0","0..0.5",">0.5"]),
 "mext":  ("mext", [-inf,2.5,15.5,60.5,180.5,inf], ["0-2","3-15","16-60","61-180","180+"]),
 "mopp":  ("mopp", [-inf,2.5,15.5,60.5,180.5,inf], ["0-2","3-15","16-60","61-180","180+"]),
 "dayal": ("dayal", [-inf,-.02,-.005,.005,.02,inf], ["<-2","-2..-0.5","-0.5..0.5","0.5..2",">2"]),
 "wid":   ("wbps", [-inf,30,60,100,200,inf], ["<30","30-60","60-100","100-200","200+"]),
 "rpos":  ("rposal", [-inf,.2,.4,.6,.8,inf], ["<0.2",".2-.4",".4-.6",".6-.8",".8+"]),
}
FEATS = ["tod","side","spy","spyal","spy30","px","rvol","gapal","vwapal","atrp","sprd","secal","dow","mext","mopp","dayal","wid","rpos"]

def derive(T):
    T = T.copy(); s = T.side.astype(float)
    T["spyal"] = T.spyret * s; T["spy30al"] = T.spy30 * s; T["gapal"] = T.gap * s; T["vwapal"] = T.vwapd * s
    T["secal"] = T.secret * s; T["dayal"] = T.dayret * s
    T["mext"] = np.where(s > 0, T.mhod, T.mlod); T["mopp"] = np.where(s > 0, T.mlod, T.mhod)
    T["rposal"] = np.where(s > 0, T.rng_pos, 1 - T.rng_pos)
    L = pd.DataFrame(index=T.index)
    for f, (col, b, lab) in BINS.items():
        if col not in T: L[f] = "na"; continue
        L[f] = pd.cut(T[col].astype(float), b, labels=lab, right=False).astype(str)
    L.loc[T.secret.isna(), "secal"] = "unmapped"
    L["side"] = np.where(s > 0, "long", "short")
    L["dow"] = pd.to_datetime(T.date).dt.day_name().str[:3]
    return T, L
