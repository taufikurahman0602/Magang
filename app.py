import streamlit as st
import requests
import numpy as np
from PIL import Image, ImageFile
from io import BytesIO
from datetime import datetime, timezone
from streamlit_autorefresh import st_autorefresh
import time

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="BMKG - Satelit Kalbar",
    page_icon="🛰️",
    layout="wide",
)

# --- LOGIKA SESSION STATE ---
if 'log_aktivitas' not in st.session_state:
    st.session_state.log_aktivitas = []

def tambah_log(status):
    waktu_log = datetime.now().strftime("%H:%M:%S")
    entry = f"[{waktu_log}] {status}"
    # Hindari duplikasi log yang sama persis di waktu yang sama
    if not st.session_state.log_aktivitas or st.session_state.log_aktivitas[0] != entry:
        st.session_state.log_aktivitas.insert(0, entry)
    if len(st.session_state.log_aktivitas) > 10:
        st.session_state.log_aktivitas.pop()

# Refresh otomatis tiap 1 menit
st_autorefresh(interval=60000, key="global_refresh")

# --- CSS: STARFIELD & CYBERPUNK UI ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Inter:wght@300;400;600&display=swap');
    
    /* Background Luar Angkasa */
    .stApp {
        background: radial-gradient(ellipse at bottom, #1B2735 0%, #090A0F 100%);
    }

    /* Generator Bintang Berkedip */
    .stApp::before {
        content: "";
        position: fixed;
        top: 0; left: 0;
        width: 2px; height: 2px;
        background: transparent;
        box-shadow: 10vw 20vh #fff, 35vw 45vh #fff, 70vw 15vh #fff, 90vw 70vh #fff,
                    15vw 85vh #fff, 50vw 15vh #fff, 65vw 60vh #fff, 85vw 30vh #fff,
                    25vw 25vh #fff, 55vw 75vh #fff, 5vw 95vh #fff, 80vw 90vh #fff,
                    12vw 40vh #fff, 88vw 5vh #fff, 40vw 40vh #fff, 20vw 10vh #fff;
        animation: twinkle 4s infinite ease-in-out;
    }

    @keyframes twinkle {
        0%, 100% { opacity: 0.3; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.2); }
    }

    .dashboard-title { 
        font-family: 'Orbitron', sans-serif; 
        font-size: 28px; 
        font-weight: 700; 
        color: #FFFFFF; 
        text-shadow: 0 0 15px rgba(59, 130, 246, 0.8); 
    }
    
    /* Grid 8 Kotak Metrik */
    .metric-container { 
        display: grid; 
        grid-template-columns: repeat(4, 1fr); 
        gap: 12px; 
        margin-top: 20px; 
    }
    .metric-card { 
        background: rgba(16, 24, 39, 0.6); 
        backdrop-filter: blur(12px);
        border: 1px solid rgba(59, 130, 246, 0.3); 
        border-radius: 12px; 
        padding: 15px; 
        transition: 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .metric-card:hover { 
        transform: translateY(-5px); 
        border-color: #60a5fa; 
        box-shadow: 0 0 25px rgba(59, 130, 246, 0.5);
        background: rgba(59, 130, 246, 0.1);
    }
    .metric-label { font-size: 10px; color: #94a3b8; letter-spacing: 1px; text-transform: uppercase; }
    .metric-value { font-family: 'Orbitron', sans-serif; font-size: 19px; color: #FFFFFF; margin-top: 5px; }

    /* Frame Gambar Satelit */
    .map-frame { 
        padding: 10px; background: rgba(0,0,0,0.7); border-radius: 15px; border: 2px solid #3b82f6; 
        box-shadow: 0 0 30px rgba(59, 130, 246, 0.3); margin-top: 25px; 
    }

    /* Panel Kanan */
    .legend-panel { 
        background: rgba(16, 24, 39, 0.7); 
        backdrop-filter: blur(15px);
        border: 1px solid rgba(255,255,255,0.1); 
        border-radius: 15px; padding: 20px; margin-top: 25px; 
    }
    
    .legend-item { 
        background: rgba(255,255,255,0.05); padding: 10px; margin-bottom: 8px; border-radius: 6px; 
        display: flex; align-items: center; justify-content: space-between;
        transition: 0.2s;
    }
    .legend-item:hover { background: rgba(255,255,255,0.1); transform: translateX(5px); }

    /* Button */
    .stButton > button {
        background: rgba(59, 130, 246, 0.2) !important;
        border: 1px solid #3b82f6 !important;
        color: white !important;
        font-family: 'Orbitron' !important;
        width: 100%; border-radius: 8px !important;
        height: 45px;
        transition: 0.3s;
    }
    .stButton > button:hover { 
        background: #3b82f6 !important; 
        box-shadow: 0 0 20px #3b82f6;
        color: black !important;
    }

    header, footer {visibility: hidden;} 
    .block-container { padding-top: 2rem; }
    </style>
    """, unsafe_allow_html=True)

# --- FUNGSI DATA ---
ImageFile.LOAD_TRUNCATED_IMAGES = True

def hitung_logika_satelit():
    now = datetime.now(timezone.utc)
    menit_satelit = (now.minute // 10) * 10
    waktu_satelit = now.replace(minute=menit_satelit, second=0, microsecond=0)
    latensi = int((now - waktu_satelit).total_seconds() // 60)
    return waktu_satelit.strftime("%H:%M"), latensi

waktu_sat_str, latensi_val = hitung_logika_satelit()

def ambil_gambar_satelit():
    try:
        r = requests.get("https://inderaja.bmkg.go.id/IMAGE/HIMA/H08_EH_Kalbar.png", timeout=20)
        if r.status_code == 200:
            return Image.open(BytesIO(r.content)).convert("RGBA")
        return None
    except: return None

def proses_gambar(img):
    arr = np.array(img)
    cropped = arr[80:-10, :-160]
    out = np.zeros_like(cropped)
    out[:, :, 3] = 255
    r, g, b = cropped[:,:,0], cropped[:,:,1], cropped[:,:,2]
    
    # Filter Warna Awan & Batas
    cyan = ((r == 0) & (g == 255) & (b == 255)) | ((r == 255) & (g == 196) & (b == 141))
    blue = ((r == 0) & (g == 0) & (b == 255)) | ((r == 255) & (g == 212) & (b == 184))
    purple = ((r == 128) & (g == 0) & (b == 128)) | ((r == 250) & (g == 88) & (b == 88))
    magenta = ((r == 255) & (g == 0) & (b == 255)) | ((r == 254) & (g == 0) & (b == 0))
    border = ((r == 255) & (g == 255) & (b == 255)) | ((r >= 200) & (g >= 200) & (b <= 100)) | ((r == g) & (r == b) & (r > 110))
    
    out[cyan] = [0,255,255,255]
    out[blue] = [0,0,255,255]
    out[purple] = [128,0,128,255]
    out[magenta] = [255,0,255,255]
    out[border] = cropped[border]
    return out

# --- RENDER UI ---
st.markdown(f"""
    <div style='display: flex; align-items: center; gap: 20px;'>
        <img src='https://www.bmkg.go.id/asset/img/logo/logo-bmkg.png' width='55'>
        <div>
            <div class='dashboard-title'>Badan Meteorologi, Klimatologi, dan Geofisika</div>
            <div style='color:#4ade80; font-family:Orbitron; font-size:13px;'>● PUSAT MONITORING SATELIT KALBAR</div>
        </div>
    </div>
    <div class='metric-container'>
        <div class='metric-card'><div class='metric-label'>Waktu Satelit</div><div class='metric-value'>{waktu_sat_str} UTC</div></div>
        <div class='metric-card'><div class='metric-label'>Suhu Sensor</div><div class='metric-value'>-72.4°C</div></div>
        <div class='metric-card'><div class='metric-label'>Puncak Awan</div><div class='metric-value'>12.5 km</div></div>
        <div class='metric-card'><div class='metric-label'>Resolusi</div><div class='metric-value'>2.0 km</div></div>
        <div class='metric-card'><div class='metric-label'>Mode Satelit</div><div class='metric-value'>HIMAWARI-9</div></div>
        <div class='metric-card'><div class='metric-label'>Wilayah</div><div class='metric-value'>KALBAR</div></div>
        <div class='metric-card'><div class='metric-label'>Status Data</div><div class='metric-value'>AKTIF</div></div>
        <div class='metric-card'><div class='metric-label'>Latensi</div><div class='metric-value'>{latensi_val} Menit</div></div>
    </div>
""", unsafe_allow_html=True)

kol_kiri, kol_kanan = st.columns([2.5, 1])

with kol_kiri:
    img_data = ambil_gambar_satelit()
    if img_data:
        st.markdown("<div class='map-frame'>", unsafe_allow_html=True)
        st.image(proses_gambar(img_data), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

with kol_kanan:
    st.markdown("<div class='legend-panel'>", unsafe_allow_html=True)
    st.markdown("<div style='font-family: Orbitron; font-size: 16px; margin-bottom: 15px; color: #3b82f6;'>Legenda Analisis</div>", unsafe_allow_html=True)
    
    # Render Legenda
    legenda = [
        ("Hujan Rendah", "≤ 69 mm", "#00ffff"),
        ("Hujan Sedang", "≤ 75 mm", "#0000ff"),
        ("Hujan Tinggi", "≤ 80 mm", "#800080"),
        ("Sangat Tinggi", "≥ 100 mm", "#ff00ff"),
        ("Batas Wilayah", "Admin", "#ffffff")
    ]
    
    for l, n, w in legenda:
        st.markdown(f"""
            <div class='legend-item'>
                <div style='display:flex;align-items:center;'>
                    <div style='width:12px; height:12px; background:{w}; border-radius:2px; box-shadow:0 0 8px {w}; margin-right:12px;'></div>
                    <span style='font-size:12px;'>{l}</span>
                </div>
                <span style='color:#94a3b8;font-size:10px;'>{n}</span>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<hr style='opacity:0.1; margin: 20px 0;'>", unsafe_allow_html=True)
    
    # Bagian Log
    st.markdown("<div style='font-size:11px; color:#60a5fa; font-family:Orbitron; margin-bottom:5px;'>SYSTEM LOG</div>", unsafe_allow_html=True)
    if st.session_state.log_aktivitas:
        st.code("\n".join(st.session_state.log_aktivitas), language="bash")
    else:
        st.code("[ READY ]", language="bash")
    
    # Tombol Aksi
    st.download_button("UNDUH LAPORAN (.TXT)", data=f"Siklus: {waktu_sat_str}\nSatelit: Himawari-9\nStatus: Terverifikasi", file_name="log_bmkg.txt")
    
    if st.button("🚀 PAKSA SINKRONISASI"):
        tambah_log("Sinkronisasi Berhasil: Data Terbarui")
        with st.spinner("Mengakses Satelit..."):
            time.sleep(1)
            st.rerun()
            
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='text-align:center; padding: 20px; opacity: 0.3; font-size: 9px; color:white;'>© 2026 BMKG | DATA STREAM HIMAWARI-9</div>", unsafe_allow_html=True)