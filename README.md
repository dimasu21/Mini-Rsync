# Mini Rsync / Data Deduplication (PySync)

Proyek ini adalah implementasi sederhana dari sistem sinkronisasi file cerdas (mirip Rsync) menggunakan **Content Defined Chunking (CDC)** dengan algoritma **Rabin-Karp Rolling Hash**.

Sistem ini memecah file menjadi potongan-potongan (chunks) berdasarkan isinya, bukan ukuran tetap. Hal ini memungkinkan sistem untuk mendeteksi pergeseran data (misalnya penyisipan teks di awal file) dan hanya mengirimkan potongan yang benar-benar baru, sehingga menghemat bandwidth dan penyimpanan (Deduplikasi).

## 🚀 Fitur

-   **Content Defined Chunking (CDC)**: Memotong file secara dinamis menggunakan Rolling Hash.
-   **Deduplikasi Data**: Hanya menyimpan satu salinan untuk potongan data yang sama, meskipun nama filenya berbeda atau posisinya bergeser.
-   **Deteksi Pergeseran (Shift Detection)**: Tahan terhadap penyisipan/penghapusan byte di tengah file.
-   **GUI Visual**: Antarmuka web menggunakan Streamlit untuk memvisualisasikan proses chunking dan deduplikasi.
-   **CLI**: Command Line Interface untuk backup dan restore.

## 📦 Instalasi

Pastikan Anda sudah menginstall Python. Kemudian install library yang dibutuhkan:

```bash
pip install streamlit pandas
```

## 🖥️ Cara Penggunaan

### 1. Menggunakan Antarmuka Web (GUI)
Cara termudah untuk mencoba dan memahami sistem ini.

```bash
streamlit run app.py
```
Akan membuka browser dimana Anda bisa:
-   Mengupload file untuk dibackup.
-   Melihat visualisasi chunk (Hijau = Baru, Abu-abu = Deduplikasi).
-   Melihat statistik penghematan data.

### 2. Menggunakan Command Line (CLI)

**Backup File:**
```bash
python main.py backup <nama_file> --store my_store --manifest manifest.json
```
Contoh:
```bash
python main.py backup dokumen.pdf
```

**Restore File:**
```bash
python main.py restore <manifest_file> <output_file> --store my_store
```
Contoh:
```bash
python main.py restore manifest.json dokumen_restore.pdf
```

## 📂 Struktur Project

-   `rolling_hash.py`: Implementasi algoritma Rabin-Karp Rolling Hash.
-   `chunker.py`: Logika pemotongan file (CDC).
-   `store.py`: Sistem penyimpanan chunk sederhana (berbasis file).
-   `main.py`: Program utama untuk CLI.
-   `app.py`: Program antarmuka web (Streamlit).
-   `test_sync.py`: Script pengujian otomatis untuk memverifikasi deduplikasi.

## 🧪 Pengujian
Anda dapat menjalankan script tes otomatis untuk membuktikan bahwa deduplikasi berfungsi saat ada penyisipan data:

```bash
python test_sync.py
```
Script ini akan membuat file, membackupnya, menyisipkan data di awal, membackup lagi, dan memverifikasi bahwa hanya data baru yang dikirim.
