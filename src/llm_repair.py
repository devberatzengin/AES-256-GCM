"""Hybrid cryptanalysis: the breaker searches, an LLM repairs, the breaker verifies.

On short ciphertexts the statistical breaker (breaker.py) often stops at a PARTIALLY
correct plaintext ("GUVENKIGIALAMINDA" instead of "GUVENLIGIALANINDA"): it can search
millions of keys but cannot read. A large language model can read but cannot search
keys. The loop below combines them:

  1. the breaker produces a candidate plaintext;
  2. the LLM rewrites it as the Turkish text it most likely is (repair);
  3. the repair is turned back into a KEY (key derivation from ciphertext + repaired text);
  4. the key is checked: a real repair is explained by ONE consistent key, a guessed
     ("hallucinated") repair is not. Only consistent letters are locked and the breaker
     searches the rest again;
  5. repeat until nothing changes.

Step 4 is the point: Kopal & Megyesi (2026, DescryptTool) report that an LLM may "repair"
words by guessing and push the plaintext in the wrong direction while the key is still
wrong, so they keep LLM corrections as post-processing for humans. Here every repair must
be explainable by a key before it is accepted.

Supported: Caesar, Vigenere (any period up to 12) and simple substitution. Other cipher
types are returned unchanged.

The LLM is reached through the `llm` argument (a function prompt -> text). By default
ask_llm() is used, chosen by the LLM_PROVIDER environment variable:
  claude-code (default) : Claude through the Claude Code command line (`claude -p`), on the
                          user's Claude subscription; built-in tools switched off, so the
                          model can only read and answer (it cannot run code)
  claude                : Anthropic API (paid; `ant auth login` or ANTHROPIC_API_KEY)
Tests pass a fake function, so nothing here needs the network.
"""
import json
import os
import shutil
import subprocess
import tempfile
from collections import Counter

import breaker
import classic
import language_model

MODEL = "claude-opus-5-5"
EFFORT = "medium"
# Share of the repaired letters that ONE key must explain. Measured on the calibration text
# (40 samples per cell, 40-150 letters): an invented but fluent Turkish text reaches at most
# 0.55 (95th percentile), a repair with 30% wrong letters at least 0.60 (5th percentile).
MIN_CONSISTENCY = 0.60
MIN_LOCK_SUPPORT = 2     # a substitution mapping is locked only if seen this many times
MAX_ROUNDS = 3

_client = None
USAGE = {"calls": 0, "input_tokens": 0, "output_tokens": 0}  # summed over all LLM calls
PRICE_PER_MTOK = (4.00, 20.00)  # claude-opus-5-5 input / output, USD per million tokens


CLAUDE_CODE_TIMEOUT = 180  # seconds per question; no answer in time counts as "not solved"


def provider() -> str:
    """Which LLM ask_llm() uses (LLM_PROVIDER: claude-code or claude)."""
    p = os.environ.get("LLM_PROVIDER", "claude-code").lower()
    return p if p in ("claude-code", "claude") else "claude-code"


def model_name() -> str:
    return MODEL


def cost_usd() -> float:
    """Anthropic API cost so far. Claude Code (subscription): 0."""
    if provider() != "claude":
        return 0.0
    return (USAGE["input_tokens"] * PRICE_PER_MTOK[0] + USAGE["output_tokens"] * PRICE_PER_MTOK[1]) / 1e6


def ask_llm(prompt: str) -> str:
    return claude(prompt) if provider() == "claude" else claude_code(prompt)


class LLMTimeout(Exception):
    """The LLM did not answer within the time limit."""


