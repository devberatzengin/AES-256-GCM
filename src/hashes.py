"""Hash (digest) recognition and dictionary cracking.

A digest's length and alphabet hint at its type (MD5 32, SHA-1 40, SHA-256 64...).
A digest is one-way: it cannot be reversed. The only practical attack is to hash
candidate passwords and compare (dictionary attack). For bcrypt, bcrypt.checkpw is used
(if available).

This module tries to crack the MD5/SHA/bcrypt digests the secret scanner (secret_scanner.py)
finds; together they complete the "digest found -> crack if weak password" flow.

Dict keys are English (code); note/name values are user-facing Turkish.
"""
import hashlib
import os
import time

import breaker

FOLDER = os.path.dirname(os.path.abspath(__file__))

# hex length -> algorithms to try (those sharing the same length together)
_LENGTHS = {
    32: ["md5"],
    40: ["sha1"],
    56: ["sha224", "sha3_224"],
    64: ["sha256", "sha3_256"],
    96: ["sha384", "sha3_384"],
    128: ["sha512", "sha3_512"],
}
_NAMES = {"md5": "MD5", "sha1": "SHA-1", "sha224": "SHA-224", "sha256": "SHA-256",
          "sha384": "SHA-384", "sha512": "SHA-512", "sha3_224": "SHA3-224",
          "sha3_256": "SHA3-256", "sha3_384": "SHA3-384", "sha3_512": "SHA3-512",
          "bcrypt": "bcrypt"}

try:
    import bcrypt as _bcrypt
except Exception:
    _bcrypt = None


def _clean(digest: str) -> str:
    return "".join(digest.split())


def is_bcrypt(digest: str) -> bool:
    o = _clean(digest)
    return o.startswith(("$2a$", "$2b$", "$2y$")) and len(o) == 60


def identify(digest: str) -> dict:
    """Return the digest's likely types (not certain; one length may fit several algorithms)."""
    o = _clean(digest)
    if is_bcrypt(o):
        return {"valid": True, "algorithms": ["bcrypt"], "names": ["bcrypt"],
                "length": len(o), "note": "bcrypt: tuzlu ve yavaş; yalnız checkpw ile denenebilir."}
    is_hex = len(o) % 2 == 0 and all(c in "0123456789abcdefABCDEF" for c in o)
    if is_hex and len(o) in _LENGTHS:
        algos = _LENGTHS[len(o)]
        return {"valid": True, "algorithms": algos, "names": [_NAMES[a] for a in algos],
                "length": len(o),
                "note": None if len(algos) == 1 else "Aynı uzunluğu paylaşan birden çok algoritma denenir."}
    return {"valid": False, "algorithms": [], "names": [], "length": len(o),
            "note": "Tanınan bir özet biçimi değil (uzunluk/alfabe uymuyor)."}


def passwords(path: str = None) -> list[str]:
    return breaker.passwords()  # data/turkish_passwords.txt


def crack(digest: str, wordlist: list[str] = None) -> dict:
    """Hash each password in the list and compare. If matched, return the password."""
    o = _clean(digest)
    info = identify(o)
    wordlist = wordlist if wordlist is not None else passwords()
    t = time.perf_counter()
    if not info["valid"]:
        return {**info, "found": False, "tries": 0, "seconds": 0.0}
    if info["algorithms"] == ["bcrypt"]:
        if _bcrypt is None:
            return {**info, "found": False, "tries": 0, "seconds": 0.0,
                    "error": "bcrypt kütüphanesi kurulu değil; kırma atlandı."}
        code = o.encode()
        for i, p in enumerate(wordlist, 1):
            try:
                if _bcrypt.checkpw(p.encode(), code):
                    return {**info, "found": True, "password": p, "algorithm": "bcrypt",
                            "tries": i, "seconds": time.perf_counter() - t}
            except ValueError:
                break
        return {**info, "found": False, "tries": len(wordlist), "seconds": time.perf_counter() - t}
    target = o.lower()
    tries = 0
    for p in wordlist:
        for algo in info["algorithms"]:
            tries += 1
            if hashlib.new(algo, p.encode()).hexdigest() == target:
                return {**info, "found": True, "password": p, "algorithm": _NAMES[algo],
                        "tries": tries, "seconds": time.perf_counter() - t}
    return {**info, "found": False, "tries": tries, "seconds": time.perf_counter() - t}


if __name__ == "__main__":
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Identifies a hash type and tries a Turkish dictionary crack.")
    ap.add_argument("digest", help="hash (hex or bcrypt)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    s = crack(a.digest)
    if a.json:
        print(json.dumps(s, ensure_ascii=False, indent=2)); raise SystemExit
    print("Type:", ", ".join(s["names"]) or "unrecognized")
    if s.get("note"):
        print("Note:", s["note"])
    if s["found"]:
        print(f"FOUND: password = {s['password']}  ({s['algorithm']}, in {s['tries']} tries, {s['seconds']:.3f} s)")
    elif s["valid"]:
        print(f"Not found ({s['tries']} tries). {s.get('error', 'Password not in dictionary.')}")
