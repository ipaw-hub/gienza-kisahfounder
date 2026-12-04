# Kisah Founder Pipeline Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Skill `/kisah-founder <founder>` yang menghasilkan riset bersumber, tabel cek fakta, script talking head 10–13 menit dengan 4–5 blok Shorts, dan packaging — lalu menjalankannya untuk episode 1 (Soichiro Honda).

**Architecture:** Aturan series ada di `series-bible.md` dan `voice.md`. Skill di `.claude/skills/kisah-founder/SKILL.md` mengorkestrasi skill yang sudah ada (deep-research, yt-script, humanizer, yt-package, yt-seo). Satu validator Python stdlib (`tools/check_script.py`) menjadi gerbang otomatis sebelum script diserahkan.

**Tech Stack:** Markdown, Python 3 stdlib (`unittest`, `re`, `dataclasses`), skill Claude Code.

**Spec:** `docs/2026-12-04-kisah-founder-design.md`

## Global Constraints

- Bahasa script: Indonesia, sapaan **saya/kalian**.
- Nama series: **Kisah Founder**.
- Durasi 10–13 menit pada 140 kata/menit → 1.400–1.820 kata terucap.
- Shorts: 4–5 blok, masing-masing 30–50 detik → 70–116 kata.
- Kredensial kreator tidak disebut di script.
- Setiap klaim fakta di script merujuk `[Sn]` yang ada di `factcheck.md`; status ∈ {`terverifikasi`, `diperdebatkan`, `mitos`}.
- Tanpa dependency pihak ketiga. Tidak ada yang dipublikasikan otomatis.
- Repo tujuan: GitHub private `gienza-kisahfounder`.

## Review Focus

1. Penanda `[SHORT n]` tanpa `[/SHORT n]` (atau nomor tidak cocok) → harus FAIL, bukan diam-diam dihitung.
2. Kata berhubung tanda hubung (`orang-orang`, `mobil-mobil`) → dihitung 1 kata.
3. Rujukan `[S3]` di dalam blok Shorts → tidak dihitung sebagai kata, tetap divalidasi ke factcheck.
4. File dengan akhir baris CRLF (ditulis di Windows) → hasil sama dengan LF.
5. `factcheck.md` kosong atau tanpa baris tabel → setiap rujukan di script FAIL "sumber tidak ditemukan".

---

### Task 1: Validator `check_script.py`

**Files:**
- Create: `tools/check_script.py`
- Test: `tests/test_check_script.py`

**Interfaces:**
- Produces:
  - `count_words(text: str) -> int` — teks terucap saja: hapus baris heading `#`, komentar `<!-- -->`, dan semua `[...]`; token = `\S+` yang mengandung minimal satu huruf/angka.
  - `@dataclass Short: n: int; title: str; text: str; words: int`
  - `parse_shorts(script: str) -> tuple[list[Short], list[str]]` — (blok, error). Pola buka `[SHORT n | judul]`, tutup `[/SHORT n]`.
  - `parse_refs(script: str) -> set[int]` — semua `[Sn]`.
  - `parse_factcheck(text: str) -> dict[int, str]` — baris tabel `| Sn | ... | status |`, status = sel terakhir, lowercase, strip.
  - `@dataclass Finding: level: str  # "FAIL" | "WARN"; message: str`
  - `check(script: str, factcheck: str, wpm: int = 140) -> list[Finding]`
  - `main(argv: list[str]) -> int` — `check_script.py <script.md> <factcheck.md>`; cetak ringkasan (kata, durasi mm:ss, tiap Short kata+detik) dan setiap finding; return 1 jika ada FAIL.
- Konstanta: `WPM=140`, `MIN_WORDS=1400`, `MAX_WORDS=1820`, `SHORT_MIN=70`, `SHORT_MAX=116`, `SHORTS_MIN=4`, `SHORTS_MAX=5`, `BACKREF = ["tadi", "nah", "karena itu", "makanya", "seperti yang", "sebelumnya", "jadi"]` (dicek di 15 kata pertama tiap Short, pencocokan kata utuh, case-insensitive).

