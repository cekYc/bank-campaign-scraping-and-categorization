import sys
import os
import re

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from core.models import session, Campaign, Category

class Categorizer:
    def __init__(self):
        self.session = session
        self.categories_map = {}
        self.load_categories()
        
        # 🧠 SÜPER AKILLI KURAL SİSTEMİ
        # Her kategori için: anahtar kelimeler, markalar, ve regex pattern'ları
        self.rules = {
            # === ALIŞVERİŞ KATEGORİLERİ ===
            "Market": {
                "keywords": [
                    "market", "gıda", "süpermarket", "bakkal", "manav", "kasap",
                    "grocery", "erzak", "alışveriş merkezi", "hipermarket",
                    "yiyecek", "içecek", "atıştırmalık", "taze", "organik"
                ],
                "brands": [
                    "migros", "carrefour", "carrefoursa", "a101", "bim", "şok",
                    "file", "macrocenter", "macro center", "istegelsin", "banabi",
                    "getir", "yemeksepeti market", "taze direkt", "happy center",
                    "kim market", "tarım kredi", "sok market", "bizim toptan",
                    "metro", "real", "özdilek", "kipa", "tesco", "gratis"
                ],
                "patterns": [r"\bmarket\b", r"\bgıda\b", r"\bsüper\s*market"]
            },
            
            "Akaryakıt": {
                "keywords": [
                    "akaryakıt", "benzin", "mazot", "motorin", "dizel", "lpg",
                    "yakıt", "benzin istasyonu", "akaryakıt istasyonu", "yakıt deposu", "litre"
                ],
                "brands": [
                    "opet", "shell", "bp", "total", "petrol ofisi", "po",
                    "aytemiz", "alpet", "lukoil", "esso", "exxonmobil", "turkuaz",
                    "kadoil", "moil", "sunpet", "euroil", "poweroil"
                ],
                "patterns": [r"akaryak[ıi]t", r"\bbenzin\b", r"\bpetrol\b", r"benzin\s*istasyon"]
            },
            
            "Giyim": {
                "keywords": [
                    "giyim", "tekstil", "moda", "konfeksiyon", "ayakkabı", "çanta",
                    "kıyafet", "elbise", "pantolon", "gömlek", "ceket", "mont",
                    "kazak", "triko", "jean", "kot", "spor giyim", "iç giyim",
                    "pijama", "çorap", "aksesuar", "kemer", "şapka", "eşarp",
                    "kravat", "takım elbise", "gelinlik", "abiye"
                ],
                "brands": [
                    "boyner", "zara", "lcw", "lc waikiki", "defacto", "koton",
                    "mavi", "mavi jeans", "altınyıldız", "altinyildiz", "beymen",
                    "network", "derimod", "desa", "flo", "pierre cardin", "us polo",
                    "polo garage", "colins", "colin's", "h&m", "pull&bear", "bershka",
                    "stradivarius", "massimo dutti", "mango", "ipekyol", "twist",
                    "adl", "roman", "setre", "vakko", "machka", "aker", "oxxo",
                    "penti", "suwen", "dagi", "kiğılı", "kigili", "sarar", "ramsey",
                    "damat", "tween", "d's damat", "hatemoglu", "hatemoğlu",
                    "yargıcı", "yargici", "brooks brothers", "lacoste", "tommy hilfiger",
                    "nike", "adidas", "puma", "new balance", "skechers", "converse",
                    "vans", "timberland", "columbia", "the north face", "jack wolfskin",
                    "kemal tanca", "hotiç", "hotic", "inci", "polaris", "tergan",
                    "greyder", "lescon", "hummel", "under armour", "reebok", "asics",
                    "decathlon", "intersport", "sportive", "sneaks up",
                    "cacharel", "lee", "wrangler", "gap", "marks & spencer", "tommy life",
                    "tommylife", "panço", "love my body", "in street", "nine west",
                    "samsonite", "tumi", "lumberjack", "forever 21", "lefties", "oysho",
                    "lululemon", "the moose"
                ],
                "patterns": [r"\bgiyim\b", r"ayakkab[ıi]", r"\bmoda\b", r"\btekstil\b"]
            },
            
            "Elektronik": {
                "keywords": [
                    "elektronik", "teknoloji", "bilgisayar", "laptop", "notebook",
                    "telefon", "cep telefonu", "akıllı telefon", "smartphone",
                    "tablet", "ipad", "beyaz eşya", "televizyon", "tv", "smart tv",
                    "kulaklık", "hoparlör", "ses sistemi", "kamera", "fotoğraf",
                    "oyun konsolu", "playstation", "xbox", "gaming", "bilgisayar",
                    "monitör", "yazıcı", "printer", "akıllı saat", "smartwatch",
                    "drone", "robot süpürge", "klima", "buzdolabı", "çamaşır makinesi",
                    "bulaşık makinesi", "fırın", "mikrodalga", "küçük ev aletleri",
                    "elektrikli süpürge", "ütü", "saç kurutma", "tıraş makinesi"
                ],
                "brands": [
                    "teknosa", "media markt", "mediamarkt", "vatan", "vatan bilgisayar",
                    "hepsiburada", "amazon", "n11", "trendyol", "samsung", "apple",
                    "iphone", "macbook", "huawei", "xiaomi", "oppo", "vivo", "realme",
                    "monster", "casper", "hp", "dell", "lenovo", "asus", "acer", "msi",
                    "lg", "sony", "philips", "beko", "arçelik", "vestel", "bosch",
                    "siemens", "profilo", "grundig", "altus", "regal", "seg",
                    "dyson", "tefal", "braun", "rowenta", "karcher", "electrolux",
                    "zanussi", "whirlpool", "candy", "indesit", "samsung", "toshiba",
                    "panasonic", "jbl", "bose", "marshall", "beats", "airpods",
                    "logitech", "razer", "steelseries", "corsair", "kingston",
                    "daikin", "mitsubishi electric", "fg euroasia"
                ],
                "patterns": [r"elektr[oi]nik", r"teknoloji", r"beyaz\s*eşya"]
            },
            
            "Restoran": {
                "keywords": [
                    "restoran", "restaurant", "kafe", "cafe", "kahve", "yemek",
                    "fast food", "fastfood", "burger", "hamburger", "pizza",
                    "döner", "kebap", "kebab", "lahmacun", "pide", "köfte",
                    "tavuk", "balık", "deniz ürünleri", "sushi", "japon",
                    "çin yemeği", "italyan", "meksika", "hint", "thai",
                    "tatlı", "pasta", "dondurma", "waffle", "krep", "kahvaltı",
                    "brunch", "öğle yemeği", "akşam yemeği", "iftar", "sahur",
                    "catering", "paket servis", "delivery", "sipariş"
                ],
                "brands": [
                    "starbucks", "yemeksepeti", "tıkla gelsin", "getir yemek",
                    "burger king", "mcdonalds", "mc donald's", "kfc", "popeyes",
                    "dominos", "domino's", "pizza hut", "little caesars", "sbarro",
                    "papa johns", "subway", "arby's", "arbys", "taco bell",
                    "big chefs", "happy moon's", "nusr-et", "nusret", "günaydın",
                    "köfteci yusuf", "baydöner", "usta dönerci", "kahve dünyası",
                    "tchibo", "gloria jeans", "caribou coffee", "espresso lab",
                    "kronotrop", "petra", "mandabatmaz", "mado", "hafız mustafa",
                    "ali usta", "simit sarayı", "midpoint", "bigchefs", "eataly",
                    "wagamama", "zuma", "sunset grill", "paper moon", "la petite maison",
                    "carluccio's", "cecconi's", "zencefil", "cook shop"
                ],
                "patterns": [r"\brestoran\b", r"\bkafe\b", r"\bcafe\b", r"\byemek\b", r"\bburger\b", r"\bpizza\b"]
            },
            
            "Seyahat": {
                "keywords": [
                    "seyahat", "tatil", "gezi", "turizm", "otel", "hotel",
                    "konaklama", "rezervasyon", "uçak", "uçuş", "havayolu",
                    "havalimanı", "otobüs", "tren", "vapur", "feribot", "cruise",
                    "gemi", "kiralık araç", "rent a car", "transfer", "vize",
                    "pasaport", "yurt dışı", "yurt içi", "yazlık", "kayak",
                    "kamp yeri", "kamp alanı", "doğa gezisi", "safari", "müze", "antik kent"
                ],
                "brands": [
                    "thy", "türk hava yolları", "pegasus", "anadolujet", "anadolu jet",
                    "sunexpress", "corendon", "onur air", "atlasjet", "borajet", "ajet",
                    "booking", "booking.com", "airbnb", "trivago", "hotels.com",
                    "expedia", "skyscanner", "obilet", "enuygun", "ucuzabilet",
                    "jolly", "jolly tur", "ets tur", "setur", "tatil budur",
                    "tatilsepeti", "tatil.com", "odamax", "otelz", "gezinomi",
                    "turizm tatil", "holiday", "club med", "hilton", "marriott",
                    "sheraton", "radisson", "crowne plaza", "intercontinental",
                    "rixos", "titanic", "calista", "voyage", "limak",
                    "akra", "barut", "ela", "maxx royal", "regnum", "kempinski",
                    "four seasons", "çırağan", "swissotel", "fairmont", "pazarama tatil",
                    "europcar", "enterprise", "avis", "hertz", "budget", "sixt", "garenta",
                    "yolcu360", "almira hotel"
                ],
                "patterns": [r"\bseyahat\b", r"\btatil\b", r"\botel\b", r"\buçak\b", r"\buçuş\b", r"\bhavayolu\b", r"rent\s*a\s*car"]
            },
            
            "E-Ticaret": {
                "keywords": [
                    "e-ticaret", "online alışveriş", "internet alışverişi",
                    "dijital", "web sitesi", "mobil uygulama", "app",
                    "online mağaza", "e-mağaza", "sanal mağaza", "indirim kodu",
                    "kupon", "promosyon kodu", "ücretsiz kargo", "hızlı teslimat"
                ],
                "brands": [
                    "trendyol", "hepsiburada", "amazon", "n11", "gittigidiyor",
                    "çiçeksepeti", "ciceksepeti", "pazarama", "morhipo", "lidyana",
                    "boyner", "markafoni", "modanisa", "enmoda", "korayspor",
                    "decathlon", "kitapyurdu", "d&r", "idefix", "kidega",
                    "yemeksepeti", "getir", "istegelsin", "banabi",
                    "pttavm", "incehesap"
                ],
                "patterns": [r"e-ticaret", r"\bonline alışveriş", r"trendyol", r"hepsiburada"]
            },
            
            # === YENİ KATEGORİLER ===
            "Kozmetik": {
                "keywords": [
                    "kozmetik", "güzellik", "cilt bakımı", "makyaj", "cilt kremi",
                    "saç bakımı", "parfüm", "koku", "deodorant", "şampuan",
                    "serum", "yüz maskesi", "ruj", "fondöten", "rimel",
                    "oje", "tırnak bakımı", "epilasyon", "lazer epilasyon", "spa", "masaj",
                    "güzellik merkezi", "güzellik salonu", "kuaför", "estetik"
                ],
                "brands": [
                    "gratis", "watsons", "sephora", "mac cosmetics", "inglot", "flormar",
                    "golden rose", "loreal", "l'oreal", "maybelline", "nyx",
                    "revlon", "rimmel", "essence", "catrice", "the body shop",
                    "kiehl's", "kiehls", "clinique", "estee lauder", "lancome",
                    "chanel", "dior", "ysl", "armani", "guerlain", "shiseido",
                    "sk-ii", "la mer", "clarins", "avene", "vichy", "bioderma",
                    "cerave", "the ordinary", "drunk elephant", "paula's choice",
                    "cosrx", "innisfree", "laneige", "sulwhasoo", "fresh",
                    "benefit", "urban decay", "too faced", "charlotte tilbury",
                    "huda beauty", "fenty beauty", "rare beauty", "ilia",
                    "nars", "bobbi brown", "laura mercier", "hourglass",
                    "rossman", "yves rocher", "oriflame", "avon",
                    "farmasi", "hunca", "pastel", "the cosmetics company store",
                    "sosyopix"
                ],
                "patterns": [r"kozmetik", r"güzellik", r"makyaj", r"parfüm"]
            },
            
            "Sağlık": {
                "keywords": [
                    "sağlık", "eczane", "ilaç", "vitamin", "takviye", "diyet",
                    "zayıflama", "protein tozu", "spor salonu", "gym",
                    "hastane", "klinik", "doktor", "check-up", "checkup",
                    "sağlık sigortası", "tamamlayıcı sigorta", "gözlük",
                    "lens", "optik", "işitme cihazı", "medikal", "tıbbi",
                    "dişçi", "diş tedavisi", "ortodonti", "implant"
                ],
                "brands": [
                    "eczane", "pharmacy", "watsons", "gratis",
                    "supplement", "whey", "bcaa", "creatine", "hardline",
                    "optimum nutrition", "myprotein", "dymatize", "muscletech",
                    "acıbadem", "memorial", "medical park", "medipol",
                    "liv hospital", "florence nightingale", "amerikan hastanesi",
                    "medicana", "hisar", "koç", "medline", "anadolu sağlık",
                    "allianz", "axa", "acibadem sigorta", "mapfre",
                    "atasun", "opmar", "göztepe optik", "afflelou"
                ],
                "patterns": [r"sağl[ıi]k", r"eczane", r"hastane", r"klinik", r"optik"]
            },
            
            "Eğitim": {
                "keywords": [
                    "eğitim", "kurs", "sertifika", "online eğitim", "uzaktan eğitim",
                    "dil kursu", "ingilizce", "almanca", "yabancı dil", "sınav",
                    "yks", "kpss", "ales", "yds", "toefl", "ielts", "gre", "gmat",
                    "üniversite", "master", "doktora", "mba", "lise", "okul",
                    "özel ders", "etüt", "dershane", "kodlama", "yazılım kursu"
                ],
                "brands": [
                    "udemy", "coursera", "edx", "linkedin learning", "skillshare",
                    "bau", "bilgi", "koç", "sabancı", "özyeğin", "yeditepe",
                    "doğa koleji", "ted koleji", "eyüboğlu", "hisar",
                    "british council", "amerikan kültür", "dilko", "mentora",
                    "cambly", "preply", "italki", "duolingo", "babbel",
                    "techcareer", "patika.dev", "kodluyoruz", "coderspace"
                ],
                "patterns": [r"eğitim", r"kurs", r"dil\s*okulu", r"sertifika"]
            },
            
            "Eğlence": {
                "keywords": [
                    "eğlence", "sinema", "film", "tiyatro", "konser", "müzik",
                    "festival", "etkinlik", "gösteri", "stand-up",
                    "oyun", "game", "bowling", "bilardo", "go-kart", "paintball",
                    "kaçış odası", "escape room", "lunapark", "tema park",
                    "alışveriş merkezi", "aktivite", "hobi"
                ],
                "brands": [
                    "biletix", "passo", "biletino", "mobilet", "bugece",
                    "cinemaximum", "mars cinema", "avşar", "prestige", "cinetech",
                    "cinemapink", "cinema pink",
                    "netflix", "disney+", "disneyplus", "amazon prime", "blutv",
                    "exxen", "gain", "mubi", "tod", "bein connect", "s sport",
                    "digiturk", "tivibu", "turkcell tv", "d-smart",
                    "playstation", "xbox", "steam", "epic games", "riot",
                    "zorlu psm", "volkswagen arena", "jolly joker", "hayal kahvesi",
                    "beşiktaş kültür merkezi", "cemal reşit rey", "iksv",
                    "theatreclix"
                ],
                "patterns": [r"\beğlence\b", r"\bsinema\b", r"\bkonser\b", r"\btiyatro\b", r"\bnetflix\b", r"\bfilm\b"]
            },
            
            "Ev & Yaşam": {
                "keywords": [
                    "mobilya", "dekorasyon", "ev tekstili", "halı", "perde",
                    "yatak odası", "koltuk", "yemek masası", "sandalye", "dolap", "gardırop",
                    "mutfak eşyası", "banyo", "aydınlatma", "lamba", "avize",
                    "bahçe mobilyası", "balkon", "piknik", "mangal",
                    "temizlik ürünleri", "deterjan", "ev bakım", "tadilat", "tamirat",
                    "boya", "inşaat malzemesi", "hırdavat", "nalburiye", "yapı market",
                    "ev aletleri", "züccaciye", "porselen", "cam eşya"
                ],
                "brands": [
                    "ikea", "koçtaş", "bauhaus", "praktiker", "tekzen", "obi",
                    "english home", "madame coco", "karaca", "bernardo",
                    "arzum", "fakir", "sinbo", "korkmaz", "emsan", "schafer",
                    "kütahya porselen", "paşabahçe", "lav", "güral",
                    "taç", "yataş", "istikbal", "bellona", "mondi", "doğtaş",
                    "çilek", "alfemo", "kelebek", "weltew", "vivense", "evidea",
                    "baumarket", "leroy merlin", "marshal", "filli boya",
                    "dyo", "marshall", "jotun", "casati", "polisan",
                    "enza home", "divanev", "puffy", "işbir yatak", "yatsan",
                    "baymak", "vaillant", "alarko carrier", "kale", "viessmann",
                    "enplus", "imannoor"
                ],
                "patterns": [r"mobilya", r"dekorasyon", r"ev\s*tekstil", r"yapı\s*market"]
            },
            
            "Otomotiv": {
                "keywords": [
                    "otomotiv", "araba", "araç", "otomobil", "oto servis", "oto bakım",
                    "yağ değişimi", "lastik", "akü", "yedek parça",
                    "kasko", "trafik sigortası", "araç muayene",
                    "araç kiralama", "rent a car", "ikinci el araç", "2. el araç", "oto galerisi",
                    "elektrikli araç", "şarj istasyonu", "ev şarj", "araç şarj"
                ],
                "brands": [
                    "toyota", "honda", "mercedes", "bmw", "audi", "volkswagen",
                    "ford", "renault", "fiat", "peugeot", "citroen", "opel",
                    "hyundai", "kia", "nissan", "mazda", "volvo", "skoda",
                    "seat", "dacia", "jeep", "land rover", "porsche", "mini",
                    "brisa", "michelin", "goodyear", "pirelli", "continental",
                    "bridgestone", "lassa", "petlas", "hankook", "yokohama",
                    "varta", "mutlu akü", "inci akü", "yuasa",
                    "sahibinden", "arabam.com", "otomerkezi",
                    "enterprise", "avis", "hertz", "budget", "sixt", "garenta",
                    "varr", "eşarj", "zes", "sharz", "voltrun", "nasiol", "auto king"
                ],
                "patterns": [r"\botomotiv\b", r"\baraç\b", r"\baraba\b", r"\blastik\b", r"oto\s*servis", r"oto\s*bakım", r"şarj\s*istasyon"]
            },
            
            "Finans": {
                "keywords": [
                    "finans", "bankacılık", "ihtiyaç kredisi", "konut kredisi",
                    "faiz oranı", "yatırım", "borsa", "hisse senedi", "döviz kuru", "altın fiyat",
                    "emeklilik", "bes", "bireysel emeklilik",
                    "faktoring", "leasing", "mortgage",
                    "taşıt kredisi", "nakit avans", "kredi başvurusu"
                ],
                "brands": [
                    "garanti bbva", "iş bankası", "akbank", "yapı kredi", "ziraat bankası",
                    "halkbank", "vakıfbank", "denizbank", "qnb finansbank",
                    "teb", "ing", "hsbc", "odeabank", "şekerbank", "anadolubank",
                    "alternatif bank", "kuveyt türk", "albaraka", "türkiye finans",
                    "ziraat katılım", "vakıf katılım", "enpara", "papara",
                    "tosla", "param", "bkm express", "troy", "mastercard", "visa"
                ],
                "patterns": [r"\bfinans\b", r"kredi\s*başvuru", r"\byatırım\b", r"\bbankacılık\b"]
            },
            
            "Telekomünikasyon": {
                "keywords": [
                    "cep telefonu hattı", "gsm operatör", "mobil hat", "internet paketi", "fiber internet",
                    "adsl", "vdsl", "5g", "4.5g", "gsm paketi", "tarife",
                    "tl yükleme", "fatura ödeme", "telefon aboneliği", "sim kart"
                ],
                "brands": [
                    "turkcell", "vodafone", "türk telekom", "turk telekom",
                    "bimcell", "pttcell", "superonline", "turknet", "millenicom"
                ],
                "patterns": [r"telekom", r"\bgsm\b", r"mobil\s*hat", r"internet\s*paket", r"fiber\s*internet"]
            },
            
            "Spor": {
                "keywords": [
                    "spor", "fitness", "gym", "antrenman", "egzersiz", "koşu",
                    "yüzme", "tenis", "basketbol", "futbol", "voleybol",
                    "bisiklet", "kayak", "snowboard", "dalış", "sörf",
                    "yoga", "pilates", "crossfit", "boks", "dövüş sanatları",
                    "outdoor spor", "doğa sporları", "trekking", "doğa yürüyüşü"
                ],
                "brands": [
                    "decathlon", "intersport", "sportive", "nike", "adidas",
                    "puma", "under armour", "reebok", "new balance", "asics",
                    "columbia", "the north face", "salomon", "mammut",
                    "mac fitness", "sports international", "mars athletic",
                    "gold's gym", "crossfit", "d-gym", "coliseum"
                ],
                "patterns": [r"spor", r"fitness", r"gym", r"antrenman"]
            },
            
            "Çocuk & Bebek": {
                "keywords": [
                    "çocuk", "bebek", "anne bebek", "hamile", "emzirme",
                    "bebek maması", "biberon", "bebek bezi", "bebek arabası", "puset",
                    "oyuncak", "çocuk odası", "bebek kıyafeti", "çocuk giyim",
                    "kreş", "anaokulu", "çocuk etkinlik", "çocuk eğitim"
                ],
                "brands": [
                    "joker", "toyzz shop", "toys r us", "chicco", "fisher price",
                    "lego", "barbie", "hot wheels", "nerf", "hasbro", "mattel",
                    "ebebek", "civil", "lcw bebek", "defacto çocuk", "koton kids",
                    "h&m kids", "zara kids", "gap kids", "mothercare", "mamas&papas",
                    "prima", "huggies", "molfix", "sleepy", "pampers", "canbebe",
                    "aptamil", "bebelac", "milupa", "nan", "similac",
                    "tommee tippee", "philips avent", "medela", "nuk", "mam",
                    "kidzania"
                ],
                "patterns": [r"\bçocuk\b", r"\bbebek\b", r"\boyuncak\b", r"anne\s*bebek"]
            },
            
            "Kitap & Kırtasiye": {
                "keywords": [
                    "kitap", "dergi", "gazete", "yayınevi", "roman", "hikaye",
                    "kırtasiye", "defter", "kalem", "okul malzemesi", "ofis malzemesi",
                    "baskı merkezi", "fotokopi", "kartvizit"
                ],
                "brands": [
                    "d&r", "kitapyurdu", "idefix", "kidega", "bkmkitap",
                    "hepsiburada kitap", "amazon books", "pandora", "robinson",
                    "remzi", "can yayınları", "yapı kredi yayınları", "iletişim",
                    "faber-castell", "staedtler", "pilot", "stabilo",
                    "pentel", "rotring", "pelikan"
                ],
                "patterns": [r"\bkitap\b", r"\bk[ıi]rtasiye\b", r"\byayınevi\b"]
            },
            
            "Pet Shop": {
                "keywords": [
                    "pet shop", "petshop", "evcil hayvan", "kedi maması", "köpek maması",
                    "akvaryum", "kedi kumu", "tasma", "kafes", "kuş yemi",
                    "veteriner", "veteriner kliniği", "pet kuaför", "pet otel"
                ],
                "brands": [
                    "petcity", "petburada", "patimarket", "petshop", "köpek dükkanı",
                    "royal canin", "proplan", "hills", "purina", "whiskas",
                    "felix", "friskies", "acana", "orijen", "taste of the wild",
                    "brit", "reflex", "jungle", "tetra", "jbl aqua"
                ],
                "patterns": [r"pet\s*shop", r"evcil\s*hayvan", r"kedi", r"köpek"]
            }
        }
        
        # Öncelik sırası (E-ticaret en sonda olmalı çünkü çok genel)
        self.priority_order = [
            "Akaryakıt", "Market", "Restoran", "Seyahat", "Kozmetik",
            "Sağlık", "Eğitim", "Eğlence", "Otomotiv", "Telekomünikasyon",
            "Spor", "Çocuk & Bebek", "Pet Shop", "Kitap & Kırtasiye",
            "Ev & Yaşam", "Giyim", "Elektronik", "Finans", "E-Ticaret"
        ]

    def load_categories(self):
        cats = self.session.query(Category).all()
        for c in cats:
            self.categories_map[c.name] = c.id
        print(f"✅ Kategoriler yüklendi: {len(self.categories_map)} adet")
        
    def ensure_categories_exist(self):
        """Tüm kategorilerin veritabanında var olduğundan emin ol"""
        needed_categories = list(self.rules.keys()) + ["Diğer"]
        
        for cat_name in needed_categories:
            if cat_name not in self.categories_map:
                # Veritabanına ekle
                new_cat = Category(name=cat_name, keywords=cat_name.lower())
                self.session.add(new_cat)
                print(f"📦 Yeni kategori eklendi: {cat_name}")
        
        self.session.commit()
        self.load_categories()  # Tekrar yükle

    def turkish_lower(self, text):
        """Türkçe karakterleri düzgün küçültür"""
        if text is None: return ""
        text = text.replace("İ", "i").replace("I", "ı")
        text = text.replace("Ğ", "ğ").replace("Ü", "ü")
        text = text.replace("Ş", "ş").replace("Ö", "ö").replace("Ç", "ç")
        return text.lower()

    def normalize_text(self, text):
        """Metni normalize et - özel karakterleri temizle"""
        text = self.turkish_lower(text)
        # Fazla boşlukları temizle
        text = re.sub(r'\s+', ' ', text)
        return text.strip()

    def calculate_score(self, text, category_data):
        """Bir kategori için eşleşme puanı hesapla"""
        score = 0
        matches = []
        
        clean_text = self.normalize_text(text)
        
        # 1. Keyword eşleşmeleri (1 puan)
        for keyword in category_data.get("keywords", []):
            keyword_lower = self.turkish_lower(keyword)
            if keyword_lower in clean_text:
                score += 1
                matches.append(f"keyword:{keyword}")
        
        # 2. Marka eşleşmeleri (2 puan - daha spesifik)
        for brand in category_data.get("brands", []):
            brand_lower = self.turkish_lower(brand)
            if brand_lower in clean_text:
                score += 2
                matches.append(f"brand:{brand}")
        
        # 3. Regex pattern eşleşmeleri (1.5 puan)
        for pattern in category_data.get("patterns", []):
            if re.search(pattern, clean_text, re.IGNORECASE):
                score += 1.5
                matches.append(f"pattern:{pattern}")
        
        return score, matches

    def find_category(self, text):
        """En uygun kategoriyi bul - puanlama sistemi ile"""
        if not text:
            return self.categories_map.get("Diğer"), "Boş metin"
        
        best_category = None
        best_score = 0
        best_matches = []
        
        # Öncelik sırasına göre kategorileri kontrol et
        for cat_name in self.priority_order:
            if cat_name not in self.rules:
                continue
            if cat_name not in self.categories_map:
                continue
                
            score, matches = self.calculate_score(text, self.rules[cat_name])
            
            # Daha yüksek puanlı kategoriyi seç
            if score > best_score:
                best_score = score
                best_category = cat_name
                best_matches = matches
        
        # Minimum eşik: en az 1 puan olmalı
        if best_score >= 1:
            return self.categories_map[best_category], f"Skor:{best_score} ({', '.join(best_matches[:3])})"
        
        return self.categories_map.get("Diğer"), "Eşleşme bulunamadı"

    def run(self, verbose=False):
        print("--- 🧠 Akıllı Kategorizasyon Başlıyor (v3.0) ---")
        
        # Önce gerekli kategorileri oluştur
        self.ensure_categories_exist()
        
        campaigns = self.session.query(Campaign).all()
        print(f"📊 İşlenecek kampanya sayısı: {len(campaigns)}")
        
        updated_count = 0
        category_stats = {}
        
        for campaign in campaigns:
            full_text = f"{campaign.title} {campaign.description or ''}"
            
            old_cat = campaign.category_id
            new_cat_id, reason = self.find_category(full_text)
            
            if new_cat_id and new_cat_id != old_cat:
                campaign.category_id = new_cat_id
                updated_count += 1
                
                cat_name = [k for k, v in self.categories_map.items() if v == new_cat_id][0]
                category_stats[cat_name] = category_stats.get(cat_name, 0) + 1
                
                if verbose:
                    print(f"✅ {campaign.title[:40]}... -> {cat_name} ({reason})")

        self.session.commit()
        
        print(f"\n📈 --- İSTATİSTİKLER ---")
        print(f"Toplam güncellenen: {updated_count}")
        print("\nKategori dağılımı:")
        for cat, count in sorted(category_stats.items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat}: {count}")
        
        # Genel dağılımı da göster
        print("\n📊 --- GENEL DAĞILIM ---")
        from sqlalchemy import func
        results = self.session.query(
            Category.name, 
            func.count(Campaign.id)
        ).outerjoin(Campaign).group_by(Category.id).all()
        
        for cat_name, count in sorted(results, key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"  {cat_name}: {count}")

if __name__ == "__main__":
    brain = Categorizer()
    brain.run()
    brain.run(verbose=True)