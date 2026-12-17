"""Binary data / encryption-mode / anomaly analysis.

What can honestly be said about a blob WITHOUT the key:
  * plain text (UTF-8, Turkish-like), compressed data (gzip / zlib / bz2 / xz / zip signatures and
    incompressible high entropy), text encodings (Base64 / Base32 / hex: decoded recursively), digests
    (MD5 / SHA lengths, bcrypt), classic-cipher letters (handed to the classical analysis);
  * modern ciphertext looks uniformly random. The MODE is visible only through side effects:
      - AES-ECB: identical 16-byte plaintext blocks give identical ciphertext blocks (repetition);
      - block mode without repetition (CBC, or ECB on non-repeating data): length is a multiple of 16;
      - stream-like modes (CTR / GCM): arbitrary length; GCM packets carry a 12-byte nonce + 16-byte tag;
  * nonce / IV reuse across several packets: in CTR / GCM the same key and nonce give the same
    keystream, so C1 xor C2 = P1 xor P2 - text-like statistics in the XOR expose it, and a known
    fragment of one message reveals the other (crib dragging).
Breaking AES itself with machine learning is not attempted: a secure block cipher's output is
computationally indistinguishable from random, so there is no statistical signal to learn.

analyze(data) -> {"class", "label", "probabilities", "evidence", "warnings", "features"}
analyze_many(packets) -> nonce / IV reuse report
"""
from __future__ import annotations

import base64
import bz2
import lzma
import math
import os
import pickle
import zlib
from collections import Counter

import numpy as np

import formats
import hashes
import layers
import secret_scanner

FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_FILE = os.path.join(FOLDER, "data", "models", "binary_rf.pkl")
BLOCK = 16
SIF1 = b"SIF1"

CLASSES = {
    "text": "Düz metin",
    "compressed": "Sıkıştırılmış veri",
    "encoding": "Metin kodlaması (Base64 / Base32 / hex)",
    "aes_ecb": "AES-ECB (blok tekrarı)",
    "block_random": "Blok şifre, tekrarsız (CBC / ECB-tekrarsız)",
    "stream_random": "Akış kipi / rastgele (CTR / GCM)",
}
MAGIC = [(b"\x1f\x8b", "gzip"), (b"BZh", "bzip2"), (b"\xfd7zXZ\x00", "xz"), (b"PK\x03\x04", "zip"),
         (b"\x78\x9c", "zlib"), (b"\x78\x01", "zlib"), (b"\x78\xda", "zlib"), (SIF1, "SIF1 (AES-256-GCM paketi)")]
FEATURE_NAMES = ["uzunluk(log2)", "entropi (bit/bayt)", "ki-kare tekdüzelik", "yazdırılabilir oran", "UTF-8 geçerli",
                 "sıkıştırma oranı", "16'lık blok tekrar oranı", "uzunluk mod 16 = 0", "Base64 alfabesi oranı",
                 "hex alfabesi oranı", "sıfır bayt oranı", "ortalama bayt", "ardışık fark entropisi"]


def to_bytes(data) -> bytes:
    if isinstance(data, (bytes, bytearray)):
        return bytes(data)
    return str(data).encode("utf-8")


def entropy(b: bytes) -> float:
    if not b:
        return 0.0
    c = np.bincount(np.frombuffer(b, dtype=np.uint8), minlength=256).astype(float)
    p = c[c > 0] / len(b)
    return float(-(p * np.log2(p)).sum())


def block_repetition(b: bytes, size: int = BLOCK) -> float:
    blocks = [b[i:i + size] for i in range(0, len(b) - len(b) % size, size)]
    if len(blocks) < 2:
        return 0.0
    return 1 - len(set(blocks)) / len(blocks)


