Kutuphane Yonetim Sistemi API (IYD 328)

Bu proje, buyuk veri kumeleri (Books ve Users) ile calisan, SQLite tabanli, performans odakli ve modern arayuze sahip bir FastAPI kutuphane yonetim sistemi arkauc uygulamasidir.

---

Ozellikler

- Veri Sayfalama (Pagination): Yuz binlerce kitap verisini sistemi yormadan, sayfa sayfa hizlica listeler.
- Detay Sorgulama: ISBN numarasi ile spesifik kitap detaylarina aninda erisim saglar.
- Kimlik Dogrulama: Veritabanindaki kullanici bilgileriyle eslesen guvenli giris sistemi.
- Islem Simulasyonu: Kullanici ve kitap kontrollerini yaparak dinamik kitap odunc alma altyapisi.
- Gelismis Dikey Panel (Stoplight Elements): Klasik yatay Swagger yerine sol tarafta dikey menusu olan, hizli test edilebilir modern arayuz.

---

Kurulum ve Calistirma

Sanal Ortami Aktif Edin:
Benim bilgisayarimda VS Code biraz sorunlu oldugu icin kodu sanal ortamda Yani VENV'in uzerine insa ettim sizde calistirmak icin sadece talimatlara uyun
Projenizin ana dizininde terminali acin ve sanal ortami calistirin.
Kod: .\venv\Scripts\activate

Gerekli Kutuphaneleri Kurun:
FastAPI ve SQLite baglantilari icin gerekli paketlerin kurulu oldugundan emin olun.
Kod: pip install fastapi uvicorn pydantic pandas

Veritabanini Doldurun (Data Loader):
CSV dosyalarindaki verileri yerel library.db dosyasina aktarmak icin aktarim scriptini calistirin.
Kod: python data_loader.py

API Sunucusunu Baslatin:
Uygulamayi canliya almak ve otomatik yenileme modunda calistirmak icin:
Kod: uvicorn main:app --reload


Yukarda verdigim tum Kodlari sirasiyla VS Code de terminale yazarak ilerleye bilirsiniz


---

API Dokumantasyonu ve Canli Test

Sunucu ayaga kalktiktan sonra tarayicinizdan asagidaki adrese giderek sol dikey menuden tum endpoint'leri gorebilir, "Send Request" butonu ile canli test edebilirsiniz:

Adres: http://127.0.0.1:8000/docs

Test Giris Bilgileri (Admin)
E-posta: admin@ostimteknik.edu.tr
Sifre: admin123_hash