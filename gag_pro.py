import requests
import time
import json

# --- KONFIGURASI UTAMA ---

# URL API DARI gagstock.gleeze.com
GAME_API_URL = "https://gagstock.gleeze.com/grow-a-garden" 

# GANTI DENGAN URL WEBHOOK DISCORD ANDA
DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/1403489470560469086/MmcftNw5xubup-7UTz-55fz1_aW6USeYeciPheFP3H-4QWNVx0GmROYaNEuqy_vFEcRX" 

# [BARU] KONFIGURASI ITEM UNTUK DILACAK
# Anda bisa menambah/mengubah daftar item di sini.
# Nama kategori (e.g., "seed", "gear") HARUS SAMA dengan nama kunci di data API.
# Tulis semua nama item dalam huruf kecil.
ITEMS_TO_TRACK = {
    "seed": [
        "carrot"
    ],
    "gear": [
        "golden shovel", 
        "golden watering can",
        "diamond shovel"
    ],
    "weather": [
        "meteor shower",
        "rainbow rain"
    ],
    # Untuk merchant, biasanya kita hanya ingin tahu jika dia muncul.
    # API mungkin memiliki item bernama "Traveling Merchant" di dalam kategori "merchant".
    "merchant": [
        "traveling merchant"
    ]
}

# Variabel untuk menyimpan item yang sudah dinotifikasi agar tidak ada notif berulang
# Formatnya sekarang: { "kategori:namaitem", "kategori:namaitemlain" }
notified_items = set()

def send_discord_notification(category, item_name, item_emoji):
    """Mengirim pesan notifikasi yang lebih dinamis ke Discord."""
    # Menentukan emoji default jika dari API tidak ada
    emoji_map = {
        "seed": "🌱",
        "gear": "🛠️",
        "weather": "☀️",
        "merchant": "💰"
    }
    emoji = item_emoji if item_emoji else emoji_map.get(category, "⭐")
    
    message = (
        f"🚨 **Update di Grow a Garden!** 🚨\n\n"
        f"**Kategori:** {category.title()}\n"
        f"**Item:** {emoji} **{item_name.title()}**\n\n"
        f"Segera cek gamenya!"
    )
    
    payload = {
        "content": message,
        "username": "GAG Universal Notifier"
    }
    
    try:
        response = requests.post(DISCORD_WEBHOOK_URL, json=payload)
        response.raise_for_status()
        print(f"Notifikasi untuk '{category}: {item_name}' berhasil dikirim.")
    except requests.exceptions.RequestException as e:
        print(f"Gagal mengirim notifikasi: {e}")

def check_for_updates():
    """Memeriksa semua kategori yang didefinisikan di ITEMS_TO_TRACK."""
    print(f"Mengecek data dari {GAME_API_URL}...")
    try:
        response = requests.get(GAME_API_URL, timeout=15)
        response.raise_for_status()
        
        api_data = response.json().get("data", {})
        if not api_data:
            print("Struktur data utama 'data' tidak ditemukan di API response.")
            return

        current_items_in_shop = set()

        # Loop untuk setiap kategori yang ingin kita lacak (seed, gear, dll.)
        for category, tracked_items in ITEMS_TO_TRACK.items():
            # Mengambil daftar item dari API untuk kategori saat ini
            category_data = api_data.get(category, {}).get("items", [])
            
            if not category_data:
                continue # Lanjut ke kategori berikutnya jika kategori ini kosong di API

            for item in category_data:
                item_name = item.get("name", "").lower()
                
                # Kunci unik untuk item ini (e.g., "seed:meteor seed")
                unique_item_key = f"{category}:{item_name}"
                current_items_in_shop.add(unique_item_key)
                
                # Cek jika item ini perlu dilacak DAN belum pernah dinotifikasi
                if item_name in tracked_items and unique_item_key not in notified_items:
                    print(f"FOUND! -> Kategori: {category.title()}, Item: {item_name.title()}")
                    send_discord_notification(category, item.get("name"), item.get("emoji"))
                    notified_items.add(unique_item_key) # Tandai sudah dinotifikasi

        # Membersihkan daftar notifikasi jika item sudah tidak ada di toko
        items_to_remove = notified_items - current_items_in_shop
        for item_key in items_to_remove:
            print(f"Item '{item_key}' sudah tidak ada, menghapus dari daftar notifikasi.")
            notified_items.remove(item_key)

    except requests.exceptions.RequestException as e:
        print(f"Gagal mengambil data dari API: {e}")
    except json.JSONDecodeError:
        print("Gagal mem-parsing data JSON dari API.")
    except Exception as e:
        print(f"Terjadi error yang tidak terduga: {e}")


# --- LOOP UTAMA ---
if __name__ == "__main__":
    print("Bot Notifikasi Universal Grow a Garden Dimulai.")
    print("Memantau kategori:", ", ".join(ITEMS_TO_TRACK.keys()))
    while True:
        check_for_updates()
        # Mengecek setiap 3 menit (180 detik)
        sleep_duration = 180 
        print(f"Pengecekan selesai. Menunggu {int(sleep_duration / 60)} menit...")
        time.sleep(sleep_duration)