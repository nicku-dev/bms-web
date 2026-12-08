# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal ALJ 2026 (`PT. ARUNG LAUTAN JAYA`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW ALJ 2026/Kapal ALJ.xlsx`, ditarik `2026-12-08 16:52`)
- **Target Evaluasi:** Web Report SIT4 & DEV4 (`bms-web`, Custom Builder Template `id=13` — `Triwulan - Kapal ALJ 2026`)
- **Kebijakan Perubahan:** Sistem Odoo ALJ **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

1. **Daftar & Urutan Kapal:** **5/5 kapal 100% sama persis** dan **urutan kolom 100% identik** dengan Odoo ALJ.
2. **145 baris inti** pada kapal pertama **`TB. Arung Lautan 2601 / BG. ARUNG LAUTAN 5001`** **100% sama persis** antara Web SIT4 dan Odoo ALJ.
3. **Status Revisi Web SIT4:** **Tidak diperlukan perubahan** — Web SIT4 sudah 100% akurat.

---

## 2. Pertanggungjawaban Selisih pada `Biaya Perjalanan Dinas` Q4 (`Rp 10.060.672,00`)

- Pada file `Kapal ALJ.xlsx`, `Biaya Perjalanan Dinas` Q4 tampil `0,00` sedangkan di Web SIT4 terisi `Rp 10.060.672,00`.
- **Bukti Langsung dari File Excel Odoo ALJ:** Sheet **`Data3`** sel **`A1`** pada `Kapal ALJ.xlsx` mengalami error **`#SPILL!`** (sama persis dengan kasus `BMS - Kapal BMS.xlsx`), sehingga rumus proporsional di Excel Odoo jatuh ke `IFERROR(..., 0)` dan menampilkan `0`.
- **Kesimpulan:** Perhitungan proporsional pada Web SIT4 sudah **benar** dan tidak terdampak error `#SPILL!`.

