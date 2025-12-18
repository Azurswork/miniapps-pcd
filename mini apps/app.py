import streamlit as st
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt
import io

# =============================
# RLE Functions
# =============================
def rle_encode(data):
    if len(data) == 0:
        return []
    encoded = []
    count = 1
    for i in range(1, len(data)):
        if data[i] == data[i-1] and count < 255:
            count += 1
        else:
            encoded.append((data[i-1], count))
            count = 1
    encoded.append((data[-1], count))
    return encoded

def rle_decode(encoded):
    return np.array([val for val, cnt in encoded for _ in range(cnt)], dtype=np.uint8)

# =============================
# Streamlit App
# =============================
st.set_page_config(page_title="RLE Image Compressor Mini Apps", layout="centered")

# Header rapi persis seperti contoh tugas
st.markdown("""
<style>
    .title-box {
        text-align: center;
        padding: 1rem;
        background-color: #1e1e1e;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .big-title {
        font-size: 42px !important;
        font-weight: bold;
        margin: 0;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="title-box">
    <h1 class="big-title">RLE Image Compressor Mini Apps</h1>
</div>
""", unsafe_allow_html=True)

uploaded_file = st.file_uploader("Upload Gambar (JPG/PNG)", type=["jpg", "jpeg", "png"])

if uploaded_file:
    # Center crop 100×100
    img = Image.open(uploaded_file).convert("RGB")
    w, h = img.size
    size = 100
    left = (w - size) // 2
    top = (h - size) // 2
    img_cropped = img.crop((left, top, left + size, top + size))

    # Grayscale untuk RLE
    gray = img_cropped.convert("L")
    data = np.array(gray).flatten()

    # RLE
    encoded = rle_encode(data)
    decoded = rle_decode(encoded).reshape(100, 100)

    # Perhitungan ukuran & statistik
    original_bytes = data.nbytes
    rle_bytes = len(encoded) * 2
    ratio = round(original_bytes / rle_bytes, 2)

    run_lengths = [cnt for _, cnt in encoded]
    total_runs = len(encoded)
    avg_run = round(np.mean(run_lengths), 2)
    max_run = max(run_lengths)
    min_run = min(run_lengths)
    long_runs = sum(1 for x in run_lengths if x >= 10)

    # RGB rata-rata
    rgb = np.array(img_cropped)
    r_mean, g_mean, b_mean = np.mean(rgb, axis=(0,1))

    # =========================
    # Hasil RLE (judul + gambar berdampingan)
    # =========================
    st.markdown(f"### Hasil RLE Gambar {uploaded_file.name}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Gambar Asli (100×100)")
        st.image(img_cropped, use_column_width=True)

    with col2:
        st.markdown("#### Visualisasi Hasil RLE")
        fig, ax = plt.subplots(figsize=(5,5))
        ax.imshow(decoded, cmap="YlGnBu_r")
        ax.axis("off")
        buf = io.BytesIO()
        plt.savefig(buf, format="png", bbox_inches="tight", pad_inches=0)
        buf.seek(0)
        st.image(buf, use_column_width=True)

    # =========================
    # Analisis RLE (rapi + ada penjelasan lengkap)
    # =========================
    st.markdown("### Analisis Metode RLE")
    st.info("""
    **Run-Length Encoding (RLE)** adalah teknik kompresi *lossless* yang menggantikan deretan piksel bernilai sama dengan pasangan *(nilai, jumlah pengulangan)*.  
    Metode ini sangat efektif pada gambar dengan banyak area warna solid (misal kartun), tetapi kurang optimal pada foto alami yang memiliki banyak variasi intensitas.
    """)

    # Baris 1 – Ukuran & Rasio
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Ukuran Asli (byte)", f"{original_bytes:,}")
    c2.metric("Ukuran RLE (byte)", f"{rle_bytes:,}", delta=f"-{original_bytes - rle_bytes:,} byte")
    c3.metric("Rasio Kompresi", f"{ratio}:1")
    c4.metric("Total Run", f"{total_runs}")

    # Baris 2 – Statistik Run-Length
    st.markdown("#### Statistik Run-Length")
    st.write("Statistik berikut menunjukkan seberapa sering piksel berulang dalam gambar:")

    r1, r2, r3, r4 = st.columns(4)
    r1.metric("Rata-rata Run (px)", avg_run)
    r2.metric("Run Terpanjang (px)", max_run)
    r3.metric("Run Terpendek (px)", min_run)
    r4.metric("Run ≥10 px", long_runs)

    # Baris 3 – RGB
    st.markdown("#### Rata-rata Warna RGB (Gambar Asli)")
    st.write("Nilai ini diambil dari gambar berwarna asli sebelum dikonversi ke grayscale untuk RLE.")

    rgb1, rgb2, rgb3 = st.columns(3)
    rgb1.metric("Red (R)", f"{r_mean:.1f}")
    rgb2.metric("Green (G)", f"{g_mean:.1f}")
    rgb3.metric("Blue (B)", f"{b_mean:.1f}")

    # Kesimpulan
    st.success("""
    **Kompresi RLE selesai!**  
    Karena RLE adalah metode *lossless*, hasil dekode **100% identik** dengan gambar asli.  
    Rasio kompresi rendah (misal <1) berarti gambar memiliki banyak variasi intensitas → RLE kurang efektif.  
    Untuk foto alami, metode seperti JPEG atau WebP biasanya jauh lebih efisien.
    """)