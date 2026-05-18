import cv2
import numpy as np

def calculate_capacity(img):
    """Menghitung kapasitas maksimal karakter (PDF Hal 19)"""
    total_bits = img.shape[0] * img.shape[1] * img.shape[2]
    max_bytes = (total_bits - 128) // 8 # Space untuk tag & delimiter
    return max_bytes

def get_quality_metrics(img1, img2):
    """Analisis MSE & PSNR (PDF Hal 3 & 4)"""
    mse = np.mean((img1.astype(np.float64) - img2.astype(np.float64)) ** 2)
    if mse == 0: return 0, 100
    psnr = 20 * np.log10(255.0 / np.sqrt(mse))
    return round(mse, 4), round(psnr, 2)

def encode_lsb(img, secret_msg, method="Sequential", seed_key=""):
    stego_flat = img.flatten().astype(np.int32)
    full_payload = f"[{seed_key}]{secret_msg}####"
    bits = np.unpackbits(np.frombuffer(full_payload.encode('utf-8', errors='ignore'), dtype=np.uint8))
    
    if len(bits) > len(stego_flat):
        return None

    indices = np.arange(len(stego_flat))
    if method == "Random":
        seed_int = sum(ord(c) * (i+1) for i, c in enumerate(seed_key)) % (2**32)
        rs = np.random.RandomState(seed_int)
        rs.shuffle(indices)
    
    stego_flat[indices[:len(bits)]] = (stego_flat[indices[:len(bits)]] & ~1) | bits
    return stego_flat.reshape(img.shape).astype(np.uint8)

def decode_lsb(img, method="Sequential", seed_key=""):
    flat_img = img.flatten()
    read_limit = min(1000000, len(flat_img)) # Limit baca bit
    
    indices = np.arange(len(flat_img))
    if method == "Random":
        seed_int = sum(ord(c) * (i+1) for i, c in enumerate(seed_key)) % (2**32)
        rs = np.random.RandomState(seed_int)
        rs.shuffle(indices)
    
    bits = flat_img[indices[:read_limit]] & 1
    raw_text = np.packbits(bits).tobytes().decode('utf-8', errors='ignore')
    
    tag = f"[{seed_key}]"
    if "####" in raw_text:
        clean = raw_text.split("####")[0]
        if clean.startswith(tag):
            return clean.replace(tag, "", 1)
    return "❌ ERROR: Seed salah atau pesan tidak ditemukan."