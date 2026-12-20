#!/usr/bin/env python3
"""Verify zero PII, secrets, local user paths, or leftover harness payloads in s11-v8-evaluation."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
import openpyxl

SCRIPT_DIR = Path(__file__).resolve().parent
EVAL_DIR = SCRIPT_DIR.parent
REPO_ROOT = EVAL_DIR.parent

FORBIDDEN_REGEX_PATTERNS = [
    ("local_workstation_path", re.compile(r"(?:\x2fUsers\x2f|\x2fhome\x2f|C:\\Users\\)")),
    ("secret_key_path", re.compile(r"m_" + r"plan\.key|" + r"open" + r"router/.*\.key", re.I)),
    ("api_key_literal", re.compile(r"sk-[A-Za-z0-9]{10,}")),
    ("bearer_header", re.compile(r"Bearer\s+[A-Za-z0-9._-]{8,}")),
    ("cluster_host_or_ip", re.compile(r"bi" + r"rr\.plabipd|134\.94\.\d+|45\.11\.229\.")),
]
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# SHA-256 16-hex prefixes of redacted personal/curator names, initials, private hostnames,
# institutional names, and internal notebook IDs (stored as hashes to avoid literal re-disclosure).
LOWER_WORD_HASHES = {
    "05056be88c7558fd", "1dbfed665657cb4b", "23ddda4810068cc4", "44dfeccef0cc15a0",
    "4d5d3824f5f745e2", "51bc9b97a4c632ed", "5d2026fb690ab5df", "7f008ce4c9c2455b",
    "94b920d06007a969", "b28c649164f451bb", "b31c358d21f3e3c1", "c43e322d400a9606",
    "c49b876c05fd3769", "c56c7b67e4006e5d", "cba3b10b29c9d7c9", "d3d2abb08e13ceb6",
    "e5866344242e3d97",
}
LOWER_BIGRAM_HASHES = {
    "3dc7fd0cd165181f",
}
EXACT_TOKEN_HASHES = {
    "1735765f4d1602e0", "9c88c15a820a8487", "c0d4133bab3fdac8", "f30f4d278b36aa5a",
}

FORBIDDEN_TOP_JSON_KEYS = {
    "cliOrWireMeta", "telemetry", "report", "startedBerlin", "finishedBerlin",
    "gitHead", "target", "fatalError", "lastError",
}
FORBIDDEN_ANYWHERE_JSON_KEYS = {
    "cliOrWireMeta", "telemetry", "trace", "sentRequestMeta", "firstName", "lastName",
}
FORBIDDEN_NAMES = (".DS_Store", "__pycache__", "cli_or_wire_meta.json", "captured_prompt.txt")
TEXT_SUFFIXES = {".md", ".py", ".mjs", ".js", ".json", ".csv", ".txt", ".svg"}


def h16(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def scan_hashed_tokens(rel: Path, text: str, findings: list):
    words_raw = re.findall(r"[A-Za-zÀ-ÿ0-9._-]+", text)
    for w in words_raw:
        if h16(w) in EXACT_TOKEN_HASHES:
            findings.append(f"{rel} [redacted_exact_hash:{h16(w)}]")
    words_low = re.findall(r"[a-zà-ÿ0-9-]+", text.lower())
    for i, w in enumerate(words_low):
        if h16(w) in LOWER_WORD_HASHES:
            findings.append(f"{rel} [redacted_term_hash:{h16(w)}]")
        if i + 1 < len(words_low):
            bg = f"{words_low[i]} {words_low[i + 1]}"
            if h16(bg) in LOWER_BIGRAM_HASHES:
                findings.append(f"{rel} [redacted_phrase_hash:{h16(bg)}]")
    for dom in re.findall(r"[a-z0-9.-]+\.[a-z]{2,}", text.lower()):
        if h16(dom) in EXACT_TOKEN_HASHES or h16(dom) in LOWER_WORD_HASHES:
            findings.append(f"{rel} [redacted_domain_hash:{h16(dom)}]")


def scan_text(path: Path, text: str, findings: list, context: str = ""):
    rel = path.relative_to(REPO_ROOT)
    loc = f"{rel}{context}"
    for label, pat in FORBIDDEN_REGEX_PATTERNS:
        m = pat.search(text)
        if m:
            findings.append(f"{loc} [{label}]: {m.group(0)!r}")
    for m in EMAIL_RE.finditer(text):
        addr = m.group(0)
        if not addr.lower().endswith("@example.org"):
            findings.append(f"{loc} [email_address]: {addr!r}")
    scan_hashed_tokens(Path(loc), text, findings)


def scan_json_keys(rel: Path, obj, findings: list, prefix: str = ""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            kp = f"{prefix}.{k}" if prefix else k
            if (prefix == "" and k in FORBIDDEN_TOP_JSON_KEYS) or (k in FORBIDDEN_ANYWHERE_JSON_KEYS):
                findings.append(f"{rel} [forbidden_json_key:{kp}]")
            scan_json_keys(rel, v, findings, kp)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            scan_json_keys(rel, item, findings, f"{prefix}[]")


def scan_xlsx(path: Path, findings: list):
    rel = path.relative_to(REPO_ROOT)
    wb = openpyxl.load_workbook(path, data_only=True)
    for prop_name in ("creator", "lastModifiedBy", "company", "title", "subject", "keywords", "description"):
        pval = str(getattr(wb.properties, prop_name, "") or "").strip()
        if pval and pval.lower() not in ("", "unknown"):
            findings.append(f"{rel} [xlsx_prop.{prop_name}]: {pval!r}")
    with zipfile.ZipFile(path, "r") as zf:
        for zname in zf.namelist():
            if zname.startswith("docProps/") and zname.endswith(".xml"):
                xml_txt = zf.read(zname).decode("utf-8", errors="ignore")
                scan_text(path, xml_txt, findings, context=f"!{zname}")
    for s in wb.sheetnames:
        ws = wb[s]
        for r_idx, row in enumerate(ws.iter_rows(values_only=True), 1):
            for c_idx, val in enumerate(row, 1):
                if val is None:
                    continue
                sval = str(val)
                scan_text(path, sval, findings, context=f"!{s}!R{r_idx}C{c_idx}")


def scan_binary_metadata(path: Path, findings: list):
    rel = path.relative_to(REPO_ROOT)
    raw = path.read_bytes()
    txt = raw.decode("latin-1", errors="ignore")
    for pat_label, pat in FORBIDDEN_REGEX_PATTERNS:
        m = pat.search(txt)
        if m:
            findings.append(f"{rel} [binary_{pat_label}]: {m.group(0)!r}")
    if path.suffix.lower() == ".pdf":
        for tag in ("Author", "Creator", "Producer"):
            for m in re.finditer(rf"/{tag}\s*\(([^)]+)\)", txt):
                val = m.group(1).strip()
                if val and "matplotlib" not in val.lower():
                    findings.append(f"{rel} [pdf_{tag}]: {val!r}")


def main():
    findings = []

    for p in sorted(EVAL_DIR.rglob("*")):
        name = p.name
        if name in FORBIDDEN_NAMES or name.startswith("turn_") or name.startswith("probe_"):
            findings.append(f"{p.relative_to(REPO_ROOT)} [forbidden_artifact_name]")
            continue
        if p.is_dir():
            continue
        suf = p.suffix.lower()
        if suf == ".xlsx":
            scan_xlsx(p, findings)
        elif suf in (".pdf", ".png"):
            scan_binary_metadata(p, findings)
        elif suf in TEXT_SUFFIXES:
            raw_text = p.read_text(encoding="utf-8", errors="ignore")
            scan_text(p, raw_text, findings)
            if suf == ".json" and (EVAL_DIR / "results" / "outputs") in p.parents:
                try:
                    obj = json.loads(raw_text)
                    scan_json_keys(p.relative_to(REPO_ROOT), obj, findings)
                except Exception as exc:
                    findings.append(f"{p.relative_to(REPO_ROOT)} [invalid_json]: {exc}")

    # Also inspect root files touched/added in this update
    for extra in (
        REPO_ROOT / ".gitignore",
        REPO_ROOT / "README.md",
        REPO_ROOT / "fair-evaluation" / "README.md",
        REPO_ROOT / "scripts" / "test_datafile_prompt.py",
        REPO_ROOT / "scripts" / "test_target_protocol.py",
    ):
        if extra.exists():
            scan_text(extra, extra.read_text(encoding="utf-8", errors="ignore"), findings)

    ds_root = (
        ([REPO_ROOT / ".DS_Store"] if (REPO_ROOT / ".DS_Store").exists() else [])
        + list((REPO_ROOT / "scripts").rglob(".DS_Store"))
        + list(EVAL_DIR.rglob(".DS_Store"))
        + list(EVAL_DIR.rglob("__pycache__"))
    )
    for d in ds_root:
        findings.append(f"{d.relative_to(REPO_ROOT)} [leftover_system_or_cache_entry]")

    if findings:
        print(f"FAIL: {len(findings)} sanitization findings:")
        for item in findings[:50]:
            print(" ", item)
        sys.exit(1)

    print("PASS: 0 PII, secret, local-path, or leftover artifact findings in s11-v8-evaluation/ and root updates.")


if __name__ == "__main__":
    main()
