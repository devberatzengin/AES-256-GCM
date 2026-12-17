"""Project web interface: encryption demos, classic ciphers, unit tests and benchmark.

Run:
    python web.py
Then in the browser: http://127.0.0.1:5000

The server is reachable only from this machine (127.0.0.1). All operations use the
project's own modules (encrypt.py, classic.py, test_all.py, benchmark.py).

API route paths and JSON keys are English (code); the page's visible text is Turkish.
"""
import contextlib
import importlib
import io
import os
import random
import time
import unittest

from flask import Flask, jsonify, render_template, request, send_file

PROJECT = os.path.dirname(os.path.abspath(__file__))
OUTPUT = os.path.normpath(os.path.join(PROJECT, "..", "output"))
os.makedirs(OUTPUT, exist_ok=True)
os.chdir(PROJECT)

import sys  # noqa: E402
sys.path.insert(0, os.path.normpath(os.path.join(PROJECT, "..", "tests")))
import benchmark  # noqa: E402
import breaker  # noqa: E402
import classic  # noqa: E402
import encrypt  # noqa: E402
import formats  # noqa: E402
import hashes  # noqa: E402
import language_model  # noqa: E402
import layers  # noqa: E402
import secret_scanner  # noqa: E402
import test_all  # noqa: E402

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB; the tool reads the whole file into memory


def error(message, code=400):
    return jsonify({"error": message}), code


def parse_packet(packet: bytes) -> dict:
    """Split the packet into its file-format parts (hex)."""
    s, n = encrypt.SALT_LEN, encrypt.NONCE_LEN
    return {
        "magic": packet[:4].hex(),
        "salt": packet[4:4 + s].hex(),
        "nonce": packet[4 + s:4 + s + n].hex(),
        "data": packet[4 + s + n:-16].hex(),
        "tag": packet[-16:].hex(),
    }


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/comparison.png")
def chart():
    return send_file(os.path.join(OUTPUT, "comparison.png"), max_age=0)


# --- Modern encryption: text -------------------------------------------------

@app.post("/api/text/encrypt")
def text_encrypt():
    v = request.get_json(force=True)
    if not v.get("password"):
        return error("Parola boş olamaz.")
    t = time.perf_counter()
    packet = encrypt.encrypt_data(v.get("text", "").encode("utf-8"), v["password"])
    return jsonify({"hex": packet.hex(), "parts": parse_packet(packet),
                    "ms": round((time.perf_counter() - t) * 1000, 1)})


@app.post("/api/text/decrypt")
def text_decrypt():
    v = request.get_json(force=True)
    try:
        packet = bytes.fromhex(v.get("hex", ""))
    except ValueError:
        return error("Geçersiz hex verisi.")
    try:
        data = encrypt.decrypt_data(packet, v.get("password", ""))
    except ValueError as e:
        return error(str(e))
    return jsonify({"text": data.decode("utf-8", errors="replace")})


# --- Modern encryption: file -------------------------------------------------

@app.post("/api/file/<op>")
def file_op(op):
    f, password = request.files.get("file"), request.form.get("password", "")
    if not f or not f.filename:
        return error("Dosya seçilmedi.")
    if not password:
        return error("Parola boş olamaz.")
    data = f.read()
    name = os.path.basename(f.filename)
    if op == "encrypt":
        out, out_name = encrypt.encrypt_data(data, password), name + ".enc"
    elif op == "decrypt":
        try:
            out = encrypt.decrypt_data(data, password)
        except ValueError as e:
            return error(str(e))
        out_name = name[:-4] if name.endswith(".enc") else name + ".dec"
    else:
        return error("Bilinmeyen işlem.", 404)
    return send_file(io.BytesIO(out), as_attachment=True, download_name=out_name,
                     mimetype="application/octet-stream")


# --- v2: explainable analysis panel and binary-data analysis -------------------

@app.post("/api/analyze")
def api_analyze():
    import panel
    d = request.get_json(force=True)
    try:
        return jsonify(panel.analyze(d.get("text", ""), d.get("alphabet", "TR26"), d.get("model", ""),
                                     d.get("mode", "marked"), int(d.get("k", 3)), int(d.get("rounds", 2)),
                                     d.get("type", ""), d.get("truth") or None, d.get("crib", "")))
    except ValueError as e:
        return error(str(e))


