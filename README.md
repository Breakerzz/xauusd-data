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
- `histdata/` : M1 dari HistData.com, 16 Mar 2009 sampai 13 Nov 2026.
- `m1/` : M1 harian dari Dukascopy untuk Mei 2003 - Mar 2009 dan sejak 13 Nov 2026 (sedang diisi, `python3 m1.py`).
- Pakai HistData: `from hd import load; df = load("1h")` (UTC). Dukascopy: `m1.parse(tanggal)`.
- Dua sumber punya sedikit beda harga; volume HistData selalu 0.
