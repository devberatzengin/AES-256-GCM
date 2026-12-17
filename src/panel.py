"""Explainable analysis panel backend (web "Analiz paneli" tab, /api/analyze).

Everything the v2 pipeline decides is returned with its evidence:
  - type probabilities from every trained classifier (RF / XGBoost / LightGBM / 1D-CNN);
  - the solver's ranking of the types it tried (penalised language score);
  - the first plaintext, key and per-letter confidence (low-confidence letters are the ones the
    marked prompt points out to the LLM);
  - each repair round: input, LLM candidates, per-candidate key fit T against the calibrated
    threshold, the chosen candidate, the character diff, and why it was accepted or rejected;
  - the final readable (word-segmented) text.
"""
from __future__ import annotations

import difflib
import os
import time

import numpy as np

import alphabet as alph
import ciphers
import lexicon
import scoring
import solver
from classifiers import models as M
from llm import providers
from repair import confidence, loop

NAMES = {"plain": "Düz metin", "caesar": "Sezar", "affine": "Affine", "vigenere": "Vigenère",
         "beaufort": "Beaufort", "autokey": "Autokey", "substitution": "Yerine koyma",
         "transposition": "Sütunlu yer değiştirme", "playfair": "Playfair"}
MODEL_NAMES = {"rf": "Rastgele orman", "xgb": "XGBoost", "lgbm": "LightGBM", "cnn": "1D-CNN"}
REASONS = {  # repair-loop reasons in Turkish for the panel
    "LLM found nothing to change": "LLM değiştirecek bir şey bulmadı",
    "LLM answer unusable (wrong length or empty)": "LLM yanıtı kullanılamadı (boş ya da uzunluk tutmuyor)",
    "key unchanged": "Türetilen anahtar aynı: metin değişmedi",
}
_classifiers: dict = {}


def classifiers(a_name: str) -> dict:
    if a_name not in _classifiers:
        found = {}
        for kind in ("rf", "xgb", "lgbm", "cnn"):
            if os.path.exists(M.path(kind, a_name)):
                try:
                    found[kind] = M.load(kind, a_name, train_if_missing=False)
                except Exception:  # optional dependency (torch / xgboost) missing
                    pass
        if not found:
            found["rf"] = M.load("rf", a_name)  # trains a small production model once
        _classifiers[a_name] = found
    return _classifiers[a_name]


def best_kind(a_name: str) -> str:
    import json
    p = os.path.join(M.MODEL_DIR, "best.json")
    found = classifiers(a_name)
    if os.path.exists(p):
        k = json.load(open(p)).get(a_name)
        if k in found:
            return k
    return next(iter(found))


def diff(before: str, after: str) -> list[dict]:
    """Character runs: {"t": "same"|"chg", "a": before-run, "b": after-run} (equal lengths)."""
    out, cur = [], None
    for x, y in zip(before, after):
        kind = "same" if x == y else "chg"
        if cur and cur["t"] == kind:
            cur["a"] += x
            cur["b"] += y
        else:
            cur = {"t": kind, "a": x, "b": y}
            out.append(cur)
    return out


def demo_llm(truth: str | None, a):
    """Offline demo model: answers with the true plaintext when known (sample texts), otherwise
    with the breaker's own text. Lets the panel show the verification path without an API."""
    def fn(prompt):
        return truth or ""
    return fn


