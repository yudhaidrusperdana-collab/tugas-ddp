import os
from datetime import datetime

import pandas as pd
import streamlit as st

# ---------- DATA ----------
HARGA_BBM = {
    "Pertalite": 10000,
    "Pertamax": 12000,
    "Pertamax Turbo": 14000,
}

FILE_RIWAYAT = "riwayat.csv"

# ---------- FUNGSI ----------
def rupiah(angka):
    return "Rp " + f"{angka:,.0f}".replace(",", ".")


def baca_riwayat():
    if os.path.exists(FILE_RIWAYAT):
        return pd.read_csv(FILE_RIWAYAT)
    return pd.DataFrame(columns=["Waktu", "Pelanggan", "BBM", "Liter", "Total", "Bayar", "Kembalian"])


def simpan_transaksi(data):
    baris = pd.DataFrame([data])
    ada = os.path.exists(FILE_RIWAYAT)
    baris.to_csv(FILE_RIWAYAT, mode="a", header=not ada, index=False)

def buat_struk(data):
    return (
        "==============================\n"
        "        SPBU NURUL FIKTRI \n"
        "==============================\n"
        f"Waktu     : {data['Waktu']}\n"
        f"Pelanggan : {data['Pelanggan']}\n"
        f"BBM       : {data['BBM']}\n"
        f"Liter     : {data['Liter']} L\n"
        "------------------------------\n"
        f"TOTAL     : {rupiah(data['Total'])}\n"
        f"Bayar     : {rupiah(data['Bayar'])}\n"
        f"Kembalian : {rupiah(data['Kembalian'])}\n"
        "==============================\n"
        "        TERIMA KASIH\n"
    )

st.sidebar.title(" Kasir SPBU")
menu = st.sidebar.radio("Menu", ["Beranda", "Transaksi", "Riwayat", "Laporan"])
df = baca_riwayat()

if menu == "Beranda":
    st.title("Beranda")
    col1, col2 = st.columns(2)
    col1.metric("Jumlah Transaksi", len(df))
    col2.metric("Total Pendapatan", rupiah(df["Total"].sum()))

    st.subheader("Harga BBM per Liter")
    for nama, harga in HARGA_BBM.items():
        st.write(f"- {nama}: {rupiah(harga)}")

elif menu == "Transaksi":
    st.title("Transaksi Baru")

    nama = st.text_input("Nama pelanggan", value="Umum")
    bbm = st.selectbox("Jenis BBM", list(HARGA_BBM.keys()))
    liter = st.number_input("Jumlah liter", min_value=1.0, max_value=200.0, value=5.0, step=0.5)

    total = int(liter * HARGA_BBM[bbm])
    st.write(f"**Total: {rupiah(total)}**")

    bayar = st.number_input("Uang dibayar (Rp)", min_value=0, value=total, step=5000)

    if st.button("Proses Transaksi"):
        if bayar < total:
            st.error("Uang kurang!")
        else:
            data = {
                "Waktu": datetime.now().strftime("%d/%m/%Y %H:%M"),
                "Pelanggan": nama,
                "BBM": bbm,
                "Liter": liter,
                "Total": total,
                "Bayar": int(bayar),
                "Kembalian": int(bayar) - total,
            }
            simpan_transaksi(data)
            st.success("Transaksi tersimpan!")
            st.code(buat_struk(data))

elif menu == "Riwayat":
    st.title("Riwayat")

    if df.empty:
        st.info("Belum ada transaksi.")
    else:
        st.dataframe(df.iloc[::-1], hide_index=True)  # terbaru di atas

        if st.button("Hapus Semua Riwayat"):
            os.remove(FILE_RIWAYAT)
            st.rerun()

elif menu == "Laporan":
    st.title("Laporan")

    if df.empty:
        st.info("Belum ada data.")
    else:
        st.subheader("Pendapatan per Jenis BBM")
        st.bar_chart(df.groupby("BBM")["Total"].sum())