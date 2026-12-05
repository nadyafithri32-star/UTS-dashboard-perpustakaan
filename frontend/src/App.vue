<script setup>
import { ref, computed, onMounted } from 'vue'

const API_URL = 'http://127.0.0.1:8000/books'

// State utama dari backend
const books = ref([])
const isLoading = ref(false)
const isSubmitting = ref(false)
const errorMessage = ref('')

// State pencarian & pengurutan
const searchQuery = ref('')
const sortOrder = ref('asc') // 'asc' (A-Z) | 'desc' (Z-A)

// State form tambah buku
const showForm = ref(false)
const newBook = ref({
  judul: '',
  penulis: '',
  kategori: '',
  stok: 0,
})

// 1. Fetch data (GET) dengan async/await & try/catch
async function fetchBooks() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const response = await fetch(API_URL)
    if (!response.ok) {
      throw new Error(`Gagal memuat data (Status: ${response.status})`)
    }
    books.value = await response.json()
  } catch (err) {
    errorMessage.value = err.message || 'Tidak dapat terhubung ke server backend.'
  } finally {
    isLoading.value = false
  }
}

// 2. Tambah buku (POST) lalu refresh daftar dari backend
async function addBook() {
  if (!newBook.value.judul.trim() || !newBook.value.penulis.trim() || !newBook.value.kategori.trim()) {
    return
  }

  isSubmitting.value = true
  errorMessage.value = ''
  try {
    const payload = {
      judul: newBook.value.judul.trim(),
      penulis: newBook.value.penulis.trim(),
      kategori: newBook.value.kategori.trim(),
      stok: Number(newBook.value.stok),
    }

    const response = await fetch(API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })

    if (!response.ok) {
      throw new Error(`Gagal menambah buku (Status: ${response.status})`)
    }

    newBook.value = { judul: '', penulis: '', kategori: '', stok: 0 }
    showForm.value = false
    await fetchBooks()
  } catch (err) {
    errorMessage.value = err.message || 'Gagal menyimpan buku baru.'
  } finally {
    isSubmitting.value = false
  }
}

// 3. Hapus buku (DELETE) lalu perbarui daftar dari backend
async function deleteBook(id) {
  errorMessage.value = ''
  try {
    const response = await fetch(`${API_URL}/${id}`, {
      method: 'DELETE',
    })

    if (!response.ok) {
      throw new Error(`Gagal menghapus buku (Status: ${response.status})`)
    }

    await fetchBooks()
  } catch (err) {
    errorMessage.value = err.message || 'Gagal menghapus data buku.'
  }
}

// 4. Computed pencarian berdasarkan judul atau penulis (.filter)
const filteredBooks = computed(() => {
  const keyword = searchQuery.value.trim().toLowerCase()
  if (!keyword) return books.value

  return books.value.filter(
    (book) =>
      book.judul.toLowerCase().includes(keyword) ||
      book.penulis.toLowerCase().includes(keyword)
  )
})

// 5. Computed berantai di atas hasil pencarian untuk urutkan A-Z / Z-A (.sort)
const sortedBooks = computed(() => {
  return [...filteredBooks.value].sort((a, b) => {
    const compare = a.judul.localeCompare(b.judul, 'id', { sensitivity: 'base' })
    return sortOrder.value === 'asc' ? compare : -compare
  })
})

function toggleSortOrder() {
  sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
}

// 6. 4 Tile Ringkasan dihitung murni dengan computed + native array methods
const totalBooks = computed(() => books.value.length)

const lowOrEmptyCount = computed(
  () => books.value.filter((book) => book.stok <= 5).length
)

const uniqueCategoriesCount = computed(
  () => new Set(books.value.map((book) => book.kategori)).size
)

const totalExemplars = computed(() =>
  books.value.reduce((total, book) => total + book.stok, 0)
)

