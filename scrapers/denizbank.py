from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time
import datetime
import re
from base_scraper import BaseScraper

class DenizBankScraper(BaseScraper):
    def __init__(self):
        super().__init__("denizbank")

    def scrape(self):
        if not self.bank:
            print("❌ DenizBank veritabanında bulunamadı!")
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Anti-Redirect Mod) ---")
        
        with sync_playwright() as p:
            # Tarayıcıyı başlat
            browser = p.chromium.launch(headless=False)
            
            # --- KRİTİK AYARLAR ---
            # Siteyi mobil sanmaması için 1920x1080 ekran ve gerçek User-Agent veriyoruz.
            page = browser.new_page(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            
            try:
                # Sonuna / koymak bazen yönlendirmeyi kırar
                url = "https://www.denizbank.com/kampanyalar/"
                print(f"Gidiliyor: {url}")
                
                # Yönlendirmeyi beklememek için domcontentloaded kullanıyoruz
                page.goto(url, timeout=60000, wait_until="domcontentloaded")
                
                # 2 saniye bekle ve URL'yi kontrol et
                time.sleep(2)
                current_url = page.url
                print(f"Şu anki adres: {current_url}")

                if "mobil-deniz" in current_url:
                    print("⚠️ Yine yönlendirme oldu! Zorla geri dönülüyor...")
                    # Eğer yine atarsa, daha spesifik bir alt sayfaya gitmeyi dene (Genelde alt sayfalar yönlendirmez)
                    # Bonus kart kampanyaları sayfasına direkt gidelim
                    safe_url = "https://www.denizbank.com/kampanyalar/kart-kampanyalari"
                    print(f"Alternatif Rota: {safe_url}")
                    page.goto(safe_url, timeout=60000, wait_until="domcontentloaded")

                # --- Çerez Uyarısı Varsa Kapat ---
                try:
                    page.click(".cookie-popup-close", timeout=2000)
                except:
                    pass

                print("Sayfa taranıyor...")
                
                # --- SCROLL DÖNGÜSÜ ---
                last_height = page.evaluate("document.body.scrollHeight")
                for _ in range(10): 
                    page.mouse.wheel(0, 5000)
                    time.sleep(2)
                    new_height = page.evaluate("document.body.scrollHeight")
                    if new_height == last_height:
                        break
                    last_height = new_height
                    print("🔄 İçerik yükleniyor...")
                
                content = page.content()
                browser.close()
                
                soup = BeautifulSoup(content, "html.parser")
                
                # Kart Seçimi
                cards = soup.select(".box.box-image")
                print(f"🔎 Bulunan Potansiyel Kart Sayısı: {len(cards)}")
                
                count = 0
                today = datetime.date.today()

                for item in cards:
                    try:
                        # Gereksiz kutuları ele (İçinde link veya tarih olmayanlar)
                        if not item.select_one(".box-link") and not item.select_one(".last-day"):
                            continue

                        # 1. LINK
                        link_el = item.select_one(".box-link")
                        if not link_el: link_el = item.select_one("a[href*='/kampanya']")
                        
                        if not link_el: continue
                        link = link_el.get("href")
                        
                        # Filtre: Dijital bankacılık linklerini atla
                        if not link or "/dijital-bankacilik/" in link: continue
                        
                        if not link.startswith("http"):
                            link = "https://www.denizbank.com" + link

                        # 2. BAŞLIK
                        title = ""
                        title_el = item.select_one(".box-title")
                        if title_el:
                            title = title_el.get_text(strip=True)
                        
                        if not title: continue
                        
                        # Filtre: Başlıkta yasaklı kelimeler
                        ignore_words = ["Şifre", "Parola", "QR", "MobilDeniz", "Dijital Onay", "TL Yükleme"]
                        if any(w in title for w in ignore_words) and "kampanya" not in title.lower():
                            continue

                        # 3. RESİM
                        image_url = None
                        img_el = item.select_one("img")
                        if img_el:
                            raw_src = img_el.get("data-src") or img_el.get("src")
                            if raw_src and "base64" not in raw_src:
                                if not raw_src.startswith("http"):
                                    image_url = "https://www.denizbank.com" + raw_src
                                else:
                                    image_url = raw_src

                        # 4. TARİH
                        end_date = None
                        last_day_el = item.select_one(".last-day")
                        if last_day_el:
                            day_text = last_day_el.get_text(strip=True)
                            match = re.search(r"(\d+)\s*Gün", day_text, re.IGNORECASE)
                            if match:
                                days_left = int(match.group(1))
                                end_date = today + datetime.timedelta(days=days_left)

                        self.save_campaign(
                            title=title,
                            description=title,
                            url=link,
                            image_url=image_url,
                            end_date=end_date
                        )
                        count += 1
                        
                    except Exception:
                        continue

                print(f"🎉 İşlem Bitti! {count} gerçek kampanya eklendi.")

            except Exception as e:
                print(f"Genel Hata: {e}")
                if 'browser' in locals():
                    browser.close()
            
            self.finish_scraping()

if __name__ == "__main__":
    bot = DenizBankScraper()
    bot.scrape()