# xauusd-data

Data historis XAUUSD H1 (sumber: Dukascopy, BID) untuk backtest.

## Status (30 Des 2026)
Belum lengkap: 45 dari ±288 file bulanan (2003-01 s/d ±2006 + 2015-03/04). Unduhan berjalan; push diulang berkala.

## Isi (diisi bertahap)
- `raw/`   : file bulanan `XAUUSD_<tahun>_<bulan 00-11>_hour_1.bin`
- `dk.py`, `par.py` : skrip unduh

## Cara pakai di sesi baru
Pilih repo ini saat memulai sesi, lalu lanjutkan unduhan hanya untuk bulan yang belum ada di `raw/`.

`XAUUSD_H1.csv` = gabungan semua bulan yang sudah ada (kolom t UTC,o,h,l,c,v). Format `.bin`: LZMA-terdekompresi, record 24 byte `>IIIIIf` (detik dari awal bulan, open, close, low, high, volume), harga/1000.
