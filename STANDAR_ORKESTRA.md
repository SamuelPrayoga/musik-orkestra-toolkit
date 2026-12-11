# Setelan standar orkestra Samuel (disetujui 6 Des 2026, "sempurna")

Template kerja terbaru: `scores/arrange_db.py` (3/4, As, 3 ayat) dan `scores/arrange_nm.py` (4/4, F, 6 ayat).
Untuk lagu baru: salin `score_db.py`/`score_nm.py`, transkripsi SATB, lalu salin `arrange_db.py` dan ubah blok konfigurasi.

## Instrumen (orkestra simfoni penuh)
- Kayu tiup: piccolo, 2 flute, 2 oboe, 2 klarinet, 2 bassoon, contrabassoon.
- Logam tiup: 4 horn, 2 trumpet, 2 trombone, tuba.
- Perkusi: timpani (sampel hit + sampel roll asli), simbal crash + suspended-cymbal swell (susCymb1-cresc-Short, puncak di 1,5 s).
- Glockenspiel, lonceng (tubular bells), celesta, harp (akor diarpeggio pelan di awal frasa, bukan pola ritmis), piano (pop 1/8 lembut di bagian B).
- Strings: Violin I, Violin II, Viola, Cello, Contrabass. Gesekan lembut (velocity x0.78, Sonatina 0.9 + VSCO 0.32, cut 3.2 kHz -2.5 dB, shelf 8 kHz +1 dB, release 1.1 s, reverb strings 0.72).
- Sub bass bulat. Tanpa drum kecuali diminta.

## Aturan aransemen
- Semua nada harmoni dari SATB (hanya gandaan oktaf). Hiasan hanya di ruang kosong: jeda melodi -> 2 not 1/8 naik ke nada berikut; nada panjang -> garis turun 1/8 (nada tangga lagu).
- Soprano harus terdengar tapi tidak terlalu keras: pembawa melodi a=0.88-0.92; biola menggandakan unisono lembut (0.42) saat melodi dibawa tiup/cello; iringan ACC=0.9.
- Ayat 1-3: orkestra penuh (semua instrumen masuk, termasuk timpani/simbal, glockenspiel, celesta, lonceng). Ayat berikutnya baru bervariasi (hening cello / kayu tiup + pizzicato / finale megah).
- Tanda dinamik per frasa (p, mp, mf, f, ff) dengan crescendo/decrescendo (HAIR).
- Pembuka: roll timpani halus (sampel roll, envelope naik) ~5 s dengan pedal cb/vc pp, memuncak (timpani + swell + crash) di ketukan pertama intro. Tidak boleh tiba-tiba.
- Puncak: timpani + simbal di titik yang ditandai Samuel (merah); tanda hijau = roll timpani + swell naik sampai titik merah. Jika tidak ditandai, pilih nada tertinggi/kadens.
- Akor akhir 5 ketuk dengan roll + swell + crash.
- Angka dicoret = kres (kecuali konteks akor menuntut lain, mis. 7 dicoret = mol). Garis dua di ujung bagian = pengulangan.
- Tema perenungan: hikmat, strings tidak boleh terdengar "marah".

## Master dan file
- Master standar (sejak 8 Des 2026; -10 bikin speaker pecah): `scores/master_std.py full.wav out.mp3 -14` = glue compression + high-pass 28 Hz + limiter, target -14 LUFS, true peak -1.5 dBTP, MP3 256k.
- Halaman preview per lagu (salin `config/preview_template.html` / halaman terakhir).
- Video lirik: `video/render_064_karaoke.py` (kartu pembuka 2 s: BE/BL, judul, nada dasar, tempo istilah Italia; satu ayat utuh, baris aktif terang, kata aktif emas; foto digelapkan + blur, kamera pelan, meter stereo emas, fade 2,5 s).
- Thumbnail: nomor BE/BL + judul saja. Nama file: "Buku Ende HKBP No. X - Judul | BL Y".
- Deskripsi YouTube: judul, satu kalimat tujuan, ajakan dengar pakai headphone/speaker, "Musik orkestra: Samuel Prayoga Tampubolon / Visual: AI", hashtag. Tanpa timestamp, tanpa kata "kredit".
- PDF partitur tidak dikirim kecuali diminta.

