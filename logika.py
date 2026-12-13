"""logika.py - VERSI SEMENTARA (placeholder).

Nama class/fungsi mengikuti proposal. Nanti diganti oleh versi asli dari
Indah (Tugas, TugasKelompok, validasi_tugas) dan Dhilan (fungsi logika).
"""
from datetime import date

PRIORITAS = ["Rendah", "Sedang", "Tinggi"]
STATUS = ["Belum Selesai", "Sedang Dikerjakan", "Selesai"]


# ---------- Bagian Indah ----------
class Tugas:
    def __init__(self, nama, mata_kuliah, deadline, prioritas, status="Belum Selesai"):
        self.nama = nama
        self.mata_kuliah = mata_kuliah
        self.deadline = deadline
        self.prioritas = prioritas
        self.status = status

    def tandai_selesai(self):
        self.status = "Selesai"


class TugasKelompok(Tugas):
    def __init__(self, nama, mata_kuliah, deadline, prioritas,
                 status="Belum Selesai", anggota=None, subtugas=None):
        super().__init__(nama, mata_kuliah, deadline, prioritas, status)
        self.anggota = anggota or []
        self.subtugas = subtugas or []


def validasi_tugas(nama, deadline):
    if not nama.strip():
        return False, "Nama tugas tidak boleh kosong."
    if deadline < date.today():
        return False, "Deadline tidak boleh sudah lewat."
    return True, ""


# ---------- Bagian Dhilan ----------
def tambah_tugas(daftar, tugas):
    daftar.append(tugas)


def hapus_tugas(daftar, tugas):
    if tugas in daftar:
        daftar.remove(tugas)


def hitung_sisa_hari(deadline):
    return (deadline - date.today()).days


def kategori_deadline(tugas):
    if tugas.status == "Selesai":
        return "selesai"
    sisa = hitung_sisa_hari(tugas.deadline)
    if sisa < 0:
        return "terlambat"
    elif sisa <= 3:
        return "mendesak"
    return "aman"


def urutkan_dan_filter_tugas(daftar, urut_berdasarkan="Deadline", filter_status="Semua"):
    hasil = []
    for t in daftar:
        if filter_status == "Semua" or t.status == filter_status:
            hasil.append(t)
    if urut_berdasarkan == "Prioritas":
        hasil.sort(key=lambda t: (-PRIORITAS.index(t.prioritas), t.deadline))
    else:
        hasil.sort(key=lambda t: t.deadline)
    return hasil


def hitung_ringkasan(daftar):
    total = len(daftar)
    selesai = sum(1 for t in daftar if t.status == "Selesai")
    persen = round(selesai / total * 100) if total else 0
    return {"total": total, "selesai": selesai,
            "belum": total - selesai, "persen": persen}


def hitung_progres_subtugas(subtugas):
    if not subtugas:
        return 0
    total = 0
    for s in subtugas:
        if s["subtugas"]:
            total += hitung_progres_subtugas(s["subtugas"])
        else:
            total += 100 if s["selesai"] else 0
    return round(total / len(subtugas))
