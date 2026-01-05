# 🤝 Katkıda Bulunma Rehberi

Öncelikle, bu projeye katkıda bulunmayı düşündüğünüz için teşekkür ederiz! 🎉

## 📋 İçindekiler

- [Davranış Kuralları](#-davranış-kuralları)
- [Nasıl Katkıda Bulunabilirim?](#-nasıl-katkıda-bulunabilirim)
- [Geliştirme Ortamı](#-geliştirme-ortamı)
- [Kod Standartları](#-kod-standartları)
- [Commit Mesajları](#-commit-mesajları)
- [Pull Request Süreci](#-pull-request-süreci)

---

## 📜 Davranış Kuralları

Bu proje, herkesin katkıda bulunabileceği açık ve kapsayıcı bir ortam sunmayı hedefler. Lütfen:

- Saygılı ve yapıcı olun
- Farklı görüşlere açık olun
- Yardımcı eleştiriler sunun
- Topluluk odaklı düşünün

---

## 🚀 Nasıl Katkıda Bulunabilirim?

### 🐛 Bug Raporlama

Bug bulduğunuzda:

1. [Issues](https://github.com/cekYc/bank-campaign-scraping-and-categorization/issues) sayfasını kontrol edin (belki zaten raporlanmıştır)
2. Yeni issue açın ve şunları belirtin:
   - Bug'ın açık bir açıklaması
   - Tekrarlama adımları
   - Beklenen davranış
   - Gerçekleşen davranış
   - Ekran görüntüleri (varsa)
   - Sistem bilgileri (OS, Python sürümü, vb.)

### 💡 Yeni Özellik Önerisi

1. Issue açın ve önerinizi detaylı açıklayın
2. Kullanım senaryolarını belirtin
3. Mümkünse mockup veya örnek kod ekleyin

### 🏦 Yeni Banka Ekleme

Yeni bir banka scraper'ı eklemek isterseniz:

1. `scrapers/base_scraper.py`'yi inceleyin
2. Yeni dosya oluşturun: `scrapers/yeni_banka.py`
3. `BaseScraper` sınıfından türetin
4. `core/seed.py`'ye banka bilgilerini ekleyin
5. Test edin ve PR açın

### 🧠 Kategorileme İyileştirme

Kategorileme sistemini iyileştirmek için:

1. `core/categorizer.py`'yi inceleyin
2. Yeni markalar veya anahtar kelimeler ekleyin
3. Test edin: `python core/categorizer.py`
4. False positive'lere dikkat edin

---

## 🔧 Geliştirme Ortamı

### Kurulum

```bash
# Repo'yu fork'layın ve klonlayın
git clone https://github.com/YOUR_USERNAME/bank-campaign-scraping-and-categorization.git
cd bank-campaign-scraping-and-categorization

# Virtual environment
python -m venv venv
source venv/bin/activate

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Playwright tarayıcılarını yükleyin
playwright install chromium
```

### Veritabanı

```bash
# MySQL'de veritabanı oluşturun
mysql -u root -p -e "CREATE DATABASE kampanya_db_dev CHARACTER SET utf8mb4;"

# .env dosyasını düzenleyin
cp .env.example .env
# DB_NAME=kampanya_db_dev
```

### Test

```bash
# Kategorileme testi
python core/categorizer.py

# API testi
python -c "from api.main import app; print('API OK')"

# Scraper testi (dikkat: gerçek istekler yapar)
python scrape_bank.py akbank --test
```

---

## 📝 Kod Standartları

### Python

- **PEP 8** kurallarına uyun
- **Type hints** kullanın
- **Docstring** yazın
- Maximum satır uzunluğu: **100 karakter**

```python
def calculate_score(text: str, rules: dict) -> float:
    """
    Kampanya metnine puan hesaplar.
    
    Args:
        text: Kampanya başlığı veya açıklaması
        rules: Kategori kuralları
        
    Returns:
        Hesaplanan puan (0.0 - 100.0 arası)
    """
    score = 0.0
    # ... kod
    return score
```

### JavaScript

- **ES6+** syntax kullanın
- **const/let** tercih edin (var değil)
- **camelCase** isimlendirme

### CSS

- **CSS Custom Properties** kullanın
- **BEM** metodolojisine uyun
- Mobile-first yaklaşım

---

## 💬 Commit Mesajları

[Conventional Commits](https://www.conventionalcommits.org/) formatını kullanın:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

### Tipler

| Tip | Açıklama |
|-----|----------|
| `feat` | Yeni özellik |
| `fix` | Bug düzeltme |
| `docs` | Dokümantasyon |
| `style` | Kod formatı (fonksiyonellik değişmez) |
| `refactor` | Kod yeniden yapılandırma |
| `test` | Test ekleme/düzeltme |
| `chore` | Build, config değişiklikleri |

### Örnekler

```bash
feat(scraper): add QNB Finansbank scraper
fix(categorizer): prevent false positives for 'et' keyword
docs(readme): add installation instructions
style(frontend): format CSS with prettier
refactor(api): simplify campaign query logic
```

---

## 🔃 Pull Request Süreci

1. **Fork** yapın ve **feature branch** oluşturun
   ```bash
   git checkout -b feature/yeni-ozellik
   ```

2. **Değişikliklerinizi yapın** ve test edin

3. **Commit'leyin**
   ```bash
   git add .
   git commit -m "feat(scope): açıklama"
   ```

4. **Push'layın**
   ```bash
   git push origin feature/yeni-ozellik
   ```

5. **Pull Request açın**
   - Değişiklikleri detaylı açıklayın
   - İlgili issue'ları referans gösterin (`Closes #123`)
   - Ekran görüntüleri ekleyin (UI değişikliklerinde)

### PR Checklist

- [ ] Kod çalışıyor ve test edildi
- [ ] Commit mesajları kurallara uygun
- [ ] Dokümantasyon güncellendi (gerekiyorsa)
- [ ] Breaking change varsa belirtildi

---

## 🏆 Katkıda Bulunanlar

Tüm katkıda bulunanlara teşekkürler! 

<!-- ALL-CONTRIBUTORS-LIST:START -->
<!-- ALL-CONTRIBUTORS-LIST:END -->

---

## ❓ Sorular?

Herhangi bir sorunuz varsa:

- [Discussions](https://github.com/cekYc/bank-campaign-scraping-and-categorization/discussions) açın
- Issue oluşturun

Katkılarınız için teşekkürler! 🙏
