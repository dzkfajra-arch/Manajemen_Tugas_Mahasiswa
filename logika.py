"""
Modul logika.py
Berisi struktur data (Class & Inheritance), validasi input, operasi CRUD,
pengurutan/penyaringan, perhitungan deadline, dan fungsi rekursif untuk SiTugas.
"""

from datetime import date


class Tugas:
    """Merepresentasikan satu tugas kuliah individu."""

    def __init__(self, nama_tugas: str, mata_kuliah: str, deadline: date, prioritas: str, status: str = "Belum Selesai"):
        self.nama_tugas = nama_tugas
        self.mata_kuliah = mata_kuliah
        self.deadline = deadline
        self.prioritas = prioritas
        self.status = status

    def tandai_selesai(self) -> None:
        """Mengubah status pengerjaan tugas menjadi 'Selesai'."""
        self.status = "Selesai"


class TugasKelompok(Tugas):
    """Mewarisi class Tugas (Inheritance) dengan tambahan daftar anggota dan sub-tugas bertingkat."""

    def __init__(
        self,
        nama_tugas: str,
        mata_kuliah: str,
        deadline: date,
        prioritas: str,
        anggota: list | None = None,
        sub_tugas: list | None = None,
        status: str = "Belum Selesai",
    ):
        super().__init__(nama_tugas, mata_kuliah, deadline, prioritas, status)
        self.anggota = anggota if anggota is not None else []
        self.sub_tugas = sub_tugas if sub_tugas is not None else []


def validasi_tugas(nama_tugas: str, mata_kuliah: str, deadline: date) -> tuple[bool, str]:
    """Memvalidasi input form agar nama/matkul tidak kosong dan deadline tidak terlewat."""
    if not nama_tugas or not nama_tugas.strip():
        return False, "Nama tugas tidak boleh kosong!"
    if not mata_kuliah or not mata_kuliah.strip():
        return False, "Mata kuliah tidak boleh kosong!"
    if deadline < date.today():
        return False, "Tanggal deadline tidak boleh sudah lewat dari hari ini!"
    return True, "Data tugas valid."


def tambah_tugas(daftar_tugas: list, tugas_baru: Tugas) -> list:
    """Menambahkan objek Tugas atau TugasKelompok ke dalam list daftar_tugas."""
    daftar_tugas.append(tugas_baru)
    return daftar_tugas


def hapus_tugas(daftar_tugas: list, indeks: int) -> list:
    """Menghapus tugas berdasarkan indeks jika indeks berada dalam rentang list."""
    if 0 <= indeks < len(daftar_tugas):
        daftar_tugas.pop(indeks)
    return daftar_tugas


def hitung_sisa_hari(deadline: date) -> int:
    """Menghitung selisih hari antara tanggal deadline dan hari ini."""
    return (deadline - date.today()).days


def kategori_deadline(sisa_hari: int, status: str) -> str:
    """Menentukan kategori urgensi tugas berdasarkan sisa hari dan status."""
    if status == "Selesai":
        return "Selesai"
    if sisa_hari < 0:
        return "Terlambat"
    if sisa_hari <= 3:
        return "Mendesak"
    return "Aman"


def urutkan_dan_filter_tugas(
    daftar_tugas: list, filter_status: str = "Semua", urut_berdasarkan: str = "Deadline"
) -> list:
    """Menyaring daftar tugas berdasarkan status dan mengurutkannya berdasarkan deadline atau prioritas."""
    if filter_status == "Semua":
        hasil = list(daftar_tugas)
    else:
        hasil = [t for t in daftar_tugas if t.status == filter_status]

    bobot_prioritas = {"Tinggi": 1, "Sedang": 2, "Rendah": 3}
    if urut_berdasarkan == "Deadline":
        hasil.sort(key=lambda t: t.deadline)
    elif urut_berdasarkan == "Prioritas":
        hasil.sort(key=lambda t: bobot_prioritas.get(t.prioritas, 4))

    return hasil


def hitung_ringkasan(daftar_tugas: list) -> dict:
    """Menghitung statistik jumlah tugas, persentase selesai, dan daftar tugas mendesak/terlambat."""
    total = len(daftar_tugas)
    selesai = sum(1 for t in daftar_tugas if t.status == "Selesai")
    belum_selesai = total - selesai
    persentase = round((selesai / total) * 100, 1) if total > 0 else 0.0
    peringatan = [
        t for t in daftar_tugas
        if t.status != "Selesai" and hitung_sisa_hari(t.deadline) <= 3
    ]
    return {
        "total": total,
        "selesai": selesai,
        "belum_selesai": belum_selesai,
        "persentase": persentase,
        "peringatan": peringatan,
    }


def hitung_progres_subtugas(daftar_subtugas: list) -> tuple[int, int]:
    """Menghitung (jumlah_selesai, total_item) secara rekursif pada struktur sub-tugas bertingkat."""
    if not daftar_subtugas:
        return 0, 0

    selesai = 0
    total = 0
    for item in daftar_subtugas:
        if item.get("sub"):
            sub_selesai, sub_total = hitung_progres_subtugas(item["sub"])
            selesai += sub_selesai
            total += sub_total
        else:
            total += 1
            if item.get("selesai", False):
                selesai += 1
    return selesai, total