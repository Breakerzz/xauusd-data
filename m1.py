"""Unduh candle M1 XAUUSD (BID, UTC) dari Dukascopy, satu file per hari.
Bisa dilanjutkan: hari yang sudah ada di m1/ dilewati. Berkas asli (.bi5) disimpan apa adanya.
Format tiap record (setelah LZMA): >5If = detik, open, close, low, high, volume; harga dibagi 1000."""
import datetime as dt, lzma, os, random, struct, subprocess, sys, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "m1")

def path(d):
    return os.path.join(OUT, str(d.year), f"{d:%Y-%m-%d}.bi5")

def fetch(d):
    url = (f"https://datafeed.dukascopy.com/datafeed/XAUUSD/{d.year}/{d.month-1:02d}/"
           f"{d.day:02d}/BID_candles_min_1.bi5")
    tmp = path(d) + ".tmp"
    os.makedirs(os.path.dirname(tmp), exist_ok=True)
    code = subprocess.run(["curl", "-s", "-m", "30", "-A", "Mozilla/5.0", "-o", tmp,
                           "-w", "%{http_code}", url], capture_output=True, text=True).stdout
    if code == "200":
        try:
            raw = open(tmp, "rb").read()
            if raw:
                lzma.decompress(raw)
            os.replace(tmp, path(d))
            return "200"
        except lzma.LZMAError:
            code = "rusak"
    if os.path.exists(tmp):
        os.remove(tmp)
    return code

def parse(d):
    raw = open(path(d), "rb").read()
    if not raw:
        return []
    base = dt.datetime(d.year, d.month, d.day)
    return [(base + dt.timedelta(seconds=s), o / 1000, h / 1000, l / 1000, c / 1000, v)
            for s, o, c, l, h, v in struct.iter_unpack(">5If", lzma.decompress(raw))]

def push(n):
    g = ["git", "-C", ROOT]
    subprocess.run(g + ["add", "m1"])
    if subprocess.run(g + ["diff", "--cached", "--quiet"]).returncode:
        subprocess.run(g + ["commit", "-qm", f"Data M1: {n} hari baru"])
    subprocess.run(g + ["pull", "-q", "--rebase"])
    subprocess.run(g + ["push", "-q"])

def main():
    d, end, new, fails = dt.date(2003, 5, 5), dt.datetime.now(dt.UTC).date(), 0, 0
    while d < end:
        if d.weekday() != 5 and not os.path.exists(path(d)):
            code = fetch(d)
            if code == "200":
                new, fails = new + 1, 0
                if new % 100 == 0:
                    push(100)
            else:
                fails += 1
                print(d, code, flush=True)
                time.sleep(min(300, 5 * fails))
                if code != "404" and fails < 30:
                    continue
                if fails >= 30:
                    break
            time.sleep(1.5 + random.random())
        d += dt.timedelta(days=1)
    push(new % 100)
    print("selesai", new, flush=True)

if __name__ == "__main__":
    main()