- [ ] **Step 1: Tulis test yang gagal** — `tests/test_check_script.py`, `unittest`, dengan helper `make_script(n_shorts, short_words, filler_words)` yang membangun script sintetis.

```python
def test_count_words_strips_markers(self):
    self.assertEqual(count_words("# Judul\nSaya [VISUAL: peta] lahir [S1] di Hamamatsu."), 4)
def test_hyphenated_is_one_word(self):
    self.assertEqual(count_words("orang-orang datang"), 2)
def test_crlf_same_as_lf(self):
    s = make_script(4, 80, 1200)
    self.assertEqual(check(s, FC), check(s.replace("\n", "\r\n"), FC.replace("\n", "\r\n")))
def test_unclosed_short_fails(self):
    shorts, errs = parse_shorts("[SHORT 1 | a]\nhalo")
    self.assertTrue(errs)
def test_valid_script_passes(self):
    self.assertEqual([f for f in check(make_script(4, 80, 1200), FC) if f.level == "FAIL"], [])
def test_too_short_total_fails(self):      # 4*80 + 500 < 1400
    self.assertTrue(any(f.level == "FAIL" and "durasi" in f.message for f in check(make_script(4, 80, 500), FC)))
def test_three_shorts_fails(self): ...      # FAIL berisi "Shorts"
def test_short_too_long_fails(self): ...    # short 130 kata → FAIL berisi "SHORT 1"
def test_backref_warns(self): ...           # short diawali "Nah, ..." → WARN berisi "nah"
def test_missing_ref_fails(self): ...       # script punya [S9], FC tidak → FAIL berisi "S9"
def test_myth_ref_warns(self): ...          # [S2] berstatus mitos → WARN berisi "S2"
def test_empty_factcheck_fails_all_refs(self): ...  # FC="" dan script punya [S1] → FAIL
def test_ref_inside_short_not_counted(self):
    s, _ = parse_shorts("[SHORT 1 | a]\nsatu dua [S1] tiga\n[/SHORT 1]")
    self.assertEqual(s[0].words, 3)
```

`FC` = tabel dengan S1 `terverifikasi`, S2 `mitos`. `make_script` menyertakan `[S1]` di filler.

- [ ] **Step 2: Jalankan, pastikan gagal** — `python3 -m unittest discover -s tests -v` → ImportError `check_script`.
- [ ] **Step 3: Implementasi** `tools/check_script.py` sesuai Interfaces. Normalisasi `\r\n`→`\n` di awal `check`. Test menambahkan `tools/` ke `sys.path`.
- [ ] **Step 4: Jalankan test** — semua PASS.
- [ ] **Step 5: Commit** — `git add tools tests && git commit -m "feat: validator script Kisah Founder"`

### Task 2: Series bible, voice, dan skill `/kisah-founder`

**Files:**
- Create: `series-bible.md`, `voice.md`, `.claude/skills/kisah-founder/SKILL.md`, `episodes/_template/{factcheck,script,shorts,package,seo}.md`
- Test: `tests/test_skill_files.py`

**Interfaces:**
- Consumes: `tools/check_script.py` (CLI dari Task 1).
- Produces: skill `kisah-founder` (frontmatter `name: kisah-founder`, `description` berisi "Kisah Founder"), folder episode `episodes/NN-slug/` berisi 5 file template.

