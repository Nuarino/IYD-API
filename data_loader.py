import os
import sqlite3
import pandas as pd

def init_database_and_load_data():
    db_path = 'library.db'
    
    if os.path.exists(db_path):
        os.remove(db_path)
        print("Eski veritabanı dosyası silindi, yenisi oluşturuluyor...")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("Tablolar oluşturuluyor...")
    
    # TABLO OLUŞTURMA İŞLEMLERİ
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Books (
            isbn TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT,
            publisher TEXT,
            year INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('Yönetici', 'Kütüphaneci', 'Öğrenci'))
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS BorrowTransactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            isbn TEXT,
            borrow_date TEXT NOT NULL,
            due_date TEXT NOT NULL,
            return_date TEXT,
            status TEXT NOT NULL CHECK(status IN ('Ödünç Verildi', 'İade Edildi', 'Gecikmiş')),
            FOREIGN KEY(user_id) REFERENCES Users(user_id),
            FOREIGN KEY(isbn) REFERENCES Books(isbn)
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Reservations (
            reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            isbn TEXT,
            reservation_date TEXT NOT NULL,
            status TEXT NOT NULL CHECK(status IN ('Beklemede', 'Tamamlandı', 'İptal Edildi')),
            FOREIGN KEY(user_id) REFERENCES Users(user_id),
            FOREIGN KEY(isbn) REFERENCES Books(isbn)
        )
    ''')
    
    conn.commit()
    print("Tablolar başarıyla oluşturuldu. Şimdi veriler yükleniyor...")

    # VERİ OKUMA VE AKTARIM İŞLEMLERİ
    try:
        books_csv_path = 'data/books.csv'
        users_csv_path = 'data/users.csv'
        
        # Books Tablosuna Veri Aktarımı
        books_df = pd.read_csv(books_csv_path, sep=';', on_bad_lines='skip', encoding='latin-1', low_memory=False)
        books_df = books_df[['ISBN', 'Book-Title', 'Book-Author', 'Publisher', 'Year-Of-Publication']].copy()
        books_df.columns = ['isbn', 'title', 'author', 'publisher', 'year']
        
        books_df['author'] = books_df['author'].fillna('Bilinmeyen Yazar')
        books_df['publisher'] = books_df['publisher'].fillna('Bilinmeyen Yayınevi')
        books_df['year'] = pd.to_numeric(books_df['year'], errors='coerce').fillna(0).astype(int)
        books_df['isbn'] = books_df['isbn'].str.strip()
        books_df = books_df.drop_duplicates(subset=['isbn'])
        
        books_df.to_sql('Books', conn, if_exists='append', index=False)
        print(f"{len(books_df)} adet kitap 'Books' tablosuna başarıyla aktarıldı.")

        # Users Tablosuna Veri Aktarımı
        users_df = pd.read_csv(users_csv_path, sep=';', on_bad_lines='skip', encoding='latin-1')
        users_df.columns = ['user_id', 'location', 'age']
        
        users_df['role'] = 'Öğrenci'
        users_df['password_hash'] = 'pbkdf2:sha256:default_hashed_password'
        users_df['email'] = users_df['user_id'].apply(lambda x: f"student{x}@ostimteknik.edu.tr")
        
        users_df = users_df[['user_id', 'email', 'password_hash', 'role']]
        users_df = users_df.drop_duplicates(subset=['user_id'])
        
        users_df.to_sql('Users', conn, if_exists='append', index=False)
        print(f"{len(users_df)} adet test kullanıcısı 'Users' tablosuna başarıyla aktarıldı.")
        
        # Varsayılan Yönetici Hesabı Ekleme
        cursor.execute('''
            INSERT INTO Users (user_id, email, password_hash, role)
            VALUES (999999, 'admin@ostimteknik.edu.tr', 'admin123_hash', 'Yönetici')
        ''')
        conn.commit()
        print("Yönetici hesabı eklendi: admin@ostimteknik.edu.tr")

    except FileNotFoundError as e:
        print(f"Hata: CSV dosyası bulunamadı. Lütfen 'data/' klasöründe 'books.csv' ve 'users.csv' dosyalarının olduğundan emin ol.")
        print(e)
    finally:
        conn.close()
        print("Veritabanı bağlantısı güvenli bir şekilde kapatıldı.")

if __name__ == "__main__":
    init_database_and_load_data()