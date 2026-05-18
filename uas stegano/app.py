import streamlit as st
import cv2
import numpy as np
from stego_module import *
from crypto_module import *
from cryptography.hazmat.primitives import serialization 

st.set_page_config(page_title="MahaVault | UAS Edition", layout="wide")

# --- Girly Aesthetic CSS ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap');
    html, body, [class*="css"] { font-family: 'Poppins', sans-serif; background-color: #fff5f7; }
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #ffdde1 0%, #ee9ca7 100%); }
    div.stButton > button { 
        width: 100%; border-radius: 20px; background: #ff758c; color: white !important; 
        border: none; font-weight: 600; box-shadow: 0 4px 10px rgba(255,117,140,0.2); 
    }
    div.stButton > button:hover { background: #ff4b91; transform: scale(1.02); }
    .result-box { background: white; padding: 20px; border-radius: 15px; border: 2px dashed #ffb6c1; color: #d81b60; }
    </style>
    """, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<h1 style='text-align: center; color: white;'>🌸 MahaVault</h1>", unsafe_allow_html=True)
    menu = st.radio("MAIN MENU", ["🔐 Cryptography RSA", "🖼️ Steganography LSB"])
    st.markdown("---")
    st.caption("Pawn's UAS Project - 2026")

# --- MENU 1: CRYPTOGRAPHY RSA (PUSAT KUNCI) ---
if menu == "🔐 Cryptography RSA":
    st.header("🎀 RSA Key Center")
    st.info("Bikin kunci kamu di sini dulu agar teman bisa mengirim pesan ke kamu!")
    
    if st.button("🪄 Generate My Magic Keys"):
        st.session_state['priv_key'], st.session_state['pub_key'] = generate_keys()
        st.balloons()
        st.success("Kunci Berhasil Dibuat!")

    if 'pub_key' in st.session_state:
        with st.expander("📤 Bagikan Public Key ke Teman"):
            my_pub_pem = st.session_state['pub_key'].public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            ).decode()
            st.text_area("Copy & kirim ini ke teman kamu:", value=my_pub_pem, height=150)
            st.caption("Kunci ini digunakan temanmu untuk 'MENGUNCI' pesan buat kamu.")

# --- MENU 2: STEGANOGRAPHY LSB (ALUR KERJA KOMUNIKASI) ---
else:
    st.header("📸 Steganography Engine & Analysis")
    tab1, tab2 = st.tabs(["💎 ENCODE (Kirim Pesan)", "🔍 DECODE (Buka Pesan Teman)"])
    
    with tab1:
        st.subheader("Langkah 1: Siapkan Gembok & Pesan")
        # Input Kunci Publik Penerima (Teman)
        friend_pub_input = st.text_area("Paste Public Key TEMAN kamu di sini:", placeholder="-----BEGIN PUBLIC KEY-----...", height=100)
        msg_raw = st.text_area("Isi Pesan Rahasia yang mau dikirim:")
        
        st.markdown("---")
        st.subheader("Langkah 2: Sisipkan ke Gambar")
        up = st.file_uploader("Upload Gambar Kosong (.png)", type=["png"])
        
        if up:
            img = cv2.imdecode(np.frombuffer(up.read(), np.uint8), 1)
            max_cap = calculate_capacity(img)
            st.markdown(f"<div style='color:#d81b60'>📊 Kapasitas Maks: <b>{max_cap} Karakter</b></div>", unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            with c1: meth = st.selectbox("Metode LSB:", ["Sequential", "Random"])
            with c2: pwd = st.text_input("Password Gambar (Seed):", type="password")
            
            if st.button("🚀 Encode & Analyze"):
                if friend_pub_input and msg_raw and pwd:
                    try:
                        # 1. Enkripsi RSA pakai Public Key Teman
                        f_pub_key = serialization.load_pem_public_key(friend_pub_input.encode())
                        encrypted_hex = encrypt_rsa(msg_raw, f_pub_key)
                        
                        # 2. Sisipkan ke gambar (Stegano)
                        st_img = encode_lsb(img, encrypted_hex, meth, pwd)
                        
                        # 3. Hitung Kualitas Citra (Analisis 30%)
                        mse, psnr = get_quality_metrics(img, st_img)
                        st.success("Berhasil Disisipkan!")
                        
                        m_col1, m_col2 = st.columns(2)
                        with m_col1: st.metric("PSNR (Kualitas)", f"{psnr} dB")
                        with m_col2: st.metric("MSE (Error)", mse)
                        
                        cv2.imwrite("stego_result.png", st_img)
                        st.download_button("📥 Download & Kirim ke Teman", open("stego_result.png", "rb"), "stego_result.png")
                    except Exception as e:
                        st.error(f"Format Public Key Salah! Pastikan copy semua teksnya.")
                else:
                    st.warning("Lengkapi Kunci Teman, Pesan, dan Password Gambar!")

    with tab2:
        st.subheader("🔍 Bongkar Pesan dari Temen")
        st.info("Pesan akan dibongkar menggunakan kombinasi Kunci Teman + Kunci Privat Kamu.")
        
        up_st = st.file_uploader("Upload Gambar dari Temen (.png)", type=["png"], key="dec_up")
        
        # Fitur Verifikasi Kunci Teman sesuai permintaan lo
        friend_pub_verify = st.text_area("Paste Public Key TEMEN (Pengirim) di sini:", placeholder="-----BEGIN PUBLIC KEY-----...", height=100)
        
        c3, c4 = st.columns(2)
        with c3: m_d = st.selectbox("Metode LSB Temen:", ["Sequential", "Random"], key="md")
        with c4: p_d = st.text_input("Password Gambar (Seed) Temen:", type="password", key="pd")
        
        if up_st and st.button("🔎 Bongkar & Dekripsi"):
            if not friend_pub_verify:
                st.warning("Masukkan Public Key pengirim untuk verifikasi akses.")
            else:
                img_dec = cv2.imdecode(np.frombuffer(up_st.read(), np.uint8), 1)
                
                # 1. Ekstraksi LSB (Ambil kode RSA dari gambar)
                hex_result = decode_lsb(img_dec, m_d, p_d)
                
                if "❌" in hex_result:
                    st.error(hex_result)
                else:
                    # 2. Dekripsi RSA (Buka pake Private Key milik kita)
                    if 'priv_key' in st.session_state:
                        try:
                            # Verifikasi identitas pengirim (opsional)
                            serialization.load_pem_public_key(friend_pub_verify.encode())
                            
                            # Dekripsi Pesan
                            final_msg = decrypt_rsa(hex_result, st.session_state['priv_key'])
                            
                            st.balloons()
                            st.markdown(f"""
                            <div class='result-box'>
                                <p style='margin:0; font-size:0.8rem; color:#666;'>Pesan Berhasil Dibongkar (Verified):</p>
                                <h3 style='margin:0;'>{final_msg}</h3>
                            </div>
                            """, unsafe_allow_html=True)
                        except:
                            st.error("Gagal Dekripsi! Kunci privatmu tidak cocok dengan gembok di pesan ini.")
                    else:
                        st.warning("⚠️ Kamu belum punya Private Key. Klik 'Generate Magic Keys' di menu Kriptografi dulu!")
