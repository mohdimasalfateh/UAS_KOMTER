from fastapi import FastAPI, Depends, HTTPException, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from . import models, database, auth
import os
import shutil
import uuid

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")

# --- SETUP STATIC FILES (GAMBAR) ---
# Buat folder jika belum ada
if not os.path.exists("app/static/images"):
    os.makedirs("app/static/images")

# Mount folder static agar bisa diakses lewat URL /static
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Membuat tabel di database
models.Base.metadata.create_all(bind=database.engine)

# --- SETUP ADMIN DEFAULT ---
# Menggunakan SessionLocal langsung untuk inisialisasi awal
db_init = database.SessionLocal()
try:
    if not db_init.query(models.User).filter(models.User.username == "admin").first():
        hashed_password = auth.hash_password("123")
        db_init.add(models.User(username="admin", password=hashed_password))
        db_init.commit()
finally:
    db_init.close()

# --- ROUTES HALAMAN ---

@app.get("/", response_class=HTMLResponse, tags=["Public / Pengguna"])
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/login", response_class=HTMLResponse, tags=["Auth & Admin"])
async def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# Mengganti /katalog menjadi /public agar sesuai permintaanmu sebelumnya
@app.get("/public", response_class=HTMLResponse, tags=["Public / Pengguna"])
async def public_catalog(request: Request):
    return templates.TemplateResponse("public.html", {"request": request})

