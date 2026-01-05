import sys
import os
from datetime import datetime

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

# Yeni modelimizi (CampaignArchive) de ekledik
from core.models import session, Bank, Campaign, Category, CampaignArchive

class BaseScraper:
    def __init__(self, bank_slug):
        self.session = session
        self.bank = self.session.query(Bank).filter_by(slug=bank_slug).first()
        # Bu tarama oturumunda bulduğumuz linkleri burada tutacağız
        self.found_urls = [] 
        
        if not self.bank:
            print(f"HATA: '{bank_slug}' bankası bulunamadı!")

    def save_campaign(self, title, description, url, image_url, start_date=None, end_date=None):
        if not self.bank: return

        # Bulduğumuz URL'yi listeye not et (Silinmemesi için işaretle)
        if url:
            self.found_urls.append(url)

        title = title.strip()
        
        # Zaten var mı?
        exists = self.session.query(Campaign).filter_by(title=title, bank_id=self.bank.id).first()
        if exists:
            # Varsa güncelle (belki resmi değişmiştir)
            if image_url and image_url != exists.image_url:
                exists.image_url = image_url
                self.session.commit()
            return

        # Yoksa ekle
        if not start_date: start_date = datetime.now().date()

        new_campaign = Campaign(
            title=title[:255],
            description=description,
            url=url,
            bank_id=self.bank.id,
            start_date=start_date,
            end_date=end_date,
            image_url=image_url
        )
        try:
            self.session.add(new_campaign)
            self.session.commit()
            print(f"✅ Eklendi: {title[:30]}...")
        except Exception as e:
            self.session.rollback()
            print(f"❌ Veritabanı Hatası: {e}")

    def finish_scraping(self):
        """
        BU FONKSİYON SİHİRLİDİR! 
        Sitede artık olmayan kampanyaları tespit eder ve arşive taşır.
        """
        if not self.bank or not self.found_urls:
            print("⚠️ Tarama verisi yok veya banka bulunamadı, temizlik yapılmadı.")
            return

        print("\n🧹 --- TEMİZLİK ZAMANI ---")
        
        # 1. Bu bankanın veritabanındaki TÜM aktif kampanyalarını getir
        db_campaigns = self.session.query(Campaign).filter_by(bank_id=self.bank.id).all()
        
        deleted_count = 0
        for camp in db_campaigns:
            # Eğer veritabanındaki kampanya, az önce taradığımız listede YOKSA -> SİLİNMİŞTİR
            if camp.url not in self.found_urls:
                try:
                    # A. Arşive kopyala
                    archive_entry = CampaignArchive(
                        original_id=camp.id,
                        title=camp.title,
                        bank_name=self.bank.name,
                        url=camp.url
                    )
                    self.session.add(archive_entry)
                    
                    # B. Ana tablodan sil
                    self.session.delete(camp)
                    deleted_count += 1
                    print(f"🗑️ Arşivlendi: {camp.title[:30]}...")
                
                except Exception as e:
                    print(f"Hata (Arşivleme): {e}")
                    self.session.rollback()

        self.session.commit()
        if deleted_count > 0:
            print(f"✅ Toplam {deleted_count} eski kampanya arşive taşındı.")
        else:
            print("✅ Veritabanı güncel, silinecek kampanya yok.")
        print("-" * 40)

    def scrape(self):
        raise NotImplementedError("Bu metodun alt sınıflarda tanımlanması gerekir.")