#!/usr/bin/env python3
"""Validator script Kisah Founder.

Pemakaian: python3 tools/check_script.py <script.md> <factcheck.md>
Exit 1 jika ada FAIL.
"""
import re
import sys
from dataclasses import dataclass

WPM = 140
MIN_WORDS = 1400
MAX_WORDS = 1820
SHORT_MIN = 70
SHORT_MAX = 116
SHORTS_MIN = 4
SHORTS_MAX = 5
BACKREF = ["tadi", "nah", "karena itu", "makanya", "seperti yang", "sebelumnya", "jadi"]
BACKREF_WINDOW = 15
STATUSES = ("terverifikasi", "diperdebatkan", "mitos")

OPEN_RE = re.compile(r"\[SHORT\s+(\d+)\s*\|\s*([^\]]*)\]")
CLOSE_RE = re.compile(r"\[/SHORT\s+(\d+)\s*\]")
REF_RE = re.compile(r"\[S(\d+)\]")
WORD_RE = re.compile(r"\w", re.UNICODE)


@dataclass
class Short:
    n: int
    title: str
    text: str
    words: int


@dataclass
class Finding:
    level: str  # "FAIL" | "WARN"
    message: str


def _normalize(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _spoken(text: str) -> str:
    """Teks yang diucapkan: tanpa heading, komentar, tabel, blok kode, dan penanda [..]."""
    text = re.sub(r"<!--.*?-->", " ", _normalize(text), flags=re.S)
    text = re.sub(r"^```.*?^```[^\n]*$", " ", text, flags=re.S | re.M)
    text = "\n".join(line for line in text.split("\n")
                     if not line.lstrip().startswith(("#", "|")))
    return re.sub(r"\[[^\]]*\]", " ", text)


def count_words(text: str) -> int:
    return sum(1 for tok in _spoken(text).split() if WORD_RE.search(tok))


def parse_shorts(script: str) -> tuple[list[Short], list[str]]:
    script = _normalize(script)
    shorts: list[Short] = []
    errors: list[str] = []
    events = sorted(
        [(m.start(), m.end(), "open", m) for m in OPEN_RE.finditer(script)]
        + [(m.start(), m.end(), "close", m) for m in CLOSE_RE.finditer(script)],
        key=lambda e: e[0],
    )
    current = None  # (n, title, body_start)
    for start, end, kind, m in events:
        n = int(m.group(1))
        if kind == "open":
            if current:
                errors.append(f"SHORT {current[0]} belum ditutup sebelum SHORT {n} dibuka")
            current = (n, m.group(2).strip(), end)
        else:
            if not current:
                errors.append(f"[/SHORT {n}] tanpa pembuka")
            elif current[0] != n:
                errors.append(f"SHORT {current[0]} ditutup dengan [/SHORT {n}]")
                current = None
            else:
                body = script[current[2]:start]
                shorts.append(Short(n, current[1], body.strip(), count_words(body)))
                current = None
    if current:
        errors.append(f"SHORT {current[0]} tidak pernah ditutup")
    return shorts, errors


def parse_refs(script: str) -> set[int]:
    return {int(n) for n in REF_RE.findall(script)}


def parse_factcheck(text: str) -> dict[int, str]:
    out: dict[int, str] = {}
    for line in _normalize(text).split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 2:
            m = re.fullmatch(r"S(\d+)", cells[0])
            if m:
                status = re.match(r"\s*(terverifikasi|diperdebatkan|mitos)\b", cells[-1].lower())
                out[int(m.group(1))] = status.group(1) if status else cells[-1].lower()
    return out


def _secs(words: int, wpm: int) -> int:
    return round(words * 60 / wpm)


def _backrefs(text: str) -> list[str]:
    head = " ".join(re.sub(r"[^\w\s-]", " ", _spoken(text).lower()).split()[:BACKREF_WINDOW])
    return [p for p in BACKREF if re.search(rf"(?<![\w-]){re.escape(p)}(?![\w-])", head)]


def check(script: str, factcheck: str, wpm: int = WPM) -> list[Finding]:
    script, factcheck = _normalize(script), _normalize(factcheck)
    findings: list[Finding] = []

    total = count_words(script)
    if not MIN_WORDS <= total <= MAX_WORDS:
        findings.append(Finding("FAIL", f"durasi {total} kata (~{_secs(total, wpm)//60}:{_secs(total, wpm)%60:02d}), "
                                        f"target {MIN_WORDS}-{MAX_WORDS} kata (10-13 menit)"))

    shorts, errors = parse_shorts(script)
    findings += [Finding("FAIL", e) for e in errors]
    if not SHORTS_MIN <= len(shorts) <= SHORTS_MAX:
        findings.append(Finding("FAIL", f"jumlah Shorts {len(shorts)}, target {SHORTS_MIN}-{SHORTS_MAX}"))
    for s in shorts:
        if not SHORT_MIN <= s.words <= SHORT_MAX:
            findings.append(Finding("FAIL", f"SHORT {s.n}: {s.words} kata (~{_secs(s.words, wpm)} dtk), "
                                            f"target {SHORT_MIN}-{SHORT_MAX} kata (30-50 dtk)"))
        for p in _backrefs(s.text):
            findings.append(Finding("WARN", f"SHORT {s.n}: pembuka memuat rujukan-ke-belakang '{p}'"))

    facts = parse_factcheck(factcheck)
    for n in sorted(parse_refs(script)):
        if n not in facts:
            findings.append(Finding("FAIL", f"S{n}: sumber tidak ditemukan di factcheck"))
        elif facts[n] not in STATUSES:
            findings.append(Finding("FAIL", f"S{n}: status '{facts[n]}' tidak dikenal, "
                                            f"pakai terverifikasi/diperdebatkan/mitos"))
        elif facts[n] == "mitos":
            findings.append(Finding("WARN", f"S{n}: berstatus mitos, pastikan script membantahnya"))
    return findings


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    with open(argv[0], encoding="utf-8") as f:
        script = f.read()
    with open(argv[1], encoding="utf-8") as f:
        factcheck = f.read()
    total = count_words(script)
    secs = _secs(total, WPM)
    print(f"Total: {total} kata, ~{secs//60}:{secs%60:02d} pada {WPM} kata/menit")
    shorts, _ = parse_shorts(script)
    for s in shorts:
        print(f"  SHORT {s.n} | {s.title}: {s.words} kata, ~{_secs(s.words, WPM)} dtk")
    findings = check(script, factcheck)
    for f in findings:
        print(f"{f.level}  {f.message}")
    n_fail = sum(f.level == "FAIL" for f in findings)
    print("LOLOS" if not n_fail else f"GAGAL ({n_fail} FAIL)")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