@app.get("/api/analyze/models")
def api_analyze_models():
    import panel
    return jsonify(panel.available_models())


@app.post("/api/analyze/sample")
def api_analyze_sample():
    import panel
    d = request.get_json(force=True)
    return jsonify(panel.sample(d.get("type", "vigenere"), d.get("alphabet", "TR26"), int(d.get("length", 120))))


@app.post("/api/binary")
def api_binary():
    from binary import analyzer
    d = request.get_json(force=True)
    others = [x for x in d.get("others", []) if x.strip()]
    data = d.get("data", "")
    if d.get("demo"):
        data, others = binary_demo(d["demo"])
    if not data.strip():
        return error("Veri boş.")
    r = analyzer.analyze(data, others or None)
    r["input"] = data if d.get("demo") else None
    r["feature_list"] = list(r["features"].items())  # jsonify sorts dict keys; keep the module's order
    r["prob_list"] = list((r.get("probabilities") or {}).items())
    r["others"] = others
    return jsonify(r)


def binary_demo(kind: str):
    """Demo inputs for the binary tab (generated on the fly; keys are random and discarded)."""
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key = os.urandom(32)
    rows = b"".join((b"kullanici:%06d|aktif|" % (i % 5)).ljust(32, b"_") for i in range(24))
    if kind == "ecb":
        e = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
        return (e.update(rows) + e.finalize()).hex(), []
    if kind == "cbc":
        e = Cipher(algorithms.AES(key), modes.CBC(os.urandom(16))).encryptor()
        return (e.update(rows) + e.finalize()).hex(), []
    if kind == "nonce":
        salt, nonce = os.urandom(16), os.urandom(12)
        k = encrypt.derive_key("ortak-parola", salt)
        pk = [encrypt.MAGIC + salt + nonce + AESGCM(k).encrypt(nonce, p, encrypt.MAGIC)
              for p in (b"Saldiri yarin sabah saat altida baslayacak.", b"Toplanti ertelendi, yeni tarih pazartesi.")]
        return pk[0].hex(), [pk[1].hex()]
    if kind == "zlib":
        import base64
        import zlib
        return base64.b64encode(zlib.compress("Türkçe metin ".encode() * 40)).decode(), []
    return "U2lmcmVsZW1lIHZlcml5aSBrb3J1ciwga29kbGFtYSB5YWxuxLF6Y2EgYmnDp2ltaW5pIGRlxJ9pxZ90aXJpci4=", []


# --- Auto breaker ------------------------------------------------------------

@app.post("/api/break")
def api_break():
    text = request.get_json(force=True).get("text", "")
    try:
        result = breaker.auto_break(text)
    except ValueError as e:
        return error(str(e))
    if "probs" in result and isinstance(result["probs"], dict):
        result["probs"] = [{"type": t, "name": breaker.TYPE_NAMES[t], "p": p} for t, p in result["probs"].items()]
    return jsonify(result)


@app.post("/api/repair")
def api_repair():
    """Hybrid loop: the LLM repairs the breaker's plaintext, the repair is checked through the key."""
    import llm_repair
    d = request.get_json(force=True)
    try:
        return jsonify(llm_repair.repair_break(d.get("text", ""), d.get("type", ""), d.get("plaintext", "")))
    except ImportError:
        return error("Gerekli bir paket kurulu değil: pip install -r requirements.txt")
    except llm_repair.LLMTimeout:
        return error("Yapay zekâ süre sınırı içinde cevap vermedi. Tekrar deneyin.")
    except Exception as e:  # missing credentials, network or API errors
        name = type(e).__name__
        low = str(e).lower()
        if "limit" in low or "usage" in low:
            return error("Claude kullanım limitiniz dolmuş. Limit yenilendikten sonra tekrar deneyin.")
        if "bulunamadı" in low:
            return error("Claude Code bu bilgisayarda bulunamadı. Kurup 'claude auth login' ile giriş yapın.")
        if name in ("AuthenticationError", "PermissionDeniedError") or any(w in low for w in ("credentials", "api_key", "api key", "authenticate", "login")):
            return error("Yapay zekâya erişilemedi. Kendi terminalinizde 'claude auth login' ile giriş yapıp sunucuyu o terminalden başlatın.")
        return error(f"Yapay zekâ isteği başarısız: {name}: {e}")


