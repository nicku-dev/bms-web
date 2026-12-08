# Berita Acara & Dokumentasi Rekonsiliasi Laporan
**Triwulan - Kapal FPS 2026 (`PT. FANGIONOPERKASA SEJATI`)**  
**Tahap 1: Evaluasi Kolom 1 — `TB. FPS 01 / TK. FPS 01A`**

- **Tanggal Pemeriksaan:** 8 Desember 2026
- **Sumber Pembanding (Baseline):** Export Excel Odoo FPS (`FPS_kapal_FPS.xlsx`, ditarik `2026-12-08 14:07:22`)
- **Target Evaluasi:** Web Report SIT4 (`bms-web`, branch `native_builder`, commit `3f4d4db`)
- **Kebijakan Perubahan:** Sistem Odoo FPS **tidak disentuh / tidak diubah sama sekali**. Seluruh penyesuaian dilakukan pada Web SIT4 (`bms-web`).

---

## 1. Ringkasan Eksekutif

Hasil pemeriksaan baris-per-baris pada **Kapal 1 (`TB. FPS 01 / TK. FPS 01A`)** menunjukkan:

1. **91 baris inti** (`PENDAPATAN JASA`, seluruh `BIAYA VARIABEL`, seluruh `BIAYA TETAP` / `TOTAL BIAYA LANGSUNG`, seluruh `BIAYA KEUANGAN`, dan `Beban Pajak Final 1,2%`) **100% sama persis** sejak awal antara Odoo FPS dan Web SIT4.
2. **3 bug pada Web SIT4** yang menyebabkan selisih (`Biaya Jasa Konsultan`, `Rupiah per Trip` YTD, dan format `%` Q4 > 100% serta `Proportional TPJ` Q4 `0,24%`) telah diperbaiki pada commit `3f4d4db` dan diverifikasi **100% identik** dengan Odoo FPS.
3. **Selisih tipis yang tersisa pada Q2–Q4 (`0,08%` pada `% EBITDA` & `% Laba Bersih` Q4)** terbukti secara matematis berasal dari **2 typo referensi periode di template MIS Builder Odoo FPS sendiri** (`Biaya Kantor` Q2–Q4 dan `Biaya Admin Bank` Q4), **bukan** bug pada Web SIT4. Data yang ditampilkan Web SIT4 adalah angka asli General Ledger (GL) yang benar.
4. **3 perbedaan desain/kebijakan** (`YTD Proporsional = SUM(Q1..Q4)`, `Expand COA` pada Pendapatan/Biaya Lain-lain & Pajak, serta `0` / `-` menggantikan `#DIV/0` saat `Trip = 0`) secara sadar dipertahankan di Web SIT4 sesuai keputusan review.

---

## 2. Perbaikan yang Telah Diterapkan di Web SIT4 (Commit `3f4d4db`)

File yang diubah:
- `app/compiler.py`
- `app/excel_writer.py`

| No | Masalah Awal di Web SIT4 | Penyebab Teknis | Perbaikan | Hasil Verifikasi (Kapal 1) |
|---|---|---|---|---|
| 1 | `Biaya Jasa Konsultan (Profesional)` kosong (`0`) di Q1–Q3 dan hanya `6.960` di Q4 | Baris proporsional tidak mengambil saldo `'ALL'` (total perusahaan) karena `TB. FPS 01` memiliki 1 jurnal analytic langsung (`2,9 jt`) di Q4 | Baris dengan `is_proportional = True` (selain laporan HO) selalu mengambil saldo `'ALL'` sebelum dikali `Proportional TPJ` | Q1 `5.733.000`, Q2 `35.551.912,50`, Q3 `11.295.000`, Q4 `657.360` — **100% sama dengan Odoo FPS** (`LABA BERSIH` Q1 = `3.419.677.212,49` identik) |
| 2 | `Rupiah per Trip` YTD bernilai `1.879.904,49` (menjumlahkan Q1+Q2+Q3+Q4) | Formula non-persentase dipaksa `SUM(Q1..Q4)` di kolom YTD | Baris rasio/pembagian (`/` atau `RUPIAH PER TRIP`) dikecualikan dari override `SUM(Q1..Q4)` dan dievaluasi langsung dari rumus YTD | YTD = **`623.170,25`** (`Pendapatan YTD / (Kapasitas × Trip YTD)`) — **100% sama dengan Odoo FPS** |
| 3 | Persentase `%` di Q4 yang > 100% terbagi 100 dua kali (`176,76%` jadi `1,77%`, `-807,23%` jadi `-8,07%`) dan `Proportional TPJ` Q4 (`0,24%`) tertulis `0%` di Excel | Heuristik `abs(val) > 1.0` mengira rasio > 100% sudah dalam skala persen, dan threshold nol Excel `< 0,005` menolkan desimal `0,0024` | Hapus pembagian `/100` berbasis `abs(val) > 1.0` (hanya cek `* 100` eksplisit di rumus) dan ubah threshold nol khusus sel `%` menjadi `0,00005` | `% Biaya Variabel` Q4 `176,76%`, `% Biaya Tetap` Q4 `525,38%`, `% Biaya Langsung` Q4 `702,14%`, `Proportional TPJ` Q4 `0,24%` (`0,0024`) — **100% sama dengan Odoo FPS** |
| 4 | Urutan kapal #21–#25 di template `id=8` tidak sama dengan Odoo | Urutan `vessels` pada template `id=8` berbeda di 5 posisi terakhir | `vessels` template `id=8` diurutkan ulang 1:1 mengikuti Odoo (#1–#25), dengan 6 kapal ekstra ditempatkan di akhir (#26–#31) | Urutan #1–#25 **100% sama dengan Odoo FPS** |

