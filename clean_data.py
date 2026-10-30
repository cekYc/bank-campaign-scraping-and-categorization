from core.models import session
from sqlalchemy import text

def clean_campaigns():
    print("🧹 Temizlik başlıyor...")
    try:
        # 1. Güvenlik kilidini aç (MySQL'e "Bana karışma" diyoruz)
        session.execute(text("SET FOREIGN_KEY_CHECKS = 0;"))
        
        # 2. Kampanyalar tablosunu tamamen boşalt
        session.execute(text("TRUNCATE TABLE campaigns;"))
        
        # 3. Ara tabloyu (kampanya-kart eşleşmelerini) de boşaltalım ki çöp kalmasın
        # (Tablo adı core/models.py'deki campaign_card_association ile aynı olmalı)
        try:
            session.execute(text("TRUNCATE TABLE campaign_card_relation;"))
        except:
            pass # Tablo yoksa sorun yok
            
        # 4. Güvenliği tekrar aç
        session.execute(text("SET FOREIGN_KEY_CHECKS = 1;"))
        session.commit()
        
        print("✅ Pırıl pırıl oldu! Tüm eski kampanyalar silindi.")
        
    except Exception as e:
        print(f"❌ Bir hata oldu: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == "__main__":
    clean_campaigns()