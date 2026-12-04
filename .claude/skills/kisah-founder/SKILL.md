---
name: kisah-founder
description: >-
  Buat satu episode series YouTube "Kisah Founder" dari nama founder atau topik: riset mendalam
  bersumber, tabel cek fakta, script talking head 10–13 menit dengan 4–5 blok Shorts, lalu judul,
  thumbnail, dan deskripsi. Gunakan untuk "/kisah-founder <nama>", "episode Kisah Founder
  berikutnya", atau "bikin script founder X".
---

# /kisah-founder

Skill ini hanya menulis. Kreator yang merekam, mengedit, dan mengunggah.

Sebelum mulai, baca `series-bible.md` dan `voice.md` di root repo. Keduanya mengikat setiap
langkah di bawah. Python tools berjalan dari root repo.

## 0. Siapkan folder episode

Nomor episode = nomor terbesar di `episodes/` + 1. Salin `episodes/_template` ke
`episodes/NN-slug-nama/`, misalnya `episodes/02-jack-ma/`.

## 1. Riset

Jalankan skill `anthropic-skills:deep-research` dengan brief di bawah. Ganti `<FOUNDER>` dengan
nama founder, dan tambahkan sudut khusus dari kreator kalau ada.

> Riset kehidupan dan perjalanan bisnis <FOUNDER> untuk script dokumenter YouTube berbahasa
> Indonesia. Utamakan sumber primer (situs/arsip resmi perusahaan, otobiografi, wawancara
> langsung), lalu biografi kredibel, jurnalisme bereputasi, dan studi kasus akademik. Yang
> dibutuhkan:
> 1. Timeline hidup dan perusahaan, dengan tahun.
> 2. Kegagalan dan titik terendah: apa yang terjadi, angka kerugiannya, dan bagaimana ia
>    menanggapinya.
> 3. Keputusan kunci dan titik balik: apa alternatifnya saat itu, dan kenapa keputusan itu
>    berisiko.
> 4. Mitos populer tentang <FOUNDER> dibandingkan versi yang terdokumentasi. Untuk setiap mitos,
>    sebutkan dari mana kemungkinan asalnya.
> 5. Kutipan asli beserta sumber primernya. Tandai kutipan viral yang tidak bisa dilacak.
> 6. Angka (penjualan, unit, modal, karyawan), masing-masing dengan tahun dan sumbernya.
>    Catat kalau sumber-sumbernya saling bertentangan.
> 7. Riset akademik atau studi kasus bisnis yang relevan untuk 2–3 pelajaran yang bisa
>    diterapkan sekarang, termasuk kritik terhadap temuan itu. Untuk setiap pelajaran, sertakan
>    satu contoh bisnis modern (sebaiknya di Indonesia atau Asia Tenggara) yang menerapkannya,
>    beserta sumbernya.

Simpan laporan ke `reports/`, dan biarkan catatan riset tetap di `research_notes/`.

## 2. Cek fakta

Isi `episodes/NN-slug/factcheck.md` dari laporan riset: satu baris per klaim yang mungkin dipakai,
lengkap dengan sumber dan status, mengikuti aturan fakta di `series-bible.md`. Kalau sebuah angka
hanya punya satu sumber sekunder, tandai **diperdebatkan**, atau buang angkanya.

## 3. Hook

Tulis 5 kandidat hook dengan formula yang berbeda-beda, memakai aturan dan formula skill
`yt-script` (`~/.claude/skills/yt-script/hooks.json`). Nilai masing-masing dengan:

```
python3 ~/.claude/skills/yt-script/hookscore.py --hook "<hook>"
```

Alat ini dibuat untuk bahasa Inggris, jadi yang dinilai adalah terjemahan Inggris setiap hook,
dan skornya hanya indikasi. Tulis tabel kandidat dan pilihan default di `hooks.md`, **bukan** di
`script.md`. `script.md` hanya berisi teks yang diucapkan beserta penandanya, karena checker
menghitung durasi dari file itu. Jangan menempelkan output checker ke `script.md`.

## 4. Script

Tulis `script.md` mengikuti struktur, penanda, dan aturan Shorts di `series-bible.md`, dengan gaya
dari `voice.md`. Setiap klaim fakta diberi `[Sn]`.

Setelah itu, lakukan pass humanizer dengan skill `humanizer:humanizer`. Hilangkan pola tulisan AI,
buat kalimat lebih pendek, dan pastikan setiap kalimat enak diucapkan. Fakta, rujukan `[Sn]`, dan
penanda tidak boleh berubah.

## 5. Validasi (wajib lolos)

```
python3 tools/check_script.py episodes/NN-slug/script.md episodes/NN-slug/factcheck.md
```

Harus keluar dengan exit 0. Untuk setiap WARN, perbaiki script atau tulis alasannya di bagian
"Catatan" pada `factcheck.md`. Bacakan dalam hati 15 kata pertama setiap blok Shorts dan pastikan
bisa dipahami tanpa konteks.

## 6. Shorts dan packaging

- `shorts.md`: salin setiap blok Shorts persis dari script, lalu tambahkan judul dan teks pembuka
  di layar.
- `package.md`: pakai aturan skill `yt-package` untuk 3 pasangan judul dan teks thumbnail. Lint
  setiap pasangan dengan `python3 ~/.claude/skills/yt-package/title.py --title "..." --thumb "..."`.
  Format judul: `<hook> | Kisah Founder`. Bagian `| Kisah Founder` boleh dibuang kalau judul
  jadi lebih dari 60 karakter.
- `seo.md`: pakai aturan skill `yt-seo`. Isinya 3 query target, deskripsi yang dua baris
  pertamanya memuat kata-kata dari query itu, daftar sumber, dan tag. Chapters baru dibuat
  setelah rekaman dengan `/yt-chapters`.

## 7. Serahkan

Ringkas untuk kreator: hook terpilih, durasi estimasi, daftar Shorts, mitos yang dibantah, dan
klaim **diperdebatkan** yang perlu mereka ketahui. Commit folder episode. Akhiri dengan
pertanyaan: **ship it, or change it?**
