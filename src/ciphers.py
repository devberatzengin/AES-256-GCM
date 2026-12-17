"""Alphabet-aware classical ciphers on integer arrays (v2 engine).

Every function takes / returns numpy int arrays with values 0..m-1 (alphabet.Alphabet.to_numbers),
so the same code serves the 26-letter (folded) and the 29-letter Turkish alphabet.

Types (CIPHER_TYPES):
  caesar        key k                    c = p + k
  affine        key (a, b), gcd(a, m)=1  c = a*p + b
  vigenere      key array K              c_i = p_i + K[i mod L]
  beaufort      key array K              c_i = K[i mod L] - p_i       (self-inverse)
  autokey       primer array P           c_i = p_i + k_i, k = P || p  (running key = plaintext)
  substitution  permutation S            c = S[p]
  transposition column order             columnar transposition, no padding
  playfair      25-letter square         TR26 only (5x5 square, J merged into I)
"""
from __future__ import annotations

import math
import random

import numpy as np

import alphabet as alph
import classic

CIPHER_TYPES = ["plain", "caesar", "affine", "vigenere", "beaufort", "autokey",
                "substitution", "transposition", "playfair"]
POLY = ("vigenere", "beaufort", "autokey")
MONO = ("caesar", "affine", "substitution")


def affine_multipliers(m: int) -> list[int]:
    return [a for a in range(1, m) if math.gcd(a, m) == 1]


# ----------------------------------------------------------------- encrypt / decrypt

def caesar(x, k, m, decrypt=False):
    return (x - k) % m if decrypt else (x + k) % m


def affine(x, key, m, decrypt=False):
    a, b = key
    if decrypt:
        return (pow(int(a), -1, m) * (x - b)) % m
    return (a * x + b) % m


def vigenere(x, key, m, decrypt=False):
    key = np.asarray(key, dtype=np.int64)
    k = np.resize(key, len(x))
    return (x - k) % m if decrypt else (x + k) % m


def beaufort(x, key, m, decrypt=False):
    key = np.asarray(key, dtype=np.int64)
    return (np.resize(key, len(x)) - x) % m  # self-inverse


def autokey(x, primer, m, decrypt=False):
    primer = np.asarray(primer, dtype=np.int64)
    L = len(primer)
    x = np.asarray(x, dtype=np.int64)
    if not decrypt:
        k = np.concatenate([primer, x])[:len(x)]
        return (x + k) % m
    p = np.empty_like(x)
    for i in range(len(x)):
        k = primer[i] if i < L else p[i - L]
        p[i] = (x[i] - k) % m
    return p


def substitution(x, key, m, decrypt=False):
    key = np.asarray(key, dtype=np.int64)
    if decrypt:
        inv = np.empty(m, dtype=np.int64)
        inv[key] = np.arange(m)
        return inv[x]
    return key[x]


def column_order(key) -> list[int]:
    """Key = list of ranks (or a word); returns the order in which columns are read."""
    return sorted(range(len(key)), key=lambda i: (key[i], i))


def transposition(x, key, m=None, decrypt=False):
    x = np.asarray(x)
    L, n = len(key), len(x)
    order = column_order(key)
    if not decrypt:
        return np.concatenate([x[s::L] for s in order]) if n else x
    lengths = [n // L + (1 if s < n % L else 0) for s in range(L)]
    out = np.empty_like(x)
    i = 0
    for s in order:
        out[s::L] = x[i:i + lengths[s]]
        i += lengths[s]
    return out


def playfair(x, key, m, decrypt=False):
    if m != 26:
        raise ValueError("Playfair is defined only for the 26-letter alphabet")
    s = alph.TR26.to_text(x)
    out = classic.playfair_decrypt(s, key) if decrypt else classic.playfair_encrypt(s, key)
    return alph.TR26.to_numbers(out, cleaned=True)


FUNCS = {"caesar": caesar, "affine": affine, "vigenere": vigenere, "beaufort": beaufort,
         "autokey": autokey, "substitution": substitution, "transposition": transposition,
         "playfair": playfair}


def encrypt(x, ctype: str, key, m: int):
    if ctype == "plain":
        return np.asarray(x).copy()
    return FUNCS[ctype](np.asarray(x, dtype=np.int64), key, m)


def decrypt(x, ctype: str, key, m: int):
    if ctype == "plain":
        return np.asarray(x).copy()
    return FUNCS[ctype](np.asarray(x, dtype=np.int64), key, m, decrypt=True)


def supported(ctype: str, m: int) -> bool:
    return not (ctype == "playfair" and m != 26)


# ----------------------------------------------------------------- keys

def random_key(ctype: str, m: int, rnd: random.Random, key_len: tuple[int, int] = (3, 8)):
    if ctype == "caesar":
        return rnd.randrange(1, m)
    if ctype == "affine":
        a = rnd.choice([a for a in affine_multipliers(m) if a != 1])
        return (a, rnd.randrange(m))
    if ctype in POLY:
        return np.array([rnd.randrange(m) for _ in range(rnd.randint(*key_len))], dtype=np.int64)
    if ctype == "substitution":
        p = list(range(m))
        rnd.shuffle(p)
        return np.array(p, dtype=np.int64)
    if ctype == "transposition":
        L = rnd.randint(3, 7)
        order = list(range(L))
        rnd.shuffle(order)
        return order
    if ctype == "playfair":
        letters = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")
        rnd.shuffle(letters)
        return "".join(letters)
    return None


def key_to_str(ctype: str, key, a: alph.Alphabet) -> str:
    if key is None:
        return ""
    if ctype in ("caesar",):
        return f"{int(key)} ({a.letters[int(key) % a.m]})"
    if ctype == "affine":
        return f"a={int(key[0])}, b={int(key[1])}"
    if ctype in POLY or ctype == "substitution":
        return a.to_text(np.asarray(key))
    if ctype == "transposition":
        return "-".join(str(int(v)) for v in key)
    return str(key)


def key_space_bits(ctype: str, m: int, key_len: int = 6, cols: int = 6) -> float:
    """log2 of the key space, H(K) for a uniformly chosen key (unicity distance numerator)."""
    if ctype == "caesar":
        return math.log2(m - 1)
    if ctype == "affine":
        return math.log2(len(affine_multipliers(m)) * m)
    if ctype in POLY:
        return key_len * math.log2(m)
    if ctype == "substitution":
        return math.lgamma(m + 1) / math.log(2)
    if ctype == "transposition":
        return math.lgamma(cols + 1) / math.log(2)
    if ctype == "playfair":
        return math.lgamma(26) / math.log(2) - math.log2(25 * 8)  # equivalent squares (rotations/reflections ~)
    return 0.0


def canonical_plain(x, ctype: str, key, m: int):
    """The plaintext a perfect breaker can recover (Playfair inserts X fillers and merges J)."""
    if ctype == "playfair":
        return decrypt(encrypt(x, ctype, key, m), ctype, key, m)
    return np.asarray(x)


def add_noise(x, rate: float, m: int, rnd: random.Random, kinds=("sub", "del")):
    """Character noise on a ciphertext: each position is, with probability `rate`, either
    replaced by a random letter or deleted (kinds chosen uniformly)."""
    out = []
    for v in np.asarray(x):
        if rnd.random() < rate:
            kind = rnd.choice(kinds)
            if kind == "sub":
                out.append(rnd.randrange(m))
            # "del": drop the letter
        else:
            out.append(int(v))
    return np.array(out, dtype=np.int64)
