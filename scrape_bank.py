#!/usr/bin/env python3
"""
🔍 Tek bir banka için scraper çalıştırıcı
Kullanım: python scrape_bank.py <banka_slug>
Örnek: python scrape_bank.py akbank
"""
import sys
import os

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_DIR)
sys.path.insert(0, PROJECT_DIR)
# Windows: emojili çıktı yönlendirilince (dosya/pipe) çökmesin
sys.stdout.reconfigure(encoding="utf-8")
# Scraper'lar "from base_scraper import ..." kullandığı için scrapers klasörü de yolda olmalı
sys.path.insert(0, os.path.join(PROJECT_DIR, "scrapers"))

AVAILABLE_BANKS = {
    "akbank": "scrapers.akbank.AkbankScraper",
    "garanti": "scrapers.garanti.GarantiScraper",
    "is-bankasi": "scrapers.isbank.IsBankScraper",
    "yapi-kredi": "scrapers.yapi_kredi.YapiKrediScraper",
    "alternatif-bank": "scrapers.alternatif_bank.AlternatifBankScraper",
    "anadolubank": "scrapers.anadolubank.AnadoluBankScraper",
    "denizbank": "scrapers.denizbank.DenizBankScraper",
}

def list_banks():
    print("\n📋 Mevcut bankalar:")
    for slug in AVAILABLE_BANKS.keys():
        print(f"   - {slug}")
    print()

def run_scraper(bank_slug):
    if bank_slug not in AVAILABLE_BANKS:
        print(f"❌ '{bank_slug}' bulunamadı!")
        list_banks()
        return
    
    print(f"\n🏦 {bank_slug.upper()} taraması başlıyor...")
    
    module_path, class_name = AVAILABLE_BANKS[bank_slug].rsplit(".", 1)
    
    try:
        import importlib
        module = importlib.import_module(module_path)
        scraper_class = getattr(module, class_name)
        scraper = scraper_class()
        scraper.scrape()
        print(f"\n✅ {bank_slug} taraması tamamlandı!")
    except Exception as e:
        print(f"❌ Hata: {e}")

def main():
    if len(sys.argv) < 2:
        print("Kullanım: python scrape_bank.py <banka_slug>")
        print("Örnek: python scrape_bank.py akbank")
        list_banks()
        return
    
    bank_slug = sys.argv[1].lower()
    
    if bank_slug == "--list":
        list_banks()
    elif bank_slug == "all":
        for slug in AVAILABLE_BANKS.keys():
            run_scraper(slug)
    else:
        run_scraper(bank_slug)

if __name__ == "__main__":
    main()
