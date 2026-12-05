from sqlalchemy import select
from sqlalchemy.orm import Session
from database import engine
from models import Matkul

with Session(engine) as db:
    # 1. Cetak mata kuliah ber-SKS 3 urut nama
    q = select(Matkul).where(Matkul.sks == 3).order_by(Matkul.nama)
    semua = db.scalars(q).all()
    print("=== Matkul SKS 3 (Urut Nama) ===")
    for m in semua:
        print(f"{m.kode} - {m.nama} ({m.sks} SKS)")

    # 2. Tambah satu mata kuliah baru (jika belum ada)
    kode_baru = "IF25-21030"
    cek = db.scalars(select(Matkul).where(Matkul.kode == kode_baru)).first()
    if not cek:
        baru = Matkul(kode=kode_baru, nama="Kecerdasan Buatan", sks=3)
        db.add(baru)
        db.commit()  # <-- Untuk No. 4, hapus/komentari baris ini
        db.refresh(baru)
        print(f"\nBerhasil ditambah: {baru.kode} - {baru.nama} (id={baru.id})")
    else:
        print(f"\nData {cek.kode} - {cek.nama} sudah ada di database!")