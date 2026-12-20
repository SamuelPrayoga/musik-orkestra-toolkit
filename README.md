# Musik Orkestra Toolkit — Instrumen HKBP

Skrip aransemen orkestra lagu Buku Ende HKBP (partitur angka SATB → MP3 orkestra) dan video lirik.

- `SETUP.sh` — pulihkan toolkit ke `~/work/orch` dan unduh pustaka sampel gratis (VSCO-2-CE, Sonatina, GeneralUser GS, Salamander, SM Drums, Naked Drums).
- `DAFTAR_LAGU.md` — semua lagu yang sudah dibuat, urut nomor Buku Ende (BE ≥ 557: BL = BE).
- `STANDAR_ORKESTRA.md` — standar musik & video terkini (lihat bagian "Pembaruan 11 Des 2026" dan "Pembaruan 15 Des 2026" untuk drum dan volume).
- `scores/` — skor SATB (`score_*.py`) dan aransemen (`arrange_*.py`); template terbaru: `score_ot.py` + `arrange_ot.py`; dengan drum dan 12/8: `score_st.py` + `arrange_st.py` + `drums_st.py`.
- Drum 3/4: `scores/score_hu.py` + `arrange_hu.py` + `drums_hu.py` (aturan di `STANDAR_ORKESTRA.md`, "Tambahan 17 Des 2026").
- `scripts/` — engine render (orchlib, vengine, piano, drum kit).
- `video/` — render video lirik, timing lirik, thumbnail, trailer channel.
- Thumbnail dan deskripsi YouTube (format terkini, termasuk baris Syair/Lagu/Arr.): `STANDAR_ORKESTRA.md`, bagian "Thumbnail dan deskripsi YouTube (pembaruan 21 Des 2026)"; skrip `video/thumbs_baru.py` + contoh `video/thumb_684.py`.
- `config/` — meta waktu per lagu dan template halaman preview.
