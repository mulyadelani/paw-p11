from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class MatkulIn(BaseModel):
    kode: str = Field(..., min_length=3, max_length=15)
    nama: str = Field(..., min_length=3, max_length=100)
    sks: int = Field(..., ge=1, le=6)

class MatkulOut(MatkulIn):
    pass

data_matkul = [
    {"kode": "IF25-22014", "nama": "Pengembangan Aplikasi Web", "sks": 3},
    {"kode": "IF25-22011", "nama": "Basis Data", "sks": 3},
    {"kode": "IF25-22012", "nama": "Struktur Data", "sks": 4},
    {"kode": "IF25-22013", "nama": "Jaringan Komputer", "sks": 3},
    {"kode": "IF25-22015", "nama": "Sistem Operasi", "sks": 3},
    {"kode": "IF25-22016", "nama": "Rekayasa Perangkat Lunak", "sks": 3},
]

A = 9  # Ganti dengan digit terakhir NIM kamu (jika 0, tetap 5)
BATAS_BAWAAN = 9 + A

@app.get("/")
def beranda():
    return {"pesan": "API KRS berjalan"}

@app.get("/halo/{nama}")
def sapa(nama: str):
    return {"pesan": f"Halo, {nama}!"}

@app.get("/matkul", response_model=list[MatkulOut])
def list_matkul(sks: int | None = None, limit: int = BATAS_BAWAAN):
    hasil = data_matkul
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:limit]

@app.get("/matkul/{kode}", response_model=MatkulOut)
def detail_matkul(kode: str):
    for m in data_matkul:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")

@app.post("/matkul", response_model=MatkulOut, status_code=status.HTTP_201_CREATED)
def tambah_matkul(item: MatkulIn):
    if any(m["kode"] == item.kode for m in data_matkul):
        raise HTTPException(status_code=409, detail=f"Kode matkul {item.kode} sudah ada")
    baru = item.model_dump()
    data_matkul.append(baru)
    return baru

@app.put("/matkul/{kode}", response_model=MatkulOut)
def ubah_matkul(kode: str, item: MatkulIn):
    for idx, m in enumerate(data_matkul):
        if m["kode"] == kode:
            diubah = item.model_dump()
            data_matkul[idx] = diubah
            return diubah
    raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")

@app.delete("/matkul/{kode}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_matkul(kode: str):
    for idx, m in enumerate(data_matkul):
        if m["kode"] == kode:
            data_matkul.pop(idx)
            return
    raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")