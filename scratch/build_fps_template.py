import json
import sqlite3
from datetime import datetime
import openpyxl

from app.db import SessionLocal, init_db
from app.models import Company, CustomBuilderTemplate
from app.engine import ReportEngine
from app.builder import build_and_compile_matrix

REF_XLSX = "/Users/nickufritzie/odoo-dev-18/bms-web/docs/reference/fps/Laporan_MIS_Builder (7).xlsx"

def get_ref_vessels():
    wb = openpyxl.load_workbook(REF_XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    ref_names = [
        str(ws.cell(6, c).value).strip()
        for c in range(2, ws.max_column + 1, 5)
        if "TOTAL" not in str(ws.cell(6, c).value).upper()
    ]
    e = ReportEngine("MASTER_PROD_2_1")
    db_vessels = {v["name"].strip(): v for v in e.get_all_vessels()}
    e.close()
    vessels = []
    for name in ref_names:
        v = db_vessels.get(name)
        if not v:
            raise ValueError(f"Vessel {name!r} not found in MASTER_PROD_2_1")
        vessels.append({"id": int(v["id"]), "name": v["name"], "is_third_party": bool(v.get("is_third_party", False))})
    return vessels

def build_rows():
    # Exact 122 rows matching Laporan_MIS_Builder (7).xlsx
    # Tuple format: (code, type, label, expression, style, extra_dict)
    raw_defs = [
        ("kapasitas", "query", "Kapasitas", "KAPASITAS", "font-weight: bold; background-color: #C2F5FF", {}),
        ("trip", "query", "Trip", "TRIP", "font-weight: bold; background-color: #C2F5FF", {}),
        ("rupiah_trip", "formula", "Rupiah per Trip", "total_pendapatan / (kapasitas * trip)", "font-weight: bold", {}),

        ("pendapatan", "data", "PENDAPATAN JASA", "TW_PENDAPATAN JASA", "font-weight: bold", {}),
        ("acc_4000011000", "account", "4000011000 Pendapatan Usaha Freight Charter Kapal FPS", "4000011000", "font-style: italic; text-indent: 4em", {}),
        ("acc_4000012000", "account", "4000012000 Pendapatan Usaha - Time Charter Kapal FPS", "4000012000", "font-style: italic; text-indent: 4em", {}),
        ("acc_4000013000", "account", "4000013000 Pendapatan Usaha - Demurrage Kapal FPS", "4000013000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000092000", "account", "5000092000 Biaya Klaim Susut", "5000092000", "font-style: italic; text-indent: 4em", {}),
        ("total_pendapatan", "formula", "Total Pendapatan Jasa", "pendapatan", "font-weight: bold; background-color: #C2F5FF", {}),

        ("biaya_operasional", "title", "BIAYA OPERASIONAL", "", "font-weight: bold", {}),
        ("biaya_langsung", "title", "BIAYA LANGSUNG", "", "font-weight: bold; text-indent: 1em", {}),
        ("biaya_variabel", "title", "BIAYA VARIABEL", "", "font-weight: bold; text-indent: 2em", {}),

        ("biaya_solar", "data", "Biaya Solar", "TW_Biaya Solar", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000011000", "account", "5000011000 Biaya Solar", "5000011000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_sparepart", "data", "Biaya Sparepart", "TW_Biaya Sparepart", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000021000", "account", "5000021000 Biaya Sparepart", "5000021000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_oli", "data", "Biaya Oli", "TW_Biaya Oli", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000012000", "account", "5000012000 Biaya Oli", "5000012000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_agency_fee", "data", "Biaya Agency Fee", "TW_Biaya Agency Fee", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000041000", "account", "5000041000 Biaya Keagenan Kapal", "5000041000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_lashing", "data", "Biaya Lashing, Unlashing, Tally, Cleaning", "TW_Biaya Lashing, Unlashing, Tally, Cleaning", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000052000", "account", "5000052000 Biaya Lashing, Tally, Trip & Cleaning", "5000052000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_tug_assist_dan_sewa_crane", "data", "Biaya Tug Assist dan Sewa Crane", "TW_Biaya Tug Assist dan Sewa Crane", "font-style: italic; font-weight: bold; text-indent: 3em", {}),

        ("biaya_sewa_kapal_luar", "data", "Biaya Sewa Kapal Luar", "TW_Biaya Sewa Kapal Luar", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000071000", "account", "5000071000 Biaya Sewa Kapal Luar", "5000071000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000072000", "account", "5000072000 Biaya Sewa Time Charter Kapal Luar", "5000072000", "font-style: italic; text-indent: 4em", {}),

        ("total_biaya_variabel", "formula", "Total Biaya Variabel", "biaya_solar + biaya_sparepart + biaya_oli + biaya_agency_fee + biaya_lashing + biaya_tug_assist_dan_sewa_crane + biaya_sewa_kapal_luar", "font-weight: bold; background-color: #C2F5FF", {}),
        ("persen_total_biaya_variabel", "formula", "% Total Biaya Variabel", "total_biaya_variabel / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("biaya_tetap", "title", "Biaya Tetap", "", "font-weight: bold", {}),

        ("biaya_gaji_tunjangan_crew_kapal", "data", "Biaya Gaji, Tunjangan Prestasi, Uang Makan Crew Kapal", "TW_Biaya Gaji, Tunjangan Prestasi, Uang Makan Crew Kapal", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000031100", "account", "5000031100 Biaya Gaji Crew", "5000031100", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000031200", "account", "5000031200 Biaya Insentif Crew", "5000031200", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000031300", "account", "5000031300 Biaya THR Crew", "5000031300", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000032100", "account", "5000032100 Biaya BPJS Tenaga Kerja Crew", "5000032100", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000032200", "account", "5000032200 Biaya BPJS Kesehatan Crew", "5000032200", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000032300", "account", "5000032300 Biaya Medical Crew", "5000032300", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000032400", "account", "5000032400 Biaya Asuransi Crew Kapal", "5000032400", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000039000", "account", "5000039000 Biaya Crew Lainnya", "5000039000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000053000", "account", "5000053000 Biaya Transportasi Crew kapal", "5000053000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000055000", "account", "5000055000 Biaya Keperluan Dapur Kapal", "5000055000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_asuransi_kapal", "data", "Biaya Asuransi (Kapal)", "TW_Biaya Asuransi Kapal", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000056000", "account", "5000056000 Biaya Asuransi Kapal", "5000056000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_docking_repair", "data", "Biaya Docking, repair and maintenance", "TW_Biaya Docking, repair & maintenance", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000061100", "account", "5000061100 Biaya Jasa Docking Besar", "5000061100", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000061200", "account", "5000061200 Biaya Material Docking Besar", "5000061200", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000062100", "account", "5000062100 Biaya Jasa Docking Kecil", "5000062100", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000062200", "account", "5000062200 Biaya Material Docking Kecil", "5000062200", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000063000", "account", "5000063000 Biaya Material Perbaikan Kapal", "5000063000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000065000", "account", "5000065000 Biaya Jasa Perbaikan Kapal", "5000065000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_perpanjangan_certificate", "data", "Biaya Perpanjangan Certificate + Class Survey dan Endors", "TW_Biaya Perpanjangan Certificate, Class Survey, dan Endors", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000043000", "account", "5000043000 Biaya Survei, Testing & Trial", "5000043000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000044000", "account", "5000044000 Biaya Keperluan & Surat Kapal", "5000044000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_modem_dan_komunikasi_kapal", "data", "Biaya modem dan komunikasi kapal", "TW_Biaya modem dan komunikasi kapal", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000057000", "account", "5000057000 Biaya Modem Dan Komunikasi Kapal", "5000057000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_demurage", "data", "Biaya Demurage", "TW_Biaya demurage", "font-style: italic; font-weight: bold; text-indent: 3em", {}),

        ("biaya_lain_lain_kas_kapal_non_upah", "data", "Biaya Lain-lain (Kas Kapal + Non Upah Premi Muatan Kapal dan Karyawan by Payroll)", "TW_Biaya Lain-lain kapal", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000051000", "account", "5000051000 Biaya Operasional Kapal", "5000051000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000054000", "account", "5000054000 Biaya Atas Pengiriman Barang", "5000054000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000059200", "account", "5000059200 Biaya Akomodasi", "5000059200", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000093000", "account", "5000093000 Biaya Pajak Lainnya", "5000093000", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000094000", "account", "5000094000 Biaya Lain-Lain", "5000094000", "font-style: italic; text-indent: 4em", {}),

        ("biaya_penyusutan", "data", "Biaya Penyusutan", "TW_Biaya Penyusutan", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_5000083100", "account", "5000083100 Biaya Penyusutan Kapal", "5000083100", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000084110", "account", "5000084110 Biaya Penyusutan Peralatan Kantor", "5000084110", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000084130", "account", "5000084130 Biaya Penyusutan Peralatan Elektronik Kantor", "5000084130", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000084320", "account", "5000084320 Biaya Penyusutan Perlengkapan Kapal", "5000084320", "font-style: italic; text-indent: 4em", {}),
        ("acc_5000084330", "account", "5000084330 Biaya Penyusutan Peralatan Elektronik Kapal", "5000084330", "font-style: italic; text-indent: 4em", {}),

        ("total_biaya_tetap", "formula", "Total Biaya Tetap", "biaya_gaji_tunjangan_crew_kapal + biaya_asuransi_kapal + biaya_docking_repair + biaya_perpanjangan_certificate + biaya_modem_dan_komunikasi_kapal + biaya_demurage + biaya_lain_lain_kas_kapal_non_upah + biaya_penyusutan", "font-weight: bold; background-color: #C2F5FF", {}),
        ("persentase_total_biaya_tetap", "formula", "% Total Biaya Tetap", "total_biaya_tetap / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("total_biaya_langsung", "formula", "TOTAL BIAYA LANGSUNG", "total_biaya_variabel + total_biaya_tetap", "font-weight: bold; background-color: #00ffff", {}),
        ("persentase_total_biaya_langsung", "formula", "% TOTAL BIAYA LANGSUNG", "total_biaya_langsung / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("biaya_tidak_langsung", "title", "BIAYA TIDAK LANGSUNG (Persentase terhadap Pendapatan)", "", "font-weight: bold; text-indent: 1em", {}),
        ("tpjpk", "formula", "TPJ Per Kapal", "total_pendapatan", "font-weight: bold; background-color: #00ffff", {}),
        ("tpj_skf", "query", "TPJ Semua Kapal FPS", "TPJ_SEMUA", "font-weight: bold; background-color: #00ffff", {}),
        ("ptpj", "formula", "Proportional TPJ", "tpjpk / tpj_skf", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("biaya_gaji_jamsostek", "data", "Biaya Gaji, jamsostek, THR dan Bonus", "TW_Biaya Gaji, jamsostek, THR dan Bonus", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_perjalanan_dinas", "data", "Biaya Perjalanan Dinas", "TW_Biaya Perjalanan Dinas", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_kantor", "data", "Biaya Kantor", "TW_Biaya Kantor", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_jasa_konsultan_profesional", "data", "Biaya Jasa Konsultan (Profesional)", "TW_Biaya Jasa Konsultan", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_asuransi_kendaraan", "data", "Biaya Asuransi (Kendaraan)", "TW_Biaya Asuransi Kendaraan", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_penyusutan_ga_1", "data", "Biaya Penyusutan (GA)", "TW_Biaya Penyusutan GA", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),

        ("total_biaya_tidak_langsung_a", "formula", "TOTAL BIAYA TIDAK LANGSUNG", "biaya_gaji_jamsostek + biaya_perjalanan_dinas + biaya_kantor + biaya_jasa_konsultan_profesional + biaya_asuransi_kendaraan + biaya_penyusutan_ga_1", "font-weight: bold; background-color: #C2F5FF", {}),
        ("persentase_total_biaya_tidak_langsung", "formula", "% TOTAL BIAYA TIDAK LANGSUNG", "total_biaya_tidak_langsung_a / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("total_biaya_operasional", "formula", "TOTAL BIAYA OPERASIONAL", "total_biaya_langsung + total_biaya_tidak_langsung_a", "font-weight: bold; background-color: #C2F5FF", {}),
        ("persen_total_biaya_operasional", "formula", "% TOTAL BIAYA OPERASIONAL", "total_biaya_operasional / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("rugi_laba_usaha", "formula", "RUGI (LABA) USAHA", "total_pendapatan - total_biaya_operasional", "font-weight: bold", {}),
        ("ebitda", "formula", "EBITDA", "total_pendapatan - (total_biaya_operasional - biaya_penyusutan - biaya_penyusutan_ga_1)", "font-weight: bold", {}),
        ("persentase_ebitda", "formula", "% EBITDA", "ebitda / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),

        ("biaya_keuangan", "title", "BIAYA KEUANGAN", "", "font-weight: bold; text-indent: 1em", {}),

        ("biaya_bunga_bank", "data", "Biaya Bunga Bank", "TW_Biaya Bunga Bank", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_8000021111", "account", "8000021111 Bunga Pinjaman Bank Mandiri (Tranche A)", "8000021111", "font-style: italic; text-indent: 4em", {}),
        ("acc_8000021112", "account", "8000021112 Bunga Pinjaman Bank Mandiri (Tranche B)", "8000021112", "font-style: italic; text-indent: 4em", {}),
        ("acc_8000021131", "account", "8000021131 Bunga Pinjaman Bank BNI KI 1", "8000021131", "font-style: italic; text-indent: 4em", {}),

        ("biaya_servicing_fee", "data", "Biaya Servicing Fee", "TW_Biaya Servicing Fee", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_8000022110", "account", "8000022110 Biaya Servicing Fee", "8000022110", "font-style: italic; text-indent: 4em", {}),

        ("biaya_provisi_bank", "data", "Biaya Provisi Bank", "TW_Biaya Provisi Bank", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_8000022130", "account", "8000022130 Biaya Provisi Bank", "8000022130", "font-style: italic; text-indent: 4em", {}),
        ("acc_8000022140", "account", "8000022140 Biaya Upront Fee", "8000022140", "font-style: italic; text-indent: 4em", {}),

        ("biaya_agen_penampungan", "data", "Biaya Agen Penampungan", "TW_Biaya Agen Penampungan", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("biaya_annual_fee", "data", "Biaya Annual Fee", "TW_Biaya Annual Fee Bank", "font-style: italic; font-weight: bold; text-indent: 3em", {}),

        ("biaya_denda_bank", "data", "Biaya Denda Bank", "TW_Biaya Denda Bank", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_8000022170", "account", "8000022170 Biaya Denda Bank", "8000022170", "font-style: italic; text-indent: 4em", {}),

        ("total_biaya_keuangan", "formula", "TOTAL BIAYA KEUANGAN", "biaya_bunga_bank + biaya_servicing_fee + biaya_provisi_bank + biaya_agen_penampungan + biaya_annual_fee + biaya_denda_bank", "font-weight: bold; background-color: #C2F5FF", {}),

        ("pendapatan_dan_biaya_lain_lain_title", "title", "PENDAPATAN DAN BIAYA LAIN-LAIN", "", "font-weight: bold; text-indent: 1em", {}),
        ("pendapatan_lain_lain_title", "title", "PENDAPATAN LAIN-LAIN (Berdasarkan Persentase Pendapatan)", "", "font-style: italic; font-weight: bold; text-indent: 3em", {}),

        ("pendapatan_bunga_bank", "data", "Pendapatan Bunga Bank", "TW_Pendapatan bunga bank", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("pendapatan_lain_lain", "data", "Pendapatan lain-lain", "TW_Pendapatan lain-lain", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("laba_selisih_kurs", "data", "Laba Selisih Kurs", "TW_Laba selisih Kurs", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("total_pendapatan_lain_lain", "formula", "Total Pendapatan Lain-lain", "pendapatan_bunga_bank + pendapatan_lain_lain + laba_selisih_kurs", "font-weight: bold; background-color: #C2F5FF", {}),

        ("biaya_lain_lain_title", "title", "BIAYA LAIN-LAIN (Berdasarkan Persentase Pendapatan)", "", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("biaya_lain_lain", "data", "Biaya Lain-lain", "TW_Biaya Lain-lain", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("biaya_admin_bank", "data", "Biaya Admin Bank", "TW_Biaya Admin Bank", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("rugi_selisih_kurs", "data", "Rugi Selisih Kurs", "TW_Rugi selisih Kurs", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("total_biaya_lain_lain", "formula", "TOTAL BIAYA LAIN-LAIN", "biaya_admin_bank + biaya_lain_lain + rugi_selisih_kurs", "font-weight: bold; background-color: #C2F5FF", {}),
        ("total_pendapatan_dan_biaya_lain_lain", "formula", "TOTAL PENDAPATAN DAN BIAYA LAIN-LAIN", "total_pendapatan_lain_lain - total_biaya_lain_lain", "font-weight: bold; background-color: #C2F5FF", {}),

        ("taksiran_pajak_title", "title", "TAKSIRAN PAJAK PENGASILAN", "", "font-weight: bold", {}),
        ("beban_pajak_final", "data", "Beban Pajak Final (1,2% dari Pendapatan)", "TW_Beban Pajak Final", "font-style: italic; font-weight: bold; text-indent: 3em", {}),
        ("acc_9000011000", "account", "9000011000 Beban Pajak Penghasilan Badan - Final", "9000011000", "font-style: italic; text-indent: 4em", {}),
        ("beban_pajak_lain_lain", "data", "Beban Pajak Lain-lain (Berdasarkan Persentase Pendapatan)", "TW_Beban Pajak Lain-lain", "font-style: italic; font-weight: bold; text-indent: 3em", {"is_proportional": True, "multiplier_row": "ptpj"}),
        ("total_taksiran_pajak_pengasilan", "formula", "TOTAL TAKSIRAN PAJAK PENGASILAN", "beban_pajak_final + beban_pajak_lain_lain", "font-weight: bold; background-color: #C2F5FF", {}),

        ("laba_rugi_bersih", "formula", "LABA (RUGI) BERSIH", "rugi_laba_usaha - total_biaya_keuangan + total_pendapatan_dan_biaya_lain_lain - total_taksiran_pajak_pengasilan", "font-weight: bold; background-color: #C2F5FF", {}),
        ("perc_laba_rugi_bersih", "formula", "% LABA (RUGI) BERSIH", "laba_rugi_bersih / total_pendapatan", "font-style: italic; color: #ff0000; background-color: #E2EFDA", {"is_percentage": True}),
    ]

    rows = []
    for idx, (code, rtype, label, expr, style, extra) in enumerate(raw_defs, 1):
        row = {
            "id": idx,
            "code": code,
            "type": rtype,
            "label": label,
            "expression": expr,
            "style": style,
        }
        row.update(extra)
        rows.append(row)
    return rows

def main():
    init_db()
    vessels = get_ref_vessels()
    rows = build_rows()
    config = {
        "year": "2026",
        "include_total_vessel": True,
        "vessels": vessels,
        "rows": rows,
    }

    db = SessionLocal()
    try:
        fps = db.query(Company).filter(Company.id == 1).first()
        fps.is_active = True
        tpl_name = "Kapal FPS 2026"
        existing = db.query(CustomBuilderTemplate).filter(
            CustomBuilderTemplate.company_id == fps.id,
            CustomBuilderTemplate.name == tpl_name
        ).first()
        now = datetime.now().isoformat()
        if existing:
            existing.config_json = json.dumps(config)
            existing.updated_at = now
            tpl_id = existing.id
        else:
            t = CustomBuilderTemplate(
                company_id=fps.id,
                name=tpl_name,
                config_json=json.dumps(config),
                created_at=now,
                updated_at=now,
            )
            db.add(t)
            db.flush()
            tpl_id = t.id
        db.commit()
        print(f"Saved CustomBuilderTemplate id={tpl_id} name={tpl_name!r} with {len(vessels)} vessels and {len(rows)} rows.")

        compiled = build_and_compile_matrix(
            company=fps,
            year="2026",
            vessels=vessels,
            rows=rows,
            db=db,
            template_name=tpl_name,
            include_total_vessel=True,
        )
    finally:
        db.close()

    # Compare against reference Excel
    wb = openpyxl.load_workbook(REF_XLSX, data_only=True)
    ws = wb[wb.sheetnames[0]]
    ref_vessels = [(c, str(ws.cell(6, c).value).strip()) for c in range(2, ws.max_column + 1, 5)]
    ref_data = {}
    for r in range(8, ws.max_row + 1):
        lbl = ws.cell(r, 1).value
        if not lbl or str(lbl).startswith("Generated on"):
            continue
        lbl = str(lbl).strip()
        for base_c, vname in ref_vessels:
            for qi, qname in enumerate(["q1", "q2", "q3", "q4", "ytd"]):
                ref_data[(lbl, vname, qname)] = ws.cell(r, base_c + qi).value

    h0 = compiled["header"][0]
    h1 = compiled["header"][1]
    if isinstance(h0, dict): h0 = h0.get("cols", [])
    if isinstance(h1, dict): h1 = h1.get("cols", [])
    v_list = []
    for h in h0:
        lbl_h = str(h.get("label", h.get("val", ""))).strip()
        if lbl_h.startswith("Kapal - "):
            lbl_h = lbl_h[len("Kapal - "):]
        v_list.extend([lbl_h] * h.get("colspan", 1))
    col_map = [(v_list[i], str(h1[i].get("label", h1[i].get("val", ""))).strip().lower()) for i in range(len(h1))]

    def to_num(v):
        if v is None or v == "" or v == "-" or str(v).startswith("#"):
            return 0.0
        try:
            return float(v)
        except Exception:
            return 0.0

    total_cells = 0
    exact_matches = 0
    row_mismatches = {}
    for row in compiled["body"]:
        lbl = str(row.get("label", "")).strip()
        is_pct = bool(row.get("is_percentage"))
        mm = []
        for ci, cell in enumerate(row.get("cells", [])):
            vname, qname = col_map[ci]
            comp_val = to_num(cell.get("val"))
            ref_val = to_num(ref_data.get((lbl, vname, qname)))
            if is_pct:
                # Reference Excel stores 16.44% as 0.1644, compiler might store 16.44 or 0.1644
                if abs(comp_val) > 1.0 and abs(ref_val) <= 1.0 and abs(comp_val / 100.0 - ref_val) <= 0.001:
                    comp_val = comp_val / 100.0
            tol = 0.001 if is_pct else 1.0
            total_cells += 1
            if abs(comp_val - ref_val) <= tol:
                exact_matches += 1
            else:
                mm.append((vname, qname, ref_val, comp_val))
        if mm:
            row_mismatches[lbl] = mm

    print(f"\n=== COMPARISON RESULT (Native Builder FPS vs Reference Excel) ===")
    print(f"Total cells: {total_cells}, Matches: {exact_matches} ({exact_matches/total_cells*100:.2f}%)")
    print(f"Rows with mismatches: {len(row_mismatches)} / {len(compiled['body'])}")
    for lbl, mm in row_mismatches.items():
        print(f"[DIFF] {lbl} ({len(mm)} cells): e.g. {mm[0][0]} [{mm[0][1]}] REF={mm[0][2]:,.4f} vs COMP={mm[0][3]:,.4f}")

if __name__ == "__main__":
    main()
