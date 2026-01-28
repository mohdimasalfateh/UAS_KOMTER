# UM Pontianak e-Library - Sistem Manajemen Perpustakaan
Proyek ini adalah aplikasi berbasi web piminjaman buku perpustakaan modern yang dibangun agar memudahkan penjaga perpustakaan...
menggunakan FastAPI (Python), PostgreSQL, dan Docker. Aplikasi ini dibuat untuk memenuhi tugas UAS Komputasi Paralel Terdistribusi.

## Fitur :
1.  BUKU: Pengunjung dapat melihat daftar buku.
2.  Sistem Peminjaman:
    - Online: Pengunjung mengajukan pinjaman lewat web, Admin melakukan ACC.
    - Offline: Admin menginput data peminjaman manual untuk pengunjung yang datang langsung.
3.  Dashboard Admin:
    - Manajemen Buku (CRUD).
    - Manajemen Stok Otomatis.
    - Statistik Peminjaman Real-time.
    - Kelola Akun Admin.
4.  Keamanan & Backup:
    - Login Admin Terenkripsi.
    - Auto Backup: Database otomatis dicadangkan setiap 24 jam ke folder lokal.

## Cara Menjalankan Aplikas :
1.  Buka Terminal
2.  alankan Server :
    Ketik perintah berikut untuk membangun dan menyalakan aplikasi:
    ```bash
    docker-compose up --build
    ```
    *Tunggu hingga muncul tulisan "Application startup complete".*
3.  Buka Websitenya (Chrome/Edge) :
    - Public : http://localhost:8000/public
    - Dashboard : http://localhost:8000/admin
    - Swagger : http://localhost:8000/dosc
     
 ## Akun Admin : 
 Gunakan akun ini untuk login pertama kali: 
 Username: admin
 Password: 123


Buka browser (Chrome/Edge).

Ketik alamat: http://localhost:8080

Kamu akan melihat halaman login Adminer. Isi datanya seperti ini:

Sistem: PostgreSQL
Server: db (Penting: jangan isi localhost, tapi nama service di docker yaitu db)
Username: postgres
Password: password_kamu
Database: uas_komter
Klik Login.