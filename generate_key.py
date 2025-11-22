import requests
import json
import os

# --- Konfigurasi ---
APIKEY_GENERATOR_URL = "http://10.12.120.43:8787/apikey"
TELEGRAM_USERNAME = "justrenatta" 
OTP_ABSEN = "048143" # Ganti dengan OTP absen saat ini yang valid
# --------------------

def generate_llm_api_key(username: str, otp: str):
    """Memanggil endpoint generator API Key."""
    
    print(f"Mencoba mendapatkan API Key untuk: {username} dengan OTP: {otp}")

    # Payload yang dikirim ke generator
    payload = {
        "username": username,
        # INI PERBAIKAN: Mengganti 'otp_absen' menjadi 'otp'
        "otp": otp 
    }
    
    try:
        response = requests.post(APIKEY_GENERATOR_URL, json=payload)
        response.raise_for_status() # Akan memicu error untuk status 4xx/5xx
        
        data = response.json()
        
        # --- Asumsi Struktur Respons ---
        # Coba ambil kunci dari berbagai field umum
        api_key = data.get("api_key") or data.get("token") or data.get("key")
        
        if api_key:
            print("\n✅ API Key berhasil didapatkan!")
            print("-------------------------------------------------")
            print(f"Key Anda: {api_key}")
            print("-------------------------------------------------")
            
            # Opsional: Tulis ke file .env secara otomatis
            try:
                with open(".env", "a") as f:
                    f.write(f"\nLLM_API_KEY=\"{api_key}\"\n")
                print("\nKey juga telah ditambahkan ke file .env.")
            except Exception as e:
                print(f"\n⚠️ Gagal menulis ke .env: {e}")
            
            return api_key
        else:
            print("\n❌ Gagal mendapatkan API Key. Kunci tidak ditemukan di respons:")
            print(json.dumps(data, indent=2))
            return None
            
    except requests.exceptions.HTTPError as e:
        print(f"\n❌ Error HTTP ({response.status_code}): OTP atau Username mungkin salah/kadaluarsa.")
        try:
            # Coba cetak pesan error dari server jika tersedia
            print("Pesan Server:", response.json())
        except:
            print("Respons Server:", response.text)
        return None
        
    except requests.RequestException as e:
        print(f"\n❌ Error koneksi: Pastikan URL {APIKEY_GENERATOR_URL} dapat diakses.")
        print(e)
        return None

if __name__ == "__main__":
    generate_llm_api_key(TELEGRAM_USERNAME, OTP_ABSEN)