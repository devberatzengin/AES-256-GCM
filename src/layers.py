"""Multi-layer (recursive) decoding: peels off data that was encoded/encrypted on top
of each other, layer by layer. A common pattern in CTFs and real data: Base64 -> hex -> Caesar...

Each step, in order:
  1. Is the current text already Turkish plaintext? (confidence score) -> done.
  2. Is it a SIF1/AES packet? -> cannot open without a password, stop.
  3. Is it a backend format (Base64/Base32/hex/URL/Morse/ROT47/JWT)? -> decode, continue.
  4. Is it a one-way digest? -> stop.
  5. Is it a classic cipher breakable with confidence? -> break, continue.
A loop (e.g. ROT47(ROT47)=identity) is prevented with the 'seen' set.

Dict keys are English (code); type/status/note values are user-facing Turkish.
"""
import breaker
import formats
import language_model

ENCODINGS = ("base64", "base32", "hex", "url", "mors", "rot47", "jwt")


def _short(s: str, n: int = 80) -> str:
    s = s.replace("\n", " ")
    return s if len(s) <= n else s[:n] + "…"


def _is_turkish(text: str) -> bool:
    import classic
    m = classic.clean(text)
    if len(m) < 12:
        return False
    g = breaker.confidence_score(language_model.model().score_text(m))
    return g >= breaker.calibration()["threshold"]


def decode_layered(text: str, max_depth: int = 8) -> dict:
    import classic
    current = (text or "").strip()
    layers = []
    seen = {current}
    for _ in range(max_depth):
        if _is_turkish(current):
            layers.append({"type": "Düz metin (Türkçe)", "status": "bitti", "preview": _short(current)})
            break
        if breaker.is_sif1_packet(current):
            layers.append({"type": "AES-256-GCM (SIF1)", "status": "durdu",
                           "note": "Parola olmadan açılamaz", "preview": _short(current)})
            break
        b = formats.identify(current)
        if b and b.get("format") in ENCODINGS and b.get("decodable") and b.get("plaintext"):
            new = b["plaintext"]
            layers.append({"type": b.get("desc") or b["format"], "status": "çözüldü",
                           "preview": _short(new)})
            if new in seen:
                layers.append({"type": "döngü", "status": "durdu",
                               "note": "Aynı çıktı tekrar üretildi", "preview": _short(new)})
                break
            seen.add(new)
            current = new
            continue
        if b and b.get("format") == "hash":
            layers.append({"type": b.get("desc", "Özet"), "status": "durdu",
                           "note": "Tek yönlü özet", "preview": _short(current)})
            break
        if len(classic.clean(current)) >= 20:
            r = breaker.auto_break(current, aes_attack=False)
            if r.get("layer") == "classic" and r.get("accepted"):
                layers.append({"type": r["type_name"], "status": "kırıldı",
                               "key": r.get("key"), "preview": _short(r["plaintext"])})
                current = r["plaintext"]
                continue
        layers.append({"type": "bilinmiyor", "status": "durdu",
                       "note": "Tanınan bir katman yok", "preview": _short(current)})
        break
    solved = sum(1 for k in layers if k["status"] in ("çözüldü", "kırıldı"))
    return {"layers": layers, "result": current, "solved_layers": solved,
            "done": bool(layers) and layers[-1]["status"] == "bitti"}


if __name__ == "__main__":
    import argparse
    import json
    ap = argparse.ArgumentParser(description="Decodes text encoded/encrypted on top of each other, layer by layer.")
    ap.add_argument("text")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    s = decode_layered(a.text)
    if a.json:
        print(json.dumps(s, ensure_ascii=False, indent=2)); raise SystemExit
    for i, k in enumerate(s["layers"], 1):
        extra = f"  key={k['key']}" if k.get("key") else (f"  ({k['note']})" if k.get("note") else "")
        print(f"{i}. [{k['status']}] {k['type']}{extra}\n   -> {k['preview']}")
    print(f"\n{s['solved_layers']} layers decoded.")
