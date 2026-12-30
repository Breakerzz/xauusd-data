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
    subprocess.run(g + ["pull", "-q", "--rebase", "--autostash"])
    subprocess.run(g + ["push", "-q"])

def days():
    """Hari yang tidak dicakup HistData: sebelum 2009-03-16 dan sejak 2026-11-13. Yang terbaru dulu."""
    one = dt.timedelta(days=1)
    for start, end in ((dt.date(2026, 11, 13), dt.datetime.now(dt.UTC).date()), (dt.date(2003, 5, 5), dt.date(2009, 3, 16))):
        d = start
        while d < end:
            if d.weekday() != 5:
                yield d
            d += one

def main(k=0, n=1):
    """Jalur k dari n mengerjakan hari ke-i dengan i % n == k. Hanya jalur 0 yang mem-push."""
    new, streak = 0, 0
    for _ in range(3):
        for i, d in enumerate(days()):
            if i % n != k:
                continue
            if os.path.exists(path(d)):
                continue
            for attempt in range(6):
                code = fetch(d)
                if code in ("200", "404"):
                    break
                time.sleep(min(60, 5 * (attempt + 1)))
            if code == "200":
                new, streak = new + 1, 0
                if new % 100 == 0 and k == 0:
                    push(100)
            else:
                streak += 1
                print(d, code, flush=True)
                if streak >= 20:
                    time.sleep(600)
                    streak = 0
            time.sleep(1.5 + random.random())
        if k == 0:
            push(new % 100)
    print("selesai", new, "gagal", [str(d) for d in days() if not os.path.exists(path(d))], flush=True)

if __name__ == "__main__":
    main(*map(int, sys.argv[1:3]))
