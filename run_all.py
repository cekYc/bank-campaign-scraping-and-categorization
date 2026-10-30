#!/usr/bin/env python3
"""
🏦 Tüm Banka Scraper'larını Çalıştır
"""
import os
import subprocess
import sys
import time

# Proje ana dizinine geç
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_DIR)
sys.path.insert(0, PROJECT_DIR)
# Windows: emojili çıktı yönlendirilince (dosya/pipe) çökmesin
sys.stdout.reconfigure(encoding="utf-8")

def run_script(script_path):
    print(f"\n{'='*60}")
    print(f"🚀 BAŞLATILIYOR: {script_path}")
    print(f"{'='*60}")
    
    # Liste olarak verince yolda boşluk olsa da (ör. C:\Program Files) sorun çıkmaz
    exit_code = subprocess.run([sys.executable, script_path]).returncode
    
    if exit_code != 0:
        print(f"❌ HATA: {script_path} çalışırken bir sorun oluştu! (Kod: {exit_code})")
    else:
        print(f"✅ TAMAMLANDI: {script_path}")
    
    time.sleep(2) # Bankalar arası nefes al

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     💰 BANKA KAMPANYA TARAMA OPERASYONU 💰                ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    # 1. Temizlik (İstersen açabilirsin ama mevcutları siler)
    # run_script("clean_data.py") 
    
    # 2. Banka Scraper'ları (Sırasıyla)
    scrapers = [
        "scrapers/garanti.py",
        "scrapers/isbank.py",
        "scrapers/yapi_kredi.py",
        "scrapers/akbank.py",
        "scrapers/alternatif_bank.py",
        "scrapers/anadolubank.py",
        "scrapers/denizbank.py",
    ]
    
    for scraper in scrapers:
        if os.path.exists(scraper):
            run_script(scraper)
        else:
            print(f"⚠️ {scraper} bulunamadı, atlanıyor...")
    
    # 3. Yapay Zeka (Kategorizör)
    print("\n🧠 --- YAPAY ZEKA (KATEGORİZÖR) ÇALIŞIYOR --- 🧠")
    run_script("core/categorizer.py")
    
    print(f"""
    ╔═══════════════════════════════════════════════════════════╗
    ║     🎉 MÜKEMMEL! TÜM VERİLER GÜNCELLENDİ. 🎉              ║
    ╚═══════════════════════════════════════════════════════════╝
    """)