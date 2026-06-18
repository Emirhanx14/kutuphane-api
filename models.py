from sqlalchemy import Column, Integer, String, ForeignKey
from database import Base


class Kullanici(Base):
    __tablename__="kullanicilar"
    id = Column(Integer, primary_key=True, index=True)
    kullanici_adi= Column(String, unique=True)
    sifre = Column(String)

class Kitap(Base):
    __tablename__="kitaplar"
    id= Column(Integer, primary_key=True, index=True)
    baslik =Column(String)
    yazar = Column(String)
    durum = Column(String)
    kullanici_id =Column(Integer, ForeignKey("kullanicilar.id"))