def claude_code(prompt: str, timeout: int = CLAUDE_CODE_TIMEOUT, effort: str = EFFORT) -> str:
    """Ask Claude through the Claude Code command line, on the user's subscription.
    Built-in tools are off (--tools ""), no MCP servers, a plain system prompt, run from an
    empty folder: the model only reads the prompt and answers. Raises LLMTimeout when no
    answer arrives within `timeout` seconds, RuntimeError when the CLI reports an error
    (for example an expired login)."""
    exe = shutil.which("claude")
    if exe is None:
        raise RuntimeError("Claude Code (claude) bulunamadı")
    cmd = [exe, "-p", "--tools", "", "--no-session-persistence", "--strict-mcp-config",
           "--output-format", "json", "--model", MODEL, "--effort", effort,
           "--system-prompt", "You are a helpful assistant."]
    with tempfile.TemporaryDirectory() as empty:
        try:
            p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                               timeout=timeout, cwd=empty)
        except subprocess.TimeoutExpired:
            USAGE["calls"] += 1
            USAGE["timeouts"] = USAGE.get("timeouts", 0) + 1
            raise LLMTimeout(f"no answer within {timeout} s")
    try:
        j = json.loads(p.stdout)
    except ValueError:
        raise RuntimeError(f"Claude Code: {(p.stdout + p.stderr).strip()[:300]}")
    if j.get("is_error"):
        raise RuntimeError(f"Claude Code: {j.get('result')}")
    USAGE["calls"] += 1
    u = j.get("usage") or {}
    USAGE["input_tokens"] += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
    USAGE["output_tokens"] += u.get("output_tokens", 0)
    return (j.get("result") or "").strip()


def claude(prompt: str, effort: str = EFFORT, max_tokens: int = 16000) -> str:
    """Send one prompt to Claude and return the text of the answer."""
    global _client
    import anthropic
    if _client is None:
        _client = anthropic.Anthropic()  # credentials from `ant auth login` or ANTHROPIC_API_KEY
    response = _client.beta.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        output_config={"effort": effort},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",  # if the model declines, the API retries on a fallback model
        messages=[{"role": "user", "content": prompt}],
    )
    USAGE["calls"] += 1
    USAGE["input_tokens"] += response.usage.input_tokens
    USAGE["output_tokens"] += response.usage.output_tokens
    if response.stop_reason == "refusal":
        return ""
    return "".join(b.text for b in response.content if b.type == "text").strip()


REPAIR_PROMPT = """Aşağıdaki metin, Türkçe bir mesajın şifresi kısmen çözülmüş hâlidir.
Türkçe karakterler ASCII'ye çevrilmiş (ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U), boşluklar ve noktalama silinmiş, tüm harfler büyük.
Bazı harfler yanlış olabilir. Metnin aslında hangi Türkçe metin olduğunu bul ve düzelt.

Kurallar:
- Harf sayısını değiştirme: çıktın tam olarak {n} harf olmalı.
- Sadece emin olduğun yerleri değiştir; anlamı belirsiz yerleri olduğu gibi bırak.
- Yalnızca düzeltilmiş metni yaz: aynı biçimde (büyük harf, boşluksuz, ASCII), açıklama ekleme.

Metin:
{text}"""

DECRYPT_PROMPT = """Aşağıdaki metin, Türkçe bir mesajın klasik bir şifreyle şifrelenmiş hâlidir.
Şifre türü ve anahtar bilinmiyor (Sezar, afin, Vigenère, yerine koyma, sütunlu yer değiştirme veya Playfair olabilir).
Türkçe karakterler ASCII'ye çevrilmiş (ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U), boşluklar ve noktalama silinmiş, tüm harfler büyük.

Şifreyi çöz. Yanıtının son satırına yalnızca çözülmüş metni yaz: büyük harf, boşluksuz, ASCII.

Şifreli metin:
{text}"""


def llm_repair_text(text: str, llm=None) -> str:
    """Ask the LLM for the Turkish text that a partial decryption most likely is.
    Returns "" if the answer does not have exactly the same number of letters."""
    llm = llm or ask_llm
    try:
        answer = llm(REPAIR_PROMPT.format(n=len(text), text=text))
    except LLMTimeout:
        return ""
    lines = [classic.clean(line) for line in answer.splitlines() if classic.clean(line)]
    repaired = lines[-1] if lines else ""
    return repaired if len(repaired) == len(text) else ""


