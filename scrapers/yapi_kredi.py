from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import datetime
import re
from base_scraper import BaseScraper

class YapiKrediScraper(BaseScraper):
    def __init__(self):
        super().__init__("yapi-kredi")

    def scrape(self):
        if not self.bank:
            print("❌ Yapı Kredi veritabanında bulunamadı!")
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Tıklamalı Mod) ---")
        
        with sync_playwright() as p:
            # İşlemi görmek için headless=False yapıyoruz
            browser = p.chromium.launch(headless=False)
            page = browser.new_page()
            
            try:
                url = "https://www.worldcard.com.tr/kampanyalar"
                print(f"Gidiliyor: {url}")
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # --- BUTON TIKLAMA DÖNGÜSÜ ---
                print("Kampanyalar yükleniyor...")
                
                # Maksimum 30 kere denesin (Sonsuz döngüye girmesin)
                for i in range(30):
                    try:
                        # Sayfanın altına in ki buton görünür olsun
                        page.mouse.wheel(0, 1000)
                        time.sleep(1) 
                        
                        # .show-more sınıfına sahip butonu ara
                        load_more_btn = page.locator(".show-more")
                        
                        # Buton var mı ve görünür mü?
                        if load_more_btn.is_visible():
                            print(f"🖱️ {i+1}. kez 'Daha Fazla Göster' butonuna tıklanıyor...")
                            load_more_btn.click()
                            # Tıkladıktan sonra yeni içeriklerin gelmesi için bekle
                            time.sleep(3) 
                        else:
                            print("✅ Artık 'Daha Fazla Göster' butonu yok, hepsi yüklendi.")
                            break
                    except Exception as e:
                        print(f"⚠️ Tıklama döngüsü bitti: {e}")
                        break
                
                # Tüm içerik yüklendi, HTML'i alalım
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                # Kartları seç
                cards = []
                # Bootstrap kolonları içinde kampanya arıyoruz
                for div in soup.select("div.col-lg-4, div.col-md-6"):
                    # İçinde 'last-day' veya kampanya linki olanları al
                    if div.select_one(".last-day") or div.select_one("a[href*='/kampanyalar/']"):
                        cards.append(div)
                
                print(f"🔎 İncelenecek Kart Sayısı: {len(cards)}")
                
                count = 0
                for item in cards:
                    try:
                        # 1. LINK
                        link_el = item.select_one("a")
                        if not link_el: continue
                        
                        link = link_el.get("href")
                        if not link or "katil" in link: continue 
                        
                        if not link.startswith("http"):
                            link = "https://www.worldcard.com.tr" + link

                        # 2. TARİH (Son Gün...)
                        end_date = None
                        last_day_el = item.select_one(".last-day p")
                        if last_day_el:
                            date_text = last_day_el.get_text(strip=True)
                            match = re.search(r"(\d{2}\.\d{2}\.\d{4})", date_text)
                            if match:
                                date_str = match.group(1)
                                end_date = datetime.datetime.strptime(date_str, "%d.%m.%Y").date()

                        # 3. BAŞLIK
                        title = ""
                        # last-day sınıfı olmayan <p> etiketlerine bak
                        desc_p = item.select_one("p:not(.last-day p)") 
                        if desc_p:
                            title = desc_p.get_text(strip=True)
                        
                        if not title:
                            img = item.select_one("img")
                            if img and img.get("alt"):
                                title = img.get("alt")[:255]

                        # 4. RESİM
                        image_url = None
                        img_el = item.select_one("img")
                        if img_el:
                            raw_src = img_el.get("src")
                            if raw_src:
                                if not raw_src.startswith("http"):
                                    image_url = "https://www.worldcard.com.tr" + raw_src
                                else:
                                    image_url = raw_src

                        # KAYDET
                        if title and link:
                            self.save_campaign(
                                title=title,
                                description=title,
                                url=link,
                                image_url=image_url,
                                end_date=end_date
                            )
                            count += 1
                            if count % 20 == 0:
                                print(f"✅ {count} kampanya işlendi...")

                    except Exception:
                        continue

                print(f"🎉 İşlem Bitti! Toplam {count} kampanya eklendi.")

            except Exception as e:
                print(f"Genel Hata: {e}")
                if 'browser' in locals():
                    browser.close()

            self.finish_scraping()

if __name__ == "__main__":
    bot = YapiKrediScraper()
    bot.scrape()