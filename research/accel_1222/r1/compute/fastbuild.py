"""Prototype V3 'fastbuild': generator.data.build_month with two string conversions replaced by integer codes
(text-patched copy of the installed source; everything else verbatim). Educational only - not financial advice.
 1. symbol-day segment starts: compare symbol / date factor codes of consecutive rows instead of factorizing str keys.
 2. yyyymmdd ints: computed once per unique date object instead of str -> datetime -> strftime -> int per row."""
import inspect, types
import numpy as np
import pandas as pd
from mcf.research.generator import data as D

SRC = inspect.getsource(D)
A_OLD = '''    seg = pd.MultiIndex.from_arrays([P["symbol"].to_numpy(), pd.Index(P["date"]).astype(str)]).factorize()[0]
    new = np.r_[True, seg[1:] != seg[:-1]]'''
A_NEW = '''    _sc = pd.factorize(P["symbol"].to_numpy())[0]
    _dc = pd.factorize(P["date"].to_numpy())[0]
    new = np.r_[True, (_sc[1:] != _sc[:-1]) | (_dc[1:] != _dc[:-1])]'''
B_OLD = '''    dint = pd.to_datetime(pd.Series(df["date"].to_numpy()[uni]).astype(str)).dt.strftime("%Y%m%d").astype(np.int32)'''
B_NEW = '''    _dcodes, _du = pd.factorize(df["date"].to_numpy()[uni])
    _dv = np.array([d.year * 10000 + d.month * 100 + d.day for d in _du], np.int32)
    dint = pd.Series(_dv[_dcodes], dtype=np.int32)'''
assert SRC.count(A_OLD) == 1 and SRC.count(B_OLD) == 1
mod = types.ModuleType("fastbuild_data")
mod.__dict__["__name__"] = "mcf.research.generator.data"
mod.__dict__["__package__"] = "mcf.research.generator"
mod.__dict__["__file__"] = D.__file__
exec(compile(SRC.replace("cache=True", "cache=False").replace(A_OLD, A_NEW).replace(B_OLD, B_NEW), "fastbuild_data", "exec"), mod.__dict__)
build_month = mod.build_month