@app.post("/api/layers")
def api_layers():
    text = request.get_json(force=True).get("text", "")
    return jsonify(layers.decode_layered(text))


@app.post("/api/keylength")
def api_keylength():
    text = request.get_json(force=True).get("text", "")
    if len(classic.clean(text)) < 20:
        return error("En az 20 harflik Vigenère metni gerekir.")
    return jsonify(classic.vigenere_length_analysis(text))


@app.post("/api/hash")
def api_hash():
    d = request.get_json(force=True)
    h = d.get("digest", "")
    wordlist = d.get("wordlist")
    wordlist = [s.strip() for s in wordlist.splitlines() if s.strip()] if wordlist else None
    return jsonify(hashes.crack(h, wordlist))


@app.post("/api/nbest")
def api_nbest():
    d = request.get_json(force=True)
    text = d.get("text", "")
    try:
        result = breaker.nbest(text, n=int(d.get("n", 3)))
    except ValueError as e:
        return error(str(e))
    if "probs" in result and isinstance(result["probs"], dict):
        result["probs"] = [{"type": t, "name": breaker.TYPE_NAMES[t], "p": p} for t, p in result["probs"].items()]
    return jsonify(result)


@app.post("/api/secret")
def api_secret():
    text = request.get_json(force=True).get("text", "")
    findings = secret_scanner.scan_text(text)
    counts = {"yuksek": 0, "orta": 0, "dusuk": 0}
    for b in findings:
        counts[b["severity"]] = counts.get(b["severity"], 0) + 1
    return jsonify({"findings": findings, "counts": counts, "line_count": text.count(chr(10)) + 1})


def _format_sample(ftype: str, plain: str, rnd) -> dict:
    import base64
    import hashlib
    short = plain[:40].strip()
    if ftype == "base64":
        return {"text": base64.b64encode(short.encode()).decode(), "true_key": "Base64 kodu", "plain": short}
    if ftype == "base32":
        return {"text": base64.b32encode(short.encode()).decode(), "true_key": "Base32 kodu", "plain": short}
    if ftype == "mors":
        code = " ".join(formats._MORSE_TABLE.get(c, "") for c in classic.clean(short)).strip()
        return {"text": code, "true_key": "Mors kodu", "plain": classic.clean(short)}
    if ftype == "rot47":
        return {"text": formats._rot47(short), "true_key": "ROT47 kodu", "plain": short}
    if ftype == "jwt":
        head = base64.urlsafe_b64encode(b'{"alg":"HS256","typ":"JWT"}').decode().rstrip("=")
        payload = base64.urlsafe_b64encode('{"kullanici":"ali","rol":"admin"}'.encode()).decode().rstrip("=")
        return {"text": f"{head}.{payload}.imza", "true_key": "JWT", "plain": "JWT gövdesi okunacak"}
    if ftype == "hash":
        return {"text": hashlib.sha256(short.encode()).hexdigest(), "true_key": "SHA-256 özeti", "plain": "(tek yönlü, çözülemez)"}
    return {"text": base64.b64encode(short.encode()).decode(), "true_key": "Base64 kodu", "plain": short}


_FORMAT_TYPES = ("base64", "base32", "mors", "rot47", "jwt", "hash")


@app.post("/api/sample")
def api_sample():
    v = request.get_json(force=True)
    ctype, n = v.get("type", "random"), max(30, min(int(v.get("length", 200)), 800))
    rnd = random.Random()
    if ctype == "random":
        ctype = rnd.choice(breaker.TYPES[1:] + ["aes"] + list(_FORMAT_TYPES))
    test = language_model.test_text()  # text not part of the model or the classifier
    plain = breaker.window(test, min(n, len(test)), rnd)
    if ctype in _FORMAT_TYPES:
        return jsonify({"type": ctype, **_format_sample(ctype, plain, rnd)})
    if ctype == "aes":
        password = rnd.choice(breaker.passwords())
        return jsonify({"type": ctype, "text": encrypt.encrypt_data(plain.encode(), password).hex(),
                        "true_key": password, "plain": plain})
    key = breaker.random_key(ctype, rnd)
    show = "-".join(str(a + 1) for a in key) if isinstance(key, list) else key
    return jsonify({"type": ctype, "text": breaker.encrypt_type(plain, ctype, key), "true_key": show, "plain": plain})


