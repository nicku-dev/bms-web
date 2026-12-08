# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal Non BMS 2026 (`PT. BINA MARITIM SEJATI`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW BMS 2026/BMS - Kapal Vendor.xlsx`, sheet `TW-Kapal Vendor`, ditarik `2026-12-08 16:47`)
- **Target Evaluasi:** Web Report SIT4 & DEV4 (`bms-web`, Custom Builder Template `id=7` — `Triwulan - Kapal Non BMS 2026`, backup asli di `/tmp/template_7_backup.json`)
- **Kebijakan Perubahan:** Sistem Odoo BMS **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

1. **Daftar & Urutan Kapal:** **10/10 kapal Odoo 100% sama & urutan identik** (ditambah `TB. Subur Jaya 02` di akhir sesuai tab `TW - Kapal Vendor with Subur Ja`).
2. **Sebelum revisi:** ditemukan 2 bug pada template `id=7` (`Biaya Sewa Kapal Luar` belum ada di template & belum masuk `R17`, serta `Pendapatan/Biaya Lain-lain` & `Pajak Lain-lain` masih aktif proporsional).
3. **Sesudah revisi (SIT4 & DEV4):** seluruh angka pada kapal pertama **`TB. FPS 19 / TK. FPS 19A`** **100% identik (selisih Rp 0,00)** dengan Odoo BMS di seluruh Q1–Q4 & YTD.

---

## 2. Daftar Perbaikan Template `id=7` (SIT4 & DEV4)

| No | Masalah Awal di Web SIT4 | Penyebab | Perbaikan |
|---|---|---|---|
| 1 | `Total Biaya Variabel` kurang **`Rp 4.651.054.650`** pada `TB. FPS 19 / TK. FPS 19A` | Baris `R81` (`Biaya Sewa Kapal Luar`, tag `TW_Biaya Sewa Kapal Luar`) belum ada di template `id=7` dan tidak masuk rumus `R17` | Menambahkan baris `R81` (`Biaya Sewa Kapal Luar`, `auto_expand_coa: true`) sebelum `R17` dan memperbarui rumus `R17` menjadi `R2+R11+R12+R13+R14+R15+R81` |
| 2 | `PENDAPATAN DAN BIAYA LAIN-LAIN` (`+Rp 537,89 jt`) & `Beban Pajak Lain-lain` (`Rp 15,49 jt`) terisi proporsional | Baris `R63–R65`, `R68–R70`, dan `R75` masih `is_proportional = True`, padahal di `BMS - Kapal Vendor.xlsx` memang diset `0` | Mematikan `is_proportional = False` dan `multiplier_row = ""` pada `R63–R65`, `R68–R70`, dan `R75` |

---

## 3. Tabel Verifikasi Akhir — `TB. FPS 19 / TK. FPS 19A`

| Baris Laporan | Periode | Sebelum Revisi | Sesudah Revisi (SIT4 & DEV4) | Odoo BMS (`BMS - Kapal Vendor.xlsx`) | Status |
|---|---|---:|---:|---:|---|
| `PENDAPATAN JASA` | YTD | `2.997.320.000,00` | **`2.997.320.000,00`** | `2.997.320.000,00` | **100% Sama** |
| `Biaya Sewa Kapal Luar` | YTD | *(tidak ada)* | **`4.651.054.650,00`** | `4.651.054.650,00` | **100% Sama** |
| `Total Biaya Variabel` | YTD | `0,00` | **`4.651.054.650,00`** | `4.651.054.650,00` | **100% Sama** |
| `% Total Biaya Variabel` | Q3 / YTD | `0,00%` | **`233,98%` / `155,17%`** | `233,98%` / `155,17%` | **100% Sama** |
| `TOTAL BIAYA LANGSUNG` | YTD | `1.158.503,00` | **`4.652.213.153,00`** | `4.652.213.153,00` | **100% Sama** |
| `TOTAL PENDAPATAN & BIAYA LAIN-LAIN` | YTD | `537.887.133,16` | **`0,00`** | `0,00` | **100% Sama** |
| `TOTAL TAKSIRAN PAJAK PENGHASILAN` | YTD | `51.458.111,75` | **`35.967.840,00`** | `35.967.840,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q3** | `1.713.641.589,24` | **`-1.686.202.550,00`** | `-1.686.202.550,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q4** | `1.768.948.929,16` | **`-4.658.443,00`** | `-4.658.443,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **YTD** | `3.482.590.518,41` | **`-1.690.860.993,00`** | `-1.690.860.993,00` | **100% Sama** |
