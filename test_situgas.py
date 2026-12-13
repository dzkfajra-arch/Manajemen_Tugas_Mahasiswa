# Bagian kode oleh: Dzikra Fajra Aulia (test_situgas.py)
from datetime import date, timedelta
from logika import (
    Tugas, TugasKelompok, validasi_tugas, tambah_tugas, hapus_tugas,
    hitung_sisa_hari, kategori_deadline, urutkan_dan_filter_tugas,
    hitung_ringkasan, hitung_progres_subtugas
)

def test_validasi_dan_crud():
    # 1. Uji validasi input kosong & deadline lewat
    valid_kosong, _ = validasi_tugas("", "DDP", date.today() + timedelta(days=2))
    assert valid_kosong is False, "Gagal: nama kosong harus ditolak"

    valid_lewat, _ = validasi_tugas("Tugas 1", "DDP", date.today() - timedelta(days=1))
    assert valid_lewat is False, "Gagal: deadline kemarin harus ditolak"

    valid_ok, _ = validasi_tugas("Tugas 1", "DDP", date.today() + timedelta(days=3))
    assert valid_ok is True, "Gagal: input valid seharusnya diterima"

    # 2. Uji tambah, ubah status, dan hapus tugas
    daftar = []
    t1 = Tugas("Praktikum 5", "DDP", date.today() + timedelta(days=2), "Tinggi")
    tambah_tugas(daftar, t1)
    assert len(daftar) == 1, "Gagal menambah tugas"

    t1.tandai_selesai()
    assert daftar[0].status == "Selesai", "Gagal mengubah status menjadi Selesai"

    hapus_tugas(daftar, 0)
    assert len(daftar) == 0, "Gagal menghapus tugas"
    print("✅ test_validasi_dan_crud BERHASIL!")


def test_logika_deadline_dan_rekursi():
    # 1. Uji hitung sisa hari & kategori deadline
    besok = date.today() + timedelta(days=1)
    minggu_depan = date.today() + timedelta(days=7)
    kemarin = date.today() - timedelta(days=1)

    assert hitung_sisa_hari(besok) == 1
    assert kategori_deadline(hitung_sisa_hari(kemarin), "Belum Selesai") == "Terlambat"
    assert kategori_deadline(hitung_sisa_hari(besok), "Belum Selesai") == "Mendesak"
    assert kategori_deadline(hitung_sisa_hari(minggu_depan), "Belum Selesai") == "Aman"

    # 2. Uji fungsi rekursif progres sub-tugas bertingkat
    sub_bertingkat = [
        {"nama": "Bab 1", "selesai": True},
        {
            "nama": "Bab 2",
            "sub": [
                {"nama": "Sub 2.1", "selesai": True},
                {"nama": "Sub 2.2", "selesai": False}
            ]
        },
        {"nama": "Bab 3", "selesai": False}
    ]
    # Total leaf sub-tugas = 4, selesai = 2 (50%)
    selesai, total = hitung_progres_subtugas(sub_bertingkat)
    assert selesai == 2 and total == 4, f"Gagal rekursi: didapat {selesai}/{total}"

    # 3. Uji ringkasan statistik
    daftar = [
        Tugas("T1", "DDP", besok, "Tinggi", "Selesai"),
        Tugas("T2", "Matdis", minggu_depan, "Rendah", "Belum Selesai")
    ]
    ringkasan = hitung_ringkasan(daftar)
    assert ringkasan["total"] == 2 and ringkasan["persentase"] == 50.0
    print("✅ test_logika_deadline_dan_rekursi BERHASIL!")


if __name__ == "__main__":
    test_validasi_dan_crud()
    test_logika_deadline_dan_rekursi()
    print("🎉 Semua pengujian unit SiTugas lolos tanpa error!")