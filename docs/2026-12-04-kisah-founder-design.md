# Kisah Founder — desain pipeline script

Tanggal: 2026-12-04 · Status: disetujui

## Tujuan dan alasan

Kreator sudah punya channel YouTube talking head dan ingin membuat series baru tentang founder
perusahaan besar, dari nol sampai sukses. Alurnya: kreator memberi nama founder atau topik,
Claude menghasilkan script siap rekam, lalu kreator merekam sendiri dan mengedit di tools lain.
Latar belakang kreator (lulusan bisnis dari universitas top dan pelaku banyak bisnis) menjadi
alasan series ini kredibel, tetapi **tidak ditonjolkan** di dalam script.

Episode 1: Soichiro Honda.

## Target

- Script talking head 10–13 menit, sekitar 1.400–1.800 kata dengan tempo bicara ±140 kata/menit.
- Ada bagian **real case modern**: pelajaran dari kisah founder, diterapkan pada contoh bisnis
  zaman sekarang, didukung riset (bukan opini motivasi).
- Ada **4–5 blok Shorts** di dalam script, masing-masing 30–50 detik (±70–115 kata), yang bisa
  dipotong langsung tanpa rekam ulang.
- Setiap klaim fakta punya sumber. Mitos populer diidentifikasi dan tidak diulang sebagai fakta.
- Referensi gaya: Raymond Chin dan Ninda Fer (ritme dan bahasa), Business Insider (struktur
  bercerita yang padat dan berbasis data).

## Yang tidak termasuk

- Web-app, teleprompter, dan database episode. Ini ditunda sampai format stabil setelah 3–5 episode.
- Editing video, thumbnail visual, dan upload. Pipeline ini hanya menulis.
- Kredensial kreator tidak dijadikan bahan cerita.

## Yang dianggap gagal (walau secara teknis jalan)

- Script terdengar seperti artikel yang dibacakan, bukan orang yang bicara.
- Mengulang mitos viral (contoh: "Honda ditolak kerja di Toyota") sebagai fakta.
- Angka atau kutipan tanpa sumber, atau kutipan motivasi palsu yang diatributkan ke founder.
- Blok Shorts yang hanya masuk akal kalau ditonton bersama video panjangnya.
- Bagian real case yang isinya generik ("jangan menyerah") tanpa langkah yang bisa dipraktikkan.

## Pendekatan

| | Pendekatan | Kelebihan | Kekurangan |
|---|---|---|---|
| **A (dipilih)** | Series bible + skill `/kisah-founder` yang memanggil skill yang sudah ada | Bisa jalan hari ini, format mudah diubah per episode | Tidak ada UI, arsip berupa folder |
| B | Web-app khusus (input topik, arsip, teleprompter) | Tampilan rapi | Format belum teruji, kemungkinan dirombak |
| C | Template Google Docs/Notion | Paling sederhana | Manual setiap kali, tanpa riset dan cek fakta otomatis |

Kreator memilih A. B dipertimbangkan ulang setelah 3–5 episode.

## Desain

### File

```
kisah-founder/
  series-bible.md            # aturan tetap series (struktur, gaya, Shorts, sumber)
  voice.md                   # profil gaya bicara kreator (salinan ~/.claude/youtube/voice.md)
  tools/check_script.py      # validator script (lihat di bawah)
  .claude/skills/kisah-founder/SKILL.md
  research_notes/ reports/   # output deep-research
  episodes/01-soichiro-honda/
    factcheck.md             # tabel klaim → sumber → status
    script.md                # script siap rekam
    shorts.md                # 4–5 blok Shorts, siap dipotong
    package.md               # judul + teks thumbnail (/yt-package)
    seo.md                   # deskripsi + tag (/yt-seo)
```

### Pipeline `/kisah-founder <nama founder>`

1. **Riset** dengan skill `deep-research`, memakai brief riset tetap:
   timeline hidup dan perusahaan; kegagalan dan titik terendah; keputusan kunci; mitos populer
   vs. versi terdokumentasi; kutipan asli beserta sumber primernya; angka beserta tahun dan sumber;
   serta riset akademik atau studi kasus bisnis yang relevan untuk bagian pelajaran.
   Untuk Honda, contohnya studi "Honda Effect" (Pascale, 1984) tentang masuknya Honda ke pasar AS
   dan konsep emergent strategy dari Mintzberg. Kandidat ini masih harus dikonfirmasi saat riset.
