from sqlalchemy import create_engine, Column, Integer, String, Text, Date, DateTime, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime

# 1. Temel Yapı Taşı
Base = declarative_base()

# --- KULLANICI - KART İLİŞKİSİ ---
user_card_association = Table(
    'user_cards', Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id')),
    Column('card_id', Integer, ForeignKey('cards.id'))
)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    wallet = relationship("Card", secondary=user_card_association, backref="owners")

# --- KAMPANYA - KART İLİŞKİSİ ---
campaign_card_association = Table(
    'campaign_card_relation', Base.metadata,
    Column('campaign_id', Integer, ForeignKey('campaigns.id')),
    Column('card_id', Integer, ForeignKey('cards.id'))
)
class Bank(Base):
    __tablename__ = 'banks'
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), unique=True)
    website = Column(String(255))
    cards = relationship("Card", back_populates="bank")
    campaigns = relationship("Campaign", back_populates="bank")

class Category(Base):
    __tablename__ = 'categories'
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False, unique=True)
    keywords = Column(String(255))
    campaigns = relationship("Campaign", back_populates="category")

class Card(Base):
    __tablename__ = 'cards'
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    bank_id = Column(Integer, ForeignKey('banks.id'))
    image_url = Column(String(255))
    bank = relationship("Bank", back_populates="cards")
    campaigns = relationship("Campaign", secondary=campaign_card_association, back_populates="cards")

class Campaign(Base):
    __tablename__ = 'campaigns'
    id = Column(Integer, primary_key=True)
    title = Column(String(255), nullable=False)
    description = Column(Text)
    start_date = Column(Date)
    end_date = Column(Date)
    url = Column(String(255))
    image_url = Column(String(500))
    bank_id = Column(Integer, ForeignKey('banks.id'))
    bank = relationship("Bank", back_populates="campaigns")
    category_id = Column(Integer, ForeignKey('categories.id'))
    category = relationship("Category", back_populates="campaigns")
    cards = relationship("Card", secondary=campaign_card_association, back_populates="campaigns")

# --- YENİ EKLENEN: SİLİNENLER (ARŞİV) TABLOSU ---
class CampaignArchive(Base):
    __tablename__ = 'campaign_archives'
    
    id = Column(Integer, primary_key=True)
    original_id = Column(Integer)  # Eski ID'si neydi?
    title = Column(String(255))
    bank_name = Column(String(255)) # İlişki kurmaya gerek yok, düz metin olsun
    url = Column(String(255))
    deleted_at = Column(DateTime, default=datetime.utcnow) # Ne zaman silindi?

# --- Veritabanı Motoru ---
import os
import sys

# Config'i import et
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

try:
    from core.config import DATABASE_URL
except ImportError:
    # Fallback
    DATABASE_URL = "mysql+mysqlconnector://root:1234@localhost/kampanya_db"

engine = create_engine(DATABASE_URL, echo=False, pool_pre_ping=True)
Session = sessionmaker(bind=engine)
session = Session()

def create_tables():
    Base.metadata.create_all(engine)
    print("MySQL tabloları (Arşiv dahil) kontrol edildi/oluşturuldu!")

if __name__ == "__main__":
    create_tables()