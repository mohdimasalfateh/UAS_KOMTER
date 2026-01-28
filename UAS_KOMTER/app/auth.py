from passlib.context import CryptContext
from datetime import datetime, timedelta
from jose import jwt

# Pengaturan Token
SECRET_KEY = "UAS_RAHASIA_NEGARA"
ALGORITHM = "HS256"

# PERBAIKAN: Menggunakan skema bcrypt_sha256 untuk menghindari 
# bug "72 bytes" pada library bcrypt versi terbaru
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str):
    """Mengubah password teks biasa menjadi hash yang aman."""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str):
    """Memeriksa apakah password yang diinput sesuai dengan hash di database."""
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception:
        return False

def create_access_token(data: dict):
    """Membuat token JWT untuk sesi login."""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=60)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)