def features(b: bytes) -> list[float]:
    n = len(b)
    if n == 0:
        return [0.0] * len(FEATURE_NAMES)
    arr = np.frombuffer(b, dtype=np.uint8)
    c = np.bincount(arr, minlength=256).astype(float)
    exp = n / 256
    chi = float(((c - exp) ** 2 / exp).sum() / max(1, n))
    printable = float(np.mean((arr >= 32) & (arr < 127) | (arr == 9) | (arr == 10) | (arr == 13) | (arr >= 0xC2)))
    try:
        b.decode("utf-8")
        utf8 = 1.0
    except UnicodeDecodeError:
        utf8 = 0.0
    comp = len(zlib.compress(b, 9)) / n
    b64set = set(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/=-_\n")
    hexset = set(b"0123456789abcdefABCDEF\n")
    diff = np.diff(arr.astype(np.int16)) % 256
    return [math.log2(n), entropy(b), chi, printable, utf8, comp, block_repetition(b),
            float(n % BLOCK == 0), sum(ch in b64set for ch in b) / n, sum(ch in hexset for ch in b) / n,
            float(np.mean(arr == 0)), float(arr.mean() / 255), entropy(diff.astype(np.uint8).tobytes())]


# ------------------------------------------------------------------ rule layer

def _magic(b: bytes):
    for sig, name in MAGIC:
        if b.startswith(sig):
            return name
    return None


def _try_decode_text(s: str):
    """Recursive decoding of text encodings (layers.decode_layered)."""
    try:
        r = layers.decode_layered(s)
    except Exception:
        return None
    return r if r.get("layers") and len(r["layers"]) > 1 else None


def parse_sif1(b: bytes) -> dict | None:
    if not b.startswith(SIF1) or len(b) < 4 + 16 + 12 + 16:
        return None
    return {"salt": b[4:20].hex(), "nonce": b[20:32].hex(), "ciphertext_len": len(b) - 32 - 16, "tag": b[-16:].hex()}


def rules(b: bytes, text: str | None):
    ev, warn, cls = [], [], None
    f = features(b)
    m = _magic(b)
    if m:
        ev.append(f"Dosya imzası: {m}")
        if m.startswith("SIF1"):
            info = parse_sif1(b)
            cls = "stream_random"
            ev.append(f"SIF1 başlığı: tuz {info['salt'][:8]}…, nonce {info['nonce']}, şifreli veri {info['ciphertext_len']} bayt + 16 bayt etiket" if info else "SIF1 başlığı bozuk")
            warn.append("Anahtar PBKDF2 ile paroladan türetilir: güvenlik parolanın gücüne bağlıdır (sözlük saldırısı: hashes/breaker).")
        else:
            cls = "compressed"
    if text is not None and cls is None:
        h = hashes.identify(text.strip()) if text.strip() else None
        if h and h.get("valid"):
            cls = "encoding"
            ev.append("Özet (hash) biçimi: " + ", ".join(h["names"][:3]) + " — tek yönlü, geri çevrilemez (yalnız sözlük saldırısı)")
        fmt = formats.identify(text)
        if fmt and fmt.get("decodable"):
            cls = "encoding"
            ev.append(f"Kodlama: {fmt.get('name')} — anahtarsız geri açılabilir")
            dec = _try_decode_text(text)
            if dec:
                ev.append("Katmanlar: " + " → ".join(l["type"] for l in dec["layers"]))
        secrets = secret_scanner.scan_text(text)
        if secrets:
            warn.append(f"Metinde {len(secrets)} olası sızmış sır/kimlik bilgisi bulundu (maskeli): "
                        + ", ".join(s.get("type", s.get("name", "?")) for s in secrets[:3]))
    rep = f[6]
    if rep > 0 and f[1] > 3.0 and cls is None:
        cls = "aes_ecb"
        ev.append(f"16 baytlık bloklardan %{100 * rep:.1f}'i tekrar ediyor: aynı düz metin bloğu aynı şifreli blok → ECB kipi")
        warn.append("ECB kipi düz metnin yapısını sızdırır (penguen örneği); CBC/GCM kullanılmalı.")
    if f[1] > 7.2 and f[5] > 0.98 and cls is None:
        ev.append(f"Entropi {f[1]:.2f} bit/bayt, sıkıştırılamıyor (oran {f[5]:.2f}): rastgele görünümlü")
    return cls, ev, warn, f


# ------------------------------------------------------------------ ML layer

_model = None


def model():
    global _model
    if _model is None:
        if os.path.exists(MODEL_FILE):
            with open(MODEL_FILE, "rb") as fh:
                _model = pickle.load(fh)
        else:
            _model = train()
    return _model


def analyze(data, others=None) -> dict:
    """Classify one blob (bytes or text). others: further packets to check for nonce reuse."""
    b = to_bytes(data)
    text = data if isinstance(data, str) else None
    if text is None:
        try:
            text = b.decode("utf-8")
        except UnicodeDecodeError:
            text = None
    # hex / base64 text holding binary: analyse the decoded bytes too
    decoded = None
    if text is not None:
        t = "".join(text.split())
        if len(t) >= 32 and all(ch in "0123456789abcdefABCDEF" for ch in t) and len(t) % 2 == 0:
            decoded = bytes.fromhex(t)
        elif len(t) >= 24:
            try:
                d = base64.b64decode(t + "=" * (-len(t) % 4), validate=True)
                if len(d) >= 16:
                    decoded = d
            except Exception:
                pass
    cls, ev, warn, f = rules(b, text)
    probs = None
    target = decoded if decoded is not None and (cls in (None, "encoding")) else b
    if decoded is not None:
        ev.append(f"Metin kodlaması çözüldü: {len(decoded)} bayt ikili veri incelendi")
        c2, ev2, w2, f = rules(decoded, None)
        ev += ev2
        warn += w2
        if c2:
            cls = c2
    m = model()
    p = m.predict_proba([features(target)])[0]
    probs = dict(sorted(zip(m.classes_, map(float, p)), key=lambda kv: -kv[1]))
    inner = None
    if cls == "encoding" and decoded is not None and not any(e.startswith("Özet (hash)") for e in ev):
        inner = next(iter(probs))  # what the decoded bytes look like (kept apart from the outer class)
        ev.append(f"Çözülen içerik: {CLASSES.get(inner, inner)}")
    if cls is None:
        cls = next(iter(probs))
    if cls in ("block_random", "stream_random") and text is not None and decoded is None and f[3] > 0.95:
        cls = "text"
    if cls == "text" and text is not None and text.strip() and sum(ch.isalpha() for ch in text) / max(1, len(text)) > 0.8 \
            and " " not in text.strip():
        ev.append("Yalnız harflerden oluşan boşluksuz metin: klasik şifre olabilir → klasik şifre analizi")
    if cls in ("block_random", "stream_random"):
        ev.append("Modern şifreli veri anahtarsız çözülemez; kip yalnızca uzunluk ve tekrar gibi yan izlerden tahmin edilir.")
    out = {"class": cls, "label": CLASSES.get(cls, cls), "inner": inner, "probabilities": probs, "evidence": ev, "warnings": warn,
           "features": dict(zip(FEATURE_NAMES, [round(v, 4) for v in features(target)]))}
    if others:
        out["nonce_reuse"] = analyze_many([data] + list(others))
    return out


# ------------------------------------------------------------------ nonce / IV reuse

def _xor(a: bytes, b: bytes) -> bytes:
    return bytes(x ^ y for x, y in zip(a, b))


def xor_textness(x: bytes) -> float:
    """Share of XOR bytes that two ASCII/UTF-8 texts would produce (high bit clear, and letter^letter
    or letter^space patterns): ~1 for reused keystreams over text, ~0.5 for independent ciphertexts."""
    if not x:
        return 0.0
    arr = np.frombuffer(x, dtype=np.uint8)
    return float(np.mean(arr < 0x80) * 0.5 + np.mean((arr < 0x20) | ((arr >= 0x40) & (arr < 0x60))) * 0.5)


def analyze_many(packets) -> dict:
    """packets: SIF1 packets (bytes / hex) or (nonce, ciphertext) pairs. Reports reused nonces and
    keystream reuse evidence (XOR statistics)."""
    parsed = []
    for i, p in enumerate(packets):
        if isinstance(p, tuple):
            parsed.append({"i": i, "nonce": p[0] if isinstance(p[0], str) else p[0].hex(), "salt": "",
                           "ct": p[1] if isinstance(p[1], bytes) else bytes.fromhex(p[1])})
            continue
        b = to_bytes(p)
        try:
            s = b.decode("ascii").strip()
            if all(ch in "0123456789abcdefABCDEF" for ch in s):
                b = bytes.fromhex(s)
        except (UnicodeDecodeError, ValueError):
            pass
        info = parse_sif1(b)
        if info:
            parsed.append({"i": i, "nonce": info["nonce"], "salt": info["salt"], "ct": b[32:-16]})
    groups = Counter((p["salt"], p["nonce"]) for p in parsed)
    findings = []
    for (salt, nonce), k in groups.items():
        if k < 2:
            continue
        idx = [p for p in parsed if (p["salt"], p["nonce"]) == (salt, nonce)]
        x = _xor(idx[0]["ct"], idx[1]["ct"])
        findings.append({"packets": [p["i"] for p in idx], "nonce": nonce, "same_salt": bool(salt),
                         "xor_textness": round(xor_textness(x), 3),
                         "severity": "kritik",
                         "explanation": ("Aynı anahtar (aynı tuz+parola) ve aynı nonce: GCM/CTR anahtar akışı tekrar ediyor. "
                                         "C1⊕C2 = P1⊕P2; bir mesajın parçası bilinirse diğeri açılır ve GCM kimlik "
                                         "doğrulaması da zayıflar.")})
    nonces = Counter(p["nonce"] for p in parsed)
    soft = [n for n, k in nonces.items() if k > 1 and not any(f["nonce"] == n for f in findings)]
    return {"packets": len(parsed), "reused": findings,
            "nonce_only_repeats": soft,
            "verdict": "Nonce tekrarı YOK" if not findings and not soft else "Nonce tekrarı VAR"}


def crib_drag(xor: bytes, crib: bytes, top: int = 5) -> list[dict]:
    """Slide a known fragment of one plaintext over P1 xor P2; printable results reveal the other."""
    out = []
    for pos in range(0, max(0, len(xor) - len(crib) + 1)):
        cand = _xor(xor[pos:pos + len(crib)], crib)
        score = sum(32 <= ch < 127 for ch in cand) / len(crib)
        if score == 1.0:
            out.append({"pos": pos, "other": cand.decode("latin-1")})
    return out[:top]


# ------------------------------------------------------------------ synthetic training data

def _structured(rnd, n):
    """Structured records (repeating 16-byte-aligned fields), typical of databases / logs / images."""
    rec = (b'{"id":%05d,"rol":"kullanici","durum":"aktif","pad":"' % rnd.randrange(99999)) + b"0" * 11 + b'"}'
    out = b""
    while len(out) < n:
        out += rec if rnd.random() < 0.8 else os.urandom(16)
    return out[:n]


def synth(kind: str, n: int, rnd, texts) -> bytes:
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key = os.urandom(32)

    def plain():
        if rnd.random() < 0.5:
            t = rnd.choice(texts).encode("utf-8")
            s = rnd.randrange(0, max(1, len(t) - n))
            return (t[s:s + n] + b" " * n)[:n]
        return _structured(rnd, n)

    if kind == "text":
        return plain()
    if kind == "compressed":
        p = plain() * 3
        return [zlib.compress, bz2.compress, lzma.compress][rnd.randrange(3)](p)[: max(n, 64)]
    if kind == "encoding":
        raw = os.urandom(n // 2) if rnd.random() < 0.5 else plain()[: n // 2]
        return [base64.b64encode, base64.b32encode, lambda d: d.hex().encode()][rnd.randrange(3)](raw)
    p = plain()
    p = p + b"\x10" * (BLOCK - len(p) % BLOCK)  # padding to whole blocks
    if kind == "aes_ecb":
        enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
        return enc.update(_structured(rnd, len(p))) + enc.finalize()  # ECB is visible only with repetition
    if kind == "block_random":
        if rnd.random() < 0.3:  # ECB on non-repeating text looks like CBC
            enc = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
            return enc.update(plain()[: len(p) - len(p) % BLOCK] or os.urandom(16)) + enc.finalize()
        enc = Cipher(algorithms.AES(key), modes.CBC(os.urandom(16))).encryptor()
        return enc.update(p) + enc.finalize()
    if kind == "stream_random":
        q = plain()[: n - rnd.randrange(1, 16)]
        if rnd.random() < 0.5:
            nonce = os.urandom(12)
            return nonce + AESGCM(key).encrypt(nonce, q, None)
        enc = Cipher(algorithms.AES(key), modes.CTR(os.urandom(16))).encryptor()
        return enc.update(q) + enc.finalize()
    raise ValueError(kind)


def dataset(n_per: int, seed: int, split: str = "train"):
    import random
    from corpus import corpus as cp
    rnd = random.Random(seed)
    texts = [d["text"] for d in cp.docs(split)]
    X, y, meta = [], [], []
    for kind in CLASSES:
        for _ in range(n_per):
            n = rnd.choice([64, 128, 256, 512, 1024, 2048])
            b = synth(kind, n, rnd, texts)
            X.append(features(b))
            y.append(kind)
            meta.append(n)
    return np.array(X), np.array(y), np.array(meta)


def train(n_per: int = 400, seed: int = 1):
    from sklearn.ensemble import RandomForestClassifier
    X, y, _ = dataset(n_per, seed)
    m = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=seed, n_jobs=-1).fit(X, y)
    os.makedirs(os.path.dirname(MODEL_FILE), exist_ok=True)
    with open(MODEL_FILE, "wb") as fh:
        pickle.dump(m, fh)
    return m
