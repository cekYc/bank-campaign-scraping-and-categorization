<div align="center">

# 🏦 Bank Campaign Scraper & Categorizer

**Türk bankalarının kredi kartı kampanyalarını otomatik toplayan, akıllı kategorize eden ve kişiselleştirilmiş fırsatlar sunan platform.**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[Türkçe](#-özellikler) | [English](#-features)

<img src="https://raw.githubusercontent.com/cekYc/bank-campaign-scraping-and-categorization/main/docs/screenshot.png" alt="Screenshot" width="800">

</div>

---

## 🎯 Proje Hakkında

Bu proje, Türkiye'deki büyük bankaların kredi kartı kampanyalarını **web scraping** ile otomatik olarak toplar, **AI tabanlı kategorileme** sistemi ile sınıflandırır ve kullanıcılara **kişiselleştirilmiş kampanya önerileri** sunar.

### Desteklenen Bankalar

| Banka | Kart | Durum |
|-------|------|-------|
| Akbank | Axess | ✅ Aktif |
| Garanti BBVA | Bonus | ✅ Aktif |
| İş Bankası | Maximum | ✅ Aktif |
| Yapı Kredi | World | ✅ Aktif |
| DenizBank | Bonus | ✅ Aktif |
| Alternatif Bank | - | ✅ Aktif |
| Anadolubank | - | ✅ Aktif |

---

## ✨ Özellikler

- 🔍 **Otomatik Tarama**: Playwright ile 7 bankadan kampanya çekme
- 🧠 **Akıllı Kategorileme**: 20 kategori, 1000+ marka, ağırlıklı puanlama sistemi
- 💳 **Kişisel Cüzdan**: Kartlarınızı ekleyin, size özel kampanyaları görün
- 🔐 **Güvenli Giriş**: JWT tabanlı kimlik doğrulama
- 🌙 **Dark Mode**: Göz yormayan karanlık tema
- 📱 **Responsive**: Mobil uyumlu modern arayüz
- 🔔 **Toast Bildirimleri**: Anlık geri bildirimler
- 🔎 **Gelişmiş Filtreler**: Banka, kategori, sıralama

---

## 🚀 Hızlı Başlangıç

### Gereksinimler

- Python 3.9+
- MySQL 8.0+
- Git

### Kurulum

```bash
# 1. Projeyi klonlayın
git clone https://github.com/cekYc/bank-campaign-scraping-and-categorization.git
cd bank-campaign-scraping-and-categorization

# 2. Virtual environment oluşturun
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate     # Windows

# 3. Kurulum scriptini çalıştırın
python setup.py
```

Setup scripti otomatik olarak:
- ✅ Python paketlerini yükler
- ✅ MySQL veritabanını oluşturur
- ✅ Tabloları hazırlar
- ✅ Başlangıç verilerini yükler
- ✅ Playwright tarayıcılarını kurar

### Çalıştırma

```bash
# API'yi başlatın
python start_api.py

# Başka bir terminalde frontend'i başlatın
cd frontend
python -m http.server 3000
```

🌐 **API**: http://localhost:8000  
🖥️ **Frontend**: http://localhost:3000  
📚 **Swagger Docs**: http://localhost:8000/docs

---

## 📁 Proje Yapısı

```
bank-campaign-scraping-and-categorization/
├── 📂 api/                    # FastAPI REST API
│   ├── main.py               # Ana API dosyası
│   └── schemas.py            # Pydantic şemaları
│
├── 📂 core/                   # Çekirdek modüller
│   ├── config.py             # Yapılandırma ayarları
│   ├── models.py             # SQLAlchemy modelleri
│   ├── security.py           # JWT ve şifreleme
│   ├── seed.py               # Başlangıç verileri
│   └── categorizer.py        # 🧠 Akıllı kategorileme
│
├── 📂 scrapers/               # Banka scraperları
│   ├── base_scraper.py       # Temel scraper sınıfı
│   ├── akbank.py             # Akbank (Axess)
│   ├── garanti.py            # Garanti (Bonus)
│   ├── isbank.py             # İş Bankası (Maximum)
│   ├── yapi_kredi.py         # Yapı Kredi (World)
│   ├── denizbank.py          # DenizBank
│   ├── alternatif_bank.py    # Alternatif Bank
│   └── anadolubank.py        # Anadolubank
│
├── 📂 frontend/               # Web arayüzü
│   ├── index.html            # Ana sayfa
│   ├── styles.css            # Modern CSS
│   └── app.js                # JavaScript
│
├── 🔧 setup.py                # Kurulum scripti
├── 🚀 start_api.py            # API başlatıcı
├── 🔄 run_all.py              # Tüm scraperları çalıştır
├── 🏦 scrape_bank.py          # Tek banka scraper
├── 🧹 clean_data.py           # Veritabanı temizleyici
├── 📋 requirements.txt        # Python bağımlılıkları
├── ⚙️ .env.example            # Örnek çevre değişkenleri
└── 📄 LICENSE                 # MIT Lisansı
```

---

## 🔧 Kullanım

### Kampanya Tarama

```bash
# Tüm bankaları tara
python run_all.py

# Tek bir bankayı tara
python scrape_bank.py akbank
python scrape_bank.py garanti
python scrape_bank.py isbank

# Mevcut bankaları listele
python scrape_bank.py --list
```

### API Endpointleri

| Endpoint | Method | Açıklama |
|----------|--------|----------|
| `/register` | POST | Yeni kullanıcı kaydı |
| `/token` | POST | Giriş yap, token al |
| `/campaigns` | GET | Tüm kampanyaları listele |
| `/campaigns/count` | GET | Kampanya sayısı |
| `/categories` | GET | Tüm kategoriler |
| `/wallet/my-campaigns` | GET | Cüzdana özel kampanyalar |
| `/wallet/add` | POST | Cüzdana kart ekle |
| `/wallet/remove` | POST | Cüzdandan kart çıkar |
| `/wallet/cards` | GET | Cüzdandaki kartlar |
| `/cards` | GET | Tüm kartları listele |
| `/banks/sorted` | GET | Bankaları kampanya sayısına göre sırala |

---

## 🧠 Kategorileme Sistemi

Akıllı kategorileme sistemi **ağırlıklı puanlama** kullanır:

| Kaynak | Puan |
|--------|------|
| Marka Eşleşmesi | 2.0 |
| Regex Pattern | 1.5 |
| Anahtar Kelime | 1.0 |

### 20 Kategori

`Market` `Akaryakıt` `Giyim` `Elektronik` `Restoran` `Seyahat` `E-Ticaret` `Kozmetik` `Sağlık` `Eğitim` `Eğlence` `Ev & Yaşam` `Otomotiv` `Finans` `Telekomünikasyon` `Spor` `Çocuk & Bebek` `Kitap & Kırtasiye` `Pet Shop` `Diğer`

### 1000+ Desteklenen Marka

Migros, CarrefourSA, BİM, A101, Trendyol, Hepsiburada, LC Waikiki, Koton, MediaMarkt, Apple, Samsung, Opet, Shell, BP, THY, Pegasus, Netflix, Spotify ve daha fazlası...

---

## ⚙️ Yapılandırma

`.env` dosyasını düzenleyerek ayarları değiştirebilirsiniz:

```env
# Veritabanı
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=kampanya_db

# Güvenlik
SECRET_KEY=your_super_secret_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=60

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

---

## 🧪 Test Kullanıcısı

Varsayılan test kullanıcısı:
- **Email**: `ben@test.com`
- **Şifre**: `123456`

---

## 🐛 Sorun Giderme

<details>
<summary><b>MySQL bağlantı hatası</b></summary>

```bash
# MySQL servisini kontrol edin
sudo systemctl status mysql

# .env dosyasındaki ayarları doğrulayın
cat .env
```
</details>

<details>
<summary><b>Playwright hatası</b></summary>

```bash
# Tarayıcıları yükleyin
playwright install chromium
```
</details>

<details>
<summary><b>Import hatası</b></summary>

```bash
# Proje dizininde olduğunuzdan emin olun
cd /path/to/bank-campaign-scraping-and-categorization
python -c "from core.models import Campaign; print('OK')"
```
</details>

---

## 🤝 Katkıda Bulunma

Katkılarınızı bekliyoruz! Detaylar için [CONTRIBUTING.md](CONTRIBUTING.md) dosyasına bakın.

1. 🍴 Fork'layın
2. 🌿 Feature branch oluşturun (`git checkout -b feature/yeni-banka`)
3. 💾 Commit'leyin (`git commit -am 'Yeni banka eklendi'`)
4. 📤 Push'layın (`git push origin feature/yeni-banka`)
5. 🔃 Pull Request açın

---

## 📜 Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır.

---

## 🙏 Teşekkürler

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Playwright](https://playwright.dev/) - Browser automation
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python SQL toolkit

---

<div align="center">

**⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!**

[🐛 Bug Report](https://github.com/cekYc/bank-campaign-scraping-and-categorization/issues) · [💡 Feature Request](https://github.com/cekYc/bank-campaign-scraping-and-categorization/issues)

Made with ❤️ in Turkey

</div>