---

## 3. Pertanggungjawaban Selisih yang Tersisa (Bukti Data GL vs Odoo FPS)

### A. Temuan 2 Typo Referensi Periode di Template MIS Builder Odoo FPS (Bukan Bug Web SIT4)

#### 1) `Biaya Kantor` (Selisih di Q2, Q3, dan Q4)

Data saldo asli General Ledger (`account_move_line` berstatus `posted`) untuk tag `TW_Biaya Kantor` tahun 2026 di database Postgres Odoo FPS:

| Kuartal | Saldo GL Asli `TW_Biaya Kantor` (IDR) | `Proportional TPJ` Kapal 1 | Hasil Web SIT4 (GL Asli × PTPJ) | Hasil Excel Odoo FPS | Selisih (Web − Odoo) |
|---|---:|---:|---:|---:|---:|
| **Q1** | `88.908.534,00` | `5,46%` | `4.854.405,96` | `4.854.405,96` | `0,00` |
| **Q2** | `60.840.289,00` | `5,55%` | `3.376.636,04` | `4.934.423,64` | `-1.557.787,60` |
| **Q3** | `50.542.111,14` | `7,53%` | `3.805.820,97` | `6.694.812,61` | `-2.888.991,64` |
| **Q4** | `34.094.088,00` | `0,24%` | `81.825,81` | `213.380,48` | `-131.554,67` |
| **Total GL Q1–Q4** | **`234.385.022,14`** | — | — | — | — |

**Bukti Matematis Kesalahan Rumus di Odoo FPS:**
- Jika angka Excel Odoo FPS di Q2, Q3, dan Q4 dibagi balik dengan `Proportional TPJ` masing-masing kuartal:
  - Q2: `4.934.423,6370 / 0,0555` = **`88.908.534,00`** *(masih menarik saldo Q1!)*
  - Q3: `6.694.812,6102 / 0,0753` = **`88.908.534,00`** *(masih menarik saldo Q1!)*
  - Q4: `213.380,4816 / 0,0024` = **`88.908.534,00`** *(masih menarik saldo Q1!)*
- **Bukti Mutlak dari Kolom YTD Excel Odoo FPS sendiri:**
  - Kolom YTD `Biaya Kantor` di Excel Odoo FPS bernilai **`11.859.882,1203`**.
  - `11.859.882,1203 / 0,0506 (PTPJ YTD)` = **`234.385.022,14`** — persis sama dengan penjumlahan saldo GL asli Q1–Q4 (`88.908.534 + 60.840.289 + 50.542.111,14 + 34.094.088`).
  - Ini membuktikan 100% bahwa saldo GL Q2–Q4 memang `60,84 jt`, `50,54 jt`, dan `34,09 jt`, sementara rumus Q2–Q4 pada template MIS Builder Odoo FPS salah copy-paste (masih mereferensikan `sumq1_26`).

#### 2) `Biaya Admin Bank` (Selisih di Q4 saja)

Data saldo asli GL untuk tag `TW_Biaya Admin Bank` tahun 2026:
- **Q3:** `Rp 4.076.499,00`
- **Q4:** `Rp 2.084.851,00`

Perbandingan Q4 (`Proportional TPJ` Q4 = `0,24%`):
- **Web SIT4 (Q4):** `2.084.851,00 × 0,24%` = **`Rp 5.003,64`** *(benar, memakai saldo GL Q4)*.
- **Excel Odoo FPS (Q4):** `4.076.499,00 × 0,24%` = **`Rp 9.783,60`** *(salah tarik saldo Q3, selisih `Rp 4.779,96`)*.

#### 3) Dampak ke `% EBITDA` dan `% LABA (RUGI) BERSIH` Q4 (`0,08%`)

Karena Pendapatan Jasa Kapal 1 di Q4 adalah `Rp 156.857.639,00`:
- Selisih `Biaya Kantor` Q4 = `Rp 131.554,67` → `131.554,67 / 156.857.639,00` = **`0,0839%`** (dibulatkan **`0,08%`**).
- Akibatnya:
  - `% EBITDA` Q4: Web SIT4 **`-364,89%`** vs Odoo **`-364,97%`** (selisih tepat `0,08%`).
  - `% LABA (RUGI) BERSIH` Q4: Web SIT4 **`-807,15%`** vs Odoo **`-807,23%`** (selisih tepat `0,08%`, termasuk selisih `Biaya Admin Bank` `Rp 4.779,96`).

