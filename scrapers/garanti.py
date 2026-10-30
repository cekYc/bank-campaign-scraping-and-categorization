from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
from datetime import date
from urllib.parse import urljoin
from base_scraper import BaseScraper

class GarantiScraper(BaseScraper):
    def __init__(self):
        super().__init__("garanti")

    def scrape(self):
        if not self.bank:
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Akıllı Mod) ---")
        
        with sync_playwright() as p:
            # Yine görsel modda açalım, ne yaptığını gör.
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            try:
                url = "https://www.bonus.com.tr/kampanyalar"
                print(f"Gidiliyor: {url}")
                
                # Sayfaya git ve bekle
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # Garanti'nin "Daha Fazla Göster" butonu varsa veya lazy load için scroll
                print("Sayfa kaydırılıyor...")
                for _ in range(5):
                    page.mouse.wheel(0, 1500)
                    time.sleep(1) # Yüklenmesi için bekle
                
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                # --- Garanti BBVA Tarama Bloğu (Final Düzeltme) ---
                import datetime

                today = datetime.date.today().isoformat()
                campaigns = []

                cards = soup.select(".campaign-box")
                print(f"🔎 İncelenecek Kart Sayısı: {len(cards)}")

                for i, item in enumerate(cards):
                    try:
                        # İlk 'a' etiketi favori butonu olduğu için, 'direct' sınıfına sahip olanı arıyoruz.
                        link_element = item.select_one("a.direct")
                        
                        # Eğer .direct ile bulamazsa, içinde 'href' olan herhangi bir a etiketini bulsun (yedek plan)
                        if not link_element:
                            link_element = item.select_one("a[href]")

                        if not link_element:
                            continue
                            
                        link = link_element.get("href")
                        if link:
                            # urljoin "../kampanyalar/x" gibi göreli linkleri de doğru birleştirir
                            link = urljoin(url, link)

                        # 2. BAŞLIK ALMA
                        title_element = item.select_one(".campaign-box__title")
                        if title_element:
                            # Ayraç olmadan iç etiketlerdeki metinler bitişik geliyor ("fiyatına6 taksit")
                            title = title_element.get_text(" ", strip=True)
                        else:
                            title = "Başlıksız Kampanya"

                        # 3. RESİM ALMA
                        img_tag = item.select_one(".campaign-box__image")
                        image_url = None
                        
                        if img_tag:
                            raw_img = img_tag.get("data-src") or img_tag.get("src")
                            if not raw_img:
                                source_tag = item.select_one("source")
                                if source_tag:
                                    raw_img = source_tag.get("data-srcset") or source_tag.get("srcset")

                            if raw_img:
                                raw_img = raw_img.strip().split(" ")[0]
                                if raw_img.startswith("/"):
                                    image_url = "https://www.bonus.com.tr" + raw_img
                                else:
                                    image_url = raw_img

                        # 4. LİSTEYE EKLEME
                        if link and title:
                            campaigns.append({
                                "title": title,
                                "description": title,
                                "url": link,
                                "image_url": image_url,
                                "start_date": today,
                                "bank_slug": "garanti",
                                "category_slug": "genel"
                            })
                            
                            if len(campaigns) <= 3:
                                print(f"✅ Örnek Eklendi: {title[:30]}... | Resim: {'VAR' if image_url else 'YOK'}")

                    except Exception:
                        continue

                print(f"🎉 İşlem Bitti! Toplam {len(campaigns)} kampanya başarıyla listeye alındı.")

                # Kampanyaları kaydet
                for camp in campaigns:
                     self.save_campaign(
                        title=camp["title"],
                        description=camp["description"],
                        url=camp["url"],
                        image_url=camp.get("image_url")
                     )

            except Exception as e:
                print(f"Genel Hata: {e}")
                if 'browser' in locals():
                    browser.close()

            self.finish_scraping()

if __name__ == "__main__":
    bot = GarantiScraper()
    bot.scrape()