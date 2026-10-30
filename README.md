# Bank Campaign Scraper and Categorizer

A platform that automatically scrapes credit card campaigns from Turkish banks, categorizes them using AI-powered classification, and provides personalized campaign recommendations.

## Supported Banks

| Bank | Card | Status |
|------|------|--------|
| Akbank | Axess | Active |
| Garanti BBVA | Bonus | Active |
| Is Bankasi | Maximum | Active |
| Yapi Kredi | World | Active |
| DenizBank | Bonus | Active |
| Alternatif Bank | - | Active |
| Anadolubank | - | Active |

## Features

- **Automatic Scraping**: Web scraping with Playwright for 7 Turkish banks
- **Smart Categorization**: 20 categories, 1000+ brands, weighted scoring system
- **Personal Wallet**: Add your cards and see personalized campaigns
- **Secure Authentication**: JWT-based authentication
- **Dark Mode**: Eye-friendly dark theme
- **Responsive Design**: Mobile-friendly modern interface
- **Toast Notifications**: Real-time feedback
- **Advanced Filters**: Filter by bank, category, sorting options

## Requirements

- Python 3.9+
- MySQL 8.0+
- Google Chrome (used by the Is Bankasi scraper)
- Git

## Quick Start

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/cekYc/bank-campaign-scraping-and-categorization.git
cd bank-campaign-scraping-and-categorization

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows

# 3. Run the setup script
python setup.py
```

The setup script automatically:
- Installs Python packages
- Creates the MySQL database
- Sets up tables
- Loads initial data
- Installs Playwright browsers

### Running

```bash
# Start the API
python start_api.py

# In another terminal, start the frontend
cd frontend
python -m http.server 3000
```

- **API**: http://localhost:8000
- **Frontend**: http://localhost:3000
- **Swagger Docs**: http://localhost:8000/docs

## Project Structure

```
bank-campaign-scraping-and-categorization/
|-- api/                    # FastAPI REST API
|   |-- main.py             # Main API file
|   |-- schemas.py          # Pydantic schemas
|
|-- core/                   # Core modules
|   |-- config.py           # Configuration settings
|   |-- models.py           # SQLAlchemy models
|   |-- security.py         # JWT and encryption
|   |-- seed.py             # Seed data
|   |-- categorizer.py      # Smart categorization
|
|-- scrapers/               # Bank scrapers
|   |-- base_scraper.py     # Base scraper class
|   |-- akbank.py           # Akbank (Axess)
|   |-- garanti.py          # Garanti (Bonus)
|   |-- isbank.py           # Is Bankasi (Maximum)
|   |-- yapi_kredi.py       # Yapi Kredi (World)
|   |-- denizbank.py        # DenizBank
|   |-- alternatif_bank.py  # Alternatif Bank
|   |-- anadolubank.py      # Anadolubank
|
|-- frontend/               # Web interface
|   |-- index.html          # Main page
|   |-- styles.css          # Modern CSS
|   |-- app.js              # JavaScript
|
|-- setup.py                # Installation script
|-- start_api.py            # API launcher
|-- run_all.py              # Run all scrapers
|-- scrape_bank.py          # Single bank scraper
|-- clean_data.py           # Database cleaner
|-- requirements.txt        # Python dependencies
|-- .env.example            # Example environment variables
|-- LICENSE                 # MIT License
```

## Usage

### Campaign Scraping

```bash
# Scrape all banks
python run_all.py

# Scrape a single bank
python scrape_bank.py akbank
python scrape_bank.py garanti
python scrape_bank.py is-bankasi

# List available banks
python scrape_bank.py --list
```

### API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/register` | POST | Register new user |
| `/token` | POST | Login, get token |
| `/campaigns` | GET | List all campaigns |
| `/campaigns/count` | GET | Campaign count |
| `/categories` | GET | All categories |
| `/wallet/my-campaigns` | GET | Wallet-specific campaigns |
| `/wallet/add` | POST | Add card to wallet |
| `/wallet/remove` | POST | Remove card from wallet |
| `/wallet/cards` | GET | Cards in wallet |
| `/cards` | GET | List all cards |
| `/banks/sorted` | GET | Banks sorted by campaign count |

## Categorization System

The smart categorization system uses weighted scoring:

| Source | Score |
|--------|-------|
| Brand Match | 2.0 |
| Regex Pattern | 1.5 |
| Keyword | 1.0 |

### 20 Categories

Market, Gasoline, Clothing, Electronics, Restaurant, Travel, E-Commerce, Cosmetics, Health, Education, Entertainment, Home & Living, Automotive, Finance, Telecommunications, Sports, Kids & Baby, Books & Stationery, Pet Shop, Other

### 1000+ Supported Brands

Migros, CarrefourSA, BIM, A101, Trendyol, Hepsiburada, LC Waikiki, Koton, MediaMarkt, Apple, Samsung, Opet, Shell, BP, THY, Pegasus, Netflix, Spotify, and more...

## Configuration

Edit the `.env` file to change settings:

```env
# Database
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=kampanya_db

# Security
SECRET_KEY=your_super_secret_key_here
ACCESS_TOKEN_EXPIRE_MINUTES=60

# API
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=True
```

## Test User

Default test user:
- **Email**: ben@test.com
- **Password**: 123456

## Troubleshooting

### MySQL Connection Error

```bash
# Check MySQL service
sudo systemctl status mysql

# Verify .env settings
cat .env
```

### Playwright Error

```bash
# Install browsers
playwright install chromium
```

### Import Error

```bash
# Make sure you are in the project directory
cd /path/to/bank-campaign-scraping-and-categorization
python -c "from core.models import Campaign; print('OK')"
```

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/new-bank`)
3. Commit your changes (`git commit -am 'Add new bank'`)
4. Push to the branch (`git push origin feature/new-bank`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Playwright](https://playwright.dev/) - Browser automation
- [SQLAlchemy](https://www.sqlalchemy.org/) - Python SQL toolkit

---

If you like this project, please give it a star!

[Bug Report](https://github.com/cekYc/bank-campaign-scraping-and-categorization/issues) | [Feature Request](https://github.com/cekYc/bank-campaign-scraping-and-categorization/issues)
