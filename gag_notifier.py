import requests
import time
import json

# --- KONFIGURASI ---

# URL API SPESIFIK DARI gagstock.gleeze.com
GAME_API_URL = "https://gagstock.gleeze.com/grow-a-garden" 

# GANTI DENGAN URL WEBHOOK DISCORD ANDA
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1403489470560469086/MmcftNw5xubup-7UTz-55fz1_aW6USeYeciPheFP3H-4QWNVx0GmROYaNEuqy_vFEcRX" 

# DAFTAR SEED YANG INGIN ANDA LACAK (tulis dalam huruf kecil)
# Anda bisa menambahkan item lain, misalnya "meteor seed", "alien seed", dll.
SEEDS_TO_TRACK = ["bamboo","mango","carrot"]

# --- LOGIKA SKRIP ---

# Variabel untuk menyimpan item yang sudah dinotifikasi agar tidak ada notif berulang
notified_items = set()

def send_discord_notification(item_name, item_emoji):
    """Mengirim pesan notifikasi ke Discord."""
    # Menggunakan emoji dari API jika tersedia, jika tidak, pakai emoji default
    emoji = item_emoji if item_emoji else "🌱"
    
    message = f"🚨 **Seed Langka Tersedia!** 🚨\n\n{emoji} **{item_name.title()}** sekarang ada di toko Grow a Garden!"
    
    payload = {
        "content": message,
        "username": "GAG Stock Bot" # Nama bot di Discord
    }
    
    try:
        response = requests.post(DISCORD_WEBHOOK_URL, json=payload)
        response.raise_for_status()
        print(f"Notifikasi untuk '{item_name}' berhasil dikirim.")
    except requests.exceptions.RequestException as e:
        print(f"Gagal mengirim notifikasi: {e}")

def check_for_new_items():
    """Memeriksa API gagstock dan mencari seed yang dilacak."""
    print(f"Mengecek stok dari {GAME_API_URL}...")
    try:
        response = requests.get(GAME_API_URL, timeout=15)
        response.raise_for_status()
        
        data = response.json()
        
        # Mengambil daftar seed dari struktur data yang benar
        # data -> data -> seed -> items
        seed_list = data.get("data", {}).get("seed", {}).get("items", [])
        
        if not seed_list:
            print("Tidak ada data seed yang ditemukan saat ini.")
            return

        current_seeds_in_shop = set()

        for item in seed_list:
            item_name = item.get("name", "").lower()
            current_seeds_in_shop.add(item_name)
            
            # Cek jika nama item ada di daftar lacak DAN belum pernah dinotifikasi
            if item_name in SEEDS_TO_TRACK and item_name not in notified_items:
                print(f"FOUND! -> {item_name.title()}")
                send_discord_notification(item.get("name"), item.get("emoji"))
                notified_items.add(item_name) # Tandai sebagai sudah dinotifikasi

        # Membersihkan daftar notifikasi jika seed sudah tidak ada di toko
        # Ini memastikan Anda akan dapat notifikasi lagi jika seed itu muncul kembali nanti
        items_to_remove = notified_items - current_seeds_in_shop
        for item in items_to_remove:
            print(f"'{item.title()}' sudah tidak ada di toko, menghapus dari daftar notifikasi.")
            notified_items.remove(item)

    except requests.exceptions.RequestException as e:
        print(f"Gagal mengambil data dari API: {e}")
    except json.JSONDecodeError:
        print("Gagal mem-parsing data JSON. Mungkin API sedang down atau format berubah.")

# --- LOOP UTAMA ---
if __name__ == "__main__":
    print("Bot Notifikasi Grow a Garden Dimulai.")
    print(f"Melacak seed: {', '.join(SEEDS_TO_TRACK)}")
    while True:
        check_for_new_items()
        # API ini sepertinya diperbarui setiap beberapa menit. 
        # Mengecek setiap 3 menit (180 detik) adalah interval yang baik.
        sleep_duration = 180 
        print(f"Pengecekan selesai. Menunggu {sleep_duration / 60} menit...")
        time.sleep(sleep_duration)