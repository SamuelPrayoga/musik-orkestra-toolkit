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
- Thumbnail dan deskripsi YouTube: lihat bagian "Thumbnail dan deskripsi YouTube (pembaruan 21 Des 2026)" di akhir berkas (menggantikan aturan lama di baris ini).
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

---
# Pembaruan 15 Des 2026 — drum dan volume (berlaku di atas bagian lama)

Acuan: BE 424 / BL 284 "Soara ni Tondi" (`score_st.py` + `arrange_st.py` + `drums_st.py`; Des, 12/8, ketuk besar = 65, 5 bait).

## Kit drum standar: Naked Drums (`scripts/ndkit.py`)
- Yamaha Recording Custom, pop akustik modern, close-mic + sedikit ruang. Multi-mic, 10 round-robin, sampai 5 velocity layer.
- Suara dibiarkan natural: tanpa EQ/kompresi per drum, hanya satu EQ ringan di bus (380 Hz -2 dB) dan ruang 0.12.
- Semua sampel dipotong supaya mulai tepat di ketukan. Sampel SM Drums (hi-hat buka, tom) telat 5-20 ms, jangan dipakai lagi tanpa koreksi.
- Balans yang disetujui (dB, `GAIN` di `drums_st.py`): K -1, S -0.5, XS -3, T1/T2 -2.5, T3 -2, H -19.5, HO -19, HP -20, R -11.5, RB -13, C1/C2 -8.
  Level drum di mix: `TGT['drums'] = -0.38`. Hi-hat harus pelan; jangan mendominasi.
- Lisensi CC BY 4.0: cantumkan "Sampel drum: Naked Drums, Wilkinson Audio (CC BY 4.0)" di deskripsi YouTube.

## Cara main drum
- Sederhana dan tetap: kick ketuk 1 & 3, snare/cross-stick ketuk 2 & 4. Tanpa ghost note dan tanpa kick sisipan acak.
- Hi-hat/ride mengalir rata (12 not per birama di 12/8); tidak boleh ada pukulan yang dilompati, hanya berhenti saat fill.
- Hi-hat + cross-stick di awal bait, ride + snare mulai bagian B. Bait lembut: ride dan snare pelan.
- Hi-hat buka-tutup hanya di beberapa ujung birama. Ride bergantian badan (R) dan kubah/bell (RB) dengan pola berbeda tiap birama (`BELL`).
- Fill snare-tom di setiap interlude -> bait, di birama 4, dan pendek di akhir bait; menuju finale paling panjang. Penutup crash + kick.
- Timpani berhenti saat drum mulai. Sub bass hanya menepi tipis saat kick (jangan sampai terdengar memompa).

## Suara yang tidak disukai
- Biola solo, violin seksi kecil VSCO, tremolo/spiccato strings, dan English horn sintetis (GM). Violin I/II memakai seksi Sonatina saja.

## Volume master
- Standar sekarang -12 LUFS, true peak sekitar -1.5 dBTP, limiter halus attack 10 ms / release 300 ms (sudah jadi bawaan `master_std.py`).
- Jangan ke -10: speaker pecah.

## Urutan render dengan drum
1. `BASS_REL=5.0 python3 arrange_st.py st_raw.mp3`
2. `python3 drums_st.py`
3. `BASS_REL=5.0 REMIX=1 python3 arrange_st.py st_raw.mp3`
4. `python3 master_std.py st_full.wav "Buku Ende HKBP No. 424 - Soara ni Tondi BL 284.mp3" -12`

---
# Tambahan 17 Des 2026 — pola drum 3/4 (menambah, tidak mengganti aturan drum 12/8 dan 4/4)

Dipakai hanya untuk lagu 3/4 yang diminta memakai drum. Acuan: BE 9 / BL 110 "Hupuji Holong Ni" (`score_hu.py` + `arrange_hu.py` + `drums_hu.py`; C, 3/4, tempo 86, 6 bait, drum di bait 4-6).
Kit, `GAIN`, level mix (`TGT['drums'] = -0.38`), dan urutan render sama persis dengan standar 15 Des 2026.

## Pola dasar (hi-hat/ride 1/8, 6 pukulan per birama, aksen 1 .74 .86 .74 .90 .76)
- Kick ketuk 1 (velocity 106). Tiap birama kedua ada kick ringan di ketuk 2½ (70-80).
- Snare / cross-stick hanya di ketuk 3 (100 / 92). Bukan pola "oom-pah-pah" di ketuk 2 dan 3.

| Bagian bait | Simbal | Backbeat |
|---|---|---|
| Baris 1-2 (melodi pertama) | hi-hat tutup | cross-stick |
| Baris 3-4 (melodi diulang) | hi-hat tutup, dibuka di 1/8 terakhir tiap birama kedua | snare |
| Baris 5-8 (bagian kedua sampai akhir) | ride badan + bell, pola bell 4 birama: 1 · 1,3 · 1 · 1,2,3 | snare |

