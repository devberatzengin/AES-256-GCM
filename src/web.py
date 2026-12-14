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
        if op == "caesar_break":
            k, solved = classic.caesar_break(text, lang)
            return jsonify({"result": solved, "key": k})
        if op == "vigenere_break":
            if len(classic.clean(text)) < 100:
                return error("Vigenère kırmak için en az ~100 harflik şifreli metin gerekir.")
            k, solved = classic.vigenere_break(text, lang)
            return jsonify({"result": solved, "key": k})
    except ValueError:
        return error("Sezar anahtarı bir tam sayı olmalı.")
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
    app.run(host="127.0.0.1", port=5000, debug=False)
