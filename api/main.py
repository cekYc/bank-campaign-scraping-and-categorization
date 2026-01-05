from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
import sys
import os

# Yollar
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.append(parent_dir)

from core.models import Session as SessionLocal, Campaign, Bank, Category, Card, User
from api import schemas
from core import security #güvenlik modülü

app = FastAPI(title="Kampanya Cüzdanı API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Tüm kaynaklara izin ver (Test için)
    allow_credentials=True,
    allow_methods=["*"], # GET, POST, PUT, DELETE hepsi serbest
    allow_headers=["*"],
)

# Swagger'daki "Authorize" butonu için
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# --- DB Dependency ---
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- GÜVENLİK KONTROLÜ (Middleware gibi çalışır) ---
def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Giriş yapılamadı (Token geçersiz)",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Tokenı çöz
        payload = security.jwt.decode(token, security.SECRET_KEY, algorithms=[security.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception
    except security.JWTError:
        raise credentials_exception
    
    # Kullanıcıyı DB'den bul
    user = db.query(User).filter(User.email == email).first()
    if user is None:
        raise credentials_exception
    return user

# --- AUTH ENDPOINTLERİ ---

@app.post("/register", response_model=schemas.UserOut)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    # 1. Email zaten var mı?
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(status_code=400, detail="Bu email zaten kayıtlı.")
    
    # 2. Şifreyi Hashle ve Kaydet
    hashed_pw = security.get_password_hash(user_data.password)
    new_user = User(email=user_data.email, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@app.post("/token", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # Kullanıcıyı bul
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # Şifre kontrolü
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email veya şifre hatalı",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Token oluştur
    access_token = security.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# --- CÜZDAN İŞLEMLERİ ---

@app.post("/wallet/add")
def add_card_to_wallet(
    item: schemas.WalletUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user) # <-- Sadece giriş yapanlar kullanabilir
):
    # Kart var mı?
    card = db.query(Card).filter(Card.id == item.card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Kart bulunamadı")
    
    # Zaten ekli mi?
    if card in current_user.wallet:
        return {"message": "Bu kart zaten cüzdanınızda var."}
    
    # Ekle
    current_user.wallet.append(card)
    db.commit()
    return {"message": f"{card.name} cüzdanınıza eklendi!"}

@app.post("/wallet/remove")
def remove_card_from_wallet(
    item: schemas.WalletUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Kartı bul
    card = db.query(Card).filter(Card.id == item.card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Kart bulunamadı")
    
    # Cüzdanda var mı?
    if card not in current_user.wallet:
        return {"message": "Bu kart zaten cüzdanınızda yok."}
    
    # Sil
    current_user.wallet.remove(card)
    db.commit()
    return {"message": f"{card.name} cüzdanınızdan çıkarıldı."}

# 1. CÜZDAN KAMPANYALARI (Pagination Ekli)
@app.get("/wallet/my-campaigns", response_model=List[schemas.CampaignOut])
def get_my_wallet_campaigns(
    skip: int = 0,     # Kaç tane atlayalım?
    limit: int = 30,    # Kaç tane getirelim?
    bank_slug: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user.wallet:
        return []

    my_bank_ids = list(set([card.bank_id for card in current_user.wallet]))

    query = db.query(Campaign).filter(Campaign.bank_id.in_(my_bank_ids))

    # Eğer kullanıcı bank slug ile filtreleme yaptıysa, buna göre daralt
    if bank_slug:
        query = query.join(Bank).filter(Bank.slug == bank_slug)
    # Kategori filtrelemesi
    if category:
        query = query.join(Category).filter(Category.name.ilike(f"%{category}%"))

    campaigns = query.offset(skip).limit(limit).all()
    return campaigns

# 2. TÜM KAMPANYALAR (Pagination Ekli)
@app.get("/campaigns", response_model=List[schemas.CampaignOut])
def get_campaigns(
    skip: int = 0, 
    limit: int = 30, 
    bank_slug: Optional[str] = None, 
    category: Optional[str] = None, 
    db: Session = Depends(get_db)
):
    query = db.query(Campaign)

    if bank_slug:
        query = query.join(Bank).filter(Bank.slug == bank_slug)
    if category:
        query = query.join(Category).filter(Category.name.ilike(f"%{category}%"))

    campaigns = query.offset(skip).limit(limit).all()
    return campaigns

@app.get("/cards", response_model=List[schemas.CardSimpleOut]) # <--- DÜZELTME
def get_all_cards(db: Session = Depends(get_db)):
    # Kullanıcı cüzdanına eklemesi için kart listesi
    cards = db.query(Card).all()
    # Formatımız şemaya uygun: id (int) ve name (str)
    return [{"id": c.id, "name": f"{c.bank.name} - {c.name}"} for c in cards]

# Kullanıcının sahip olduğu kartları listele (Silme ekranı için)
@app.get("/wallet/cards", response_model=List[schemas.CardSimpleOut])
def get_my_wallet_cards(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return [{"id": c.id, "name": f"{c.bank.name} - {c.name}"} for c in current_user.wallet]

# --- BANKA SIRALAMA ALGORİTMASI ---
@app.get("/banks/sorted")
def get_banks_sorted(db: Session = Depends(get_db)):
    """
    Bankaları aktif kampanya sayısına göre PYTHON tarafında sıralar.
    Bu yöntem %100 garanti sonuç verir.
    """
    # 1. Verileri Çek (Sıralamayı veritabanına bırakma)
    results = db.query(Bank, func.count(Campaign.id).label("campaign_count"))\
        .outerjoin(Campaign)\
        .group_by(Bank.id)\
        .all()
    
    # 2. Python ile Sırala (Büyükten Küçüğe: reverse=True)
    # x[1] listenin ikinci elemanı yani 'campaign_count' oluyor
    sorted_results = sorted(results, key=lambda x: x[1], reverse=True)
    
    # 3. JSON formatına çevir
    response_data = []
    for bank, count in sorted_results:
        response_data.append({
            "name": bank.name,
            "slug": bank.slug,
            "campaign_count": count
        })
    
    return response_data


# --- KATEGORİLER ---
@app.get("/categories", response_model=List[schemas.CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    """Tüm kategorileri döndürür"""
    categories = db.query(Category).order_by(Category.name).all()
    return categories


# --- KAMPANYA SAYISI ---
@app.get("/campaigns/count")
def get_campaigns_count(
    bank_slug: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Toplam kampanya sayısını döndürür"""
    query = db.query(func.count(Campaign.id))
    
    if bank_slug:
        query = query.join(Bank).filter(Bank.slug == bank_slug)
    if category:
        query = query.join(Category).filter(Category.name.ilike(f"%{category}%"))
    
    count = query.scalar()
    return {"count": count}