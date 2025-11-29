import streamlit as st
import os
import time
import pandas as pd
import shutil
from chunker import FileChunker
from store import ChunkStore

st.set_page_config(page_title="Mini Rsync / Deduplikasi", layout="wide")

st.title("🔄 Mini Rsync / Deduplikasi Data")
st.markdown("""
Alat ini mendemonstrasikan **Content Defined Chunking (CDC)** menggunakan algoritma Rabin-Karp.
Program ini memecah file menjadi potongan-potongan berdasarkan isinya, memungkinkannya mendeteksi pergeseran data dan hanya mengunggah bagian yang berubah.
""")

# Sidebar Configuration
st.sidebar.header("Konfigurasi")
store_dir = st.sidebar.text_input("Direktori Penyimpanan", "store")
window_size = st.sidebar.number_input("Ukuran Jendela Rolling Hash", value=48)
mask_bits = st.sidebar.number_input("Mask Bits (Ukuran Chunk Rata-rata = 2^bits)", value=13)

# Initialize Store
if "store" not in st.session_state:
    st.session_state.store = ChunkStore(store_dir)

# Helper to process file
def process_file(file_path):
    chunker = FileChunker(window_size=window_size, mask_bits=mask_bits)
    store = ChunkStore(store_dir)
    
    chunks_info = []
    total_size = 0
    new_size = 0
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    # We need to read the file to count bytes for progress (optional, but good for UX)
    file_size = os.path.getsize(file_path)
    processed_bytes = 0
    
    start_time = time.time()
    
    for offset, size, sha256, data in chunker.chunk_file(file_path):
        _, is_new = store.put(data)
        
        chunks_info.append({
            "offset": offset,
            "size": size,
            "hash": sha256,
            "status": "Baru" if is_new else "Deduplikasi",
            "color": "#28a745" if is_new else "#6c757d" # Green for new, Grey for old
        })
        
        total_size += size
        if is_new:
            new_size += size
            
        processed_bytes += size
        progress = min(processed_bytes / file_size, 1.0)
        progress_bar.progress(progress)
        
    end_time = time.time()
    duration = end_time - start_time
    status_text.text(f"Diproses dalam {duration:.3f} detik")
    
    return chunks_info, total_size, new_size

# Main UI
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("1. Pilih File")
    uploaded_file = st.file_uploader("Pilih file untuk dibackup", type=None)
    
    if uploaded_file:
        # Save to a temp path to simulate local file
        temp_dir = "temp_source"
        if not os.path.exists(temp_dir):
            os.makedirs(temp_dir)
        
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
            
        st.success(f"File dimuat: {uploaded_file.name} ({uploaded_file.size} bytes)")
        
        if st.button("Mulai Backup / Sinkronisasi"):
            with st.spinner("Sedang memecah dan menyinkronkan..."):
                chunks, total, new = process_file(file_path)
                st.session_state.chunks = chunks
                st.session_state.stats = {
                    "total": total,
                    "new": new,
                    "ratio": (1 - new/total) * 100 if total > 0 else 0
                }

with col2:
    st.subheader("2. Visualisasi")
    
    if "stats" in st.session_state:
        stats = st.session_state.stats
        
        # Metrics
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Ukuran", f"{stats['total']:,} bytes")
        m2.metric("Ditransfer (Baru)", f"{stats['new']:,} bytes")
        m3.metric("Penghematan Deduplikasi", f"{stats['ratio']:.1f}%")
        
        # Chunk Visualization
        st.write("### Peta Chunk")
        st.caption("Setiap kotak mewakili satu chunk. Hijau = Data Baru, Abu-abu = Data Lama (Deduplikasi).")
        
        chunks = st.session_state.chunks
        
        # Create a visual representation using HTML/CSS grid
        # We'll limit the number of chunks displayed to avoid crashing the browser if there are thousands
        max_chunks_display = 500
        display_chunks = chunks[:max_chunks_display]
        
        html_blocks = ""
        for chunk in display_chunks:
            color = chunk["color"]
            tooltip = f"Offset: {chunk['offset']}, Size: {chunk['size']}, Hash: {chunk['hash'][:8]}..."
            html_blocks += f'<div style="background-color: {color}; width: 20px; height: 20px; margin: 2px; display: inline-block; border-radius: 3px;" title="{tooltip}"></div>'
            
        if len(chunks) > max_chunks_display:
            html_blocks += f"<div style='display:inline-block; margin: 5px;'>... (+{len(chunks)-max_chunks_display} lainnya)</div>"
            
        st.markdown(f'<div style="display: flex; flex-wrap: wrap;">{html_blocks}</div>', unsafe_allow_html=True)
        
        # Detailed Data
        with st.expander("Lihat Detail Chunk"):
            df = pd.DataFrame(chunks)
            st.dataframe(df[["offset", "size", "status", "hash"]])

    else:
        st.info("Unggah file dan klik 'Mulai Backup' untuk melihat visualisasi.")

st.markdown("---")
st.markdown("### Cara Menguji Deduplikasi?")
st.markdown("""
1. Unggah file (misal, `gambar.png`). Klik **Mulai Backup**. Anda akan melihat semua chunk berwarna **Hijau** (semua baru).
2. Ubah file secara lokal (atau unggah versi yang sedikit dimodifikasi, misal `gambar_copy.png` dengan sedikit perubahan).
3. Klik **Mulai Backup** lagi. Anda akan melihat sebagian besar chunk berwarna **Abu-abu** (deduplikasi) dan hanya sedikit yang Hijau!
""")
