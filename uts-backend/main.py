import asyncio
import json
import os
from typing import Literal
import httpx
from pydantic import Field, ValidationError
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models import Project

app = FastAPI(title="API Portofolio Proyek")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DB = Annotated[Session, Depends(get_db)]


class ProjectIn(BaseModel):
    judul: str = Field(..., min_length=2, max_length=120)
    deskripsi: str | None = None
    teknologi: str = Field(..., min_length=2, max_length=150)
    link_github: str | None = None
    tahun: int = Field(..., ge=2000, le=2100)


class ProjectOut(ProjectIn):
    model_config = ConfigDict(from_attributes=True)
    id: int


@app.get("/projects", response_model=list[ProjectOut])
def daftar_projects(db: DB):
    return db.scalars(select(Project).order_by(Project.id)).all()


@app.post("/projects", response_model=ProjectOut, status_code=status.HTTP_201_CREATED)
def tambah_project(p: ProjectIn, db: DB):
    baru = Project(**p.model_dump())
    db.add(baru)
    db.commit()
    db.refresh(baru)
    return baru

@app.put("/projects/{project_id}", response_model=ProjectOut)
def ubah_project(project_id: int, p: ProjectIn, db: DB):
    data = db.get(Project, project_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"Project ID {project_id} tidak ditemukan")
    data.judul = p.judul
    data.deskripsi = p.deskripsi
    data.teknologi = p.teknologi
    data.link_github = p.link_github
    data.tahun = p.tahun
    db.commit()
    db.refresh(data)
    return data


@app.delete("/projects/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def hapus_project(project_id: int, db: DB):
    data = db.get(Project, project_id)
    if not data:
        raise HTTPException(status_code=404, detail=f"Project ID {project_id} tidak ditemukan")
    db.delete(data)
    db.commit()

# --- Fitur AI Pertemuan 13: Saran Kategori & Ringkasan Proyek ---
LLM_MODE = os.environ.get("LLM_MODE", "tiruan")
LLM_BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
LLM_MODEL = os.environ.get("LLM_MODEL", "llama3.2")
LLM_KEY = os.environ.get("LLM_API_KEY", "")

class SaranIn(BaseModel):
    judul: str = Field(min_length=3)
    teknologi: str = ""
    catatan: str = Field(min_length=15)

class SaranOut(BaseModel):
    kategori: Literal[
        "Aplikasi Web",
        "Aplikasi Mobile",
        "Kecerdasan Buatan",
        "Internet of Things",
        "Sistem Informasi Geografis",
    ]
    ringkasan: str = Field(min_length=10)

SISTEM_SARAN = """Kamu asisten portofolio proyek mahasiswa informatika.
Dari judul, teknologi, dan catatan proyek, balas HANYA JSON:
{"kategori": salah satu dari "Aplikasi Web", "Aplikasi Mobile", "Kecerdasan Buatan", "Internet of Things", "Sistem Informasi Geografis",
"ringkasan": "1-2 kalimat deskripsi proyek yang rapi dan profesional"}.
Jangan menambah fakta atau teknologi yang tidak disebut pengguna."""
async def tanya_llm_saran(isi: str) -> str:
    if LLM_MODE == "tiruan":
        await asyncio.sleep(3)
        teks_kecil = isi.lower()
        if any(k in teks_kecil for k in ["flutter", "android", "mobile", "kotlin"]):
            kat = "Aplikasi Mobile"
        elif any(k in teks_kecil for k in ["ai", "ml", "machine learning", "llm", "python"]):
            kat = "Kecerdasan Buatan"
        elif any(k in teks_kecil for k in ["iot", "esp32", "arduino", "sensor"]):
            kat = "Internet of Things"
        elif any(k in teks_kecil for k in ["gis", "peta", "leaflet", "qgis", "spasial"]):
            kat = "Sistem Informasi Geografis"
        else:
            kat = "Aplikasi Web"
        return json.dumps({
            "kategori": kat,
            "ringkasan": f"Proyek {kat.lower()} yang dikembangkan untuk menyelesaikan kebutuhan pengguna secara terstruktur berdasarkan catatan proyek."
        })

    try:
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(
                f"{LLM_BASE}/chat/completions",
                headers={"Authorization": f"Bearer {LLM_KEY}"},
                json={
                    "model": LLM_MODEL,
                    "messages": [
                        {"role": "system", "content": SISTEM_SARAN},
                        {"role": "user", "content": isi},
                    ],
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI sedang tidak dapat dihubungi")

@app.post("/projects/saran", response_model=SaranOut)
async def saran_proyek(m: SaranIn):
    isi = f"Judul: {m.judul}\nTeknologi: {m.teknologi}\nCatatan: {m.catatan}"
    jawaban = await tanya_llm_saran(isi)
    try:
        return SaranOut.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")