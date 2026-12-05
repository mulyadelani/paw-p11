from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    judul: Mapped[str] = mapped_column(String(120), nullable=False)
    deskripsi: Mapped[str | None] = mapped_column(Text, nullable=True)
    teknologi: Mapped[str] = mapped_column(String(150), nullable=False)
    link_github: Mapped[str | None] = mapped_column(String(255), nullable=True)
    tahun: Mapped[int] = mapped_column(Integer, nullable=False)