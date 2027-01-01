"""NAS100 (USATECHIDXUSD) M1 Dukascopy (bid, UTC) 2011-09-18 s/d 2026-12-30.
from nas100 import load; df = load()          # M1
df = load("1h")                                 # resample ke timeframe lain (pandas rule)
"""
import glob, os
import pandas as pd

DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dukascopy", "nas100_m1")


def load(rule=None, years=None):
    fs = sorted(glob.glob(os.path.join(DIR, "NAS100_M1_*.csv.gz")))
    if years:
        fs = [f for f in fs if int(f[-11:-7]) in years]
    df = pd.concat([pd.read_csv(f) for f in fs])
    df.index = pd.to_datetime(df.pop("timestamp"), unit="ms")
    df.index.name = "t"
    df.columns = ["o", "h", "l", "c"]
    df = df[~df.index.duplicated()].sort_index()
    if rule:
        df = df.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last"}).dropna()
    return df
