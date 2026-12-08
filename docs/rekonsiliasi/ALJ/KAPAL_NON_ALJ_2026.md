# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal Non ALJ 2026 (`PT. ARUNG LAUTAN JAYA`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW ALJ 2026/Kapal Vendor.xlsx`, ditarik `2026-12-08 16:52`)
- **Target Evaluasi:** Web Report SIT4 & DEV4 (`bms-web`, Custom Builder Template `id=14` — `Triwulan - Kapal Non ALJ 2026`, backup asli di `/tmp/template_14_backup.json`)
- **Kebijakan Perubahan:** Sistem Odoo ALJ **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

1. **Daftar & Urutan Kapal:** **3/3 kapal 100% sama & urutan identik** dengan Odoo ALJ.
2. **Sebelum revisi:** ditemukan 2 bug yang sama dengan Kapal Non BMS pada template `id=14` (`Biaya Sewa Kapal Luar` belum ada di template & belum masuk rumus `R17`, serta `Pendapatan/Biaya Lain-lain` & `Pajak Lain-lain` masih aktif proporsional).
3. **Sesudah revisi (SIT4 & DEV4):** `Total Biaya Variabel` (`Rp 8.461.213.667,86` YTD) dan seluruh pos proporsional (`0,00`) pada kapal pertama **`TB. AS JAYA 20 / BG. AS GLORY 15`** **100% sama persis** dengan Odoo ALJ.

---

## 2. Daftar Perbaikan Template `id=14` (SIT4 & DEV4)

| No | Masalah Awal di Web SIT4 | Penyebab | Perbaikan |
|---|---|---|---|
| 1 | `Total Biaya Variabel` kurang **`Rp 5.453.225.807`** pada `TB. AS JAYA 20 / BG. AS GLORY 15` (`Q3 -3,15 M`, `Q4 -2,30 M`) | Baris `R81` (`Biaya Sewa Kapal Luar`, tag `TW_Biaya Sewa Kapal Luar`) belum ada di template `id=14` dan tidak masuk rumus `R17` | Menambahkan baris `R81` (`Biaya Sewa Kapal Luar`, `auto_expand_coa: true`) sebelum `R17` dan memperbarui rumus `R17` menjadi `R2+R11+R12+R13+R14+R15+R81` |
| 2 | `PENDAPATAN DAN BIAYA LAIN-LAIN` & `Beban Pajak Lain-lain` masih aktif proporsional | Baris `R63–R65`, `R68–R70`, dan `R75` masih `is_proportional = True` | Mematikan `is_proportional = False` dan `multiplier_row = ""` pada `R63–R65`, `R68–R70`, dan `R75` |

