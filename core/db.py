"""
Veritabanı bağlantı yönetimi
"""
from sqlalchemy.orm import Session
from core.models import Session as SessionLocal, engine, Base

def get_db():
    """FastAPI dependency için veritabanı session'ı döndürür"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Veritabanı tablolarını oluşturur"""
    Base.metadata.create_all(bind=engine)
    print("✅ Veritabanı tabloları oluşturuldu/kontrol edildi.")

def check_connection():
    """Veritabanı bağlantısını test eder"""
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        return True
    except Exception as e:
        print(f"❌ Veritabanı bağlantı hatası: {e}")
        return False