// 7. Helper badge status stok (0 = Habis, 1-5 = Menipis, >=6 = Tersedia)
function getStockLabel(stok) {
  if (stok === 0) return 'Stok Habis'
  if (stok <= 5) return 'Menipis'
  return 'Tersedia'
}

function getStockClass(stok) {
  if (stok === 0) return 'badge-habis'
  if (stok <= 5) return 'badge-menipis'
  return 'badge-tersedia'
}

onMounted(() => {
  fetchBooks()
})
</script>

<template>
  <main class="container">
    <header class="page-header">
      <h1>Dashboard Perpustakaan</h1>
      <p class="subtitle">Manajemen koleksi buku dan pemantauan stok</p>
    </header>

    <!-- Baris 4 Tile Ringkasan -->
    <section class="stats-grid" aria-label="Ringkasan Data Buku">
      <article class="stat-card">
        <span class="stat-label">Total Buku</span>
        <strong class="stat-value">{{ totalBooks }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Stok Menipis + Habis</span>
        <strong class="stat-value stat-warning">{{ lowOrEmptyCount }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Jumlah Kategori</span>
        <strong class="stat-value">{{ uniqueCategoriesCount }}</strong>
      </article>
      <article class="stat-card">
        <span class="stat-label">Total Eksemplar</span>
        <strong class="stat-value">{{ totalExemplars }}</strong>
      </article>
    </section>

    <!-- Toolbar: Pencarian, Urutkan, Tombol Tambah -->
    <section class="toolbar">
      <input
        v-model="searchQuery"
        type="search"
        class="search-input"
        placeholder="Cari judul atau penulis..."
        aria-label="Cari judul atau penulis"
      />
      <div class="toolbar-actions">
        <button type="button" class="btn btn-secondary" @click="toggleSortOrder">
          Urutkan: {{ sortOrder === 'asc' ? 'A - Z' : 'Z - A' }}
        </button>
        <button type="button" class="btn btn-primary" @click="showForm = !showForm">
          {{ showForm ? 'Tutup Form' : '+ Tambah Buku' }}
        </button>
      </div>
    </section>

    <!-- Form Tambah Buku -->
    <form v-if="showForm" class="add-form" @submit.prevent="addBook">
      <div class="form-grid">
        <label class="form-field">
          <span>Judul Buku</span>
          <input v-model="newBook.judul" type="text" required placeholder="Contoh: Arsitektur Web Modern" />
        </label>
        <label class="form-field">
          <span>Penulis</span>
          <input v-model="newBook.penulis" type="text" required placeholder="Contoh: Rendra Pratama" />
        </label>
        <label class="form-field">
          <span>Kategori</span>
          <input v-model="newBook.kategori" type="text" required placeholder="Contoh: Teknologi" />
        </label>
        <label class="form-field">
          <span>Stok</span>
          <input v-model.number="newBook.stok" type="number" min="0" required />
        </label>
      </div>
      <div class="form-actions">
        <button type="submit" class="btn btn-primary" :disabled="isSubmitting">
          {{ isSubmitting ? 'Menyimpan...' : 'Simpan Buku' }}
        </button>
      </div>
    </form>

    <!-- Status UI: Loading / Error / Kosong / Berhasil -->
    <div v-if="isLoading" class="status-box status-loading">
      Memuat daftar buku dari server...
    </div>

    <div v-else-if="errorMessage" class="status-box status-error">
      <p>{{ errorMessage }}</p>
      <button type="button" class="btn btn-secondary" @click="fetchBooks">Coba Lagi</button>
    </div>

    <div v-else-if="sortedBooks.length === 0" class="status-box status-empty">
      Tidak ada buku yang cocok dengan pencarian "{{ searchQuery }}".
    </div>

    <section v-else class="table-wrapper">
      <table class="book-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>Judul</th>
            <th>Penulis</th>
            <th>Kategori</th>
            <th>Stok</th>
            <th>Status</th>
            <th>Aksi</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="book in sortedBooks" :key="book.id">
            <td>{{ book.id }}</td>
            <td class="col-title">{{ book.judul }}</td>
            <td>{{ book.penulis }}</td>
            <td>{{ book.kategori }}</td>
            <td>{{ book.stok }}</td>
            <td>
              <span class="badge" :class="getStockClass(book.stok)">
                {{ getStockLabel(book.stok) }}
              </span>
            </td>
            <td>
              <button type="button" class="btn btn-danger" @click="deleteBook(book.id)">
                Hapus
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>
  </main>
</template>

<style>
*,
*::before,
*::after {
  box-sizing: border-box;
}

body {
  margin: 0;
  font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background-color: #f4f6f9;
  color: #1e293b;
}
</style>

<style scoped>
.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 16px;
}

.page-header {
  margin-bottom: 20px;
}

.page-header h1 {
  margin: 0 0 4px;
  font-size: 1.5rem;
}

.subtitle {
  margin: 0;
  color: #64748b;
  font-size: 0.95rem;
}

/* Mobile-first (< 768px): 1 kolom agar aman di 375px tanpa scroll horizontal */
.stats-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  margin-bottom: 20px;
}

