Catur Klasik - Edisi Kayu Hangat
==================================

Game catur desktop berbasis Python dan Pygame yang dirombak ulang supaya tampilannya lebih bersih, hangat, dan nyaman dimainkan. Daripada memakai papan polos dan sprite piksel kecil yang terlihat pecah saat diperbesar, versi baru ini hadir dengan nuansa kayu maple dan kenari (Warm Wood) serta aksen kuningan yang elegan.

Cocok buat yang ingin main catur santai melawan komputer, tanding berdua di satu layar, atau sekadar belajar membaca notasi langkah catur.


Apa Saja yang Baru?
-------------------

1. Bidak Catur HD (Bukan Lagi Piksel Pecah)
   Sebelumnya, gambar bidak bawaan hanya berukuran sekitar 16x18 piksel lalu dipaksa membesar ke 75x75 piksel. Sekarang semua bidak Staunton digambar ulang secara prosedural lewat Pillow dengan teknik supersampling 4x dan bayangan lembut, jadi garisnya mulus dan tetap tajam.

2. Tampilan Papan dan Panel Samping Lebih Rapi
   - Papan kayu maple dan kenari dengan bingkai kayu gelap, garis kuningan tipis, serta koordinat huruf (a-h) dan angka (1-8) yang otomatis ikut menyesuaikan kalau papan diputar.
   - Titik petunjuk langkah legal (titik kecil untuk kotak kosong, lingkaran untuk bidak lawan yang bisa dimakan), sorotan langkah terakhir, dan efek cahaya merah saat raja kena sekak.
   - Kartu pemain di kanan menampilkan jam catur digital, ikon bidak yang sudah dimakan, serta selisih poin material (+1, +3, dan seterusnya).

3. Riwayat Langkah dengan Notasi Standar (SAN)
   Dulu log gerakan cuma menampilkan 1 baris terakhir lalu terhapus. Sekarang riwayat langkah dicatat lengkap dalam dua kolom (Putih dan Hitam) memakai notasi catur standar seperti e4, Nf3, O-O, sampai tanda sekak (+) dan skakmat, lengkap dengan scroll pakai roda mouse.

4. Main Lebih Halus Tanpa Nge-freeze
   - Bisa klik-lalu-klik atau langsung drag-and-drop bidak ke kotak tujuan.
   - Animasi geser bidak dibuat halus (ease-out).
   - AI berpikir di background thread, jadi jam dan antarmuka tidak ikut macet saat AI lagi menghitung langkah di level Sulit.
   - Tombol Undo di mode lawan AI otomatis membatalkan 2 langkah (langkah AI dan langkah kamu), jadi langsung balik ke giliranmu.


Fitur Lengkap
-------------

- Dua mode permainan: Main Melawan AI atau 2 Pemain Lokal.
- Tiga tingkat kesulitan AI (Mudah, Sedang, Sulit) berbasis Minimax + Alpha-Beta Pruning dengan pengurutan langkah tangkapan terlebih dahulu.
- Pilihan batas waktu per pemain: 5 menit, 10 menit, 15 menit, atau Tanpa Batas.
- Aturan catur lengkap: rokade (pendek dan panjang), en passant, promosi pion (Menteri, Benteng, Gajah, Kuda), skakmat, dan seri (stalemate).
- Simpan dan lanjutkan permainan kapan saja lewat tombol Simpan (tersimpan ke savegame.json).
- Putar papan, nyalakan/bisukan efek suara, serta tombol Menyerah.


Kontrol dan Pintasan Keyboard
-----------------------------

Selain pakai mouse (klik atau drag-and-drop), kamu juga bisa pakai tombol cepat berikut saat permainan berlangsung:

- Z   : Undo (batalkan langkah terakhir)
- F   : Putar arah papan (Putih di bawah atau Hitam di bawah)
- M   : Bisu / aktifkan suara
- S   : Simpan permainan ke savegame.json
- Esc : Batalkan pilihan bidak, atau kembali ke Menu Utama


Struktur Proyek
---------------

- main.py          : Titik masuk utama, loop 60 FPS, animasi, drag-and-drop, dan thread AI.
- chess_engine.py  : Aturan catur, validasi langkah legal, notasi SAN, evaluasi papan, dan AI.
- ui_components.py : Komponen tampilan menu utama, papan, panel samping, modal promosi, dan layar selesai.
- pieces_hd.py     : Pembuat gambar bidak Staunton beresolusi tinggi dengan Pillow.
- theme.py         : Pengaturan ukuran jendela, warna tema Warm Wood, dan tipografi.
- requirements.txt : Daftar pustaka Python yang dibutuhkan.
- assets/          : Koleksi suara efek (.wav) dan aset lama.


Cara Menjalankan di Komputer Lokal
----------------------------------

Pastikan sudah terpasang Python 3.10 atau lebih baru, lalu jalankan perintah ini di terminal:

1. Clone repositori dan masuk ke foldernya:
   git clone https://github.com/BekaGensss/game_catur.git
   cd game_catur

2. Pasang dependensi yang dibutuhkan:
   pip install -r requirements.txt

3. Jalankan gamenya:
   python main.py

   (Di Linux atau macOS, gunakan python3 main.py jika perintah python belum mengarah ke Python 3.)
