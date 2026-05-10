import streamlit as st
import pandas as pd
import time
import random
import plotly.express as px
from main import SatelliteSystem

# --- SAYFA AYARLARI ---
st.set_page_config(
    page_title="TURKSAT-6A SECURE COMMAND",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS İLE ARAYÜZÜ TANINMAZ HALE GETİRME (MODİFİYE) ---
st.markdown("""
    <style>
    /* Ana Arka Planı Simsiyah Yap */
    .stApp {
        background-color: #000000;
        background-image: radial-gradient(#1a1a1a 1px, transparent 1px);
        background-size: 20px 20px;
        color: #00ff41; /* Hacker Yeşili */
        font-family: 'Courier New', Courier, monospace; /* Terminal Fontu */
    }
    
    /* Sidebar (Sol Menü) Rengini Değiştir */
    section[data-testid="stSidebar"] {
        background-color: #111;
        border-right: 2px solid #00ff41;
    }
    
    /* Butonları Askeri Tarza Çevir */
    div.stButton > button {
        background-color: #000;
        color: #00ff41;
        border: 2px solid #00ff41;
        border-radius: 0px;
        font-family: 'Courier New', monospace;
        text-transform: uppercase;
        letter-spacing: 2px;
        transition: all 0.3s ease;
    }
    div.stButton > button:hover {
        background-color: #00ff41;
        color: #000;
        box-shadow: 0 0 15px #00ff41;
    }

    /* Tabloları Özelleştir */
    div[data-testid="stDataFrame"] {
        border: 1px solid #333;
    }
    
    /* Başlıkları Özelleştir */
    h1, h2, h3 {
        color: #fff !important;
        text-shadow: 0 0 10px #00ff41;
    }
    </style>
    """, unsafe_allow_html=True)

# --- SESSION STATE ---
if 'system' not in st.session_state:
    st.session_state.system = SatelliteSystem()

# --- BAŞLIK ALANI ---
col1, col2, col3 = st.columns([1, 6, 2])
with col1:
    st.markdown("## 🛰️")
with col2:
    st.title("TURKSAT-6A [SECURE LINK]")
    st.markdown("**STATUS:** <span style='color:green'>ONLINE</span> | **ENCRYPTION:** <span style='color:cyan'>AES-256-GCM</span>", unsafe_allow_html=True)
with col3:
    st.metric(label="SYSTEM UPTIME", value="99.9%", delta="Stable")

st.markdown("---")

# --- SOL MENÜ ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/924/924915.png", width=80)
    st.header("COMMAND CENTER")
    
    user_id = st.selectbox("OPERATOR ID", ["admin_01", "operator_05", "hacker_666"])
    
    st.info("Awaiting Input...")
    command = st.text_input("INPUT COMMAND CODE", "ADJUST_ORBIT_5_DEG")
    
    st.markdown("---")
    st.markdown("**DEVICE TELEMETRY**")
    device_id = st.text_input("DEVICE ID", "DEV-HQ-01")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        is_patched = st.checkbox("OS PATCHED", value=True)
    with col_s2:
        has_malware = st.checkbox("MALWARE?", value=False)
    
    st.markdown("---")
    
    if st.button(">> EXECUTE COMMAND"):
        request = {
            "user_id": user_id,
            "source_ip": "192.168.1.55" if user_id != "hacker_666" else "10.10.10.66",
            "device_id": device_id,
            "command": command,
            "device_health": {"os_patched": is_patched, "malware_detected": has_malware}
        }
        with st.spinner('ENCRYPTING PACKET...'):
            st.session_state.system.process_command(request)
            time.sleep(0.5)
        st.success("TRANSMISSION SENT")

    if st.button("!! INJECT RADIATION !!"):
        request = {
            "user_id": user_id,
            "source_ip": "192.168.1.10",
            "device_id": device_id,
            "command": "CRITICAL_ORBIT_UPDATE",
            "device_health": {"os_patched": True, "malware_detected": False}
        }
        st.session_state.system.process_command(request, scenario_type="RADIATION")
        st.error("ANOMALY INJECTED")

# --- ORTA EKRAN ---
# FARK YARATACAK KISIM: 3D Harita ve Grafikler

tab1, tab2, tab3 = st.tabs(["🌍 LIVE TRACKING", "📊 THREAT INTELLIGENCE", "📜 ENCRYPTED LEDGER"])

with tab1:
    # UYDULARIN YERİNİ GÖSTEREN FAKE HARİTA
    # Bu diğerlerinde kesinlikle olmayacak bir özellik
    st.subheader("ORBITAL POSITIONING SYSTEM")
    
    # Rastgele bir uydu konumu oluşturuyoruz
    lat = 39.9334 + (random.random() - 0.5) * 10
    lon = 32.8597 + (random.random() - 0.5) * 20
    
    map_data = pd.DataFrame({'lat': [lat], 'lon': [lon]})
    
    # Basit ama etkili harita
    st.map(map_data, zoom=3, size=20000, color='#00ff00')
    
    st.caption(f"CURRENT COORDINATES: LAT {lat:.4f} | LON {lon:.4f} | ALTITUDE: 35,786 km")

with tab2:
    try:
        df = pd.read_csv('satcom_logs.csv')
        
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("#### ATTACK VECTORS")
            # Karanlık tema uyumlu grafik
            fig_pie = px.pie(df, names='Status', hole=0.5, 
                             color_discrete_map={'SUCCESS':'#00ff00', 'BLOCKED_BY_ZTA':'#ff0000', 'INTEGRITY_FAIL':'#ffa500'})
            fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
            st.plotly_chart(fig_pie, use_container_width=True)
            
        with c2:
            st.markdown("#### SYSTEM LATENCY")
            success_df = df[df['Status'] == 'SUCCESS']
            if not success_df.empty:
                fig_bar = px.bar(success_df, x='User_ID', y='Latency(ms)', color='Latency(ms)')
                fig_bar.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
                st.plotly_chart(fig_bar, use_container_width=True)
            else:
                st.warning("NO DATA AVAILABLE")
    except:
        st.error("DATABASE OFFLINE. INITIATE FIRST COMMAND.")

with tab3:
    st.subheader("BLOCKCHAIN TRANSACTION LOGS")
    try:
        df = pd.read_csv('satcom_logs.csv')
        # Sadece son 5 işlemi göster ve ters çevir
        st.dataframe(df.iloc[::-1].head(10), use_container_width=True)
    except:
        st.write("LEDGER EMPTY")

# --- ALT KISIM (TERMINAL GÖRÜNÜMÜ) ---
st.markdown("---")
with st.expander("🖥️ SYSTEM KERNEL LOGS", expanded=True):
    st.code("""
    [SYSTEM] ZTA ENGINE: ACTIVE
    [SYSTEM] BLOCKCHAIN NODE: SYNCED (Peers: 12)
    [SYSTEM] AES-256 MODULE: READY
    [INFO] Listening on port 443...
    """, language="bash")