import os
import time
import undetected_chromedriver as uc
from bs4 import BeautifulSoup
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from base_scraper import BaseScraper

class IsBankScraper(BaseScraper):
    def __init__(self):
        super().__init__("is-bankasi")

    def scrape(self):
        if not self.bank:
            return

        print(f"--- {self.bank.name} Taraması Başlıyor (Undetected Mode) ---")
        
        # 1. Tarayıcı Ayarları
        # ChromeOptions tekrar kullanılamıyor, bu yüzden her denemede yenisini oluşturuyoruz
        def build_options():
            options = uc.ChromeOptions()
            # options.add_argument('--headless') # Debug için kapalı kalsın
            # Chrome yolu verilmezse undetected_chromedriver her işletim sisteminde kendisi bulur
            chrome_binary = os.getenv("CHROME_BINARY")
            if chrome_binary:
                options.binary_location = chrome_binary
            options.add_argument('--no-sandbox')
            options.add_argument('--disable-dev-shm-usage')
            return options

        print("Tarayıcı hazırlanıyor...")

        driver = None
        try:
            try:
                driver = uc.Chrome(options=build_options())
            except Exception as e:
                # Versiyon hatası olursa
                print(f"Tarayıcı ilk denemede açılamadı ({e}), tekrar deneniyor...")
                driver = uc.Chrome(options=build_options(), version_main=None)

            url = "https://www.maximum.com.tr/kampanyalar"
            print(f"Gidiliyor: {url}")
            driver.get(url)

            print("Site açıldı, elementler bekleniyor...")
            
            # İlk yükleme beklemesi
            WebDriverWait(driver, 30).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, ".card.shadow-lg"))
            )
            
            # --- GÜVENLİ SCROLL DÖNGÜSÜ (SONA KADAR GİT) ---
            print("Sayfa sonuna kadar kaydırılıyor (Bu biraz sürebilir)...")
            last_height = driver.execute_script("return document.body.scrollHeight")
            
            while True:
                # En alta in
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(3) # Yüklenmesi için bekle
                
                # Yeni yüksekliği al
                new_height = driver.execute_script("return document.body.scrollHeight")
                
                if new_height == last_height:
                    # Yükseklik değişmediyse sayfa bitmiştir
                    print("✅ Sayfa sonuna gelindi.")
                    break
                
                last_height = new_height
                print("🔄 Yükleniyor...")
            
            # HTML'i al
            content = driver.page_source
            driver.quit() # İşimiz bitti, kapatabiliriz
            
            # --- Parse İşlemi ---
            soup = BeautifulSoup(content, "html.parser")
            cards = soup.select(".card.shadow-lg")
            print(f"🔎 İncelenecek Kart Sayısı: {len(cards)}")

            for card in cards:
                try:
                    # Başlık
                    title_el = card.select_one(".uur-dskshow h3.card-text")
                    if not title_el:
                        title_el = card.select_one("h3.card-text")
                    
                    if not title_el: continue
                    title = title_el.text.strip()

                    # Link
                    link_el = card.select_one("a[href^='/kampanyalar']")
                    link = ""
                    if link_el:
                        link = link_el.get('href', '')
                        if link and not link.startswith("http"):
                            link = "https://www.maximum.com.tr" + link

                    # Resim
                    img_el = card.select_one("img.card-img-top")
                    image_url = ""
                    if img_el:
                        image_url = img_el.get('src') or ""
                        if image_url and not image_url.startswith("http"):
                            image_url = "https://www.maximum.com.tr" + image_url

                    self.save_campaign(
                        title=title,
                        description=title,
                        url=link,
                        image_url=image_url
                    )

                except Exception as e:
                    print(f"Kart hatası: {e}")
                    continue
            
            # --- KRİTİK NOKTA: TEMİZLİK ---
            # Artık tüm sayfayı taradığımıza emin olduğumuz için bunu güvenle çağırabiliriz.
            self.finish_scraping()

        except Exception as e:
            print(f"Genel Hata: {e}")
            try:
                if driver: driver.quit()
            except:
                pass

if __name__ == "__main__":
    bot = IsBankScraper()
    bot.scrape()