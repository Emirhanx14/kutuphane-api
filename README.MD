# Kütüphane API

Kullanıcıların kişisel kitap listelerini yönetebileceği bir REST API.

## Kurulum

1. Repoyu klonla
2. Sanal ortam oluştur: `python -m venv venv`
3. Aktif et: `venv\Scripts\activate`
4. Paketleri kur: `pip install fastapi uvicorn sqlalchemy passlib python-jose`
5. Çalıştır: `python -m uvicorn main:app --reload`

## Endpointler

| Method | URL | Açıklama |
|--------|-----|----------|
| POST | /kayit-ol | Kullanıcı kaydı |
| POST | /Giris-Yap | Giriş, token al |
| POST | /kitap-ekle | Kitap ekle |
| GET | /kitap-listele | Kitapları listele |
| GET | /kitap-ara | Kitap ara |
| PUT | /kitap-guncelle/{id} | Kitap güncelle |
| DELETE | /kitap-sil/{id} | Kitap sil |

## Teknolojiler

- FastAPI
- SQLAlchemy
- SQLite
- JWT Authentication