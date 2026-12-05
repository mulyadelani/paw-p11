from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Matkul

app = FastAPI(title="API KRS PostgreSQL")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=4, max_length=12)
    nama: str = Field(..., min_length=2)
    sks: int = Field(..., ge=1, le=6)
    deskripsi: str | None = None


class MatkulOut(MatkulIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.get("/matkul", response_model=list[MatkulOut])
def daftar_matkul(db: DB):
    return db.scalars(select(Matkul).order_by(Matkul.id)).all()


@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(m: MatkulIn, db: DB):
    cek = db.scalars(select(Matkul).where(Matkul.kode == m.kode)).first()
    if cek:
        raise HTTPException(status_code=409, detail=f"Kode {m.kode} sudah ada")
    baru = Matkul(**m.model_dump())
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return baru


@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, m: MatkulIn, db: DB):
    data = db.scalars(select(Matkul).where(Matkul.kode == kode)).first()
    if not data:
        raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")
    data.kode = m.kode
    data.nama = m.nama
    data.sks = m.sks
    data.deskripsi = m.deskripsi
    db.commit()
    db.refresh(data)
    return data


@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str, db: DB):
    data = db.scalars(select(Matkul).where(Matkul.kode == kode)).first()
    if not data:
        raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")
    db.delete(data)
    db.commit()