---
# Pembaruan 11 Des 2026 — standar kerja terkini (berlaku di atas bagian lama)

## Template terbaru (pakai ini untuk lagu baru)
- Orkestra simfoni "ala Disney" tanpa drum: `scores/score_ot.py` + `scores/arrange_ot.py` (4/4, F, 5 ayat, BE 192).
  Varian: `arrange_hr.py` (4/4 Es, 5 ayat), `arrange_tp.py` (3/4, 7 ayat), `arrange_jw.py` (2/4 + bass root-fifth/oom-pah),
  `arrange_ml.py` (satu putaran panjang, gesekan 1/8 "hidup" + pukulan timpani), `arrange_hd.py` + `drums_hd.py` (drum akustik SM Drums).
- Format skor: dict S/A/T/B per birama, token `derajat[#|b][^|v][@oktaf]:ketuk` (oktaf absolut, mis. `5@3` = do-sol oktaf 3), `0` = istirahat.
  Cek akor: `python3 score_xx.py` (cetak akor per ketuk) sebelum render.
- Konfigurasi di arranger: NV, PFX, BPM, BOUNDS (8 baris), SLEN, soff() (intro/interlude -> offset bait), DBF (ketuk berat),
  DYN/HAIR/LEADS per bait, FULL (bait penuh), RED_UP (puncak timpani+simbal), ROLLS, xs (harpa glissando), BELLX.
- Render: `BASS_REL=5.0 python3 arrange_xx.py out.mp3` (background). Ubah level saja: `REMIX=1 ... ` (tanpa render ulang).
- Master: `python3 master_std.py xx_full.wav "Buku Ende HKBP No. X - Judul | BL Y.mp3" -14`.
  Bila Samuel minta lebih keras: -12 dengan `LIM_ATK=10 LIM_REL=300` (limiter halus).

## Selera tetap (dari revisi Samuel)
- Warna Disney: celesta/glockenspiel, tubular bells di puncak, paduan suara "aah", glissando harpa NAIK di ketuk istirahat
  dan TURUN (hanya nada akor) di not panjang yang melodinya menurun; flute/piccolo run TIDAK disukai (ganti harpa).
- Tanpa sleigh bells. Tanpa fanfare trumpet/horn tambahan di sela frasa. Tanpa drum kecuali diminta.
- Bait 1-3 penuh, bait berikut variasi (bait ringan: pizzicato + celesta, tanpa puncak timpani), bait terakhir finale.
- Puncak timpani+simbal di titik merah; jika tidak ditandai pilih awal frasa klimaks. "Al-lah" bernada la: simbal hanya di "-lah".
- Bass bulat, sub bass BASS_REL 5.0 (standar terakhir). Root-fifth (oom-pah) hanya bila diminta.
- Drum (bila diminta): kit akustik utuh SM Drums ("studio kit" natural), kick nendang, tanpa timpani saat drum main,
  penutup crash+kick (bukan snare).
- Intro/interlude: sesuai tanda di partitur, masing-masing sekali. Akor penutup 5 ketuk. "1 . ." = 3 ketuk (titik = ketuk).

## Video lirik (video/render_192.py = versi terbaru, mendukung 1-6 baris, halaman tanpa "Ayat")
- times_XXX.py: lirik per baris + batas offset per baris; suku kata per not (lewati not kedua slur via SKIP).
- Bait "Musik" (tanpa lirik) lewat kunci 'musik' di times.json; baris ulang (tanda ulang) lewat 'DL'.
- Audio: `ffmpeg -i mp3 -af "adelay=2000:all=1" -c:a pcm_f32le audio.wav` (tanpa desis). Render 6 bagian paralel, concat, AAC 256k.
- Thumbnail: video/thumb_XXX.py. Hapus watermark foto (dengan izin) pakai inpaint OpenCV per wilayah.

## Trailer channel
- video/trailer_audio.py (medley 6 lagu, crossfade 1,5 s) + video/trailer_render.py (gaya peluncuran acara: latar gelap,
  bingkai & garis emas, narasi realistis tentang notasi Buku Logu, tanpa judul lagu).