**Kesimpulan:** Angka Web SIT4 pada `Biaya Kantor` Q2–Q4 dan `Biaya Admin Bank` Q4 adalah angka akuntansi GL yang **benar**, dan sengaja tidak diubah agar tidak meniru kesalahan referensi periode pada template Odoo FPS.

---

### B. Perbedaan Kebijakan/Desain yang Disepakati Dipertahankan di Web SIT4

| No | Aspek | Perilaku di Web SIT4 | Perilaku di Odoo FPS | Alasan Dipertahankan |
|---|---|---|---|---|
| 1 | **Kolom YTD Baris Proporsional** (Biaya Tidak Langsung, Pendapatan/Biaya Lain-lain, Pajak Lain-lain) | `YTD = SUM(Q1 + Q2 + Q3 + Q4)` | `YTD = Total_GL_YTD × PTPJ_YTD` | Lebih konsisten secara laporan keuangan agar penjumlahan horizontal `Q1 + Q2 + Q3 + Q4` selalu cocok dengan kolom `YTD` (tanpa selisih pembobotan ulang). |
| 2 | **Rincian COA (`auto_expand_coa`)** di `PENDAPATAN DAN BIAYA LAIN-LAIN` & `PAJAK` | Menampilkan rincian baris per akun COA (170 baris) | Hanya menampilkan baris ringkasan (123 baris) | Memudahkan penelusuran/audit akun secara langsung tanpa perlu buka GL terpisah. |
| 3 | **`Rupiah per Trip` saat `Trip = 0`** (Q4) | Menampilkan `0` (format `-`) | Menampilkan teks `#DIV/0` | Lebih rapi di tampilan UI & Excel, tidak memicu error `#DIV/0!` bila pengguna membuat rumus tambahan di Excel, dan tidak memengaruhi kolom YTD maupun laba/rugi. |

---

### C. Catatan Beda Waktu Penarikan (`TPJ Semua Kapal FPS` Q4)

- Pada perbandingan file awal, terdapat selisih tepat `-Rp 234.000.000,00` pada `TPJ Semua Kapal FPS` Q4 (`TB. FPS 28 / TK. FPS 28A`: Web `664.302.030` vs Odoo `898.302.030`).
- **Penyebab:** Perbedaan jam penarikan data terhadap database produksi yang aktif (`Triwulan_-_Kapal_FPS_2026_20261208_134822.xlsx` ditarik pukul **13:48:22**, sedangkan `FPS_kapal_FPS.xlsx` ditarik pukul **14:07:22**).
- **Verifikasi:** Pada pengecekan langsung ke Postgres setelahnya, saldo Q4 `TB. FPS 28 / TK. FPS 28A` di Web SIT4 sudah `898.302.030,00` (sama persis dengan Odoo FPS).

---

## 4. Tabel Ringkasan Verifikasi Akhir — Kapal 1 (`TB. FPS 01 / TK. FPS 01A`)

| Baris Laporan | Periode | Sebelum Revisi | Sesudah Revisi (SIT4) | Odoo FPS | Keterangan |
|---|---|---:|---:|---:|---|
| `Rupiah per Trip` | YTD | `1.879.904,49` | **`623.170,25`** | `623.170,25` | **100% Sama** |
| `Rupiah per Trip` | Q4 | `0` | **`0`** | `#DIV/0` | Kebijakan Web (Trip = 0) |
| `Biaya Jasa Konsultan (Profesional)` | Q1 | `0,00` | **`5.733.000,00`** | `5.733.000,00` | **100% Sama** |
| `Biaya Jasa Konsultan (Profesional)` | Q2 | `0,00` | **`35.551.912,50`** | `35.551.912,50` | **100% Sama** |
| `Biaya Jasa Konsultan (Profesional)` | Q3 | `0,00` | **`11.295.000,00`** | `11.295.000,00` | **100% Sama** |
| `Biaya Jasa Konsultan (Profesional)` | Q4 | `6.960,00` | **`657.360,00`** | `657.360,00` | **100% Sama** |
| `% Total Biaya Variabel` | Q4 | `1,77%` | **`176,76%`** | `176,76%` | **100% Sama** |
| `% Total Biaya Tetap` | Q4 | `5,25%` | **`525,38%`** | `525,38%` | **100% Sama** |
| `% TOTAL BIAYA LANGSUNG` | Q4 | `7,02%` | **`702,14%`** | `702,14%` | **100% Sama** |
| `Proportional TPJ` | Q4 | `0,00%` | **`0,24%`** | `0,24%` | **100% Sama** |
| `LABA (RUGI) BERSIH` | Q1 | `3.425.410.212,49` | **`3.419.677.212,49`** | `3.419.677.212,49` | **100% Sama** |
| `% EBITDA` | Q4 | `-3,64%` | **`-364,89%`** | `-364,97%` | Selisih `0,08%` dari typo `Biaya Kantor` Q4 Odoo |
| `% LABA (RUGI) BERSIH` | Q4 | `-8,07%` | **`-807,15%`** | `-807,23%` | Selisih `0,08%` dari typo `Biaya Kantor` & `Admin Bank` Q4 Odoo |

