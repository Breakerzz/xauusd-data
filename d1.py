"""Unduh data harian (D1) sepanjang sejarah dari Yahoo Finance ke d1/<kelas>/<simbol>.csv.
Jalankan lagi untuk memperbarui. Harga o,h,l,c sudah disesuaikan split (bukan dividen); adj = close disesuaikan dividen."""
import csv, datetime as dt, json, os, subprocess, time, urllib.parse

def jk(s): return [x + ".JK" for x in s.split()]

UNIVERSE = {
 "saham_id": jk("AALI ACES ADMR ADRO AKRA AMMN AMRT ANTM ARTO ASII BBCA BBNI BBRI BBTN BMRI BREN BRIS BRMS BRPT BSDE BUKA "
    "BUMI CPIN CTRA CUAN DEWA DSSA ELSA EMTK ERAA ESSA EXCL GGRM GOTO HMSP HRUM ICBP INCO INDF INDY INKP INTP ISAT ITMG "
    "JPFA JSMR KLBF MAPA MAPI MBMA MDKA MEDC MIKA MNCN MTEL MYOR NCKL PANI PGAS PGEO PTBA PTPP PTRO PWON RAJA SCMA SIDO "
    "SMGR SMRA SRTG TBIG TINS TKIM TLKM TOWR TPIA ULTJ UNTR UNVR WIFI WIKA"),
 "saham_us": ("AAPL MSFT NVDA AMZN GOOGL GOOG META TSLA AVGO BRK-B LLY JPM V MA UNH XOM JNJ WMT PG HD COST ORCL MRK ABBV "
    "CVX KO PEP BAC CRM AMD NFLX ADBE TMO MCD CSCO ACN ABT LIN DHR QCOM INTC INTU TXN AMGN IBM GE CAT BA DIS NKE PFE "
    "VZ T CMCSA GS MS WFC C AXP BLK PYPL UBER ABNB SHOP PLTR COIN MSTR SMCI MU AMAT LRCX KLAC ASML TSM ARM PANW CRWD "
    "SNOW NOW SBUX F GM LMT RTX DE UPS FDX MMM HON").split(),
 "indeks_etf": ("^JKSE ^JKLQ45 ^GSPC ^NDX ^IXIC ^DJI ^RUT ^VIX ^N225 ^HSI ^FTSE ^GDAXI ^FCHI ^STOXX50E 000001.SS ^KS11 "
    "^BSESN ^AXJO ^STI ^KLSE QQQ SPY DIA IWM VOO VTI TLT GLD SLV USO EEM EIDO XLF XLK XLE SMH SOXX ARKK "
    "DX-Y.NYB GC=F SI=F CL=F BZ=F NG=F HG=F PL=F NQ=F MNQ=F ES=F YM=F").split(),
 "kripto": ("BTC-USD ETH-USD BNB-USD SOL-USD XRP-USD ADA-USD DOGE-USD TRX-USD AVAX-USD LINK-USD DOT-USD LTC-USD "
    "BCH-USD XLM-USD ATOM-USD ETC-USD XMR-USD NEAR-USD FIL-USD HBAR-USD").split(),
 "forex": [p + "=X" for p in ("EURUSD GBPUSD USDJPY USDCHF USDCAD AUDUSD NZDUSD EURGBP EURJPY EURCHF EURAUD EURCAD EURNZD "
    "GBPJPY GBPCHF GBPAUD GBPCAD GBPNZD AUDJPY AUDCAD AUDCHF AUDNZD CADJPY CADCHF CHFJPY NZDJPY NZDCAD NZDCHF "
    "USDIDR USDSGD USDCNY USDHKD").split()],
}
ROOT = os.path.dirname(os.path.abspath(__file__))

def fetch(sym):
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}"
           f"?period1=-2000000000&period2={int(time.time())}&interval=1d")
    out = subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", url], capture_output=True, text=True).stdout
    r = json.loads(out)["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose")
    off = r["meta"].get("gmtoffset", 0)
    rows = []
    for i, t in enumerate(r.get("timestamp", [])):
        if q["close"][i] is None: continue
        day = (dt.datetime(1970, 1, 1) + dt.timedelta(seconds=t + off)).date()
        rows.append([day, q["open"][i], q["high"][i], q["low"][i], q["close"][i], adj[i] if adj else q["close"][i], q["volume"][i]])
    return rows

failed, summary = [], []
for kind, syms in UNIVERSE.items():
    os.makedirs(f"{ROOT}/d1/{kind}", exist_ok=True)
    for s in syms:
        for attempt in range(3):
            try:
                rows = fetch(s); break
            except Exception:
                rows = []; time.sleep(3)
        if not rows:
            failed.append(s); continue
        with open(f"{ROOT}/d1/{kind}/{s}.csv", "w", newline="") as f:
            w = csv.writer(f); w.writerow("t o h l c adj v".split()); w.writerows(rows)
        summary.append([kind, s, len(rows), rows[0][0], rows[-1][0]])
        time.sleep(0.5)
with open(f"{ROOT}/d1/INDEX.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("kelas simbol baris dari sampai".split()); w.writerows(summary)
print("berhasil", len(summary), "gagal", failed)
