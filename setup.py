#!/usr/bin/env python3
"""
🏦 Kampanya Cüzdanı - Kurulum ve Başlatma Script'i
Projeyi ilk kez çalıştırmadan önce bu script'i kullanın.
"""
import subprocess
import sys
import os

# Proje ana dizinine geç
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_DIR)
sys.path.insert(0, PROJECT_DIR)
# Windows: emojili çıktı yönlendirilince (dosya/pipe) çökmesin
sys.stdout.reconfigure(encoding="utf-8")

def run_command(command, description):
    """Komut çalıştır ve sonucu göster"""
    print(f"\n{'='*50}")
    print(f"🔄 {description}")
    print(f"{'='*50}")
    result = subprocess.run(command)
    if result.returncode != 0:
        print(f"⚠️ Uyarı: {description} tamamlanırken bir sorun olabilir.")
    return result.returncode

def check_mysql():
    """MySQL bağlantısını kontrol et"""
    try:
        import mysql.connector
        from core.config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_PORT
        
        # Önce veritabanı olmadan bağlan
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        cursor = conn.cursor()
        
        # Veritabanını oluştur (yoksa)
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        print(f"✅ MySQL bağlantısı başarılı! ({DB_HOST}:{DB_PORT})")
        print(f"✅ Veritabanı '{DB_NAME}' hazır.")
        
        cursor.close()
        conn.close()
        return True
    except ImportError:
        print("❌ mysql-connector-python yüklü değil. 'pip install mysql-connector-python' komutunu çalıştırın.")
        return False
    except Exception as e:
        print(f"❌ MySQL Hatası: {e}")
        print("💡 .env dosyasındaki veritabanı ayarlarını kontrol edin.")
        return False

def setup_database():
    """Veritabanı tablolarını ve seed verilerini oluştur"""
    print("\n📦 Veritabanı tabloları oluşturuluyor...")
    
    try:
        from core.models import create_tables
        create_tables()
        print("✅ Tablolar oluşturuldu!")
    except Exception as e:
        print(f"❌ Tablo oluşturma hatası: {e}")
        return False
    
    print("\n🌱 Başlangıç verileri (seed) yükleniyor...")
    try:
        from core.seed import seed_database
        seed_database()
        print("✅ Seed verileri yüklendi!")
    except Exception as e:
        print(f"❌ Seed hatası: {e}")
        return False
    
    return True

def install_playwright():
    """Playwright browser'larını kur"""
    print("\n🎭 Playwright browser'ları kontrol ediliyor...")
    result = subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                          capture_output=True, text=True)
    if result.returncode == 0:
        print("✅ Playwright hazır!")
    else:
        print("⚠️ Playwright browser kurulumu için: 'playwright install chromium' komutunu çalıştırın.")

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     💰 KAMPANYA CÜZDANI - KURULUM SIHIRBAZI 💰           ║
    ╠═══════════════════════════════════════════════════════════╣
    ║  Bu script aşağıdaki işlemleri yapacak:                   ║
    ║  1. Python bağımlılıklarını kontrol et                    ║
    ║  2. MySQL veritabanını hazırla                            ║
    ║  3. Tabloları oluştur                                     ║
    ║  4. Başlangıç verilerini yükle                            ║
    ║  5. Playwright'ı kur (scraping için)                      ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    input("Devam etmek için ENTER'a basın...")
    
    # 1. Bağımlılıkları yükle
    print("\n📚 Python paketleri kontrol ediliyor...")
    if run_command([sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "-q"],
                   "Bağımlılıklar yükleniyor") != 0:
        print("\n❌ Python paketleri yüklenemedi. Yukarıdaki pip hatasını kontrol edin.")
        return
    
    # 2. MySQL kontrol
    if not check_mysql():
        print("\n❌ MySQL bağlantısı kurulamadı. Lütfen:")
        print("   1. MySQL servisinin çalıştığından emin olun")
        print("   2. .env dosyasındaki ayarları kontrol edin")
        return
    
    # 3. Database setup
    if not setup_database():
        print("\n❌ Veritabanı kurulumu başarısız oldu.")
        return
    
    # 4. Playwright
    install_playwright()
    
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     🎉 KURULUM TAMAMLANDI! 🎉                             ║
    ╠═══════════════════════════════════════════════════════════╣
    ║                                                           ║
    ║  🚀 API'yi başlatmak için:                                ║
    ║     python start_api.py                                   ║
    ║                                                           ║
    ║  🔍 Kampanya taramak için:                                ║
    ║     python run_all.py                                     ║
    ║                                                           ║
    ║  🌐 Frontend için index.html dosyasını açın               ║
    ║     veya bir web sunucusu ile servis edin                 ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

if __name__ == "__main__":
    main()
