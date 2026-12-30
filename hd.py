"""Unduh M1 XAUUSD (BID) dari HistData.com ke histdata/. load() mengubah waktu ke UTC (musim dingin +5 jam, musim panas Eropa +4 jam)."""
import datetime as dt, io, os, re, subprocess, sys, tempfile, time, zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "histdata")
BASE = "https://www.histdata.com"

def get(year, month=None):
    name = f"XAUUSD_M1_{year}{f'{month:02d}' if month else ''}.zip"
    dest = os.path.join(OUT, name)
    if os.path.exists(dest):
        return "ada"
    page = f"{BASE}/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/xauusd/{year}" + (f"/{month}" if month else "")
    with tempfile.TemporaryDirectory() as t:
        jar = os.path.join(t, "c")
        html = subprocess.run(["curl", "-s", "-m", "60", "-A", "Mozilla/5.0", "-c", jar, page], capture_output=True, text=True).stdout
        m = re.search(r'id="tk" value="([0-9a-f]+)"', html)
        if not m:
            return "tanpa token"
        data = f"tk={m[1]}&date={year}&datemonth={year}{f'{month:02d}' if month else ''}&platform=ASCII&timeframe=M1&fxpair=XAUUSD"
        subprocess.run(["curl", "-s", "-m", "180", "-A", "Mozilla/5.0", "-b", jar, "-e", page, "-d", data,
                        "-o", dest + ".tmp", f"{BASE}/get.php"])
    if os.path.exists(dest + ".tmp") and zipfile.is_zipfile(dest + ".tmp"):
        os.replace(dest + ".tmp", dest)
        return "baru"
    if os.path.exists(dest + ".tmp"):
        os.remove(dest + ".tmp")
    return "tidak ada"

def load(rule=None):
    """DataFrame M1 (UTC); rule contoh '5min', '1h', '4h', '1D'."""
    import glob, pandas as pd
    parts = []
    for f in sorted(glob.glob(f"{OUT}/*.zip")):
        z = zipfile.ZipFile(f)
        n = next(x for x in z.namelist() if x.endswith(".csv"))
        parts.append(pd.read_csv(z.open(n), sep=";", header=None, names="t o h l c v".split()))
    df = pd.concat(parts)
    t = pd.to_datetime(df.t, format="%Y%m%d %H%M%S") + pd.Timedelta(hours=5)
    # Dicocokkan dengan Dukascopy: saat musim panas Eropa (DST UE) selisihnya 4 jam, bukan 5.
    summer = pd.Series(False, index=t.index)
    for y in t.dt.year.unique():
        a, b = (pd.Timestamp(y, m, 31) for m in (3, 10))
        a, b = (x - pd.Timedelta(days=(x.weekday() + 1) % 7) + pd.Timedelta(hours=1) for x in (a, b))
        summer |= (t - pd.Timedelta(hours=1) >= a) & (t - pd.Timedelta(hours=1) < b)
    df["t"] = t - pd.to_timedelta(summer.astype(int), unit="h")
    df = df.drop_duplicates("t").sort_values("t").set_index("t")
    if rule:
        df = df.resample(rule).agg({"o": "first", "h": "max", "l": "min", "c": "last", "v": "sum"}).dropna()
    return df

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    now = dt.date.today()
    for y in range(2000, now.year):
        print(y, get(y), flush=True); time.sleep(1)
    for m in range(1, now.month + 1):
        print(now.year, m, get(now.year, m), flush=True); time.sleep(1)
