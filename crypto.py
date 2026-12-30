"""Unduh candle intraday spot dari arsip resmi Binance (data.binance.vision) ke kripto/<PAIR>/<tf>/.
BTC & ETH: M1. Koin lain: M5. Timeframe lebih besar dibentuk dengan load(). Jalankan lagi untuk memperbarui."""
import datetime as dt, io, os, subprocess, sys, zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.abspath(__file__))
PAIRS = {c + "USDT": ("1m" if c in ("BTC", "ETH") else "5m") for c in
         "BTC ETH BNB SOL XRP ADA DOGE TRX AVAX LINK DOT LTC BCH XLM ATOM ETC XMR NEAR FIL HBAR".split()}
BASE = "https://data.binance.vision/data/spot"

def get(job):
    pair, tf, period, kind = job
    name = f"{pair}-{tf}-{period}.zip"
    dest = f"{ROOT}/kripto/{pair}/{tf}/{name}"
    if os.path.exists(dest):
        return "ada"
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    code = subprocess.run(["curl", "-s", "-m", "120", "--retry", "3", "-o", dest + ".tmp", "-w", "%{http_code}",
                           f"{BASE}/{kind}/klines/{pair}/{tf}/{name}"], capture_output=True, text=True).stdout
    if code == "200" and zipfile.is_zipfile(dest + ".tmp"):
        os.replace(dest + ".tmp", dest)
        return "baru"
    if os.path.exists(dest + ".tmp"):
        os.remove(dest + ".tmp")
    return "tidak ada" if code == "404" else "GAGAL"

def jobs(pair, tf):
    today = dt.datetime.now(dt.UTC).date()
    y, m = 2017, 1
    while (y, m) < (today.year, today.month):
        yield pair, tf, f"{y}-{m:02d}", "monthly"
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    for d in range(1, today.day):
        yield pair, tf, f"{today.year}-{today.month:02d}-{d:02d}", "daily"

def load(pair, rule=None):
    """DataFrame candle; rule contoh '15min', '1h', '4h', '1D'."""
    import glob, pandas as pd
    parts = []
    for f in sorted(glob.glob(f"{ROOT}/kripto/{pair}/*/*.zip")):
        d = pd.read_csv(zipfile.ZipFile(f).open(os.path.basename(f)[:-4] + ".csv"), header=None,
                        usecols=range(6), names="t o h l c v".split())
        d = d[pd.to_numeric(d.t, errors="coerce").notna()].astype(float)
        # arsip 2025+ memakai mikrodetik, sebelumnya milidetik
        d["t"] = pd.to_datetime(d.t.where(d.t < 1e14, d.t // 1000).astype("int64"), unit="ms")
        parts.append(d)
    df = pd.concat(parts).drop_duplicates("t").sort_values("t").set_index("t")
    if rule:
        df = df.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna()
    return df

if __name__ == "__main__":
    for pair, tf in PAIRS.items():
        with ThreadPoolExecutor(4) as ex:
            res = list(ex.map(get, jobs(pair, tf)))
        print(pair, tf, {k: res.count(k) for k in set(res)}, flush=True)