# --- Classic ciphers ---------------------------------------------------------

@app.post("/api/classic")
def api_classic():
    v = request.get_json(force=True)
    op, text = v.get("op"), v.get("text", "")
    key, lang = str(v.get("key", "")).strip(), v.get("lang", "auto")
    if not classic.clean(text):
        return error("Metinde A-Z harfi yok.")
    try:
        if op in ("caesar_encrypt", "caesar_decrypt"):
            k = int(key)
            result = getattr(classic, op)(text, k)
            return jsonify({"result": result})
        if op in ("vigenere_encrypt", "vigenere_decrypt"):
            if not classic.clean(key):
                return error("Vigenère anahtarı en az bir harf içermeli.")
            return jsonify({"result": getattr(classic, op)(text, key)})
        if op == "substitution_encrypt":
            k = classic.clean(key)
            if len(k) != 26 or len(set(k)) != 26:
                return error("Yerine koyma anahtarı 26 harfin her birini bir kez içermeli.")
            return jsonify({"result": classic.substitution_encrypt(text, k)})
        if op == "affine_encrypt":
            parts = [x for x in key.replace(";", ",").replace(" ", ",").split(",") if x]
            a, b = int(parts[0]), int(parts[1])
            if a % 26 not in classic.AFFINE_A:
                return error("Affine için a sayısı 26 ile ortak böleni olmayan bir tek sayı olmalı (1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25).")
            return jsonify({"result": classic.affine_encrypt(text, a % 26, b % 26)})
        if op in ("playfair_encrypt", "transposition_encrypt"):
            if len(classic.clean(key)) < 2:
                return error("Anahtar kelime en az iki harf içermeli.")
            return jsonify({"result": getattr(classic, op)(text, classic.clean(key))})
        if op == "caesar_break":
            k, solved = classic.caesar_break(text, lang)
            return jsonify({"result": solved, "key": k})
        if op == "vigenere_break":
            if len(classic.clean(text)) < 100:
                return error("Vigenère kırmak için en az ~100 harflik şifreli metin gerekir.")
            k, solved = classic.vigenere_break(text, lang)
            return jsonify({"result": solved, "key": k})
    except (ValueError, IndexError):
        return error("Anahtar sayı olmalı: Sezar için bir sayı (ör. 7), affine için iki sayı (ör. 5,8).")
    return error("Bilinmeyen işlem.")


# --- Unit tests --------------------------------------------------------------

class _Result(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.records = []

    def startTest(self, test):
        super().startTest(test)
        self._t = time.perf_counter()

    def _add(self, test, status, message=""):
        self.records.append({"name": test._testMethodName,
                             "desc": (test.shortDescription() or ""),
                             "status": status, "message": message,
                             "ms": round((time.perf_counter() - self._t) * 1000, 1)})

    def addSuccess(self, test):
        super().addSuccess(test); self._add(test, "pass")

    def addFailure(self, test, err):
        super().addFailure(test, err); self._add(test, "fail", self._exc_info_to_string(err, test))

    def addError(self, test, err):
        super().addError(test, err); self._add(test, "error", self._exc_info_to_string(err, test))


@app.post("/api/tests")
def api_tests():
    # Test the latest code if it changed
    for m in (classic, encrypt, language_model, breaker, benchmark, test_all):
        importlib.reload(m)
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_all)
    result = _Result()
    t = time.perf_counter()
    suite.run(result)
    return jsonify({"tests": result.records, "total": result.testsRun,
                    "success": result.wasSuccessful(),
                    "ms": round((time.perf_counter() - t) * 1000, 1)})


# --- Benchmark ---------------------------------------------------------------

@app.post("/api/benchmark")
def api_benchmark():
    importlib.reload(classic); importlib.reload(encrypt); importlib.reload(benchmark)
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        benchmark.main()
    import csv
    with open(os.path.join(OUTPUT, "results.csv")) as f:
        rows = [{k: float(v) for k, v in s.items()} for s in csv.DictReader(f)]
    return jsonify({"rows": rows, "output": out.getvalue(),
                    "chart": f"/comparison.png?t={int(time.time())}"})


if __name__ == "__main__":
    print("Interface: http://127.0.0.1:5000")
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "5000")), debug=False)
