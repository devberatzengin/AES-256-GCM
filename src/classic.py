"""Classic ciphers (for comparison): Caesar, Vigenere and breaking methods.

- Caesar breaking: frequency analysis (chi-square), with English or Turkish letter frequencies.
- Vigenere breaking: first the key length (Friedman / index of coincidence),
  then each column is broken as a separate Caesar by frequency analysis.
Works only on A-Z letters; Turkish characters are first folded to ASCII.
"""
import string
from collections import Counter

ALPHABET = string.ascii_uppercase
_TR = str.maketrans("çğıöşüÇĞİÖŞÜ", "cgiosuCGIOSU")

# Letter frequencies (%), A..Z
ENGLISH_FREQ = [8.17, 1.49, 2.78, 4.25, 12.70, 2.23, 2.02, 6.09, 6.97, 0.15, 0.77, 4.03, 2.41,
                6.75, 7.51, 1.93, 0.10, 5.99, 6.33, 9.06, 2.76, 0.98, 2.36, 0.15, 1.97, 0.07]
# Turkish frequencies, Turkish letters folded into their ASCII counterpart (c+ç, g+ğ, i+ı, o+ö, s+ş, u+ü).
# Q, W, X do not exist in Turkish; a tiny value avoids division by zero in chi-square.
TURKISH_FREQ = [11.92, 2.84, 2.11, 4.71, 8.91, 0.46, 2.38, 1.21, 13.71, 0.03, 4.68, 5.92, 3.75,
                7.49, 3.26, 0.89, 0.01, 6.72, 4.81, 3.01, 5.08, 0.95, 0.01, 0.01, 3.37, 1.50]
FREQS = {"en": ENGLISH_FREQ, "tr": TURKISH_FREQ}


def clean(text: str) -> str:
    return "".join(c for c in text.translate(_TR).upper() if c in ALPHABET)


def caesar_encrypt(text: str, key: int) -> str:
    return "".join(ALPHABET[(ALPHABET.index(c) + key) % 26] for c in clean(text))


def caesar_decrypt(text: str, key: int) -> str:
    return caesar_encrypt(text, -key)


def vigenere_encrypt(text: str, key: str) -> str:
    m, k = clean(text), clean(key)
    return "".join(ALPHABET[(ALPHABET.index(c) + ALPHABET.index(k[i % len(k)])) % 26] for i, c in enumerate(m))


def vigenere_decrypt(text: str, key: str) -> str:
    m, k = clean(text), clean(key)
    return "".join(ALPHABET[(ALPHABET.index(c) - ALPHABET.index(k[i % len(k)])) % 26] for i, c in enumerate(m))


def beaufort_encrypt(text: str, key: str) -> str:
    """Beaufort: c = k - p (mod 26). Self-inverse: decrypting is encrypting again."""
    m, k = clean(text), clean(key)
    return "".join(ALPHABET[(ALPHABET.index(k[i % len(k)]) - ALPHABET.index(c)) % 26] for i, c in enumerate(m))


beaufort_decrypt = beaufort_encrypt


def autokey_encrypt(text: str, primer: str) -> str:
    """Autokey Vigenère: the key stream is the primer followed by the plaintext itself."""
    m = clean(text)
    stream = (clean(primer) + m)[:len(m)]
    return "".join(ALPHABET[(ALPHABET.index(c) + ALPHABET.index(k)) % 26] for c, k in zip(m, stream))


def autokey_decrypt(text: str, primer: str) -> str:
    m, out = clean(text), []
    stream = list(clean(primer))
    for i, c in enumerate(m):
        p = ALPHABET[(ALPHABET.index(c) - ALPHABET.index(stream[i])) % 26]
        out.append(p)
        stream.append(p)
    return "".join(out)


def _chi_square(text: str, freq: list[float]) -> float:
    """Chi-square distance between the text's letter distribution and the language's expected one."""
    counts = Counter(text)
    n = len(text)
    total = sum(freq)
    return sum((counts.get(ALPHABET[i], 0) - n * freq[i] / total) ** 2 / (n * freq[i] / total)
               for i in range(26))


def _caesar_best(ciphertext: str, freq: list[float]) -> tuple[int, float]:
    scores = [(_chi_square(caesar_decrypt(ciphertext, k), freq), k) for k in range(26)]
    score, k = min(scores)
    return k, score


def caesar_break(ciphertext: str, lang: str = "auto") -> tuple[int, str]:
    """Find the most likely Caesar key by frequency analysis (chi-square).

    lang: "en", "tr" or "auto" (tries both languages, picks the better fit).
    """
    ciphertext = clean(ciphertext)
    langs = list(FREQS) if lang == "auto" else [lang]
    k, _ = min((_caesar_best(ciphertext, FREQS[d]) for d in langs), key=lambda x: x[1])
    return k, caesar_decrypt(ciphertext, k)


