from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True)
    password = Column(String)

class Book(Base):
    __tablename__ = "books"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    author = Column(String)
    stock = Column(Integer, default=1)
    image_url = Column(String, nullable=True) # Kolom baru untuk gambar

class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer, ForeignKey("books.id"))
    borrower_name = Column(String)
    
    # Kolom Tambahan untuk Form Publik
    address = Column(String)      # Alamat Lengkap
    phone = Column(String)        # Nomor HP
    duration = Column(Integer)    # Lama Pinjam (Hari)
    collateral = Column(String)   # Jenis Jaminan
    
    # Kolom Status Persetujuan Admin
    # default=False artinya harus di-ACC dulu baru jadi True
    is_approved = Column(Boolean, default=False) 
    
    book = relationship("Book")