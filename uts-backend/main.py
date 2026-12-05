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