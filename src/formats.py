"""Backend data-format recognition: given a piece of data, first ask "what is this?".

Recognizes the encodings and digest (hash) formats seen most in real backend work:
Base64 / Base64URL, hexadecimal (hex), JWT, URL encoding, and bcrypt / MD5 / SHA-1 /
SHA-256 digests. Decodes the format when possible (Base64/hex/URL reversed, the JWT
body is read); digests are one-way and cannot be reversed.

Runs BEFORE the classic-cipher text reaches the classifier: a piece of data is first
filtered by "which format", and the rest is judged as "which classic cipher".

The dict values are user-facing Turkish strings; the dict keys are code (English).
"""
import base64
import binascii
import json
import re
import urllib.parse

# Digest (hash) formats: name -> (length, description). All hex and one-way.
_HEX_HASH = {
    32: ("MD5", "128 bit MD5 özeti"),
    40: ("SHA-1", "160 bit SHA-1 özeti"),
    56: ("SHA-224", "224 bit SHA-224 özeti"),
    64: ("SHA-256", "256 bit SHA-256 özeti"),
    96: ("SHA-384", "384 bit SHA-384 özeti"),
    128: ("SHA-512", "512 bit SHA-512 özeti"),
}
_BCRYPT = re.compile(r"^\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}$")
_JWT = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]*$")
_HEX = re.compile(r"^[0-9a-fA-F]+$")
_B64 = re.compile(r"^[A-Za-z0-9+/]+={0,2}$")
_B64URL = re.compile(r"^[A-Za-z0-9_-]+={0,2}$")
_B32 = re.compile(r"^[A-Z2-7]+=*$")
_MORSE = re.compile(r"^[.\-/ ]+$")

# Morse alphabet (A-Z, 0-9). A reverse table is built for decoding.
_MORSE_TABLE = {
    "A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.",
    "H": "....", "I": "..", "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.",
    "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.", "S": "...", "T": "-", "U": "..-",
    "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--..",
    "0": "-----", "1": ".----", "2": "..---", "3": "...--", "4": "....-",
    "5": ".....", "6": "-....", "7": "--...", "8": "---..", "9": "----.",
}
_MORSE_REV = {v: k for k, v in _MORSE_TABLE.items()}


def _rot47(s: str) -> str:
    """ROT47: shifts printable ASCII (33-126) by 47; it is its own inverse."""
    return "".join(chr(33 + (ord(c) - 33 + 47) % 94) if 33 <= ord(c) <= 126 else c for c in s)


def _morse_decode(s: str) -> str | None:
    """Words separated by ' / ', letters by spaces."""
    words = []
    for word in s.strip().split("/"):
        letters = [_MORSE_REV.get(k) for k in word.split()]
        if any(h is None for h in letters):
            return None
        words.append("".join(letters))
    return " ".join(w for w in words if w)


def _printable(b: bytes) -> bool:
    """Is the byte string mostly readable text? (UTF-8 and few control characters)"""
    try:
        s = b.decode("utf-8")
    except UnicodeDecodeError:
        return False
    if not s:
        return False
    printable = sum(c.isprintable() or c in "\r\n\t" for c in s)
    return printable / len(s) >= 0.9


def _b64_decode(raw: str, url: bool) -> bytes | None:
    if url:
        raw = raw.replace("-", "+").replace("_", "/")
    try:
        padded = raw + "=" * (-len(raw) % 4)
        return base64.b64decode(padded, validate=True)
    except (binascii.Error, ValueError):
        return None


