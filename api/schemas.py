from pydantic import BaseModel
from typing import Optional, List
from datetime import date

# 1. Banka Şeması (JSON içinde nasıl görünecek?)
class BankOut(BaseModel):
    name: str
    slug: str
    website: Optional[str] = None

    class Config:
        from_attributes = True # ORM (SQLAlchemy) modunu açar

# 2. Kategori Şeması
class CategoryOut(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# 3. Kampanya Şeması (En önemlisi)
class CampaignOut(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    url: Optional[str] = None
    image_url: Optional[str] = None
    start_date: Optional[date] = None
    
    # İlişkili verileri de gösterelim
    bank: BankOut
    category: Optional[CategoryOut] = None

    class Config:
        from_attributes = True


# --- KULLANICI İŞLEMLERİ ---

class UserCreate(BaseModel):
    email: str
    password: str

class UserOut(BaseModel):
    id: int
    email: str
    # Şifreyi asla geri dönmüyoruz!
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class WalletUpdate(BaseModel):
    card_id: int # Kullanıcının cüzdanına ekleyeceği kartın ID'si

# Basit Kart Listesi için Şema
class CardSimpleOut(BaseModel):
    id: int
    name: str