- Level per bait: bait drum pertama .98, bait lebih teduh .93, finale 1.06.

## Fill 3/4 (selalu di nada tahan, istirahat, atau nada angkat; selalu mendarat di ketuk 1)
- `small` (1 ketuk): nada angkat menuju melodi ulangan dan menuju bagian kedua.
- `clx` (3 ketuk = satu birama penuh): tepat sebelum nada tertinggi; selesai sebelum nada itu berbunyi.
- `u2` (2 ketuk): masuk drum pertama kali, ujung bait ke bait berikut, dan sebelum akor penutup.
- Ujung bait yang ditahan "1 . . ." lalu nada angkat = 5 ketuk: satu birama groove (3) + fill `u2` (2).
- Crash + kick di ketuk 1 bait dan di nada puncak; akor penutup dua crash + kick.
- Timpani diam sejak drum masuk. Tempo tidak diregangkan lagi sebelum bait yang memakai drum.

---
# Thumbnail dan deskripsi YouTube (pembaruan 21 Des 2026)
Berlaku untuk lagu baru; menggantikan aturan thumbnail/deskripsi lama di bagian "Master dan file".

## Thumbnail (1280x720, `video/thumbs_baru.py`, contoh `video/thumb_684.py`)
- Gaya BE 44: foto penuh selebar bingkai. Bangunan gereja/menara di satu sisi, judul besar di sisi lain di atas penggelapan halus (gradasi biru-gelap).
- TIDAK BOLEH ada ruang/panel khusus untuk tulisan. Bila foto kurang lebar, sisi kosong diisi foto yang sama diperbesar + diburamkan (`bg()`).
- Bila langit foto sangat terang, gradasi dibuat lebar (mulai ~26% lebar, sepanjang ~38%) supaya tidak terlihat seperti panel.
- Bila menara ada di kanan, judul pindah ke kiri (contoh `video/thumb_54.py`).
- Pastikan tulisan tidak menyentuh bagian bangunan (geser blok teks ke atas bila perlu, contoh `video/thumb_59.py`).
- Isi teks, urut dari atas:
  1. `BUKU ENDE X  ·  BUKU LOGU Y` (emas, Lora 650)
  2. Judul Batak, besar, 1-2 baris (putih, Lora 700, ukuran otomatis)
  3. Garis emas pendek
  4. `Instrumen Orkestra` (italic putih)
  5. Bila syair/lagu ada pengarangnya (tertulis di partitur): baris kecil `Syair: <nama>  ·  Lagu: <nama>` (putih) lalu `Arr. Samuel Prayoga Tampubolon` (emas)
- Nama file: `Buku Ende HKBP No. X - Judul BL Y - Thumbnail.jpg`.

## Kartu judul di video
- Kartu pembuka: BE/BL, judul, nada dasar (Do = ...), birama · tempo istilah Italia.
- Kartu judul kedua: judul + "Instrumen orkestra"; bila ada pengarang, tambah baris kecil `Syair: ...  ·  Lagu: ...  ·  Arr. Samuel Prayoga Tampubolon`.

## Deskripsi YouTube
Judul video:
```
Buku Ende HKBP No. X - Judul | BL Y | Instrumen Orkestra
```
Deskripsi:
```
Judul (Buku Ende X · Buku Logu Y), satu kalimat tentang suasana/tujuan aransemen.

Dengarkan dengan headphone atau speaker yang baik supaya detail orkestranya terasa.

Syair: <pengarang>; terjemahan <penerjemah> (<tahun>)      <- bila tertulis di partitur
Lagu: <komponis>                                           <- bila tertulis di partitur
Aransemen orkestra: Samuel Prayoga Tampubolon              (tanpa pengarang: "Musik orkestra: Samuel Prayoga Tampubolon")
Sampel drum: Naked Drums, Wilkinson Audio (CC BY 4.0)      <- hanya bila lagu memakai drum
Visual: AI

#BukuEnde #HKBP #JudulTanpaSpasi #InstrumenOrkestra #InstrumenHKBP
```
- Tanpa timestamp, tanpa kata "kredit". Tambah tagar tema bila cocok (mis. #LaguNatal, judul asli Inggris).
- Contoh lengkap (BE 684 "Lea Situtu"): syair "Love Lifted Me", James Rowe; terjemahan Pdt. JAU Doloksaribu (2001); lagu Howard E. Smith; drum di bait 2-3.

---
# Nomor Buku Ende dan Buku Logu (21 Des 2026)
- Mulai **BE 557 dan seterusnya, nomor BL sama dengan nomor BE** (contoh: BE 559 = BL 559, BE 684 = BL 684). Tidak perlu ditanyakan lagi.
- Di bawah 557 nomor BL berbeda; ambil dari partitur atau tanyakan.
- Daftar lagu yang sudah dibuat (urut nomor BE): `DAFTAR_LAGU.md` — tambahkan satu baris setiap lagu baru selesai.

