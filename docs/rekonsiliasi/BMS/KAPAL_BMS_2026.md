# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal BMS 2026 (`PT. BINA MARITIM SEJATI`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW BMS 2026/BMS - Kapal BMS.xlsx`, ditarik `2026-12-08 16:46`)
- **Target Evaluasi:** Web Report SIT4 (`bms-web`, commit `9db4784`, Custom Builder Template `id=6` — `Triwulan - Kapal BMS 2026`)
- **Kebijakan Perubahan:** Sistem Odoo BMS **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

Hasil pemeriksaan **Kapal BMS (`Triwulan - Kapal BMS 2026`, `id=6`)** pada kapal aktif pertama **`SPOB BINA MARITIM 3401`**:

1. **Daftar & Urutan Kapal:** **21/21 kapal 100% sama persis** dan **urutan kolom 100% identik** dengan Odoo BMS.
2. **136 baris inti** (`PENDAPATAN JASA`, `Rupiah per Trip`, seluruh `BIAYA VARIABEL`, seluruh `BIAYA TETAP`, `TOTAL BIAYA LANGSUNG`, `TOTAL BIAYA TIDAK LANGSUNG`, `TOTAL BIAYA OPERASIONAL`, `RUGI (LABA) USAHA`, `EBITDA`, seluruh `BIAYA KEUANGAN`, dan `Beban Pajak Final 1,2%`) **100% sama persis** antara Web SIT4 dan Odoo BMS (perbedaan `< Rp 1` hanya pembulatan integer di tampilan YTD Odoo).
3. **Status Revisi Web SIT4:** **Tidak diperlukan perubahan kode maupun template** — Web SIT4 sudah 100% akurat.

---

## 2. Pertanggungjawaban Selisih pada `PENDAPATAN DAN BIAYA LAIN-LAIN` & `Beban Pajak Lain-lain`

Pada file pembanding `BMS - Kapal BMS.xlsx`, seluruh baris `PENDAPATAN DAN BIAYA LAIN-LAIN` dan `Beban Pajak Lain-lain` di 21 kapal tampil `0,00`, sedangkan di Web SIT4 terisi proporsional (contoh pada `SPOB BINA MARITIM 3401`: Pendapatan & Biaya Lain-lain YTD `+Rp 215.079.253,84`, Pajak Lain-lain YTD `Rp 2.788.630,12`).

**Bukti Langsung dari Rumus Excel Odoo BMS (`BMS - Kapal BMS.xlsx`):**
- Rumus asli di Odoo BMS pada akun `8000011100`, `8000012100`, `8000029100`, `9000019000`, dll. adalah:
  ```excel
  =IFERROR(-INDEX(Data3!$D$1:$D$500, MATCH($A202&"*", Data3!$A$1:$A$500, 0)) * J$17 / $DF$17, 0)
  ```
- Rasio pengali `J$17 / $DF$17` = `6.126.750.000 / 111.069.944.775` = **`5,52%`**, sama persis dengan `Proportional TPJ` pada Web SIT4.
- **Penyebab nilai `0` di file Excel Odoo:** Sheet **`Data3`** sel **`A1`** pada file export Odoo Dashboard mengalami error **`#SPILL!`**, sehingga fungsi `IFERROR(..., 0)` otomatis mengembalikan `0`.
- **Kesimpulan:** Perhitungan proporsional pada Web SIT4 sudah **100% benar** sesuai desain rumus asli Odoo BMS (dan konsisten dengan FPS) tanpa terdampak error `#SPILL!`.
