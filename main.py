from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import sqlite3
import os

# VERİTABANI BAĞLANTI FONKSİYONU
def get_db_connection():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(base_dir, "library.db")
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# PYDANTIC VERI ŞABLONLARI
class LoginRequest(BaseModel):
    email: str
    password: str

class BorrowRequest(BaseModel):
    user_id: int
    isbn: str

# API TANIMI VE DİKEY PANEL AYARI
app = FastAPI(title="Kütüphane API", docs_url=None, redoc_url=None)

@app.get("/docs", include_in_schema=False)
async def custom_docs():
    return HTMLResponse("""
    <!doctype html>
    <html lang="en">
      <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
        <title>Kütüphane API - Dikey Panel</title>
        <script src="https://unpkg.com/@stoplight/elements/web-components.min.js"></script>
        <link rel="stylesheet" href="https://unpkg.com/@stoplight/elements/styles.min.css">
      </head>
      <body>
        <elements-api 
            apiDescriptionUrl="/openapi.json" 
            router="hash" 
            layout="sidebar"
        />
      </body>
    </html>
    """)

# ENDPOINT İŞLEMLERİ

@app.get("/")
def read_root():
    return {"mesaj": "Kütüphane Yönetim Sistemi API'sine Hoş Geldiniz!"}

@app.get("/api/istatistikler")
def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Books")
    total_books = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM Users")
    total_users = cursor.fetchone()[0]
    conn.close()
    return {"toplam_kitap": total_books, "toplam_kullanici": total_users, "durum": "Sistem Aktif"}

@app.get("/api/books")
def get_books(page: int = 1, limit: int = 20):
    conn = get_db_connection()
    cursor = conn.cursor()
    offset = (page - 1) * limit
    cursor.execute("SELECT * FROM Books LIMIT ? OFFSET ?", (limit, offset))
    books = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return {"sayfa": page, "limit": limit, "kitaplar": books}

@app.get("/api/books/{isbn}")
def get_book_by_isbn(isbn: str):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Books WHERE ISBN = ?", (isbn,))
    book = cursor.fetchone()
    conn.close()
    if book is None:
        raise HTTPException(status_code=404, detail="Aradığınız kitap bulunamadı.")
    return dict(book)

@app.post("/api/auth/login")
def login(request: LoginRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Users WHERE email = ? AND password_hash = ?", (request.email, request.password))
    user = cursor.fetchone()
    conn.close()
    
    if user is None:
        raise HTTPException(status_code=401, detail="E-posta veya şifre hatalı.")
    
    user_dict = dict(user)
    return {
        "mesaj": "Giriş başarılı!",
        "kullanici": {
            "id": user_dict.get("user_id"),
            "email": user_dict.get("email"),
            "rol": user_dict.get("role")
        }
    }

@app.post("/api/books/borrow")
def borrow_book(request: BorrowRequest):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM Users WHERE user_id = ?", (request.user_id,))
    if cursor.fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
        
    cursor.execute("SELECT * FROM Books WHERE ISBN = ?", (request.isbn,))
    book = cursor.fetchone()
    if book is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Kitap bulunamadı.")
    
    conn.close()
    return {
        "mesaj": "Kitap başarıyla ödünç alındı!",
        "detay": {
            "kullanici_id": request.user_id,
            "kitap_isbn": request.isbn,
            "kitap_adi": dict(book).get("Book-Title") or dict(book).get("title")
        }
    }