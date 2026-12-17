"""Prompts of the repair loop: plain, confidence-marked and top-k; plus the LLM-alone baseline.
Every prompt exists for both alphabets (TR26 folded ASCII, TR29 real Turkish letters)."""
from __future__ import annotations

import re

import numpy as np

import alphabet as alph

ALPHABET_NOTE = {
    "TR26": "Türkçe karakterler ASCII'ye çevrilmiş (ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U), boşluklar ve noktalama silinmiş, tüm harfler büyük.",
    "TR29": "Türkçe harfler korunmuş (Ç, Ğ, I, İ, Ö, Ş, Ü dahil 29 harf), boşluklar ve noktalama silinmiş, tüm harfler büyük.",
}
FORMAT_NOTE = {
    "TR26": "aynı biçimde (büyük harf, boşluksuz, ASCII)",
    "TR29": "aynı biçimde (büyük harf, boşluksuz, Türkçe harflerle)",
}

PLAIN = """Aşağıdaki metin, Türkçe bir mesajın şifresi kısmen çözülmüş hâlidir.
{alpha}
Bazı harfler yanlış olabilir. Metnin aslında hangi Türkçe metin olduğunu bul ve düzelt.

Kurallar:
- Harf sayısını değiştirme: çıktın tam olarak {n} harf olmalı.
- Sadece emin olduğun yerleri değiştir; anlamı belirsiz yerleri olduğu gibi bırak.
- Yalnızca düzeltilmiş metni yaz: {fmt}, açıklama ekleme.

Metin:
{text}"""

MARKED = """Aşağıdaki metin, Türkçe bir mesajın şifresi kısmen çözülmüş hâlidir.
{alpha}
Çözücü bazı harflerden emin değil: bu harfler KÜÇÜK harfle yazıldı. Büyük harfler büyük olasılıkla doğrudur.
{alts}
Metnin aslında hangi Türkçe metin olduğunu bul ve düzelt. Önce küçük harfli (şüpheli) yerlere odaklan.

Kurallar:
- Harf sayısını değiştirme: çıktın tam olarak {n} harf olmalı.
- Büyük harfleri ancak çok eminsen değiştir.
- Yalnızca düzeltilmiş metni yaz: {fmt_upper}, açıklama ekleme.

Metin:
{text}"""

TOPK_TAIL = """
Tek bir düzeltme yerine birbirinden farklı {k} olası düzeltme yaz. Her biri ayrı satırda, satır başında
"1)", "2)" ... olsun; her satır tam olarak {n} harf, {fmt}. Başka bir şey yazma."""

DECRYPT = """Aşağıdaki metin, Türkçe bir mesajın klasik bir şifreyle şifrelenmiş hâlidir.
Şifre türü ve anahtar bilinmiyor (Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme veya Playfair olabilir).
{alpha}

Şifreyi çöz. Yanıtının son satırına yalnızca çözülmüş metni yaz: {fmt}.

Şifreli metin:
{text}"""


def _lower(s: str, a: alph.Alphabet) -> str:
    if a.name == "TR29":
        return s.replace("I", "ı").replace("İ", "i").lower()
    return s.lower()


def marked_text(plain: np.ndarray, sus: np.ndarray, a: alph.Alphabet) -> str:
    s = a.to_text(plain)
    return "".join(_lower(ch, a) if sus[i] else ch for i, ch in enumerate(s))


def alternatives_note(plain, sus, alts, a: alph.Alphabet, limit: int = 12) -> str:
    seen, items = set(), []
    for i in np.flatnonzero(sus):
        al = [a.letters[v] for v in alts.get(int(i), []) if v != plain[i]]
        if not al:
            continue
        cur = a.letters[int(plain[i])]
        key = (cur, tuple(al))
        if key in seen:
            continue
        seen.add(key)
        items.append(f"{_lower(cur, a)} → belki {'/'.join(al)}")
        if len(items) >= limit:
            break
    return ("Şüpheli harfler için çözücünün ikinci tahminleri: " + "; ".join(items) + ".") if items else ""


def build(plain, a: alph.Alphabet, mode: str = "plain", k: int = 1, sus=None, alts=None) -> str:
    n = len(plain)
    if mode == "marked" and sus is not None and sus.any():
        p = MARKED.format(alpha=ALPHABET_NOTE[a.name], n=n, fmt_upper=FORMAT_NOTE[a.name],
                          alts=alternatives_note(plain, sus, alts or {}, a), text=marked_text(plain, sus, a))
    else:
        p = PLAIN.format(alpha=ALPHABET_NOTE[a.name], n=n, fmt=FORMAT_NOTE[a.name], text=a.to_text(plain))
    if k > 1:
        p += TOPK_TAIL.format(k=k, n=n, fmt=FORMAT_NOTE[a.name])
    return p


def decrypt_prompt(cipher_text: str, a: alph.Alphabet) -> str:
    return DECRYPT.format(alpha=ALPHABET_NOTE[a.name], fmt=FORMAT_NOTE[a.name], text=cipher_text)


def align_to(cand: str, current: str) -> str:
    """Project a candidate of slightly different length onto the current text's positions:
    equal-size blocks of the alignment take the candidate's letters, unequal blocks keep the
    current letters. LLMs often drop or add a letter; without this the whole answer is lost."""
    import difflib
    out = list(current)
    sm = difflib.SequenceMatcher(None, current, cand, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag in ("equal", "replace") and i2 - i1 == j2 - j1:
            out[i1:i2] = cand[j1:j2]
    return "".join(out)


def parse_candidates(answer: str, n: int, a: alph.Alphabet, k: int = 1, current: str | None = None) -> list[str]:
    """Letter strings of n letters from the answer (numbered lines for top-k), deduplicated.
    Lines whose length is off by at most max(2, 5%) are aligned to `current` (align_to);
    other lines are dropped (reported as unusable by the loop)."""
    out = []
    tol = max(2, n // 20)
    for line in answer.splitlines():
        line = re.sub(r"^\s*\d+\s*[).:-]\s*", "", line)
        s = a.clean(line)
        if current is not None and s and len(s) != n and abs(len(s) - n) <= tol:
            s = align_to(s, current)
        if len(s) == n and s not in out:
            out.append(s)
    if k == 1:
        return out[-1:] if out else []
    return out[:k]


def parse_decryption(answer: str, a: alph.Alphabet) -> str:
    lines = [a.clean(line) for line in answer.splitlines() if a.clean(line)]
    return lines[-1] if lines else ""
