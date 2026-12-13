"""app.py - Antarmuka SiTugas (bagian Abwan Kurnia Harahap).

Disesuaikan dengan logika.py versi tim (atribut nama_tugas, sub_tugas, dst).
"""
from datetime import date

import streamlit as st

from logika import (
    Tugas, TugasKelompok, validasi_tugas,
    tambah_tugas, hapus_tugas,
    hitung_sisa_hari, kategori_deadline,
    urutkan_dan_filter_tugas, hitung_ringkasan,
    hitung_progres_subtugas,
)

PRIORITAS = ["Rendah", "Sedang", "Tinggi"]
STATUS = ["Belum Selesai", "Selesai"]


# ---------- Fungsi bantu ----------
def parse_subtugas(teks):
    """Ubah teks (satu sub-tugas per baris) menjadi struktur bertingkat.
    Awali baris dengan '-' untuk menjadikannya sub-tugas dari baris di atasnya.
    Format hasil: [{"nama": str, "selesai": bool, "sub": [...]}]
    """
    akar = {"sub": []}
    tumpukan = [(-1, akar)]
    for baris in teks.splitlines():
        baris = baris.strip()
        level = len(baris) - len(baris.lstrip("-"))
        nama = baris.lstrip("-").strip()
        if not nama:
            continue
        node = {"nama": nama, "selesai": False, "sub": []}
        while tumpukan[-1][0] >= level:
            tumpukan.pop()
        tumpukan[-1][1]["sub"].append(node)
        tumpukan.append((level, node))
    return akar["sub"]


def tampilkan_subtugas(sub_tugas, kunci, level=0):
    """Tampilkan checkbox sub-tugas secara rekursif."""
    for i, s in enumerate(sub_tugas):
        k = f"{kunci}_{i}"
        indent = "\u2003" * level
        if s.get("sub"):
            st.markdown(f"{indent}**{s['nama']}**")
            tampilkan_subtugas(s["sub"], k, level + 1)
        else:
            s["selesai"] = st.checkbox(f"{indent}{s['nama']}", value=s.get("selesai", False), key=k)


# ---------- 1. Form tambah tugas ----------
def tampilkan_form_tambah():
    st.subheader("Tambah Tugas")
    jenis = st.radio("Jenis tugas", ["Individu", "Kelompok"], horizontal=True)

    with st.form("form_tambah", clear_on_submit=True):
        nama = st.text_input("Nama tugas")
        mk = st.text_input("Mata kuliah")
        deadline = st.date_input("Tanggal deadline", value=date.today(), min_value=date.today())
        prioritas = st.selectbox("Prioritas", PRIORITAS, index=1)
        status = st.selectbox("Status", STATUS)

        anggota_teks, subtugas_teks = "", ""
        if jenis == "Kelompok":
            anggota_teks = st.text_input("Anggota kelompok (pisahkan dengan koma)")
            subtugas_teks = st.text_area(
                "Sub-tugas (satu per baris, awali dengan '-' untuk tingkat bawahnya)",
                placeholder="Laporan\n-Bab 1\n-Bab 2\n--Riset pustaka\nPresentasi",
            )
        kirim = st.form_submit_button("Simpan")

    if kirim:
        valid, pesan = validasi_tugas(nama, mk, deadline)
        if not valid:
            st.error(pesan)
            return
        if jenis == "Kelompok":
            anggota = [a.strip() for a in anggota_teks.split(",") if a.strip()]
            tugas = TugasKelompok(nama.strip(), mk.strip(), deadline, prioritas,
                                  anggota=anggota, sub_tugas=parse_subtugas(subtugas_teks),
                                  status=status)
        else:
            tugas = Tugas(nama.strip(), mk.strip(), deadline, prioritas, status)
        tambah_tugas(st.session_state.daftar_tugas, tugas)
        st.success(f"Tugas '{tugas.nama_tugas}' berhasil ditambahkan.")


# ---------- 2. Ringkasan dan peringatan ----------
def tampilkan_ringkasan_peringatan():
    r = hitung_ringkasan(st.session_state.daftar_tugas)

    c1, c2, c3 = st.columns(3)
    c1.metric("Selesai", r["selesai"])
    c2.metric("Belum selesai", r["belum_selesai"])
    c3.metric("Persentase selesai", f"{r['persentase']}%")
    st.progress(min(r["persentase"] / 100, 1.0))

    for t in r["peringatan"]:
        sisa = hitung_sisa_hari(t.deadline)
        if kategori_deadline(sisa, t.status) == "Terlambat":
            st.error(f"Terlambat {abs(sisa)} hari: {t.nama_tugas} ({t.mata_kuliah})")
        else:
            st.warning(f"Mendesak, sisa {sisa} hari: {t.nama_tugas} ({t.mata_kuliah})")


# ---------- 3. Daftar tugas ----------
def tampilkan_daftar_tugas():
    st.subheader("Daftar Tugas")
    c1, c2 = st.columns(2)
    urut = c1.selectbox("Urutkan berdasarkan", ["Deadline", "Prioritas"])
    filter_status = c2.selectbox("Filter status", ["Semua"] + STATUS)

    daftar = st.session_state.daftar_tugas
    hasil = urutkan_dan_filter_tugas(daftar, filter_status, urut)
    if not hasil:
        st.info("Belum ada tugas yang sesuai.")
        return

    baris = []
    for t in hasil:
        sisa = hitung_sisa_hari(t.deadline)
        baris.append({
            "Tugas": t.nama_tugas,
            "Mata Kuliah": t.mata_kuliah,
            "Deadline": t.deadline.strftime("%d-%m-%Y"),
            "Sisa Hari": sisa,
            "Prioritas": t.prioritas,
            "Status": t.status,
            "Kategori": kategori_deadline(sisa, t.status),
        })
    st.dataframe(baris, width="stretch", hide_index=True)

    st.markdown("**Aksi**")
    for t in hasil:
        with st.expander(f"{t.nama_tugas} - {t.mata_kuliah}"):
            if isinstance(t, TugasKelompok):
                st.write("Anggota: " + (", ".join(t.anggota) if t.anggota else "-"))
                if t.sub_tugas:
                    tampilkan_subtugas(t.sub_tugas, f"sub_{id(t)}")
                    selesai, total = hitung_progres_subtugas(t.sub_tugas)
                    persen = round(selesai / total * 100) if total else 0
                    st.progress(persen / 100,
                                text=f"Progres sub-tugas: {selesai}/{total} ({persen}%)")

            a, b = st.columns(2)
            if a.button("Tandai selesai", key=f"selesai_{id(t)}", disabled=t.status == "Selesai"):
                t.tandai_selesai()
                st.rerun()
            if b.button("Hapus", key=f"hapus_{id(t)}"):
                hapus_tugas(daftar, daftar.index(t))
                st.rerun()


# ---------- 4. Main ----------
def main():
    st.set_page_config(page_title="SiTugas", page_icon="📚", layout="wide")
    st.title("📚 SiTugas")
    st.caption("Sistem Informasi Tugas Kuliah - manajemen tugas dan pengingat deadline")

    # Streamlit menjalankan ulang script tiap interaksi, jadi data disimpan di session_state
    if "daftar_tugas" not in st.session_state:
        st.session_state.daftar_tugas = []

    with st.sidebar:
        tampilkan_form_tambah()

    tampilkan_ringkasan_peringatan()
    st.divider()
    tampilkan_daftar_tugas()


if __name__ == "__main__":
    main()