- [ ] **Step 1: Test gagal** — `test_skill_frontmatter` (SKILL.md diawali `---`, punya `name: kisah-founder`); `test_referenced_paths_exist` (setiap path relatif dalam backtick di SKILL.md yang diawali `series-bible`, `voice`, `tools/`, `episodes/_template` ada di disk); `test_template_script_has_markers` (`episodes/_template/script.md` memuat `[SHORT 1 |`, `[/SHORT 1]`, `[VISUAL:`, `[S1]`).
- [ ] **Step 2: Jalankan** → FAIL (file belum ada).
- [ ] **Step 3: Tulis `series-bible.md`** — salin dari spec: struktur 7 bagian beserta durasi, aturan penanda, aturan Shorts, aturan cek fakta (2 sumber independen atau 1 primer untuk angka; `diperdebatkan` wajib diberi penanda; `mitos` hanya untuk dibantah), gaya rujukan (Raymond Chin/Ninda Fer untuk ritme, Business Insider untuk struktur), larangan menonjolkan kredensial, format real case (prinsip + riset → contoh bisnis sekarang → satu langkah minggu ini).
- [ ] **Step 4: Tulis `voice.md`** — dari template `~/.claude/youtube/voice.md`, isi: sapaan saya/kalian; audiens: pelaku/calon pelaku bisnis Indonesia; nada: tenang, analitis, hangat, tidak menggurui; larangan: klaim tanpa sumber, kutipan motivasi palsu, kredensial pribadi. Tandai "diperbarui setelah contoh video tersedia". Salin juga ke `~/.claude/youtube/voice.md`.
- [ ] **Step 5: Tulis SKILL.md** — langkah pipeline 1–7 dari spec, termasuk brief riset tetap untuk deep-research (7 butir dari spec), perintah validasi `python3 tools/check_script.py episodes/NN-slug/script.md episodes/NN-slug/factcheck.md` yang wajib exit 0, dan gate akhir "ship it, or change it?".
- [ ] **Step 6: Tulis template episode.**
- [ ] **Step 7: Jalankan semua test** → PASS.
- [ ] **Step 8: Commit** — `git commit -m "feat: series bible, voice, skill kisah-founder"`

### Task 3: Episode 1 — Soichiro Honda

**Files:** `research_notes/…`, `reports/…` (dari deep-research), `episodes/01-soichiro-honda/*.md`

- [ ] **Step 1: Riset** — jalankan skill `anthropic-skills:deep-research` dengan brief dari SKILL.md untuk Soichiro Honda. Wajib mencakup: verifikasi mitos "ditolak Toyota", kisah piston ring & penolakan kualitas, kehancuran pabrik (bom & gempa) dan penjualannya ke Toyota, sepeda bermotor pascaperang, Takeo Fujisawa, Super Cub, masuk pasar AS dan studi "Honda Effect" (Pascale) beserta kritiknya, CVCC. Riset akademik untuk bagian pelajaran.
- [ ] **Step 2: `factcheck.md`** — setiap klaim → sumber → status.
- [ ] **Step 3: Hook** — 5 kandidat; nilai masing-masing dengan `python3 ~/.claude/skills/yt-script/hookscore.py --hook "..."`; cantumkan skor di `script.md` bagian atas; pilih tertinggi sebagai default.
- [ ] **Step 4: Tulis `script.md`** mengikuti bible & voice; lalu pass humanizer.
- [ ] **Step 5: Validasi** — `python3 tools/check_script.py episodes/01-soichiro-honda/script.md episodes/01-soichiro-honda/factcheck.md` → exit 0; tinjau setiap WARN dan perbaiki atau beri alasan.
- [ ] **Step 6: `shorts.md`** — salin 4–5 blok persis dari script + judul Short.
- [ ] **Step 7: `package.md`** via `/yt-package` (3 pasangan, lint `title.py`), `seo.md` via `/yt-seo`.
- [ ] **Step 8: Commit** — `git commit -m "content: episode 01 Soichiro Honda"`

### Task 4: Push ke GitHub

- [ ] **Step 1:** Setelah kreator membuat repo kosong private `gienza-kisahfounder` di GitHub, lampirkan ke sesi (`add_repo`), `git remote add origin …`, `git push -u origin main` (retry 4× dengan backoff).
- [ ] **Step 2:** Verifikasi `git ls-remote origin main` sama dengan `git rev-parse main`.