# --- API AUTH ---
@app.post("/api/login", tags=["Auth & Admin"])
def login(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not auth.verify_password(password, user.password):
        raise HTTPException(status_code=401, detail="Username atau password salah")
    return {"status": "success"}

# --- API BUKU ---
@app.get("/api/books", tags=["Public / Pengguna"])
def get_books(db: Session = Depends(database.get_db)):
    return db.query(models.Book).all()

@app.post("/api/books", tags=["Admin: Buku"])
def add_book(
    title: str = Form(...), 
    author: str = Form(...), 
    stock: int = Form(...), 
    file: UploadFile = File(None), # File bersifat opsional
    db: Session = Depends(database.get_db)
):
    image_path = None
    if file:
        # Simpan file dengan nama unik
        file_ext = file.filename.split(".")[-1]
        filename = f"{uuid.uuid4()}.{file_ext}"
        file_location = f"app/static/images/{filename}"
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        image_path = f"/static/images/{filename}"

    new_book = models.Book(title=title, author=author, stock=stock, image_url=image_path)
    db.add(new_book)
    db.commit()
    return {"status": "success"}

@app.put("/api/books/{id}", tags=["Admin: Buku"])
def update_book(
    id: int, 
    title: str = Form(...), 
    author: str = Form(...), 
    stock: int = Form(...), 
    file: UploadFile = File(None),
    db: Session = Depends(database.get_db)
):
    book = db.query(models.Book).filter(models.Book.id == id).first()
    if book:
        book.title, book.author, book.stock = title, author, stock
        if file:
            file_ext = file.filename.split(".")[-1]
            filename = f"{uuid.uuid4()}.{file_ext}"
            file_location = f"app/static/images/{filename}"
            with open(file_location, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            book.image_url = f"/static/images/{filename}"
        db.commit()
    return {"status": "success"}

@app.delete("/api/books/{id}", tags=["Admin: Buku"])
def delete_book(id: int, db: Session = Depends(database.get_db)):
    db.query(models.Book).filter(models.Book.id == id).delete()
    db.commit()
    return {"status": "success"}

# --- API PINJAMAN (DENGAN LOGIKA ACC) ---

@app.post("/api/loans/request", tags=["Public / Pengguna"])
def request_loan(
    book_id: int, 
    borrower: str, 
    address: str, 
    phone: str, 
    duration: int, 
    collateral: str,
    db: Session = Depends(database.get_db)
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book or book.stock <= 0:
        raise HTTPException(status_code=400, detail="Stok buku tidak tersedia")
    
    if duration > 10:
        raise HTTPException(status_code=400, detail="Durasi maksimal 10 hari")

    new_loan = models.Loan(
        book_id=book_id,
        borrower_name=borrower,
        address=address,
        phone=phone,
        duration=duration,
        collateral=collateral,
        is_approved=False # Menunggu konfirmasi admin
    )
    db.add(new_loan)
    db.commit()
    return {"status": "pending", "message": "Permintaan terkirim"}

# --- API INPUT MANUAL ADMIN (LANGSUNG ACC) ---
@app.post("/api/loans/manual", tags=["Admin: Peminjaman"])
def manual_loan(
    book_id: int, 
    borrower: str, 
    address: str, 
    phone: str, 
    duration: int, 
    collateral: str,
    db: Session = Depends(database.get_db)
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()
    if not book or book.stock <= 0:
        raise HTTPException(status_code=400, detail="Stok buku tidak tersedia")
    
    # Admin input manual = Langsung ACC & Kurangi Stok
    book.stock -= 1

    new_loan = models.Loan(book_id=book_id, borrower_name=borrower, address=address, phone=phone, duration=duration, collateral=collateral, is_approved=True)
    db.add(new_loan)
    db.commit()
    return {"status": "success"}

@app.get("/api/loans", tags=["Admin: Peminjaman"])
def get_loans(db: Session = Depends(database.get_db)):
    loans = db.query(models.Loan).all()
    # Mengembalikan data lengkap termasuk judul buku (join)
    return [{
        "id": l.id, 
        "borrower": l.borrower_name, 
        "address": l.address,
        "phone": l.phone,
        "duration": l.duration,
        "collateral": l.collateral,
        "title": l.book.title if l.book else "Buku Terhapus", 
        "is_approved": l.is_approved
    } for l in loans]

@app.put("/api/loans/approve/{id}", tags=["Admin: Peminjaman"])
def approve_loan(id: int, db: Session = Depends(database.get_db)):
    loan = db.query(models.Loan).filter(models.Loan.id == id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")
    
    book = db.query(models.Book).filter(models.Book.id == loan.book_id).first()
    if not book or book.stock <= 0:
        raise HTTPException(status_code=400, detail="Stok buku habis")
    
    # Logika Inti: Kurangi stok hanya saat di-ACC
    book.stock -= 1
    loan.is_approved = True
    db.commit()
    return {"status": "approved"}

@app.delete("/api/loans/{id}", tags=["Admin: Peminjaman"])
def delete_or_return_loan(id: int, db: Session = Depends(database.get_db)):
    loan = db.query(models.Loan).filter(models.Loan.id == id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Data tidak ditemukan")
    
    # Jika yang dihapus adalah pinjaman yang sudah Aktif (is_approved=True), kembalikan stok
    if loan.is_approved:
        book = db.query(models.Book).filter(models.Book.id == loan.book_id).first()
        if book:
            book.stock += 1
            
    db.delete(loan)
    db.commit()
    return {"status": "success"}

# --- API STATISTIK DASHBOARD ---
@app.get("/api/stats", tags=["Admin: Statistik"])
def get_stats(db: Session = Depends(database.get_db)):
    return {
        "books": db.query(models.Book).count(),
        "loans_pending": db.query(models.Loan).filter(models.Loan.is_approved == False).count(),
        "loans_active": db.query(models.Loan).filter(models.Loan.is_approved == True).count()
    }

# --- API ADMINS ---
@app.get("/api/admins", tags=["Auth & Admin"])
def get_admins(db: Session = Depends(database.get_db)):
    return db.query(models.User).all()

@app.post("/api/admins", tags=["Auth & Admin"])
def add_admin(username: str = Form(...), password: str = Form(...), db: Session = Depends(database.get_db)):
    hashed = auth.hash_password(password)
    db.add(models.User(username=username, password=hashed))
    db.commit()
    return {"status": "success"}

@app.delete("/api/admins/{id}", tags=["Auth & Admin"])
def del_admin(id: int, db: Session = Depends(database.get_db)):
    db.query(models.User).filter(models.User.id == id).delete()
    db.commit()
    return {"status": "success"}