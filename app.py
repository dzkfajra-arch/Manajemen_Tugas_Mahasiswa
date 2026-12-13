"""app.py - Antarmuka SiTugas (bagian Abwan Kurnia Harahap)."""
from datetime import date

import streamlit as st

from logika import (
    PRIORITAS, STATUS,
    Tugas, TugasKelompok, validasi_tugas,
    tambah_tugas, hapus_tugas,
    hitung_sisa_hari, kategori_deadline,
    urutkan_dan_filter_tugas, hitung_ringkasan,
    hitung_progres_subtugas,
)


# ---------- Fungsi bantu ----------
def parse_subtugas(teks):
    """Ubah teks (satu sub-tugas per baris) menjadi struktur bertingkat.
    Awali baris dengan '-' untuk menjadikannya sub-tugas dari baris di atasnya.
    Contoh:  Bab 1 / -Riset / --Cari jurnal / Bab 2
    """
    akar = {"subtugas": []}
    tumpukan = [(-1, akar)]
    for baris in teks.splitlines():
        baris = baris.strip()
        level = len(baris) - len(baris.lstrip("-"))
        nama = baris.lstrip("-").strip()
        if not nama:
            continue
        node = {"nama": nama, "selesai": False, "subtugas": []}
        while tumpukan[-1][0] >= level:
            tumpukan.pop()
        tumpukan[-1][1]["subtugas"].append(node)
        tumpukan.append((level, node))
    return akar["subtugas"]


def tampilkan_subtugas(subtugas, kunci, level=0):
    """Tampilkan checkbox sub-tugas secara rekursif."""
    for i, s in enumerate(subtugas):
        k = f"{kunci}_{i}"
        indent = "\u2003" * level
        if s["subtugas"]:
            st.markdown(f"{indent}**{s['nama']}**")
            tampilkan_subtugas(s["subtugas"], k, level + 1)
        else:
            s["selesai"] = st.checkbox(f"{indent}{s['nama']}", value=s["selesai"], key=k)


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
        valid, pesan = validasi_tugas(nama, deadline)
        if not valid:
            st.error(pesan)
            return
        if jenis == "Kelompok":
            anggota = [a.strip() for a in anggota_teks.split(",") if a.strip()]
            tugas = TugasKelompok(nama.strip(), mk.strip(), deadline, prioritas, status,
                                  anggota=anggota, subtugas=parse_subtugas(subtugas_teks))
        else:
            tugas = Tugas(nama.strip(), mk.strip(), deadline, prioritas, status)
        tambah_tugas(st.session_state.daftar_tugas, tugas)
        st.success(f"Tugas '{tugas.nama}' berhasil ditambahkan.")


# ---------- 2. Ringkasan dan peringatan ----------
def tampilkan_ringkasan_peringatan():
    daftar = st.session_state.daftar_tugas
    r = hitung_ringkasan(daftar)

    c1, c2, c3 = st.columns(3)
    c1.metric("Selesai", r["selesai"])
    c2.metric("Belum selesai", r["belum"])
    c3.metric("Persentase selesai", f"{r['persen']}%")
    st.progress(r["persen"] / 100)

    for t in daftar:
        kategori = kategori_deadline(t)
        sisa = hitung_sisa_hari(t.deadline)
        if kategori == "terlambat":
            st.error(f"Terlambat {abs(sisa)} hari: {t.nama} ({t.mata_kuliah})")
        elif kategori == "mendesak":
            st.warning(f"Mendesak, sisa {sisa} hari: {t.nama} ({t.mata_kuliah})")


# ---------- 3. Daftar tugas ----------
def tampilkan_daftar_tugas():
    st.subheader("Daftar Tugas")
    c1, c2 = st.columns(2)
    urut = c1.selectbox("Urutkan berdasarkan", ["Deadline", "Prioritas"])
    filter_status = c2.selectbox("Filter status", ["Semua"] + STATUS)

    hasil = urutkan_dan_filter_tugas(st.session_state.daftar_tugas, urut, filter_status)
    if not hasil:
        st.info("Belum ada tugas yang sesuai.")
        return

    baris = []
    for t in hasil:
        baris.append({
            "Tugas": t.nama,
            "Mata Kuliah": t.mata_kuliah,
            "Deadline": t.deadline.strftime("%d-%m-%Y"),
            "Sisa Hari": hitung_sisa_hari(t.deadline),
            "Prioritas": t.prioritas,
            "Status": t.status,
        })
    st.dataframe(baris, width="stretch", hide_index=True)

    st.markdown("**Aksi**")
    for t in hasil:
        with st.expander(f"{t.nama} - {t.mata_kuliah}"):
            if isinstance(t, TugasKelompok):
                st.write("Anggota: " + (", ".join(t.anggota) if t.anggota else "-"))
                if t.subtugas:
                    tampilkan_subtugas(t.subtugas, f"sub_{id(t)}")
                    progres = hitung_progres_subtugas(t.subtugas)
                    st.progress(progres / 100, text=f"Progres sub-tugas: {progres}%")

            a, b = st.columns(2)
            if a.button("Tandai selesai", key=f"selesai_{id(t)}", disabled=t.status == "Selesai"):
                t.tandai_selesai()
                st.rerun()
            if b.button("Hapus", key=f"hapus_{id(t)}"):
                hapus_tugas(st.session_state.daftar_tugas, t)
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