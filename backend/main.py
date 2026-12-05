import json
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, StrictInt

app = FastAPI(
    title="API Dashboard Perpustakaan (Soal A)",
    description="REST API FastAPI in-memory untuk manajemen koleksi buku UTS Web Application Development.",
    version="1.0.0",
)

# Aktifkan CORS agar frontend Vue lokal (Vite :5173) bisa memanggil backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Skema Pydantic (validasi field wajib & tipe data)
class BookBase(BaseModel):
    judul: str = Field(..., min_length=1, description="Judul buku")
    penulis: str = Field(..., min_length=1, description="Nama penulis buku")
    kategori: str = Field(..., min_length=1, description="Kategori buku")
    stok: StrictInt = Field(..., ge=0, description="Jumlah stok buku (wajib angka bulat >= 0)")


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    judul: Optional[str] = Field(None, min_length=1)
    penulis: Optional[str] = Field(None, min_length=1)
    kategori: Optional[str] = Field(None, min_length=1)
    stok: Optional[StrictInt] = Field(None, ge=0)


class Book(BookBase):
    id: int


# Penyimpanan in-memory (list Python, bukan database)
books_db: List[Book] = []


def load_seed_data() -> None:
    seed_path = Path(__file__).resolve().parent / "seed_books.json"
    if not seed_path.exists():
        raise FileNotFoundError(f"File seed tidak ditemukan di: {seed_path}")

    with open(seed_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    books_db.clear()
    for item in raw_data:
        books_db.append(Book(**item))


@app.on_event("startup")
def startup_event():
    load_seed_data()


@app.get(
    "/books",
    response_model=List[Book],
    summary="Ambil semua data buku",
    description="Mengembalikan seluruh daftar buku yang tersimpan di list in-memory.",
)
def get_books():
    return books_db


@app.post(
    "/books",
    response_model=Book,
    status_code=status.HTTP_201_CREATED,
    summary="Tambah buku baru",
    description="Menambahkan buku baru ke list in-memory dengan ID otomatis.",
)
def create_book(payload: BookCreate):
    next_id = max((book.id for book in books_db), default=0) + 1
    new_book = Book(id=next_id, **payload.model_dump())
    books_db.append(new_book)
    return new_book


@app.delete(
    "/books/{book_id}",
    status_code=status.HTTP_200_OK,
    summary="Hapus buku berdasarkan ID",
    description="Menghapus satu data buku dari list in-memory berdasarkan ID.",
)
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            deleted = books_db.pop(index)
            return {"message": "Buku berhasil dihapus", "deleted_id": deleted.id}
    raise HTTPException(status_code=404, detail=f"Buku dengan ID {book_id} tidak ditemukan")


@app.patch(
    "/books/{book_id}",
    response_model=Book,
    summary="Update data/stok buku (Bonus)",
    description="Mengubah sebagian field buku (misalnya update stok) berdasarkan ID.",
)
def update_book(book_id: int, payload: BookUpdate):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            updated_data = book.model_dump()
            patch_data = payload.model_dump(exclude_unset=True)
            updated_data.update(patch_data)
            books_db[index] = Book(**updated_data)
            return books_db[index]
    raise HTTPException(status_code=404, detail=f"Buku dengan ID {book_id} tidak ditemukan")