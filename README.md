# SHOPLENS

## SISTEM REKOMENDASI PRODUK

Temukan produk yang paling sesuai.
Sistem rekomendasi berbasis konten yang menemukan produk serupa berdasarkan karakteristik produk, kategori, subkategori, deskripsi, merek, dan fitur numerik.

---

## RINGKASAN SISTEM

### Jumlah Produk

**1.000**
Produk dalam dataset

### Recommendation Records

**5.000**
Rekomendasi yang dihasilkan

### Mean Similarity

**0.7989**
Rata-rata tingkat kemiripan

### Top-1 Similarity

**0.8142**
Rata-rata kemiripan rekomendasi pertama

### Top-1 Category Match

**100%**
Kesesuaian kategori utama

### Top-5 Subcategory Match

**100%**
Kesesuaian subkategori

---

# MESIN REKOMENDASI

## Cari Produk Serupa

Pilih produk untuk melihat lima rekomendasi dengan tingkat kemiripan tertinggi.

**Sistem Aktif**

### ASUS Mouse Ed. 462

**Lihat Rekomendasi →**

---

# PRODUK DIPILIH

## ASUS Mouse Ed. 462

**ASUS**
Elektronik
Mouse

Produk ini digunakan sebagai dasar pencarian produk yang memiliki karakteristik serupa.

**Produk Acuan**

---

# HASIL REKOMENDASI

## 5 Produk Teratas

Diurutkan berdasarkan tingkat kemiripan dari yang paling tinggi.

**5 hasil**

### RANK 1

**ASUS Mouse Ed. 400**

ASUS
Elektronik
Mouse

**Tingkat Kemiripan**
**0.8063**

80.6% kemiripan

---

### RANK 2

**ASUS Mouse Ed. 535**

ASUS
Elektronik
Mouse

**Tingkat Kemiripan**
**0.8022**

80.2% kemiripan

---

### RANK 3

**ASUS Mouse Ed. 751**

ASUS
Elektronik
Mouse

**Tingkat Kemiripan**
**0.8012**

80.1% kemiripan

---

### RANK 4

**ASUS Mouse Ed. 568**

ASUS
Elektronik
Mouse

**Tingkat Kemiripan**
**0.7967**

79.7% kemiripan

---

### RANK 5

**Logitech Mouse Ed. 279**

Logitech
Elektronik
Mouse

**Tingkat Kemiripan**
**0.6797**

68.0% kemiripan

---

# ✦ CARA KERJA REKOMENDASI

## Mengapa produk ini direkomendasikan?

ShopLens membandingkan karakteristik produk acuan dengan produk lain menggunakan beberapa atribut produk. Sistem menghitung tingkat kemiripan dan mengurutkan produk berdasarkan skor tertinggi untuk menghasilkan lima rekomendasi teratas.

## Content-Based Recommendation

ShopLens menggunakan pendekatan **Content-Based Filtering** untuk menemukan produk yang memiliki karakteristik serupa berdasarkan informasi produk.

### Judul Produk

**45%**

### Deskripsi

**20%**

### Subkategori

**20%**

### Kategori Utama

**10%**

### Merek

**5%**

---

# VALIDASI MODEL

## Struktur Recommendation

Model menghasilkan tepat lima rekomendasi untuk setiap produk.

### Expected Recommendations

**5.000**

### Actual Recommendations

**5.000**

### Self Recommendations

**0**

### Duplicate Pairs

**0**

### Invalid Similarity Scores

**0**

### Invalid Ranks

**0**

Hasil validasi menunjukkan bahwa seluruh output memenuhi struktur Top-5 tanpa rekomendasi terhadap produk itu sendiri, pasangan duplikat, maupun skor atau peringkat yang tidak valid.

---

# EVALUASI REKOMENDASI

## Overall Similarity

### Mean Similarity

**0.7989**

### Minimum Similarity

**0.6760**

### Maximum Similarity

**1.0000**

---

## Top-1 Evaluation

### Category Match

**100.00%**

### Subcategory Match

**100.00%**

### Mean Similarity

**0.8142**

---

## Top-5 Evaluation

### Category Match

**100.00%**

### Subcategory Match

**100.00%**

### Mean Similarity

**0.7989**

Hasil evaluasi menunjukkan bahwa rekomendasi yang dihasilkan tetap berada dalam kategori utama dan subkategori yang sesuai pada dataset yang dievaluasi.

---

# RECOMMENDATION QUALITY

## Diversity & Concentration

### Unique Recommended Products

**360**

Produk unik yang muncul sebagai rekomendasi.

### Unique Products per Top-5

**5.00**

Setiap daftar rekomendasi rata-rata berisi lima produk yang berbeda.

### Unique Brands per Top-5

**1.13**

Rekomendasi cenderung berasal dari merek yang serupa karena model mempertimbangkan kemiripan atribut produk.

### Highest Product Share

**0.80%**

Produk yang paling sering direkomendasikan hanya menyumbang 0.80% dari seluruh recommendation slots.

---

# TENTANG SISTEM

## Rekomendasi Berbasis Konten

ShopLens merupakan sistem rekomendasi produk berbasis **Content-Based Filtering** yang menggunakan karakteristik produk untuk menemukan produk serupa.

Model menggabungkan:

* TF-IDF untuk representasi fitur teks
* Cosine Similarity untuk menghitung kemiripan
* Category-aware candidate generation
* Normalisasi fitur numerik
* Weighted similarity scoring

Sistem memproses **1.000 produk** dan menghasilkan **5.000 recommendation records**, dengan lima rekomendasi untuk setiap produk sumber.

---

# PIPELINE REKOMENDASI

**Product Dataset**
↓
**Data Cleaning**
↓
**Feature Engineering**
↓
**TF-IDF & Numerical Features**
↓
**Category-Aware Candidate Generation**
↓
**Similarity Scoring**
↓
**Top-5 Recommendations**
↓
**Model Evaluation & Quality Analysis**
↓
**Dashboard**

---

# SHOPLENS

**Sistem Rekomendasi Produk Berbasis Konten**

Content-Based Product Recommendation System
