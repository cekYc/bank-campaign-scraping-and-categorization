#!/usr/bin/env python3
"""
🚀 Kampanya Cüzdanı API Başlatıcı
"""
import sys
import os

# Proje ana dizinine geç
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(PROJECT_DIR)
sys.path.insert(0, PROJECT_DIR)
# Windows: emojili çıktı yönlendirilince (dosya/pipe) çökmesin
sys.stdout.reconfigure(encoding="utf-8")

def main():
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     💰 KAMPANYA CÜZDANI API 💰                            ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    try:
        import uvicorn
        from core.config import API_HOST, API_PORT, DEBUG
        
        print(f"🌐 API başlatılıyor: http://{API_HOST}:{API_PORT}")
        print(f"📖 Swagger Docs: http://localhost:{API_PORT}/docs")
        print(f"📊 Debug Mode: {DEBUG}")
        print("-" * 50)
        
        uvicorn.run(
            "api.main:app",
            host=API_HOST,
            port=API_PORT,
            reload=DEBUG
        )
    except ImportError as e:
        print(f"❌ Hata: {e}")
        print("💡 Önce 'python setup.py' komutunu çalıştırın.")
    except Exception as e:
        print(f"❌ API başlatılamadı: {e}")

if __name__ == "__main__":
    main()
