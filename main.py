from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API KRS")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

@app.get("/matkul")
def list_matkul(sks: int | None = None, limit: int = BATAS_BAWAAN):
    hasil = data_matkul
    if sks is not None:
        hasil = [m for m in hasil if m["sks"] == sks]
    return hasil[:limit]

@app.get("/matkul/{kode}")
def detail_matkul(kode: str):
    for m in data_matkul:
        if m["kode"] == kode:
            return m
    raise HTTPException(status_code=404, detail=f"Matkul {kode} tidak ditemukan")

@app.get("/halo/{nama}")
def sapa(nama: str):
    return {"pesan": f"Halo, {nama}!"}