.stat-card {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.stat-label {
  font-size: 0.85rem;
  color: #64748b;
}

.stat-value {
  font-size: 1.75rem;
  color: #0f172a;
}

.stat-warning {
  color: #b45309;
}

/* Toolbar responsif dengan flex-wrap */
.toolbar {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 16px;
}

.search-input {
  flex: 1 1 240px;
  min-width: 0;
  padding: 10px 12px;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  font-size: 0.95rem;
  background: #ffffff;
}

.toolbar-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.btn {
  padding: 10px 14px;
  border: none;
  border-radius: 8px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
}

.btn-primary {
  background-color: #2563eb;
  color: #ffffff;
}

.btn-secondary {
  background-color: #e2e8f0;
  color: #1e293b;
}

.btn-danger {
  background-color: #fee2e2;
  color: #b91c1c;
  padding: 6px 10px;
  font-size: 0.85rem;
}

/* Form tambah buku */
.add-form {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 16px;
  margin-bottom: 20px;
}

.form-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 0.85rem;
  font-weight: 600;
}

.form-field input {
  padding: 8px 10px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  font-size: 0.95rem;
}

.form-actions {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}

/* Status UI */
.status-box {
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  padding: 24px;
  text-align: center;
  color: #475569;
}

.status-error {
  border-color: #fecaca;
  background: #fef2f2;
  color: #991b1b;
}

/* Tabel dengan scroll horizontal aman di layar sempit */
.table-wrapper {
  width: 100%;
  overflow-x: auto;
  background: #ffffff;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
}

.book-table {
  width: 100%;
  border-collapse: collapse;
  min-width: 640px;
}

.book-table th,
.book-table td {
  padding: 12px 14px;
  text-align: left;
  border-bottom: 1px solid #f1f5f9;
  font-size: 0.92rem;
}

.book-table th {
  background: #f8fafc;
  font-weight: 600;
  color: #475569;
}

.col-title {
  font-weight: 600;
}

/* Badge Status Stok */
.badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.8rem;
  font-weight: 600;
  white-space: nowrap;
}

.badge-tersedia {
  background-color: #dcfce7;
  color: #166534;
}

.badge-menipis {
  background-color: #fef3c7;
  color: #92400e;
}

.badge-habis {
  background-color: #fee2e2;
  color: #991b1b;
}

/* Breakpoint Tablet: 768px - 1023px */
@media (min-width: 768px) and (max-width: 1023px) {
  .container {
    padding: 24px;
  }

  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .form-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

/* Breakpoint Desktop: >= 1024px */
@media (min-width: 1024px) {
  .container {
    padding: 32px 24px;
  }

  .stats-grid {
    grid-template-columns: repeat(4, 1fr);
  }

  .form-grid {
    grid-template-columns: repeat(4, 1fr);
  }
}
</style>