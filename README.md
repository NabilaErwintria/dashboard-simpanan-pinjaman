# Pantau Bank Jatim

Dashboard berita dan isu BRI dibanding bank lain di Jawa Timur. Tanpa data internal, aman untuk portofolio.

## Jalankan di lokal
1. Install Python 3.9 atau lebih baru (tidak perlu library tambahan).
2. Uji tampilan dengan data contoh: `python pipeline.py --demo`
3. Ambil berita nyata: `python pipeline.py` (butuh internet; riwayat 90 hari disimpan di `data/articles.json`)
4. Buka `index.html` di browser (klik dua kali). Atau `python -m http.server 8000` lalu buka http://localhost:8000

## Update harian
- Windows: Task Scheduler, jalankan `python pipeline.py` tiap pagi.
- Mac/Linux: cron, mis. `0 6 * * * cd /path/pantau-bank-jatim && python pipeline.py`
- Untuk publikasi gratis: taruh folder di repo GitHub, jalankan pipeline lewat GitHub Actions terjadwal, lalu aktifkan GitHub Pages.

## Cara kerja
- `pipeline.py`: Google News RSS -> tag bank, wilayah, topik, sentimen (aturan kata kunci) -> dedup judul mirip -> `data.js`
- `index.html`: dashboard statis membaca `data.js`: share of voice, sentimen, tren harian, deteksi lonjakan negatif, peta isu bank × topik, daftar berita.

## Batasan dan langkah berikutnya
- Sentimen dan topik berbasis kata kunci; ganti fungsi `tag()` dengan IndoBERT atau LLM untuk akurasi lebih baik.
- Hanya judul dan tautan yang disimpan (hak cipta). Cek ketentuan Google News dan sumber sebelum penggunaan skala besar.
- Daftar `BANKS`, `REGIONS`, `TOPICS` di `pipeline.py` mudah diubah.
- Ide lanjutan: media sosial, ulasan Play Store, alert Telegram, benchmark DPK/kredit/NPL dari OJK, tanya-jawab RAG atas arsip.

## Halaman Peluang Ekspansi (`ekspansi.html`)
Mengumpulkan berita yang menandakan peluang perluasan kantor cabang: proyek strategis dan infrastruktur, perumahan baru, industri dan investasi, energi, pasar dan koperasi desa, serta kampus, rumah sakit, dan wisata. Dibuat oleh `pipeline.py` ke `expansion.js` (riwayat di `data/expansion.json`). Kategori dan bobot ada di `EXP` dalam `pipeline.py`.
Catatan: jika judul tidak menyebut wilayah, wilayah diambil dari kueri pencarian, jadi sesekali bisa meleset. Indeks adalah sinyal awal, bukan rekomendasi buka cabang.
File bersama: `style.css` (tema putih-biru) dan `tip.js` (tooltip laptop dan HP).
