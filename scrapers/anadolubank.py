from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import datetime
from base_scraper import BaseScraper

class AnadoluBankScraper(BaseScraper):
    def __init__(self):
        super().__init__("anadolubank")

    def scrape(self):
        if not self.bank:
            print("❌ Anadolubank veritabanında bulunamadı!")
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Full Mod) ---")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            try:
                url = "https://www.anadolubank.com.tr/kampanyalar"
                print(f"Gidiliyor: {url}")
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # --- SONSUZ SCROLL DÖNGÜSÜ ---
                print("Tüm kampanyalar yükleniyor (Sonuna kadar gidilecek)...")
                
                last_height = page.evaluate("document.body.scrollHeight")
                
                while True:
                    # Sayfanın en altına güçlü bir kaydırma yap
                    page.mouse.wheel(0, 10000) 
                    time.sleep(3) # Yüklenmesi için bekle
                    
                    new_height = page.evaluate("document.body.scrollHeight")
                    
                    if new_height == last_height:
                        # Yükseklik değişmediyse, belki internet yavaştır, bir şans daha ver
                        print("⏳ Bekleniyor...")
                        time.sleep(3)
                        new_height = page.evaluate("document.body.scrollHeight")
                        
                        if new_height == last_height:
                            print("✅ Sayfa sonuna ulaşıldı (Artık yüklenen yeni bir şey yok).")
                            break
                    
                    last_height = new_height
                    print("🔄 Yeni içerik yüklendi, devam ediliyor...")
                
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                cards = soup.select(".kampanyaWrapper")
                print(f"🔎 Bulunan Kart Sayısı: {len(cards)}")
                
                count = 0
                for item in cards:
                    try:
                        # 1. LINK
                        link_el = item.select_one("a.link")
                        if not link_el: continue
                        
                        link = link_el.get("href")
                        if not link: continue
                        
                        if not link.startswith("http"):
                            link = "https://www.anadolubank.com.tr" + link

                        # 2. BAŞLIK
                        title = ""
                        title_el = item.select_one(".kampanyaTitle")
                        if title_el:
                            title = title_el.get_text(strip=True)
                        else:
                            img_alt = item.select_one(".kampanyaImg")
                            if img_alt: title = img_alt.get("alt")
                        
                        if not title: continue

                        # 3. RESİM
                        image_url = None
                        img_el = item.select_one(".kampanyaImg")
                        if img_el:
                            image_url = img_el.get("src")
                            if image_url and not image_url.startswith("http"):
                                image_url = "https://www.anadolubank.com.tr" + image_url

                        self.save_campaign(
                            title=title,
                            description=title,
                            url=link,
                            image_url=image_url
                        )
                        count += 1
                        
                    except Exception as e:
                        continue

                print(f"🎉 İşlem Bitti! Toplam {count} kampanya eklendi.")

            except Exception as e:
                print(f"Genel Hata: {e}")
                if 'browser' in locals():
                    browser.close()
            
            # Arşivleme
            self.finish_scraping()

if __name__ == "__main__":
    bot = AnadoluBankScraper()
    bot.scrape()