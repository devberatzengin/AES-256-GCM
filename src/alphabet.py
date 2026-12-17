"""Alphabets for Turkish classical cryptanalysis.

TR26 : the classic 26-letter Latin alphabet; Turkish letters folded (ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U).
       This is what the original system (classic.py) used.
TR29 : the real 29-letter Turkish alphabet ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ; Turkish letters are
       kept and upper-casing is Turkish-aware (i→İ, ı→I). Q, W, X do not exist in Turkish and are
       rewritten (Q→K, W→V, X→KS).

Every alphabet turns text into a 0..m-1 integer array (to_numbers) and back (to_text); all v2
ciphers, language models and breakers work on these arrays, so one code path serves both.
"""
from __future__ import annotations

import numpy as np

_CIRCUMFLEX = str.maketrans("âîûÂÎÛ", "aiuAİU")


class Alphabet:
    def __init__(self, name: str, letters: str, fold: dict[str, str], vowels: str,
                 front: str, back: str, rounded: str):
        self.name = name
        self.letters = letters
        self.m = len(letters)
        self.index = {c: i for i, c in enumerate(letters)}
        self._fold = str.maketrans(fold) if fold else None
        self.vowels = set(vowels)
        self.front = set(front)      # front (ince) vowels
        self.back = set(back)        # back (kalın) vowels
        self.rounded = set(rounded)  # rounded (yuvarlak) vowels
        # fast encoding: letter -> one byte (its index)
        self._enc = str.maketrans({c: chr(i) for i, c in enumerate(letters)})
        self._arr = np.array(list(letters))

    # -- text <-> numbers -------------------------------------------------
    def upper(self, text: str) -> str:
        """Turkish-aware upper-casing (i→İ, ı→I) followed by the alphabet's folding."""
        t = text.translate(_CIRCUMFLEX).replace("i", "İ").replace("ı", "I").upper()
        if self._fold:
            t = t.translate(self._fold)
        return t

    def clean(self, text: str) -> str:
        """Keep only letters of this alphabet (upper case, no spaces or punctuation)."""
        idx = self.index
        return "".join(c for c in self.upper(text) if c in idx)

    def to_numbers(self, text: str, cleaned: bool = False) -> np.ndarray:
        s = text if cleaned else self.clean(text)
        if not s:
            return np.zeros(0, dtype=np.int64)
        return np.frombuffer(s.translate(self._enc).encode("latin-1"), dtype=np.uint8).astype(np.int64)

    def to_text(self, x) -> str:
        x = np.asarray(x, dtype=np.int64)
        return "".join(self._arr[x]) if len(x) else ""

    def words(self, text: str) -> list[str]:
        """Words of a natural text (keeps word boundaries), cleaned to this alphabet."""
        out = []
        for w in self.upper(text).split():
            w = "".join(c for c in w if c in self.index)
            if w:
                out.append(w)
        return out

    def __repr__(self):
        return f"Alphabet({self.name}, m={self.m})"


TR26 = Alphabet(
    "TR26", "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    fold={"Ç": "C", "Ğ": "G", "İ": "I", "Ö": "O", "Ş": "S", "Ü": "U"},
    vowels="AEIOU", front="E", back="A", rounded="OU",  # I, O, U are ambiguous after folding
)

TR29 = Alphabet(
    "TR29", "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZ",
    fold={"Q": "K", "W": "V", "X": "KS"},
    vowels="AEIİOÖUÜ", front="EİÖÜ", back="AIOU", rounded="OÖUÜ",
)

ALPHABETS = {"TR26": TR26, "TR29": TR29}


def get(name_or_alpha) -> Alphabet:
    if isinstance(name_or_alpha, Alphabet):
        return name_or_alpha
    return ALPHABETS[str(name_or_alpha).upper()]
