from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import time
from sqlalchemy.exc import OperationalError

# Ambil URL dari environment variable
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password_kamu@db:5432/uas_komter")

# Tambahkan pool_pre_ping agar SQLAlchemy mengecek koneksi sebelum digunakan
engine = create_engine(
    DATABASE_URL, 
    pool_pre_ping=True,
    pool_recycle=3600
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Fungsi tambahan untuk memastikan DB siap saat aplikasi startup (Opsional tapi sangat membantu)
def wait_for_db():
    retries = 5
    while retries > 0:
        try:
            conn = engine.connect()
            conn.close()
            return True
        except OperationalError:
            retries -= 1
            print(f"Database belum siap, mencoba lagi dalam 2 detik... (Sisa percobaan: {retries})")
            time.sleep(2)
    return False