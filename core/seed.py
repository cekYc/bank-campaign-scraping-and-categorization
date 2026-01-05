import sys
import os

# --- IMPORT HATASI ÇÖZÜMÜ ---
# Bu kod bloğu, python'a "Benim proje ana klasörüm bir üst dizindir" der.
# Böylece hem 'core.models' hem de 'models' diyerek çağırsan hata almazsın.
current_dir = os.path.dirname(os.path.abspath(__file__)) # core klasörü
parent_dir = os.path.dirname(current_dir) # bank klasörü (ana klasör)
sys.path.append(parent_dir)
# -----------------------------

from sqlalchemy.orm import sessionmaker
from core.models import engine, Bank, Card, Category, Base

# Tabloları oluştur (Eğer yoksa)
Base.metadata.create_all(bind=engine)

# Session oluşturucu
Session = sessionmaker(bind=engine)
session = Session()

def seed_database():
    print("🌱 Veritabanı tohumlanıyor (Seeding)...")

    # --- 1. KATEGORİLERİ EKLE ---
    categories = [
        "Market", "Akaryakıt", "Giyim", "Elektronik", 
        "Restoran", "Seyahat", "E-Ticaret", "Kozmetik",
        "Sağlık", "Eğitim", "Eğlence", "Ev & Yaşam",
        "Otomotiv", "Finans", "Telekomünikasyon", "Spor",
        "Çocuk & Bebek", "Kitap & Kırtasiye", "Pet Shop", "Diğer"
    ]

    for cat_name in categories:
        exists = session.query(Category).filter_by(name=cat_name).first()
        if not exists:
            new_cat = Category(name=cat_name, keywords=cat_name.lower())
            session.add(new_cat)
            print(f"📦 Kategori eklendi: {cat_name}")

    # --- 2. BANKALAR VE KARTLAR ---
    # Eski yapını korudum ve Alternatif Bank'ı ekledim
    bank_data = {
        "Garanti BBVA": {
            "slug": "garanti",
            "website": "https://www.bonus.com.tr",
            "cards": ["Bonus", "Bonus Genç", "Miles&Smiles", "Shop&Fly", "American Express"]
        },
        "İş Bankası": {
            "slug": "is-bankasi",
            "website": "https://www.maximum.com.tr",
            "cards": ["Maximum", "Maximiles", "Maximum Genç"]
        },
        "Yapı Kredi": {
            "slug": "yapi-kredi",
            "website": "https://www.worldcard.com.tr",
            "cards": ["World", "Crystal", "Adios", "Play"]
        },
        "Akbank": {
            "slug": "akbank",
            "website": "https://www.axess.com.tr",
            "cards": ["Axess", "Wings", "Free"]
        },
        # --- YENİ EKLENEN BANKA ---
        "Alternatif Bank": {
            "slug": "alternatif-bank",
            "website": "https://www.alternatifbank.com.tr",
            "cards": ["Alternatif Bonus"] # Onların bonus özellikli kartı
        },
        "Anadolubank": {
            "slug": "anadolubank",
            "website": "https://www.anadolubank.com.tr",
            "cards": ["Worldcard"] # Anadolubank, Yapı Kredi World altyapısını kullanır
        },
        "DenizBank": {
            "slug": "denizbank",
            "website": "https://www.denizbank.com",
            "cards": ["Deniz Bonus", "Deniz Kart"] 
        }
    }

    print("\n🏦 Bankalar ve Kartlar kontrol ediliyor...")
    
    for bank_name, data in bank_data.items():
        # Bankayı kontrol et veya ekle
        bank = session.query(Bank).filter_by(slug=data["slug"]).first()
        if not bank:
            bank = Bank(name=bank_name, slug=data["slug"], website=data["website"])
            session.add(bank)
            session.commit() # ID oluşması için commit şart
            print(f"✅ Banka eklendi: {bank_name}")
        else:
            print(f"ℹ️ Mevcut Banka: {bank_name}")
        
        # Kartları ekle
        for card_name in data["cards"]:
            card_exists = session.query(Card).filter_by(name=card_name, bank_id=bank.id).first()
            if not card_exists:
                new_card = Card(name=card_name, bank=bank)
                session.add(new_card)
                print(f"  -> 💳 Kart eklendi: {card_name}")

    session.commit()
    session.close()
    print("\n🎉 --- İŞLEM BAŞARIYLA TAMAMLANDI! ---")

if __name__ == "__main__":
    seed_database()