2. **Cek fakta** (`factcheck.md`): setiap klaim yang akan masuk script dicatat dengan sumber dan
   status `terverifikasi` / `diperdebatkan` / `mitos`. Angka butuh minimal 2 sumber independen
   atau 1 sumber primer. Klaim `diperdebatkan` hanya boleh masuk dengan penanda di script
   ("menurut versi X..."). Klaim `mitos` hanya boleh muncul untuk dibantah.
3. **Script** mengikuti aturan `/yt-script`, `series-bible.md`, dan `voice.md`.
   Ada 5 kandidat hook yang dinilai dengan `hookscore.py`, lalu kreator memilih satu.
4. **Pass humanizer**: script ditulis ulang agar terdengar seperti orang bicara (kalimat pendek,
   tanpa frasa khas AI), tanpa mengubah fakta.
5. **Validasi** dengan `check_script.py`, harus lolos sebelum diserahkan.
6. **Packaging**: `/yt-package` untuk 3 pasangan judul dan teks thumbnail, `/yt-seo` untuk
   deskripsi dan tag. Chapters dibuat **setelah rekaman** dengan `/yt-chapters` dari transkrip,
   karena timecode aslinya baru ada setelah rekaman.
7. **Gate**: kreator membaca dan merevisi. Tidak ada yang dipublikasikan otomatis.

### Struktur episode (series bible)

| # | Bagian | Durasi kira-kira |
|---|---|---|
| 0 | Cold open: hook (sering berupa mitos yang dibongkar atau momen paling dramatis) | 0:00–0:30 |
| 1 | Sebelum terkenal: asal-usul, apa yang membentuk dia | 1,5–2 mnt |
| 2 | Titik terendah: kegagalan nyata, dengan detail | 2–2,5 mnt |
| 3 | Titik balik: keputusan atau kejadian yang mengubah arah | 2–2,5 mnt |
| 4 | Langkah yang membuatnya besar | 2–2,5 mnt |
| 5 | Real case modern: 2–3 pelajaran, masing-masing berisi prinsip (dengan riset), contoh bisnis sekarang, dan satu langkah yang bisa dicoba minggu ini | 2,5–3 mnt |
| 6 | Penutup, satu kalimat inti, dan teaser episode berikutnya | 0:30 |

Penanda di `script.md`:
- `[SHORT n | judul]` … `[/SHORT n]`: blok mandiri. Kalimat pertamanya harus bisa jadi hook tanpa
  konteks, dan tidak boleh berisi rujukan ke belakang ("tadi", "karena itu", "nah").
- `[VISUAL: ...]`: saran B-roll atau grafik untuk editor.
- `[S3]`: rujukan ke baris sumber nomor 3 di `factcheck.md`.

### `tools/check_script.py` (Python standar, tanpa dependency)

Membaca `script.md` dan `factcheck.md`, lalu melaporkan:
- total kata yang diucapkan (tanpa penanda) dan estimasi durasi pada 140 kata/menit, gagal jika
  di luar 10–13 menit;
- jumlah blok Shorts (harus 4–5) dan durasi tiap blok (harus 30–50 detik);
- kata rujukan-ke-belakang di 15 kata pertama tiap blok Shorts (peringatan);
- rujukan `[Sn]` yang tidak ada di `factcheck.md`, dan klaim berstatus `mitos` yang dirujuk tanpa
  konteks bantahan (peringatan untuk ditinjau manual).

## Keputusan kreator

- Pendekatan A. Web-app ditunda.
- Durasi 10–13 menit (direvisi dari 8–10), 4–5 Shorts berdurasi 30–50 detik, ada bagian real case modern.
- Riset memakai deep-research, dengan cek fakta dan dukungan riset ilmiah.
- Kredensial kreator hanya latar belakang dan tidak ditonjolkan.

## Keputusan yang diambil Claude (bisa dikoreksi)

- Tempo 140 kata/menit sebagai dasar estimasi. Disesuaikan setelah rekaman pertama.
- Chapters dibuat setelah rekam, bukan sebelumnya.
- Struktur 7 bagian di atas, yang diturunkan dari gaya bercerita Business Insider dan pola retensi
  `/yt-script`.

## Diserahkan ke builder

- Isi lengkap brief riset dan prompt di SKILL.md.
- Heuristik deteksi kata rujukan-ke-belakang di checker.

## Jawaban kreator atas pertanyaan terbuka

1. **Sapaan:** saya/kalian. Profil `voice.md` diisi bertahap; contoh video menyusul jika ada.
2. **Nama series:** Kisah Founder.
3. **Penyimpanan:** repo GitHub private `gienza-kisahfounder`.