def identify(data: str) -> dict | None:
    """Recognize the backend format of the input. If unrecognized, None (left to the classic-cipher layer).

    Returns: {"format", "name", "desc", "decodable", "plaintext"?, "note"?}
    """
    s = data.strip()
    if not s:
        return None
    packed = "".join(s.split())  # drop spaces and line breaks

    # 0) Morse code: only dot, dash, slash and space
    if _MORSE.match(s) and ("." in s or "-" in s) and len(s) >= 3:
        plaintext = _morse_decode(s)
        if plaintext:
            return {"format": "mors", "name": "Mors kodu", "decodable": True,
                    "desc": "Mors kodu", "plaintext": plaintext,
                    "note": "Kodlamadır, şifreleme değil; sabit alfabeyle geri açılır."}

    # 1) JWT: dot-separated in three parts, body is Base64URL JSON
    if _JWT.match(packed) and packed.count(".") == 2:
        head, body, _sig = packed.split(".")
        hb, hg = _b64_decode(head, True), _b64_decode(body, True)
        if hb and hg:
            try:
                header, payload = json.loads(hb), json.loads(hg)
                return {"format": "jwt", "name": "JWT", "decodable": True,
                        "desc": f"JSON Web Token · algoritma {header.get('alg', '?')}",
                        "plaintext": json.dumps(payload, ensure_ascii=False, indent=2),
                        "note": "Gövde Base64URL ile kodlanmış JSON; şifreli değildir, imza anahtarsız doğrulanamaz."}
            except (json.JSONDecodeError, UnicodeDecodeError):
                pass

    # 2) bcrypt password hash
    if _BCRYPT.match(packed):
        return {"format": "bcrypt", "name": "bcrypt", "decodable": False,
                "desc": "bcrypt parola özeti", "note": "Tek yönlü özet; geri çözülemez, yalnızca denenerek doğrulanır."}

    # 3) Fixed-length hex -> may be a digest
    if _HEX.match(packed) and len(packed) in _HEX_HASH:
        name, desc = _HEX_HASH[len(packed)]
        return {"format": "hash", "name": name, "decodable": False,
                "desc": desc, "note": "Tek yönlü özet (hash); geri çözülemez."}

    # 4) Hex data (even length, >= 8 chars)
    if _HEX.match(packed) and len(packed) % 2 == 0 and len(packed) >= 8:
        raw = bytes.fromhex(packed)
        if _printable(raw):
            return {"format": "hex", "name": "Onaltılık (hex)", "decodable": True,
                    "desc": "Onaltılık kodlanmış metin", "plaintext": raw.decode("utf-8"),
                    "note": "Kodlamadır, şifreleme değil; anahtarsız geri açılır."}

    # 5) Base32 (A-Z2-7) — BEFORE Base64, since its charset is a subset
    if _B32.match(packed) and len(packed.rstrip("=")) >= 8 and len(packed) % 8 == 0:
        try:
            raw = base64.b32decode(packed)
            if _printable(raw):
                return {"format": "base32", "name": "Base32", "decodable": True,
                        "desc": "Base32 kodlanmış metin", "plaintext": raw.decode("utf-8"),
                        "note": "Kodlamadır, şifreleme değil; anahtarsız geri açılır."}
        except (binascii.Error, ValueError):
            pass

    # 6) Base64 / Base64URL
    url = "-" in packed or "_" in packed
    pattern = _B64URL if url else _B64
    if pattern.match(packed) and len(packed) >= 8 and len(packed.rstrip("=")) % 4 != 1:
        raw = _b64_decode(packed.rstrip("="), url)
        if raw is not None and _printable(raw):
            name = "Base64URL" if url else "Base64"
            return {"format": "base64", "name": name, "decodable": True,
                    "desc": f"{name} kodlanmış metin", "plaintext": raw.decode("utf-8"),
                    "note": "Kodlamadır, şifreleme değil; anahtarsız geri açılır."}

    # 7) URL (percent) encoding
    if "%" in s and re.search(r"%[0-9a-fA-F]{2}", s):
        plaintext = urllib.parse.unquote(s)
        if plaintext != s and _printable(plaintext.encode("utf-8")):
            return {"format": "url", "name": "URL kodlaması", "decodable": True,
                    "desc": "Yüzde (percent) kodlanmış metin", "plaintext": plaintext,
                    "note": "Kodlamadır, şifreleme değil; anahtarsız geri açılır."}

    # 8) ROT47 — printable but symbol-heavy input that, decoded, turns into mostly
    #    letter/space readable text. (Not certain, kept last.)
    if len(packed) >= 12 and all(33 <= ord(c) <= 126 for c in packed):
        letter_ratio = sum(c.isalpha() for c in s) / len(s)
        plaintext = _rot47(s)
        dec_letter = sum(c.isalpha() or c.isspace() for c in plaintext) / len(plaintext)
        if letter_ratio < 0.5 and dec_letter >= 0.85:
            return {"format": "rot47", "name": "ROT47", "decodable": True,
                    "desc": "ROT47 ile kaydırılmış metin", "plaintext": plaintext,
                    "note": "Sabit kaydırmalı kodlamadır, şifreleme değil; anahtarsız geri açılır."}

    return None