def analyze(text: str, alphabet: str = "TR26", model: str = "", mode: str = "marked", k: int = 3,
            rounds: int = 2, ctype: str = "", truth: str | None = None, crib: str = "") -> dict:
    a = alph.get(alphabet)
    c = a.to_numbers(text)
    if len(c) < 10:
        raise ValueError("En az 10 harflik şifreli metin gerekli.")
    t0 = time.time()
    sc = scoring.preset(scoring.STRONG, a.name)
    clfs = classifiers(a.name)
    probs_all = {}
    for kind, clf in clfs.items():
        p = clf.proba(c)
        probs_all[kind] = [{"type": str(t), "name": NAMES.get(t, t), "p": round(float(v), 4)} for t, v in p.items()]
    kind = best_kind(a.name)
    probs = {d["type"]: d["p"] for d in probs_all[kind]}
    crib_x = a.to_numbers(crib, cleaned=False) if crib else None
    if ctype:
        sol = solver.break_as(c, ctype, sc, crib=crib_x)
        ranking = [(ctype, round(sol.score, 4))]
    else:
        res = solver.solve(c, sc, probs, crib=crib_x)
        sol, ctype, ranking = res["solution"], res["type"], res["ranking"]
    t_break = time.time() - t0
    first = a.to_text(sol.plain)
    conf, alts = confidence.position_confidence(c, ctype, sol, sc)
    sus = confidence.suspicious(conf)
    out = {
        "alphabet": a.name, "length": int(len(c)), "classifier": kind, "classifier_name": MODEL_NAMES.get(kind, kind),
        "probs": probs_all, "model_names": MODEL_NAMES, "type": ctype, "type_name": NAMES.get(ctype, ctype),
        "ranking": [{"type": t, "name": NAMES.get(t, t), "score": s} for t, s in ranking],
        "first": {"text": first, "key": ciphers.key_to_str(ctype, sol.key, a), "score": round(sc.full(sol.plain), 4),
                  "confidence": [round(float(v), 3) for v in conf], "suspicious": [bool(v) for v in sus],
                  "readable": lexicon.lexicon(a.name).readable(first), "seconds": round(t_break, 1)},
        "threshold": loop.threshold(), "rounds": [], "final": None,
    }
    if truth:
        tx = a.to_numbers(truth)
        if len(tx) == len(c):
            out["first"]["accuracy"] = round(solver.accuracy(sol.plain, ciphers.canonical_plain(tx, ctype, sol.key, a.m)
                                                              if ctype == "playfair" else tx), 4)
    if model:
        llm = None
        if model == "demo":
            llm = demo_llm(a.to_text(a.to_numbers(truth)) if truth else first, a)
            k = 1
        cfg = loop.RepairConfig(model=model, mode=mode, k=int(k), rounds=int(rounds), timeout=90, experiment="web")
        r = loop.repair(c, ctype, sol, sc, cfg, llm=llm)  # budget overrun comes back as status "error"
        prev = first
        for e in r["log"]:
            rd = {"round": e["round"], "status": e.get("status"), "accepted": bool(e.get("accepted")),
                  "reason": _reason(e, out["threshold"]), "marked": e.get("marked"),
                  "candidates": [{"text": s["candidate"], "T": s["T"], "ok": "rejected" not in s,
                                  "lang": s.get("lang_conf"), "select": s.get("select"), "key": s.get("key"),
                                  "diff": diff(prev, s["candidate"]) if len(s["candidate"]) == len(prev) else None}
                                 for s in e.get("scored", [])],
                  "T": e.get("T"), "key": e.get("key")}
            if e.get("result"):
                rd["result"] = e["result"]
                rd["diff"] = diff(prev, e["result"])
            out["rounds"].append(rd)
            if e.get("accepted"):
                prev = e["result"]
        final = a.to_text(r["plain"])
        out["final"] = {"text": final, "key": ciphers.key_to_str(ctype, r["key"], a),
                        "readable": lexicon.lexicon(a.name).readable(final), "changed": final != first}
        if truth and "accuracy" in out["first"]:
            out["final"]["accuracy"] = round(solver.accuracy(r["plain"], a.to_numbers(truth)), 4)
    out["seconds"] = round(time.time() - t0, 1)
    return out


def _reason(e, thr) -> str:
    if e.get("accepted"):
        return (f"Kabul: aday tek bir anahtarla açıklanıyor (T = {e['T']:.2f} ≥ eşik {thr:.2f}); "
                f"metin bu anahtarla şifreli metinden yeniden çözüldü.")
    r = e.get("reason", "")
    if r.startswith("no candidate explained"):
        return f"Ret: hiçbir aday tek bir anahtarla açıklanamadı (T < {thr:.2f}) — LLM büyük olasılıkla uydurdu."
    if r.startswith("language score did not improve"):
        return ("Ret: aday bir anahtarla açıklanıyor ama metnin Türkçe dil puanını artırmıyor — "
                "küçük, yanlış bir düzeltme olabilir (E4'te bulunan bozulma türü).")
    if r in REASONS:
        return "Durdu: " + REASONS[r]
    if r.startswith("LLM "):
        return {"LLM timeout": "Ret: LLM süre sınırında yanıt vermedi",
                "LLM error": "Ret: LLM isteği başarısız", "LLM truncated": "Ret: LLM yanıtı kesildi"}.get(r, "Ret: " + r)
    return "Durdu: " + REASONS.get(r, r)


def sample(ctype: str, alphabet: str = "TR26", length: int = 120, seed: int | None = None) -> dict:
    """A test-split window encrypted with a random key (for the panel's sample button)."""
    import random
    from corpus import corpus as cp
    a = alph.get(alphabet)
    rnd = random.Random(seed)
    w = cp.WindowSampler("test", a.name, seed=rnd.randrange(10 ** 6)).sample(length, 1)[0]
    x = a.to_numbers(w["text"], cleaned=True)
    key = ciphers.random_key(ctype, a.m, rnd)
    return {"cipher": a.to_text(ciphers.encrypt(x, ctype, key, a.m)), "truth": a.to_text(x),
            "key": ciphers.key_to_str(ctype, key, a), "type": ctype, "doc": w.get("doc_id")}


def available_models() -> list[dict]:
    out = [{"id": "", "name": "LLM yok (yalnız çözücü)"},
           {"id": "demo", "name": "Demo (çevrimdışı, doğru metni öneren sahte model)"}]
    import shutil
    import urllib.request
    try:
        urllib.request.urlopen(providers.OLLAMA_URL + "/api/tags", timeout=0.5)
        out += [{"id": "ollama:qwen2.5:3b", "name": "Yerel: Qwen2.5 3B (Ollama)"},
                {"id": "ollama:gemma2:2b", "name": "Yerel: Gemma2 2B (Ollama)"}]
    except Exception:
        pass
    if providers.gemini_key():
        out += [{"id": "gemini:gemini-3.8-flash", "name": "Gemini Flash (API)"},
                {"id": "gemini:gemini-pro-latest", "name": "Gemini Pro (API)"}]
    if shutil.which("claude"):
        out.append({"id": "claude-code:claude-haiku-5-5", "name": "Claude Haiku (Claude Code)"})
    return out
