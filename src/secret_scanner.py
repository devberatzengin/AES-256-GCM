"""Secret (leak) scanner: finds leaked credentials in files and folders.

Two sources combine:
  1. Provider patterns (regex): AWS/Google/GitHub/Slack/OpenAI/Stripe keys,
     JWT, private-key blocks, bcrypt digests, password/secret assignments in source code,
     connection strings containing user:password.
  2. The format engine (formats.identify) + breaker: Base64/JWT/hash in free tokens and
     SIF1 (AES-256-GCM) packets; the same as the project's classic/modern decode engine.

Each finding is masked (the raw secret is not printed) and given a line number and severity.
Goal: "is there a leaked secret in my files and what kind?" -- real DevSecOps work.

Dict keys are English (code); type/desc and severity values are user-facing Turkish.
"""
import argparse
import json
import os
import re
import sys

import breaker
import formats

# (name, compiled regex, secret-group index, severity, description)
_RAW = [
    ("Özel anahtar bloğu", r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |PGP )?PRIVATE KEY-----", 0, "yuksek", "PEM/OpenSSH özel anahtarı"),
    ("AWS erişim anahtarı", r"\bAKIA[0-9A-Z]{16}\b", 0, "yuksek", "AWS access key ID"),
    ("Google API anahtarı", r"\bAIza[0-9A-Za-z_\-]{35}\b", 0, "yuksek", "Google API key"),
    ("GitHub token", r"\bgh[pousr]_[0-9A-Za-z]{36,}\b", 0, "yuksek", "GitHub kişisel erişim jetonu"),
    ("GitHub PAT", r"\bgithub_pat_[0-9A-Za-z_]{40,}\b", 0, "yuksek", "GitHub ince ayar PAT"),
    ("Slack token", r"\bxox[baprs]-[0-9A-Za-z\-]{10,}\b", 0, "yuksek", "Slack API jetonu"),
    ("OpenAI anahtarı", r"\bsk-(?:proj-)?[A-Za-z0-9_\-]{20,}\b", 0, "yuksek", "OpenAI gizli anahtarı"),
    ("Stripe canlı anahtar", r"\b[sr]k_live_[0-9A-Za-z]{20,}\b", 0, "yuksek", "Stripe canlı anahtar"),
    ("JWT", r"\beyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]*\b", 0, "orta", "JSON Web Token (gövdesi okunabilir)"),
    ("bcrypt özeti", r"\$2[aby]\$\d{2}\$[./0-9A-Za-z]{53}", 0, "orta", "bcrypt parola özeti"),
    ("Bağlantı dizgisi parolası", r"(?i)\b(?:postgres|postgresql|mysql|mongodb|redis|amqp|ftp)://[^:\s/]+:([^@\s]+)@", 1, "yuksek", "URL içinde gömülü parola"),
    ("Kod içinde sır ataması", r"(?i)\b(?:password|passwd|pwd|secret|api[_-]?key|apikey|access[_-]?token|auth[_-]?token|token)\b[\"']?\s*[:=]\s*[\"']([^\"'\s]{6,})[\"']", 1, "yuksek", "Kaynak kodda sabit parola/secret"),
]
PATTERNS = [(name, re.compile(d), g, o, a) for (name, d, g, o, a) in _RAW]

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "data", "veri", ".idea", "dist", "build"}
BINARY_EXT = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".gz", ".tar", ".pkl",
              ".woff", ".woff2", ".ttf", ".ico", ".mp4", ".pyc", ".so", ".dylib", ".bin"}
MAX_SIZE = 1_000_000  # files over 1 MB are skipped


def mask(s: str) -> str:
    s = s.strip()
    if len(s) <= 8:
        return s[0] + "***" if s else "***"
    return f"{s[:4]}***{s[-2:]} ({len(s)} karakter)"


def _token_formats(line: str):
    """Pass free tokens to the format engine: catch Base64/JWT/hash or SIF1 (AES)."""
    for raw in re.findall(r"[A-Za-z0-9+/_\-]{20,}={0,2}", line):
        part = breaker.is_sif1_packet(raw)
        if part is not None:
            yield ("AES-256-GCM paketi", raw, "yuksek", "SIF1 şifreli veri (anahtar kırılamaz, parola hedef)")
            continue
        try:
            b = formats.identify(raw)
        except Exception:
            b = None
        if not b:
            continue
        t = b.get("format")
        if t == "jwt":
            yield ("JWT", raw, "orta", "JSON Web Token")
        elif t == "hash":
            yield (f"{b.get('desc', 'Özet')}", raw, "orta", "Tek yönlü özet (sözlükle denenebilir)")
        elif t in ("base64", "base32") and b.get("decodable") and len(raw) >= 32:
            yield (f"{t} verisi", raw, "dusuk", "Kodlanmış veri; gizli içerik olabilir")


def scan_text(text: str) -> list[dict]:
    findings = []
    seen = set()  # avoid (line, secret) duplicates
    for no, line in enumerate(text.splitlines(), 1):
        if len(line) > 4000:
            line = line[:4000]
        for name, pattern, group, severity, desc in PATTERNS:
            for m in pattern.finditer(line):
                secret = m.group(group) if group and m.groups() else m.group(0)
                key = (no, secret)
                if key in seen:
                    continue
                seen.add(key)
                findings.append({"line": no, "type": name, "severity": severity,
                                 "evidence": mask(secret), "desc": desc})
        for name, raw, severity, desc in _token_formats(line):
            key = (no, raw)
            if key in seen:
                continue
            seen.add(key)
            findings.append({"line": no, "type": name, "severity": severity,
                             "evidence": mask(raw), "desc": desc})
    order = {"yuksek": 0, "orta": 1, "dusuk": 2}
    findings.sort(key=lambda b: (order.get(b["severity"], 3), b["line"]))
    return findings


def _is_text_file(path: str) -> bool:
    if os.path.splitext(path)[1].lower() in BINARY_EXT:
        return False
    try:
        if os.path.getsize(path) > MAX_SIZE:
            return False
        with open(path, "rb") as f:
            head = f.read(2048)
        return b"\x00" not in head
    except OSError:
        return False


def scan_file(path: str) -> list[dict]:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return []
    for b in scan_text(text):
        b["file"] = path
        yield b


def scan_path(path: str) -> list[dict]:
    result = []
    if os.path.isfile(path):
        result.extend(scan_file(path))
    else:
        for root, dirs, files in os.walk(path):
            dirs[:] = [k for k in dirs if k not in SKIP_DIRS]
            for d in files:
                p = os.path.join(root, d)
                if _is_text_file(p):
                    result.extend(scan_file(p))
    return result


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scans files/folders for leaked secrets.")
    ap.add_argument("path", help="file or folder to scan")
    ap.add_argument("--json", action="store_true", help="JSON output")
    a = ap.parse_args(argv)
    findings = scan_path(a.path)
    if a.json:
        print(json.dumps(findings, ensure_ascii=False, indent=2))
        return
    if not findings:
        print("No secrets found.")
        return
    print(f"{len(findings)} findings:\n")
    print(f"{'SEVERITY':8} {'TYPE':28} {'LINE':>6}  EVIDENCE / FILE")
    for b in findings:
        where = f"{b.get('file', '')}:{b['line']}" if b.get("file") else f"line {b['line']}"
        print(f"{b['severity']:8} {b['type'][:28]:28} {b['line']:>6}  {b['evidence']}  [{where}]")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
