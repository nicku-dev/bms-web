# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Head Office ALJ 2026 (`PT. ARUNG LAUTAN JAYA`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW ALJ 2026/Head Office.xlsx`, ditarik `2026-12-08 16:52`)
- **Target Evaluasi:** Web Report SIT4 & DEV4 (`bms-web`, Custom Builder Template `id=15` — `Triwulan - HO`)
- **Kebijakan Perubahan:** Sistem Odoo ALJ **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

1. **141 baris inti** (seluruh `BIAYA LANGSUNG`, `BIAYA TIDAK LANGSUNG`, `BIAYA KEUANGAN`, dan `TAKSIRAN PAJAK PENGHASILAN`) sejak awal **100% sama persis (selisih Rp 0,00)** antara Web SIT4 dan Odoo ALJ HO.
2. **Perbaikan di Web SIT4 (`app/compiler.py`):** Baris `PENDAPATAN DAN BIAYA LAIN-LAIN` (`+Rp 126.771.023,15`) dijadikan `0,00` di Head Office ALJ agar sama persis dengan `Head Office.xlsx` dan mencegah double-counting konsolidasi.
3. **Hasil Verifikasi Akhir:** `LABA (RUGI) BERSIH` Head Office ALJ **100% identik (selisih Rp 0,00)** di seluruh Q1, Q2, Q3, Q4, dan YTD (`-Rp 5.477.925.108,16`).

