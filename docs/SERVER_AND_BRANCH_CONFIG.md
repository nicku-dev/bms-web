# Dokumentasi Konfigurasi Server & Pemetaan Branch (`bms-web`)

- **Terakhir diperbarui:** 8 Desember 2026
- **Server Host Aplikasi (`bms-web`):** `10.100.1.58` (hostname: `fr-100-091`, SSH user: `nicku.pasaribu`)

---

## 1. Instance Aplikasi `bms-web` (FastAPI / Uvicorn)

Seluruh instance `bms-web` berjalan di server **`10.100.1.58`** menggunakan systemd (`/etc/systemd/system/odoo-*.service`):

| Environment | URL / Akses | Port | Folder Source Code | Systemd Service | Branch Aktif Saat Ini | Commit Terakhir |
|---|---|---:|---|---|---|---|
| **DEV4** (Development) | `https://odoo-dev4.lenterateknologi.com`<br>`http://10.100.1.58:3000` | `3000` | `~/srv/odoo-dev4/bms-web` | `odoo-dev4.service` | **`dev`** | `288dc44` |
| **SIT4** (System Integration Testing) | `https://odoo-sit4.lenterateknologi.com`<br>`http://10.100.1.58:8501` | `8501` | `~/srv/odoo-sit4/bms-web` | `odoo-sit4.service` | **`native_builder`** | `288dc44` |

> [!NOTE]
> - Saat ini **`dev` (DEV4)** dan **`native_builder` (SIT4)** sudah **100% sinkron 1:1** pada commit `288dc44` (termasuk konfigurasi template FPS `id=8, 9, 11` di `app_config.db`).
> - Di `.agents/AGENTS.md` sebelumnya tercatat branch standar SIT4 adalah `sit`, namun secara aktual di server `~/srv/odoo-sit4/bms-web` sedang menjalankan branch **`native_builder`**.

---

## 2. Pemetaan Lengkap Branch Git (`bms-web`)

| Branch | Commit Terakhir | Server Tujuan | Status / Peruntukan |
|---|---|---|---|
| **`native_builder`** | `288dc44` | **SIT4** (`10.100.1.58:8501`) | **Aktif** — branch pengembangan utama & live di `odoo-sit4.service`. |
| **`dev`** | `288dc44` | **DEV4** (`10.100.1.58:3000`) | **Aktif** — branch live di `odoo-dev4.service`, disinkronkan 1:1 dari `native_builder`. |
| `sit` | `bb5323c` | *(tidak dipakai live saat ini)* | Legacy branch SIT sebelum migrasi ke `native_builder`. |
| `main` | `7b099bf` | *(baseline)* | Branch utama/baseline lama. |
| `manual` | `9777381` | *(arsip)* | Branch eksperimen modul `bms_duckdb_booster`. |
| `backup/tpj_fixes` | `270b04f` | *(arsip)* | Branch backup perbaikan TPJ lama. |
| `backup/old_native_builder` | `25f2ba1` | *(arsip lokal)* | Backup lama sebelum refactor `native_builder`. |

---

## 3. Server Produksi Sumber Data (Read-Only)

Server produksi hanya digunakan sebagai sumber data OLTP (Odoo) dan pembacaan GL (Postgres). **Jangan mengubah/menyentuh data atau konfigurasi di server produksi.**

| Sumber Data | URL Odoo | IP Server Odoo | IP Server Postgres |
|---|---|---|---|
| **FPS-prod** (`PT. FANGIONOPERKASA SEJATI`) | `https://odoo-fps.lenterateknologi.com` | `10.100.1.62` | `10.100.1.61` |
| **BMS-prod** | `https://odoo-bms.lenterateknologi.com` | `10.110.1.5` | `10.100.1.61` |

---

## 4. Daftar Lengkap Service `odoo-*.service` di Server `10.100.1.58`

Sebagai referensi agar tidak tertukar saat mengelola service di `10.100.1.58`:

| Service | Aplikasi / Deskripsi | Folder |
|---|---|---|
| `odoo-dev1.service` | Odoo 16 UAT (`odoo-dev1.lenterateknologi.com`) | `~/srv/odoo-dev1` |
| `odoo-dev2.service` | Odoo 18 FA (`odoo-dev2.lenterateknologi.com`) | `~/srv/odoo-dev2` |
| `odoo-dev3.service` | Odoo 18 Dev 3 LKT (`odoo-dev3.lenterateknologi.com`) | `~/srv/odoo-dev3` |
| **`odoo-dev4.service`** | **FastAPI BMS Web Frontend — DEV4 (Port 3000)** | **`~/srv/odoo-dev4/bms-web`** |
| `odoo-dev5.service` | Odoo 20 Community Dev 5 (`odoo-dev5.lenterateknologi.com`) | `~/srv/odoo-dev5` |
| `odoo-sit1.service` | Odoo 18 SIT 1 (`odoo-sit1.lenterateknologi.com`) | `~/srv/odoo-sit1` |
| `odoo-sit2.service` | Odoo 18 SIT 2 (`odoo-sit2.lenterateknologi.com`) | `~/srv/odoo-sit2` |
| `odoo-sit3.service` | Odoo 18 SIT 3 (`odoo-sit3.lenterateknologi.com`) | `~/srv/odoo-sit3` |
| **`odoo-sit4.service`** | **FastAPI BMS Web Frontend — SIT4 (Port 8501)** | **`~/srv/odoo-sit4/bms-web`** |
| `odoo-sit5.service` | Odoo 18 SIT 5 — BMS Prod Clone (`odoo-sit5.lenterateknologi.com`) | `~/srv/odoo-sit5` |

---

## 5. Perintah Standar Deploy & Restart

### Deploy ke SIT4 (`native_builder`)
```bash
ssh -t nicku.pasaribu@10.100.1.58 "cd ~/srv/odoo-sit4/bms-web && git pull origin native_builder && sudo systemctl restart odoo-sit4.service"
```

### Deploy ke DEV4 (`dev`)
```bash
# 1. Di lokal: samakan branch dev dengan native_builder lalu push
git checkout dev && git merge --ff-only native_builder && git push origin dev && git checkout native_builder

# 2. Di server 10.100.1.58: pull dan restart DEV4
ssh -t nicku.pasaribu@10.100.1.58 "cd ~/srv/odoo-dev4/bms-web && git pull origin dev && sudo systemctl restart odoo-dev4.service"
```

### Cek Status & Log Service
```bash
ssh nicku.pasaribu@10.100.1.58 "systemctl status odoo-sit4.service odoo-dev4.service --no-pager"
```

