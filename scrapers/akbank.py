from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import datetime
import re
from base_scraper import BaseScraper

class AkbankScraper(BaseScraper):
    def __init__(self):
        super().__init__("akbank")

    def scrape(self):
        if not self.bank:
            print("❌ Akbank veritabanında bulunamadı!")
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Hybrid Mod) ---")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            try:
                url = "https://www.axess.com.tr/kampanyalar"
                print(f"Gidiliyor: {url}")
                page.goto(url, timeout=90000, wait_until="domcontentloaded")
                
                # Çerez uyarısını kapat
                try:
                    page.click("#cookie-accept", timeout=3000)
                except:
                    pass

                print("Kampanyalar yükleniyor (Scroll + Tıkla)...")
                
                # --- AKILLI DÖNGÜ ---
                # Hem scroll yapacağız hem butona basacağız
                previous_height = 0
                
                for i in range(50): # 50 deneme (Yeterince uzun)
                    try:
                        # 1. Önce iyice aşağı kaydır (Otomatik yükleme tetiklensin)
                        page.mouse.wheel(0, 5000)
                        time.sleep(2) # Yüklenmesi için bekle
                        
                        # 2. Buton var mı diye kontrol et (Senin verdiğin sınıf: .moreButton)
                        # Görünürse tıkla, görünmezse sadece scroll'a devam et
                        load_more = page.locator(".moreButton")
                        
                        if load_more.count() > 0 and load_more.first.is_visible():
                            print(f"🖱️ {i+1}. kez 'Daha Fazlasını Göster' butonuna tıklanıyor...")
                            load_more.first.click(force=True)
                            time.sleep(3)
                        else:
                            # Buton yoksa belki sadece scroll yetiyordur.
                            # Sayfa boyutu değişmediyse bitmiştir.
                            current_height = page.evaluate("document.body.scrollHeight")
                            if current_height == previous_height:
                                # Son bir şans daha verelim, belki geç yükleniyordur
                                time.sleep(2)
                                current_height = page.evaluate("document.body.scrollHeight")
                                if current_height == previous_height:
                                    print("✅ Sayfa sonuna gelindi (Yükseklik değişmiyor).")
                                    break
                            
                            previous_height = current_height
                            print(f"🔄 {i+1}. Scroll yapıldı, devam ediliyor...")

                    except Exception as e:
                        print(f"⚠️ Döngü uyarısı: {e}")
                        # Hata olsa bile devam etmeye çalış
                        continue
                
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                # Kartları seç (.campaingBox yazım hatasına dikkat)
                cards = soup.select(".campaingBox")
                
                print(f"🔎 İncelenecek Kart Sayısı: {len(cards)}")
                
                count = 0
                for item in cards:
                    try:
                        # 1. LINK ALMA
                        link_el = item.select_one(".textArea a.dLink")
                        if not link_el: continue
                        
                        link = link_el.get("href")
                        if not link: continue
                        
                        if not link.startswith("http"):
                            link = "https://www.axess.com.tr" + link

                        # 2. BAŞLIK ALMA
                        title = ""
                        title_el = item.select_one(".textArea p")
                        if title_el:
                            title = title_el.get_text(strip=True)
                        
                        if not title or len(title) < 5:
                            slug = link.split("/")[-1]
                            title = slug.replace("-", " ").title()

                        # 3. RESİM ALMA
                        image_url = None
                        img_el = item.select_one(".imgArea img")
                        if img_el:
                            raw_src = img_el.get("src")
                            if raw_src:
                                if not raw_src.startswith("http"):
                                    image_url = "https://www.axess.com.tr" + raw_src
                                else:
                                    image_url = raw_src

                        # KAYDET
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

            self.finish_scraping()

if __name__ == "__main__":
    bot = AkbankScraper()
    bot.scrape()