def index_of_coincidence(text: str) -> float:
    """Probability that two randomly chosen letters are equal (IoC).
    Natural language ~0.065 (English), uniformly random text ~0.038."""
    n = len(text)
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in Counter(text).values()) / (n * (n - 1))


def _mean_ioc(ciphertext: str, L: int) -> float:
    return sum(index_of_coincidence(ciphertext[i::L]) for i in range(L)) / L


def key_length_candidates(ciphertext: str, max_len: int = 20) -> list[int]:
    """Friedman method: when the text is split into columns of the correct length,
    each column is a single Caesar, so the mean IoC of the columns approaches natural
    language. Returns the lengths whose IoC reaches 70% of the best one."""
    ciphertext = clean(ciphertext)
    # Each column should keep at least ~20 letters; shorter columns make frequency analysis unreliable.
    max_len = max(1, min(max_len, len(ciphertext) // 20))
    means = {L: _mean_ioc(ciphertext, L) for L in range(1, max_len + 1)}
    best = max(means.values())
    return [L for L, v in means.items() if v >= 0.7 * best]


def _shortest_period(key: str) -> str:
    """Reduce a repeating key like 'SECRETSECRET' to 'SECRET'."""
    for p in range(1, len(key) + 1):
        if len(key) % p == 0 and key[:p] * (len(key) // p) == key:
            return key[:p]
    return key


def vigenere_break(ciphertext: str, lang: str = "auto", max_len: int = 20) -> tuple[str, str]:
    """Break Vigenere without the key: returns (found key, decrypted text).

    1) Likely key lengths are picked with IoC.
    2) For each candidate length every column is broken by frequency analysis (as Caesar).
    3) The candidate whose plaintext best matches the language (lowest chi-square) wins.
       Multiples of the correct length give the same text; on close scores the shortest key wins.
    """
    ciphertext = clean(ciphertext)
    langs = list(FREQS) if lang == "auto" else [lang]
    candidates = []
    for L in key_length_candidates(ciphertext, max_len):
        for d in langs:
            key = _shortest_period("".join(ALPHABET[_caesar_best(ciphertext[i::L], FREQS[d])[0]]
                                           for i in range(L)))
            score = _chi_square(vigenere_decrypt(ciphertext, key), FREQS[d])
            candidates.append((score, len(key), key))
    # Long keys lower chi-square artificially on short columns (overfitting);
    # among candidates within 50% of the best score (a wrong key scores far worse) pick the shortest key.
    best = min(a[0] for a in candidates)
    _, _, key = min((a for a in candidates if a[0] <= 1.5 * best), key=lambda a: (a[1], a[0]))
    return key, vigenere_decrypt(ciphertext, key)


# --- Substitution (monoalphabetic) cipher ------------------------------------
# Key: a permutation of the alphabet. In the plaintext A -> key[0], B -> key[1] ...

def substitution_encrypt(text: str, key: str) -> str:
    table = str.maketrans(ALPHABET, key.upper())
    return clean(text).translate(table)


def substitution_decrypt(text: str, key: str) -> str:
    table = str.maketrans(key.upper(), ALPHABET)
    return clean(text).translate(table)


# --- Columnar transposition --------------------------------------------------
# The text is written in rows of the key length; columns are read in the
# alphabetical order of the key letters (ties left to right). No padding.

def _column_order(key) -> list[int]:
    """Key word or list of numbers -> order in which columns are read."""
    if isinstance(key, str):
        key = clean(key)
    return sorted(range(len(key)), key=lambda i: (key[i], i))


def transposition_encrypt(text: str, key) -> str:
    m = clean(text)
    L = len(key)
    return "".join(m[s::L] for s in _column_order(key))


def transposition_decrypt(text: str, key) -> str:
    m = clean(text)
    L, n = len(key), len(m)
    lengths = [n // L + (1 if s < n % L else 0) for s in range(L)]
    cols, i = {}, 0
    for s in _column_order(key):
        cols[s] = m[i:i + lengths[s]]
        i += lengths[s]
    return "".join(cols[j % L][j // L] for j in range(n))


# --- Affine cipher -----------------------------------------------------------
# E(x) = (a*x + b) mod 26, with a coprime to 26. Atbash = affine(25, 25),
# ROT13 = affine(1, 13) (i.e. Caesar 13). Decrypt: D(y) = a_inv * (y - b) mod 26.

AFFINE_A = [1, 3, 5, 7, 9, 11, 15, 17, 19, 21, 23, 25]  # coprime to 26


def _mod_inverse(a: int) -> int:
    return pow(a, -1, 26)


def affine_encrypt(text: str, a: int, b: int) -> str:
    return "".join(ALPHABET[(a * ALPHABET.index(c) + b) % 26] for c in clean(text))


def affine_decrypt(text: str, a: int, b: int) -> str:
    ai = _mod_inverse(a)
    return "".join(ALPHABET[(ai * (ALPHABET.index(c) - b)) % 26] for c in clean(text))


# --- Playfair cipher ---------------------------------------------------------
# 5x5 key square (J merged with I). Digraph (letter-pair) cipher.

def _playfair_square(key: str) -> list[str]:
    seen = []
    for c in clean(key).replace("J", "I"):
        if c not in seen:
            seen.append(c)
    for c in "ABCDEFGHIKLMNOPQRSTUVWXYZ":  # no J
        if c not in seen:
            seen.append(c)
    return seen  # 25 letters, row by row


def _playfair_digraphs(m: str) -> list[str]:
    m = clean(m).replace("J", "I")
    pairs, i = [], 0
    while i < len(m):
        a = m[i]
        b = m[i + 1] if i + 1 < len(m) else "X"
        if a == b:
            pairs.append(a + "X")
            i += 1
        else:
            pairs.append(a + b)
            i += 2
    return pairs


def playfair_encrypt(text: str, key: str) -> str:
    square = _playfair_square(key)
    pos = {c: (i // 5, i % 5) for i, c in enumerate(square)}
    out = []
    for pair in _playfair_digraphs(text):
        (r1, c1), (r2, c2) = pos[pair[0]], pos[pair[1]]
        if r1 == r2:
            out.append(square[r1 * 5 + (c1 + 1) % 5] + square[r2 * 5 + (c2 + 1) % 5])
        elif c1 == c2:
            out.append(square[((r1 + 1) % 5) * 5 + c1] + square[((r2 + 1) % 5) * 5 + c2])
        else:
            out.append(square[r1 * 5 + c2] + square[r2 * 5 + c1])
    return "".join(out)


def playfair_decrypt(text: str, key: str) -> str:
    square = _playfair_square(key)
    pos = {c: (i // 5, i % 5) for i, c in enumerate(square)}
    m = clean(text).replace("J", "I")
    out = []
    for i in range(0, len(m) - 1, 2):
        (r1, c1), (r2, c2) = pos[m[i]], pos[m[i + 1]]
        if r1 == r2:
            out.append(square[r1 * 5 + (c1 - 1) % 5] + square[r2 * 5 + (c2 - 1) % 5])
        elif c1 == c2:
            out.append(square[((r1 - 1) % 5) * 5 + c1] + square[((r2 - 1) % 5) * 5 + c2])
        else:
            out.append(square[r1 * 5 + c2] + square[r2 * 5 + c1])
    return "".join(out)


# --- Vigenere key length: Kasiski and Friedman ------------------------------
KP_TR = sum(v * v for v in TURKISH_FREQ) / 10000  # Turkish kappa_p (sum p_i^2)
KP_EN = sum(v * v for v in ENGLISH_FREQ) / 10000
KR = 1 / 26  # random text kappa_r


def kasiski_candidates(ciphertext: str, max_len: int = 20, n: int = 3) -> dict:
    """Kasiski examination: distances between repeated n-grams are multiples of the
    key length. For each length L returns the number of distances L divides (votes);
    the L with the most votes is the likely key length."""
    s = clean(ciphertext)
    positions = {}
    for i in range(len(s) - n + 1):
        positions.setdefault(s[i:i + n], []).append(i)
    votes = Counter()
    for poss in positions.values():
        if len(poss) < 2:
            continue
        for a, b in zip(poss, poss[1:]):
            distance = b - a
            for L in range(2, max_len + 1):
                if distance % L == 0:
                    votes[L] += 1
    return dict(votes)


def friedman_length(ciphertext: str, lang: str = "tr") -> float:
    """Friedman test: estimates the key length from the text's IoC.
    L ~ (kappa_p - kappa_r) / (kappa_o - kappa_r); kappa_o is the observed IoC."""
    s = clean(ciphertext)
    if len(s) < 2:
        return 0.0
    kp = KP_TR if lang == "tr" else KP_EN
    ko = index_of_coincidence(s)
    denom = ko - KR
    if denom <= 1e-9:
        return float(len(s))  # IoC dropped to random: long key
    return (kp - KR) / denom


def vigenere_length_analysis(ciphertext: str, max_len: int = 20, lang: str = "tr") -> dict:
    """Returns the three methods together: Kasiski votes, Friedman estimate, column IoCs."""
    s = clean(ciphertext)
    upper = max(1, min(max_len, len(s) // 20))
    kas = kasiski_candidates(s, max_len)
    cols = {L: round(_mean_ioc(s, L), 4) for L in range(1, upper + 1)}
    best_col = max(cols, key=cols.get) if cols else 1
    best_kas = max(kas, key=kas.get) if kas else None
    return {"kasiski": kas, "kasiski_best": best_kas,
            "friedman": round(friedman_length(s, lang), 2),
            "column_ioc": cols, "column_ioc_best": best_col}
