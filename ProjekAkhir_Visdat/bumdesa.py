import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# =========================
# KONFIGURASI HALAMAN
# =========================
st.set_page_config(
    page_title="Dashboard BUM Desa Penggilingan Padi",
    layout="wide"
)

st.title("📊 Dashboard Analisis BUM Desa Penggilingan Padi")
st.markdown("Visualisasi dan analisis data BUM Desa sektor penggilingan padi di Provinsi Aceh")

# =========================
# LOAD & CLEAN DATA
# =========================
@st.cache_data
def load_data():
    # Path aman untuk Streamlit Cloud
    BASE_DIR = Path(__file__).parent
    DATA_PATH = BASE_DIR / "ketersediaan-bumdesa-perdagangan-bidang-pertanian.csv"

    df = pd.read_csv(DATA_PATH, sep=";")

    # Penyeragaman nama kolom
    df.columns = [
        'kode_provinsi', 'nama_provinsi',
        'kode_kabupaten', 'nama_kabupaten',
        'kode_kecamatan', 'nama_kecamatan',
        'kode_desa', 'nama_desa',
        'tahun', 'bumdes_perdagangan', 'perdagangan_pertanian'
    ]

    # Data Cleaning
    df = df.drop_duplicates()
    df = df.dropna()

    # Validasi tipe data
    df['tahun'] = df['tahun'].astype(int)

    return df

df = load_data()

# =========================
# SIDEBAR FILTER
# =========================
st.sidebar.header("🔎 Filter Data")

kabupaten = st.sidebar.multiselect(
    "Pilih Kabupaten",
    options=sorted(df['nama_kabupaten'].unique()),
    default=sorted(df['nama_kabupaten'].unique())
)

tahun = st.sidebar.multiselect(
    "Pilih Tahun",
    options=sorted(df['tahun'].unique()),
    default=sorted(df['tahun'].unique())
)

df_filtered = df[
    (df['nama_kabupaten'].isin(kabupaten)) &
    (df['tahun'].isin(tahun))
]

# =========================
# METRIK UTAMA
# =========================
col1, col2, col3 = st.columns(3)
col1.metric("Jumlah Desa", df_filtered['nama_desa'].nunique())
col2.metric("Jumlah Kabupaten", df_filtered['nama_kabupaten'].nunique())
col3.metric("Total Data", len(df_filtered))

# =========================
# VISUALISASI
# =========================
st.subheader("📈 Visualisasi Data")

# 1. Bar Chart
df_kab = df_filtered.groupby('nama_kabupaten').size().reset_index(name='jumlah')
fig_bar = px.bar(
    df_kab,
    x='nama_kabupaten',
    y='jumlah',
    title="Jumlah Data BUM Desa per Kabupaten",
    color_discrete_sequence=px.colors.qualitative.Set2
)
st.plotly_chart(fig_bar, use_container_width=True)

# 2. Pie Chart
fig_pie = px.pie(
    df_filtered,
    names='bumdes_perdagangan',
    title="Proporsi BUM Desa Bidang Perdagangan",
    color_discrete_sequence=px.colors.qualitative.Set2
)
st.plotly_chart(fig_pie, use_container_width=True)

# 3. Line Chart
df_tahun = df_filtered.groupby('tahun').size().reset_index(name='jumlah')
fig_line = px.line(
    df_tahun,
    x='tahun',
    y='jumlah',
    markers=True,
    title="Tren Jumlah Data BUM Desa per Tahun",
    color_discrete_sequence=["#4C72B0"]  # biru soft
)
st.plotly_chart(fig_line, use_container_width=True)

# 4. Histogram
df_count = df_filtered.groupby('nama_kabupaten').size().reset_index(name='jumlah_bumdesa')
fig_hist = px.histogram(
    df_count,
    x='jumlah_bumdesa',
    nbins=10,
    title="Distribusi Jumlah BUM Desa per Kabupaten",
    color_discrete_sequence=["#55A868"]  # hijau soft
)
st.plotly_chart(fig_hist, use_container_width=True)

# =========================
# TABEL DATA
# =========================
st.subheader("📋 Data Detail")
st.dataframe(df_filtered)
