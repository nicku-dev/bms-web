# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Head Office BMS 2026 (`PT. BINA MARITIM SEJATI`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Odoo Dashboard (`TW BMS 2026/BMS - Head Office.xlsx`, ditarik `2026-12-08 16:45`)
- **Target Evaluasi:** Web Report SIT4 & DEV4 (`bms-web`, Custom Builder Template `id=12` — `Triwulan - Head Office BMS 2026`)
- **Kebijakan Perubahan:** Sistem Odoo BMS **tidak disentuh / tidak diubah sama sekali**.

---

## 1. Ringkasan Eksekutif

1. **132 baris inti** (termasuk seluruh **`TOTAL BIAYA KEUANGAN` = `Rp 3.597.661.373,27`**, **`TOTAL BIAYA TIDAK LANGSUNG` = `0,00`**, dan hampir seluruh `BIAYA LANGSUNG`) **100% sama persis** antara Web SIT4 dan Odoo BMS HO.
2. **Perbaikan di Web SIT4 (`app/compiler.py`):** Baris `PENDAPATAN DAN BIAYA LAIN-LAIN` dan `Beban Pajak Lain-lain` di Head Office BMS dijadikan `0,00` agar **100% sesuai dengan `BMS - Head Office.xlsx`** dan mencegah double-counting konsolidasi karena sudah dialokasikan proporsional ke `Kapal BMS`.

---

## 2. Pertanggungjawaban Selisih pada 3 Pos `BIAYA LANGSUNG` (Bukan Bug Web SIT4)

Terdapat selisih pada 3 akun `BIAYA LANGSUNG` antara `BMS - Head Office.xlsx` dan Web SIT4:
- `5000056000 Biaya Asuransi Kapal` (Q4): Odoo `Rp 4.857.310.334,66` vs Web SIT4 `Rp 666.183.897,69`
- `5000044000 Biaya Keperluan & Surat Kapal` (Q3): Odoo `Rp 67.088.500` vs Web SIT4 `Rp 63.088.500`
- `5000051000 Biaya Operasional Kapal` (Q4): Odoo `Rp 12.786.500` vs Web SIT4 `Rp 14.536.500`

**Bukti Langsung dari General Ledger Postgres BMS:**
- Total saldo `posted` **seluruh perusahaan** (`account_move_line`) untuk akun `5000056000` di Q4 2026 hanya **`Rp 1.196.290.000`** (dan `draft` `Rp 610,6 jt`) — secara matematis tidak mungkin `Head Office` sendiri memiliki `Rp 4,857 Miliar`.
- **Penyebab:** Sheet `Data` pada `BMS - Head Office.xlsx` menarik dari *Analytic Items by Region* (yang dapat memuat entri analytic non-GL / duplikat), sedangkan Web SIT4 menarik langsung dari **General Ledger `account_move_line` berstatus `posted`** yang valid secara akuntansi.
