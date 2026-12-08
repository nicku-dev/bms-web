# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal NON FPS 2026 (`PT. FANGIONOPERKASA SEJATI`)**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Excel Odoo FPS (`FPS_kapal_NON_FPS.xlsx`, ditarik `2026-12-08 14:16`)
- **Target Evaluasi:** Web Report SIT4 (`bms-web`, Custom Builder Template `id=9` — `Triwulan - Kapal NON FPS 2026`)
- **Kebijakan Perubahan:** Sistem Odoo FPS **tidak disentuh / tidak diubah sama sekali**. Seluruh perbaikan dilakukan pada konfigurasi template Web SIT4 (`app_config.db`, backup template asli tersimpan di `/tmp/template_9_backup.json` pada server SIT4).

---

## 1. Ringkasan Eksekutif

Pemeriksaan pada kapal aktif pertama **`TB. Subur Jaya 02`** dan kapal tambahan **`TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506`** menunjukkan:

1. **Sebelum revisi:** ditemukan **3 ketidaksesuaian** pada template `Triwulan - Kapal NON FPS 2026` (`id=9`) di Web SIT4 (`Total Biaya Variabel` tidak menjumlahkan `Biaya Sewa Kapal Luar`, `Pendapatan/Biaya Lain-lain` & `Pajak Lain-lain` masih terisi alokasi proporsional, serta 1 kapal aktif Q4 belum masuk daftar kapal).
2. **Sesudah revisi:** hasil kompilasi Web SIT4 pada `TB. Subur Jaya 02` dan `TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506` **100% identik (selisih Rp 0,00)** dengan Excel Odoo FPS pada seluruh kolom Q1, Q2, Q3, Q4, dan YTD.

---

## 2. Daftar Perbaikan pada Template Web SIT4 (`id=9`)

| No | Masalah Awal di Web SIT4 | Penyebab | Perbaikan yang Diterapkan |
|---|---|---|---|
| 1 | `Total Biaya Variabel` (`R17`) kurang sebesar nilai `Biaya Sewa Kapal Luar` (`R81`) (contoh: `-Rp 105.000.000` pada `TB. Subur Jaya 02`) | Rumus `R17` hanya tertulis `R2+R11+R12+R13+R14+R15` (lupa menjumlahkan `R81`) | Rumus `R17` diperbarui menjadi `R2+R11+R12+R13+R14+R15+R81` *(template Kapal FPS `id=8` sudah diverifikasi memiliki `+R81`)* |
| 2 | `PENDAPATAN DAN BIAYA LAIN-LAIN` (`+Rp 100,47 jt`) dan `Beban Pajak Lain-lain` (`Rp 19,5 rb`) terisi alokasi proporsional di Kapal NON FPS | Baris `R63`, `R64`, `R65`, `R68`, `R69`, `R70`, dan `R75` masih memiliki `is_proportional = True` dengan `multiplier_row = "R36"`, padahal di Odoo FPS seluruh 87 kapal Non-FPS bernilai `0` | `is_proportional` diubah menjadi `False` dan `multiplier_row = ""` pada baris `R63–R65`, `R68–R70`, dan `R75` di template `id=9` |
| 3 | Kapal `TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506` belum masuk ke laporan Web SIT4 (Q4 Pendapatan `Rp 4,995 Miliar`, Laba Bersih `Rp 1,309 Miliar`) | Kapal baru belum terdaftar pada daftar `vessels` template `id=9` | Menambahkan `{id: 205, name: "TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506"}` ke `vessels` template `id=9` (total 86 kapal) |
| 4 | Urutan 86 kapal terurut abjad A–Z (berbeda 85/85 posisi dari Odoo) | Daftar `vessels` di template `id=9` tersimpan urut abjad | Seluruh 86 kapal pada `vessels` template `id=9` diurutkan ulang **1:1 mengikuti urutan Odoo FPS** (`#1 TB. Ita Lestari V` s/d `#86 TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506`) |

---

## 3. Tabel Verifikasi Akhir (Sesudah Revisi vs Odoo FPS)

### A. `TB. Subur Jaya 02`

| Baris Laporan | Periode | Sebelum Revisi | Sesudah Revisi (SIT4) | Odoo FPS | Status |
|---|---|---:|---:|---:|---|
| `PENDAPATAN JASA` | Q3 / YTD | `495.000.000,00` | **`495.000.000,00`** | `495.000.000,00` | **100% Sama** |
| `Biaya Sewa Kapal Luar` | Q1 / Q2 / YTD | `35 jt / 70 jt / 105 jt` | **`35 jt / 70 jt / 105 jt`** | `35 jt / 70 jt / 105 jt` | **100% Sama** |
| `Total Biaya Variabel` | Q1 | `0,00` | **`35.000.000,00`** | `35.000.000,00` | **100% Sama** |
| `Total Biaya Variabel` | Q2 | `0,00` | **`70.000.000,00`** | `70.000.000,00` | **100% Sama** |
| `Total Biaya Variabel` | YTD | `2.300.000,00` | **`107.300.000,00`** | `107.300.000,00` | **100% Sama** |
| `TOTAL BIAYA LANGSUNG` | YTD | `174.653.002,30` | **`279.653.002,30`** | `279.653.002,30` | **100% Sama** |
| `TOTAL PENDAPATAN & BIAYA LAIN-LAIN` | Q3 / YTD | `100.474.479,25` | **`0,00`** | `0,00` | **100% Sama** |
| `TOTAL TAKSIRAN PAJAK PENGHASILAN` | Q3 / YTD | `5.959.502,70` | **`5.940.000,00`** | `5.940.000,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q1** | `0,00` | **`-35.000.000,00`** | `-35.000.000,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q2** | `0,00` | **`-70.000.000,00`** | `-70.000.000,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q3** | `414.861.974,25` | **`314.406.997,70`** | `314.406.997,70` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **YTD** | `414.861.974,25` | **`209.406.997,70`** | `209.406.997,70` | **100% Sama** |

### B. `TB. HUA NAVIGATOR 6 / BG. PALM HERO 2506`

| Baris Laporan | Periode | Sesudah Revisi (SIT4) | Odoo FPS | Status |
|---|---|---:|---:|---|
| `PENDAPATAN JASA` | Q4 / YTD | **`4.995.000.000,00`** | `4.995.000.000,00` | **100% Sama** |
| `Total Biaya Variabel` | Q4 / YTD | **`3.626.000.000,00`** | `3.626.000.000,00` | **100% Sama** |
| `TOTAL TAKSIRAN PAJAK PENGHASILAN` | Q4 / YTD | **`59.940.000,00`** | `59.940.000,00` | **100% Sama** |
| **`LABA (RUGI) BERSIH`** | **Q4 / YTD** | **`1.309.060.000,00`** | `1.309.060.000,00` | **100% Sama** |

---

## 4. Catatan Kebijakan Desain yang Dipertahankan
- Sel yang bernilai `#DIV/0` di Odoo saat `PENDAPATAN JASA = 0` atau `Trip = 0` ditampilkan sebagai `0` (`-`) di Web SIT4 agar rapi dan aman untuk rumus Excel tambahan.
- Struktur rincian COA (`auto_expand_coa`) tetap dipertahankan sesuai kebijakan pelaporan Web SIT4.

