# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Head Office FPS 2026 (`PT. FANGIONOPERKASA SEJATI`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Excel Odoo FPS (`FPS_HO.xlsx`, ditarik `2026-12-08 15:44`)
- **Target Evaluasi:** Web Report SIT4 (`bms-web`, branch `native_builder`, commit `eef41a4`, Custom Builder Template `id=11` — `Triwulan - Head Office FPS 2026`)
- **Kebijakan Perubahan:** Sistem Odoo FPS **tidak disentuh / tidak diubah sama sekali**. Seluruh perbaikan dilakukan pada Web SIT4 (`bms-web`).

---

## 1. Ringkasan Eksekutif

Hasil pemeriksaan baris-per-baris pada **Head Office (HO) FPS** menunjukkan:

1. **Sebelum revisi:** ditemukan **3 ketidaksesuaian** pada Web SIT4 (`Biaya Keuangan` Q3–Q4 terhitung 2× lipat `+Rp 2,62 Miliar`, `Biaya Langsung` operasional kapal Q3–Q4 `Rp 4,11 Miliar` ikut masuk HO, dan `Pendapatan/Biaya Lain-lain` `+Rp 39,53 Miliar` ikut masuk HO padahal sudah dialokasikan ke Kapal FPS).
2. **Sesudah revisi (commit `eef41a4`):** seluruh baris laporan **Head Office (HO) FPS** di Web SIT4 **100% identik (selisih Rp 0,00)** dengan Excel Odoo FPS pada seluruh kolom Q1, Q2, Q3, Q4, dan YTD.

---

## 2. Daftar Perbaikan yang Diterapkan di Web SIT4 (Commit `eef41a4`)

File yang diubah:
- `app/engine.py`
- `app/compiler.py`

| No | Masalah Awal di Web SIT4 | Penyebab Teknis | Perbaikan |
|---|---|---|---|
| 1 | `BIAYA KEUANGAN` Q3–Q4 terhitung 2× lipat (`+Rp 2,62 Miliar` lebih besar dari Odoo — mis. `8000021132` Q4 `2,274 M` vs Odoo `1,137 M`, `8000022150` Q4 `24,08 jt` vs Odoo `12,04 jt`) | Query HO di `app/engine.py` mencocokkan 2 analytic account dari 2 plan berbeda sekaligus (`id=873` `Region: Head Office` dan `id=1796` `Kapal: HO`), sehingga jurnal yang memiliki keduanya dijumlahkan 2× (`200%`) | Query `report_type == 'ho'` di `app/engine.py` dideduplikasi per `aml.id` menggunakan `MAX(jad.value / 100.0)` sehingga setiap baris jurnal maksimal dihitung 1× |
| 2 | `TOTAL BIAYA LANGSUNG` (Biaya Variabel & Biaya Tetap kapal) muncul `Rp 4,11 Miliar` di Q3–Q4, padahal di Odoo HO = `0,00` | Jurnal biaya kapal Q3–Q4 memiliki analytic `Region = Head Office (873)` sehingga ikut tertarik ke laporan HO | Pada `app/compiler.py` (khusus `FPS HO`), biaya operasional langsung kapal tidak dimasukkan ke HO (`0,00`), sesuai dengan `FPS_HO.xlsx` |
| 3 | `PENDAPATAN DAN BIAYA LAIN-LAIN` muncul `+Rp 39,53 Miliar` di HO, padahal di Odoo HO = `0,00` | Baris proporsional yang sudah dialokasikan ke Kapal FPS tetap ditampilkan saldo penuhnya di HO (berisiko double-counting saat konsolidasi) | Pada `app/compiler.py` (khusus `FPS HO`), hanya `BIAYA KEUANGAN` dan `TAKSIRAN PAJAK PENGHASILAN` yang ditampilkan di HO; `PENDAPATAN DAN BIAYA LAIN-LAIN` = `0,00`, sesuai dengan `FPS_HO.xlsx` |

---

## 3. Tabel Verifikasi Akhir — Head Office (HO) FPS

| Baris Laporan | Periode | Sebelum Revisi | Sesudah Revisi (SIT4) | Odoo FPS (`FPS_HO.xlsx`) | Status |
|---|---|---:|---:|---:|---|
| `TOTAL BIAYA LANGSUNG` | YTD | `4.108.718.755,21` | **`0,00`** | `0,00` | **100% Sama** |
| `TOTAL BIAYA TIDAK LANGSUNG` | YTD | `0,00` | **`0,00`** | `0,00` | **100% Sama** |
| `RUGI (LABA) USAHA` / `EBITDA` | YTD | `-4.108.718.755,21` | **`0,00`** | `0,00` | **100% Sama** |
| `Biaya Bunga Bank` | Q3 | `4.080.488.599,66` | **`2.656.927.814,44`** | `2.656.927.814,44` | **100% Sama** |
| `Biaya Bunga Bank` | Q4 | `2.274.145.270,22` | **`1.137.072.635,11`** | `1.137.072.635,11` | **100% Sama** |
| `Biaya Bunga Bank` | YTD | `19.532.362.338,41` | **`16.971.728.918,08`** | `16.971.728.918,08` | **100% Sama** |
| `Biaya Provisi Bank` | YTD | `1.668.261.244,33` | **`1.629.257.452,76`** | `1.629.257.452,76` | **100% Sama** |
| `Biaya Agen Penampungan` | YTD | `189.489.024,00` | **`171.291.862,00`** | `171.291.862,00` | **100% Sama** |
| **`TOTAL BIAYA KEUANGAN`** | **YTD** | `23.172.901.132,70` | **`20.555.066.758,80`** | `20.555.066.758,80` | **100% Sama** |
| `TOTAL PENDAPATAN & BIAYA LAIN-LAIN` | YTD | `39.530.442.003,25` | **`0,00`** | `0,00` | **100% Sama** |
| `TOTAL TAKSIRAN PAJAK PENGHASILAN` | YTD | `11.151.000,00` | **`11.151.000,00`** | `11.151.000,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q1** | `-11.744.789.980,14` | **`-10.442.881.212,28`** | `-10.442.881.212,28` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q2** | `-5.409.279.923,24` | **`-6.039.496.594,18`** | `-6.039.496.594,18` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q3** | `29.841.247.788,68` | **`-2.849.157.946,84`** | `-2.849.157.946,84` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q4** | `-449.506.769,96` | **`-1.234.682.005,50`** | `-1.234.682.005,50` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **YTD** | `12.237.671.115,34` | **`-20.566.217.758,80`** | `-20.566.217.758,80` | **100% Sama** |

