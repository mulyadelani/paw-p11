import asyncio
import os
import json
from typing import Literal
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ValidationError

load_dotenv()

app = FastAPI(title="API Ringkas Pengumuman")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

MODE = os.environ.get("LLM_MODE", "tiruan")
BASE = os.environ.get("LLM_BASE_URL", "http://localhost:11434/v1")
MODEL = os.environ.get("LLM_MODEL", "llama3.2")
KUNCI = os.environ.get("LLM_API_KEY", "")

# --- TODO 1: Model masukan, model keluaran, dan prompt sistem ---
class TeksIn(BaseModel):
    teks: str = Field(min_length=50)

class Ringkasan(BaseModel):
    poin: list[str] = Field(min_length=1, max_length=3)
    kategori: Literal["akademik", "kegiatan", "beasiswa", "lainnya"]

SISTEM = """Kamu meringkas pengumuman kampus untuk mahasiswa.
Balas HANYA JSON: {"poin": [maks 3 kalimat], "kategori": salah satu
dari akademik, kegiatan, beasiswa, lainnya}. Jangan menambah fakta."""

# --- TODO 2: Fungsi tanya_llm dan endpoint /ringkas ---
async def tanya_llm(sistem: str, isi: str) -> str:
    if MODE == "tiruan":
        await asyncio.sleep(4)
        return json.dumps({
            "poin": [
                "Ini adalah poin ringkasan contoh pertama dari mode tiruan.",
                "Ini adalah poin ringkasan contoh kedua dari mode tiruan."
            ],
            "kategori": "lainnya"
        })

    try:
        async with httpx.AsyncClient(timeout=60) as c:
            r = await c.post(
                f"{BASE}/chat/completions",
                headers={"Authorization": f"Bearer {KUNCI}"},
                json={
                    "model": MODEL,
                    "messages": [
                        {"role": "system", "content": sistem},
                        {"role": "user", "content": isi},
                    ],
                },
            )
            r.raise_for_status()
            return r.json()["choices"][0]["message"]["content"]
    except httpx.HTTPError:
        raise HTTPException(503, "Layanan AI sedang tidak dapat dihubungi")

@app.post("/ringkas", response_model=Ringkasan)
async def ringkas(m: TeksIn):
    jawaban = await tanya_llm(SISTEM, m.teks)
    try:
        return Ringkasan.model_validate_json(jawaban)
    except ValidationError:
        raise HTTPException(502, "Jawaban AI tidak sesuai format")

    