# xauusd-data

Data historis XAUUSD H1 (sumber: Dukascopy, BID) untuk backtest.

## Status (30 Des 2026)
LENGKAP: 287 file bulanan 2003-01 s/d 2026-11 (data riil mulai ±Mei 2003). Desember 2026 belum ada (bulan berjalan).
- `XAUUSD_H1.csv`: semua jam termasuk bar akhir pekan datar (v=0)
- `XAUUSD_H1_clean.csv`: hanya bar dengan volume > 0 (142.952 bar) — pakai ini untuk backtest

## Isi (diisi bertahap)
- `raw/`   : file bulanan `XAUUSD_<tahun>_<bulan 00-11>_hour_1.bin`
- `dk.py`, `par.py` : skrip unduh

## Cara pakai di sesi baru
Pilih repo ini saat memulai sesi, lalu lanjutkan unduhan hanya untuk bulan yang belum ada di `raw/`.

`XAUUSD_H1.csv` = gabungan semua bulan yang sudah ada (kolom t UTC,o,h,l,c,v). Format `.bin`: LZMA-terdekompresi, record 24 byte `>IIIIIf` (detik dari awal bulan, open, close, low, high, volume), harga/1000.

## Data harian (D1) multi-aset
- `d1/<kelas>/<simbol>.csv` : saham_id, saham_us, indeks_etf, kripto, forex (sumber: Yahoo Finance). Daftar dan rentang: `d1/INDEX.csv`.
- Perbarui: `python3 d1.py`
- Daftar saham adalah pilihan saham utama, bukan seluruh bursa. Candle hari terakhir bisa belum tutup.
- Belum diperiksa kualitasnya; cek lonjakan harga aneh (terutama forex) sebelum backtest.

## Pakai di sesi mana pun
    git clone https://github.com/Breakerzz/xauusd-data

## Intraday kripto (Binance spot, UTC, pasangan USDT)
- `kripto/<PAIR>/1m/` BTC dan ETH; `kripto/<PAIR>/5m/` 18 koin lain. Data mulai 2017 atau saat koin terdaftar.
- XMRUSDT berhenti di Februari 2024.
- Pakai: `from crypto import load; df = load("BTCUSDT", "4h")`
- Perbarui: `python3 crypto.py`

## XAUUSD M1
- **`dukascopy/m1/` : M1 LENGKAP 5 Mei 2003 s/d 30 Des 2026** (Dukascopy bid, UTC, 1 file .csv.gz per tahun, ±10,4 juta bar,
  tanpa celah > 4 hari). Pakai: `from dkm1 import load; df = load()` atau `load("1h")`, `load(years=[2025, 2026])`.
  Diunduh dengan `npx dukascopy-node -i xauusd -from 2003-01-01 -to 2026-12-31 -t m1 -f csv` per tahun.
- `dukascopy/download/` : D1 Dukascopy 2002-2026 (`npx dukascopy-node ... -t d1`).
- `histdata/` : M1 dari HistData.com, 16 Mar 2009 sampai 13 Nov 2026 (sumber kedua, untuk uji silang).
  `from hd import load; df = load("1h")` (UTC). Volume HistData selalu 0.
- `m1/` : potongan M1 Dukascopy per hari (.bi5) dari pengunduh lama; sudah tergantikan `dukascopy/m1/`.

## NAS100 M1 (Dukascopy USATECHIDXUSD)
- `dukascopy/nas100_m1/NAS100_M1_YYYY.csv.gz`, bid, UTC, kolom timestamp(ms),open,high,low,close.
- Rentang 2011-09-19 s/d 2026-12-30; data kosong 2011-09-24 s/d 2012-01-19, jadi pakai mulai 2012-01-19.
- Bar saat pasar tutup diisi flat (O=H=L=C) oleh Dukascopy.
- Loader: `from nas100 import load; df = load("1h")`.