def llm_decrypt(ciphertext: str, llm=None) -> str:
    """Baseline: the LLM alone tries to decrypt (no breaker, no key). Used in experiment3."""
    llm = llm or ask_llm
    try:
        answer = llm(DECRYPT_PROMPT.format(text=classic.clean(ciphertext)))
    except LLMTimeout:
        return ""  # no answer within the time limit counts as not solved
    lines = [classic.clean(line) for line in answer.splitlines() if classic.clean(line)]
    return lines[-1] if lines else ""


# ---------------------------------------------------------------- key derivation

def _vigenere_from_repair(cipher: str, repaired: str, max_len: int = 12):
    """Each position gives one key letter: k = c - p (mod 26). For every period L the
    majority letter of each column is taken; consistency = share of positions that agree
    with that key. The shortest period with the best consistency wins."""
    shifts = [(ord(c) - ord(p)) % 26 for c, p in zip(cipher, repaired)]
    best = None
    for L in range(1, min(max_len, max(1, len(cipher) // 4)) + 1):
        key, agree = [], 0
        for i in range(L):
            col = Counter(shifts[i::L])
            k, cnt = col.most_common(1)[0]
            key.append(k)
            agree += cnt
        consistency = agree / len(shifts)
        if best is None or consistency > best[0] + 1e-9:
            best = (consistency, "".join(classic.ALPHABET[k] for k in key))
    consistency, key = best
    key = classic._shortest_period(key)
    return key, consistency


def _substitution_from_repair(cipher: str, repaired: str):
    """Votes cipher letter -> plain letter. A mapping is locked when it is the clear
    majority for that cipher letter, seen at least MIN_LOCK_SUPPORT times, and no other
    cipher letter claims the same plain letter more strongly (the key must be one-to-one).
    Consistency = share of positions explained by the locked mappings plus the rest."""
    votes = {}
    for c, p in zip(cipher, repaired):
        votes.setdefault(c, Counter())[p] += 1
    chosen = {}
    for c, cnt in votes.items():
        p, k = cnt.most_common(1)[0]
        if k >= MIN_LOCK_SUPPORT and k / sum(cnt.values()) >= 0.75:
            chosen[c] = (p, k)
    by_plain = {}
    for c, (p, k) in chosen.items():
        if p not in by_plain or k > chosen[by_plain[p]][1]:
            by_plain[p] = c
    fixed = {c: p for p, c in by_plain.items()}
    agree = sum(1 for c, p in zip(cipher, repaired) if fixed.get(c) == p or (c not in fixed and
                votes[c].most_common(1)[0][0] == p))
    return fixed, agree / len(cipher)


# ---------------------------------------------------------------- the loop

def repair_loop(ciphertext: str, ctype: str, plaintext: str, llm=None, rounds: int = MAX_ROUNDS) -> dict:
    """Run breaker -> LLM -> key -> breaker until nothing changes.

    ctype/plaintext: the breaker's choice and candidate (e.g. from breaker.auto_break).
    Returns the final plaintext/key and a log of every round (what the LLM proposed,
    how consistent it was with a single key, and whether it was accepted)."""
    cipher = classic.clean(ciphertext)
    current, key = classic.clean(plaintext), None
    log = []
    if ctype not in ("caesar", "vigenere", "substitution") or not cipher:
        return {"plaintext": current, "key": None, "changed": False, "log": log,
                "note": f"{ctype}: the repair loop supports Caesar, Vigenere and substitution"}
    dm = language_model.model()
    for r in range(rounds):
        repaired = llm_repair_text(current, llm)
        entry = {"round": r + 1, "llm": repaired}
        if not repaired:
            entry.update(accepted=False, reason="LLM answer unusable (wrong length or empty)")
            log.append(entry)
            break
        if repaired == current:
            entry.update(accepted=False, reason="LLM found nothing to change")
            log.append(entry)
            break
        if ctype in ("caesar", "vigenere"):
            new_key, consistency = _vigenere_from_repair(cipher, repaired, 1 if ctype == "caesar" else 12)
            new_plain = classic.vigenere_decrypt(cipher, new_key)
        else:
            fixed, consistency = _substitution_from_repair(cipher, repaired)
            new_key, new_plain = breaker.substitution_break(cipher, fixed=fixed)
            entry["locked"] = len(fixed)
        entry.update(consistency=round(consistency, 3), key=new_key, result=new_plain,
                     lm_before=round(dm.score_text(current), 3), lm_after=round(dm.score_text(new_plain), 3))
        if consistency < MIN_CONSISTENCY:
            entry.update(accepted=False, reason="repair is not explained by one key (likely guessed)")
            log.append(entry)
            break
        if new_plain == current:
            entry.update(accepted=False, reason="key unchanged")
            log.append(entry)
            break
        entry["accepted"] = True
        log.append(entry)
        current, key = new_plain, new_key
    return {"plaintext": current, "key": key, "changed": any(e.get("accepted") for e in log), "log": log}


SUPPORTED = ("caesar", "vigenere", "substitution")
# Types the classifier often confuses with simple substitution on short texts. Every
# monoalphabetic cipher (Caesar, affine) is a special case of substitution, so when the
# breaker picks one of these, the substitution candidate is also shown to the LLM.
SUBSTITUTION_FALLBACK = ("affine", "playfair")


def repair_break(ciphertext: str, ctype: str, plaintext: str, llm=None) -> dict:
    """Repair loop on the breaker's answer; when the breaker chose a type the loop does
    not support but that is often mistaken for substitution, also on the substitution
    candidate. Among the runs whose repair was ACCEPTED (explained by one key), the one
    whose plaintext the language model scores highest wins; if none was accepted the
    breaker's answer is kept unchanged."""
    runs = []
    if ctype in SUPPORTED:
        runs.append((ctype, repair_loop(ciphertext, ctype, plaintext, llm)))
    if ctype in SUBSTITUTION_FALLBACK:
        _, sub_plain = breaker.substitution_break(classic.clean(ciphertext))
        runs.append(("substitution", repair_loop(ciphertext, "substitution", sub_plain, llm)))
    accepted = [(t, r) for t, r in runs if r["changed"]]
    logs = [{"type": t, **e} for t, r in runs for e in r["log"]]
    if not accepted:
        return {"plaintext": classic.clean(plaintext), "key": None, "changed": False, "type": ctype,
                "log": logs, "tried": [t for t, _ in runs]}
    dm = language_model.model()
    t, best = max(accepted, key=lambda tr: dm.score_text(tr[1]["plaintext"]))
    return {"plaintext": best["plaintext"], "key": best["key"], "changed": True, "type": t,
            "log": logs, "tried": [t for t, _ in runs]}


def hybrid_break(ciphertext: str, llm=None) -> dict:
    """Full pipeline: breaker.auto_break, then repair_break on its result."""
    first = breaker.auto_break(ciphertext, aes_attack=False)
    ctype = first.get("type")
    plain = first.get("plaintext") or ""
    if first.get("layer") != "classic" or not plain:
        return {"breaker": first, "repair": None, "plaintext": plain}
    rep = repair_break(ciphertext, ctype, plain, llm)
    return {"breaker": first, "repair": rep, "plaintext": rep["plaintext"], "type": rep["type"]}


if __name__ == "__main__":
    # Connection check: one short question to the chosen provider.
    print("Provider:", provider(), "· model:", model_name())
    print("Test answer:", ask_llm("Sadece 'tamam' yaz."))
