from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database import SessionLocal, engine
from passlib.context import CryptContext
from pydantic import BaseModel
from jose import jwt, JWTError
from datetime import timedelta, datetime
import models

models.Base.metadata.create_all(bind=engine)
app = FastAPI()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth_scheme=OAuth2PasswordBearer(tokenUrl=("/Giris-Yap"))

SECRET_KEY ="Gizli Anahtar"
ALGORITHM ="HS256"
TOKEN_SURESI=30

def get_db():
    db=SessionLocal()

    try:
        yield db
    finally:
        db.close()

class KullaniciSchema(BaseModel):
    kullanici_adi : str
    sifre : str

class KutuphaneSchema(BaseModel):
    baslik: str
    yazar: str
    durum: str


def sifrele(sifre: str):
    return pwd_context.hash(sifre)

def token_olustur(veri: dict):
    kopya = veri.copy()
    bitis = datetime.utcnow() + timedelta(minutes=30)
    kopya.update({"exp": bitis})
    return jwt.encode(kopya, SECRET_KEY, algorithm=ALGORITHM)

@app.post("/kayit-ol")

def kayit_olustur(kullanici: KullaniciSchema, db: Session=Depends(get_db)):
    hashed_sifre = sifrele(kullanici.sifre)
    mevcut_kullanici = db.query(models.Kullanici).filter(models.Kullanici.kullanici_adi==kullanici.kullanici_adi).first()
    yeni_kullanici = models.Kullanici(
        kullanici_adi = kullanici.kullanici_adi, sifre= hashed_sifre
    )
    if mevcut_kullanici:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Mevcut Kullanıcı Adı")
    try:
        db.add(yeni_kullanici)
        db.commit()
        db.refresh(yeni_kullanici)

    except:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Kayıt esnasında bir hata oluştu")

    return{"mesaj": f"{yeni_kullanici.kullanici_adi} başarıyla kayıt oldu !"}



@app.post("/Giris-Yap")
def giris_yap(form:OAuth2PasswordRequestForm = Depends(), db: Session=Depends(get_db)):

    db_kullanici = db.query(models.Kullanici).filter(models.Kullanici.kullanici_adi == form.username).first()

    if not db_kullanici:
        return{"Kullanıcı Adı bulunamadı! "}
    
    if not pwd_context.verify(form.password, db_kullanici.sifre):
        return{"girdiğiniz şifre hatalıdır"}    
    
    token = token_olustur({"sub": form.username})
    
    return{"access_token": token, "token_type":"Bearer"}

def token_dogrula(token:str = Depends(oauth_scheme)):
    try:
        veri = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        kullanici_adi= veri.get("sub")
        if kullanici_adi is None:
            raise HTTPException(status_code=401, detail="Geçersiz Token")
        return kullanici_adi
    except JWTError:
        raise HTTPException(status_code=401, detail="Geçersiz Token")
@app.post("/kitap-ekle")
def kitap_ekle(kutuphane: KutuphaneSchema, db:Session=Depends(get_db), kullanici_adi: str=Depends(token_dogrula)):
    kullanici= db.query(models.Kullanici).filter(models.Kullanici.kullanici_adi == kullanici_adi).first()
    yeni_kitap = models.Kitap(
       baslik=kutuphane.baslik,
       yazar=kutuphane.yazar,
       durum=kutuphane.durum,
       kullanici_id = kullanici.id)
    #aynı kitaptan 2 tane olabileceği için kitap ayırmıyorum !!
    try:
        db.add(yeni_kitap)
        db.commit()
        db.refresh(yeni_kitap)
    except:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Kayıt esnasında bir hata oluştu")
    return {"mesaj": f"{yeni_kitap.baslik} eklendi. Güncel durum: {yeni_kitap.durum}"}

@app.get("/kitap-listele")

def kitap_listele(db:Session=Depends(get_db), kullanici_adi: str=Depends(token_dogrula)):
    kullanici = db.query(models.Kullanici).filter(models.Kullanici.kullanici_adi == kullanici_adi).first()
    kitaplar = db.query(models.Kitap).filter(models.Kitap.kullanici_id == kullanici.id).all()
    return kitaplar

@app.delete("/kitap-sil/{id}")

def kitap_sil(id:int, db:Session=Depends(get_db), kullanici_adi: str=Depends(token_dogrula)):
    silinecek_kitap= db.query(models.Kitap).filter(models.Kitap.id == id).first()
    if not silinecek_kitap:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aradığınız öge bulunamadı!")
    try:
        db.delete(silinecek_kitap)
        db.commit()
    except:
        db.rollback()

    return {"mesaj": f"{silinecek_kitap.baslik} Başarıyla silindi"}


@app.put("/kitap-guncelle/{id}")

def kitap_guncelle(id:int, kutuphane: KutuphaneSchema, db: Session=Depends(get_db), kullanici_adi: str=Depends(token_dogrula)):
    guncellenecek_kitap = db.query(models.Kitap).filter(models.Kitap.id == id).first()
    if not guncellenecek_kitap:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bulunamadı")
    guncellenecek_kitap.baslik = kutuphane.baslik
    guncellenecek_kitap.yazar = kutuphane.yazar
    guncellenecek_kitap.durum = kutuphane.durum

    db.commit()
    db.refresh(guncellenecek_kitap)
    return {"mesaj": f"{guncellenecek_kitap.baslik} güncellendi"}


@app.get("/kitap-ara")

def kitap_ara(kitap: str= None, yazar:str=None, db: Session= Depends(get_db), kullanici_adi :str= Depends(token_dogrula)):

    kitaplar = db.query(models.Kitap).filter( 
        or_( 
            models.Kitap.baslik == kitap,
            models.Kitap.yazar == yazar
        )).all()
    return kitaplar
