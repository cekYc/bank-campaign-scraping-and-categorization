from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import datetime
from base_scraper import BaseScraper

class AlternatifBankScraper(BaseScraper):
    def __init__(self):
        super().__init__("alternatif-bank")

    def scrape(self):
        if not self.bank:
            print("❌ Alternatif Bank veritabanında bulunamadı!")
            return

        print(f"--- {self.bank.name} Taraması Başlıyor ---")
        
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False) # Görmek için False
            page = browser.new_page()
            
            try:
                url = "https://www.alternatifbank.com.tr/kampanyalar"
                print(f"Gidiliyor: {url}")
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # Biraz aşağı kaydıralım (Ne olur ne olmaz)
                page.mouse.wheel(0, 3000)
                time.sleep(3)
                
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                # Tüm kampanya kartlarını seçiyoruz
                cards = soup.select("div.card-campaign")
                print(f"🔎 Sayfadaki Toplam Kart Sayısı: {len(cards)}")
                
                count = 0
                ignored_count = 0
                
                for item in cards:
                    try:
                        # --- KRİTİK FİLTRELEME ---
                        # Eğer class listesinde "passive" varsa, bu kampanya bitmiştir.
                        classes = item.get("class", [])
                        if "passive" in classes:
                            ignored_count += 1
                            continue # Döngüyü kır ve sıradakine geç

                        # 1. LINK
                        link_el = item.select_one("a")
                        if not link_el: continue
                        
                        link = link_el.get("href")
                        if not link: continue
                        
                        if not link.startswith("http"):
                            link = "https://www.alternatifbank.com.tr" + link

                        # 2. BAŞLIK
                        title = ""
                        title_el = item.select_one(".text h3")
                        if title_el:
                            title = title_el.get_text(strip=True)
                        else:
                            # Linkten başlık türetme (Yedek)
                            img = item.select_one("img")
                            if img and img.get("alt"):
                                title = img.get("alt")
                        
                        if not title: continue

                        # 3. RESİM
                        image_url = None
                        img_el = item.select_one("figure img")
                        if img_el:
                            raw_src = img_el.get("src")
                            if raw_src:
                                if not raw_src.startswith("http"):
                                    # Alternatif bank resim yolu bazen "uploads/..." şeklinde
                                    if raw_src.startswith("/"):
                                        image_url = "https://www.alternatifbank.com.tr" + raw_src
                                    else:
                                        image_url = "https://www.alternatifbank.com.tr/" + raw_src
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
                        print(f"Hata: {e}")
                        continue

                print(f"🎉 İşlem Bitti! {count} aktif kampanya eklendi.")
                print(f"🗑️ {ignored_count} adet süresi dolmuş ('passive') kampanya elendi.")

            except Exception as e:
                print(f"Genel Hata: {e}")
                if 'browser' in locals():
                    browser.close()
            
            # Temizlik ve Arşivleme
            self.finish_scraping()

if __name__ == "__main__":
    bot = AlternatifBankScraper()
    bot.scrape()