"""Automatic cipher-type recognition and breaking for Turkish texts.

Flow (auto_break, three layers):
  1. Modern encrypted packet: it is hex but starts with the SIF1 magic (AES-256-GCM).
     The key cannot be broken; only a dictionary attack for a weak password is tried.
  2. Backend data format (formats.py): Base64, hex, JWT, URL encoding, bcrypt/MD5/SHA
     digests. An encoding is decoded without a key; a digest is one-way, not reversible.
  3. Classic cipher: statistical features are extracted, a random forest tells the 7
     classes apart (plain, Caesar, Vigenere, substitution, transposition, affine,
     Playfair); a type-specific breaker searches for the most likely plaintext with
     the Turkish trigram language model.

Type codes are English; the TYPE_NAMES values are user-facing Turkish display strings.
"""
import itertools
import json
import math
import os
import pickle
import random
import time
from collections import Counter

import numpy as np

import classic
import encrypt
import formats
import language_model
import segment

FOLDER = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(FOLDER, "data", "classifier.pkl")
PASSWORD_LIST = os.path.join(FOLDER, "data", "turkish_passwords.txt")
CALIBRATION_FILE = os.path.join(FOLDER, "data", "calibration.json")

TYPES = ["plain", "caesar", "vigenere", "substitution", "transposition", "affine", "playfair"]
MONO = ("caesar", "affine", "substitution")  # monoalphabetic; similar statistics, all tried
TYPE_NAMES = {"plain": "Düz metin (şifresiz)", "caesar": "Sezar", "vigenere": "Vigenère",
              "substitution": "Yerine koyma", "transposition": "Sütunlu yer değiştirme",
              "affine": "Affine", "playfair": "Playfair",
              "aes": "AES-256-GCM (SIF1 paketi)"}
FEATURE_NAMES = ["IoC", "periyodik IoC artışı", "ki-kare (ham)", "ki-kare (sıralı)",
                 "en iyi Sezar ki-karesi", "trigram skoru", "harf entropisi", "ünlü oranı"]
VOWELS = set("AEIOU")


# --- Features ----------------------------------------------------------------

def _chi_square(counts: np.ndarray, expected: np.ndarray) -> float:
    return float(((counts - expected) ** 2 / expected).sum())


def features(text: str) -> list[float]:
    m = classic.clean(text)
    n = len(m)
    x = language_model.to_numbers(m)
    dm = language_model.model()
    p = dm.letter_prob
    counts = np.bincount(x, minlength=26).astype(float)
    ioc = classic.index_of_coincidence(m)
    max_len = max(2, min(10, n // 15))
    periodic = max(sum(classic.index_of_coincidence(m[i::L]) for i in range(L)) / L
                   for L in range(2, max_len + 1))
    chi_raw = _chi_square(counts, n * p) / n
    chi_sorted = _chi_square(np.sort(counts)[::-1], n * np.sort(p)[::-1]) / n
    chi_caesar = min(_chi_square(np.roll(counts, -k), n * p) for k in range(26)) / n
    freq = counts[counts > 0] / n
    entropy = float(-(freq * np.log2(freq)).sum())
    vowel = sum(c in VOWELS for c in m) / n
    return [ioc, periodic - ioc, chi_raw, chi_sorted, chi_caesar, dm.score(x), entropy, vowel]


# --- Sample generation (for training and experiments) ------------------------

def random_key(ctype: str, rnd: random.Random):
    if ctype == "caesar":
        return rnd.randrange(1, 26)
    if ctype == "vigenere":
        return "".join(rnd.choice(classic.ALPHABET) for _ in range(rnd.randint(3, 8)))
    if ctype == "substitution":
        letters = list(classic.ALPHABET)
        rnd.shuffle(letters)
        return "".join(letters)
    if ctype == "transposition":
        L = rnd.randint(3, 7)
        order = list(range(L))
        rnd.shuffle(order)
        return order
    if ctype == "affine":
        return (rnd.choice(classic.AFFINE_A), rnd.randrange(26))
    if ctype == "playfair":
        letters = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")
        rnd.shuffle(letters)
        return "".join(letters)
    return None


def encrypt_type(text: str, ctype: str, key) -> str:
    return {"plain": lambda: classic.clean(text),
            "caesar": lambda: classic.caesar_encrypt(text, key),
            "vigenere": lambda: classic.vigenere_encrypt(text, key),
            "substitution": lambda: classic.substitution_encrypt(text, key),
            "transposition": lambda: classic.transposition_encrypt(text, key),
            "affine": lambda: classic.affine_encrypt(text, key[0], key[1]),
            "playfair": lambda: classic.playfair_encrypt(text, key)}[ctype]()


def window(text: str, n: int, rnd: random.Random) -> str:
    b = rnd.randrange(0, len(text) - n + 1)
    return text[b:b + n]


# --- Classifier --------------------------------------------------------------

def train(n_samples: int = 500, seed: int = 7):
    """Train a random forest on samples generated from the training corpus (test paragraphs excluded)."""
    from sklearn.ensemble import RandomForestClassifier
    rnd = random.Random(seed)
    text = language_model.training_text()
    X, y = [], []
    for ctype in TYPES:
        for _ in range(n_samples):
            n = rnd.randint(40, 500)
            m = window(text, n, rnd)
            X.append(features(encrypt_type(m, ctype, random_key(ctype, rnd))))
            y.append(ctype)
    clf = RandomForestClassifier(n_estimators=300, min_samples_leaf=2, random_state=seed, n_jobs=-1)
    clf.fit(X, y)
    with open(MODEL_FILE, "wb") as f:
        pickle.dump(clf, f)
    return clf


_clf = None


def classifier():
    global _clf
    if _clf is None:
        if os.path.exists(MODEL_FILE):
            with open(MODEL_FILE, "rb") as f:
                _clf = pickle.load(f)
        else:
            _clf = train()
    return _clf


def predict_type(text: str) -> dict:
    clf = classifier()
    probs = clf.predict_proba([features(text)])[0]
    return dict(sorted(zip(clf.classes_, (float(v) for v in probs)), key=lambda kv: -kv[1]))


# --- Confidence calibration and rejection -----------------------------------
# The decrypted text's language score (log-probability per letter) cannot be read alone.
# Logistic regression turns it into a probability that separates real Turkish from
# non-language (shuffled-letter) text: confidence = P(text is real Turkish | language score).
# Below the confidence threshold the system says "could not solve" (gives no wrong answer).

def _calibration_samples(seed: int = 11, n_each: int = 800):
    """Positive: windows from the CALIBRATION text (not in the model, not the test text).
    Negative: five cases standing for a failed decrypt -- (1) shuffled-letter text,
    (2) decrypt with a WRONG Vigenere key, (3) decrypt with a WRONG substitution key,
    (4)-(5) the OPTIMIZED output of the Vigenere / substitution breaker run on a text they
    cannot solve (a Playfair ciphertext). (4)-(5) are what auto_break meets in practice:
    a breaker with many free key letters fits a meaningless but Turkish-looking text.
    This sets the threshold against 'close but wrong' decrypts, not just random garbage."""
    rnd = random.Random(seed)
    dm = language_model.model()
    positive = classic.clean(language_model.calibration_text())  # never the test text
    upper = min(500, len(positive) - 1)
    scores, labels = [], []
    for _ in range(n_each):
        n = rnd.randint(40, upper)
        m = window(positive, n, rnd)
        scores.append(dm.score_text(m)); labels.append(1)
        case = rnd.randrange(5)
        if case == 0:
            kl = list(m); rnd.shuffle(kl); neg = "".join(kl)
        elif case == 1:
            wrong = "".join(rnd.choice(classic.ALPHABET) for _ in range(rnd.randint(3, 8)))
            neg = classic.vigenere_decrypt(m, wrong)
        elif case == 2:
            letters = list(classic.ALPHABET); rnd.shuffle(letters)
            neg = classic.substitution_decrypt(m, "".join(letters))
        else:
            c = encrypt_type(m, "playfair", random_key("playfair", rnd))
            neg = (vigenere_break if case == 3 else substitution_break)(c)[1]
        scores.append(dm.score_text(neg)); labels.append(0)
    return np.array(scores).reshape(-1, 1), np.array(labels)


def calibrate(seed: int = 11, target_precision: float = 0.95) -> dict:
    """Train logistic regression, pick the lowest confidence threshold that reaches the
    target precision, and write it to data/calibration.json."""
    from sklearn.linear_model import LogisticRegression
    X, y = _calibration_samples(seed)
    lr = LogisticRegression().fit(X, y)
    w, b = float(lr.coef_[0][0]), float(lr.intercept_[0])
    conf = 1 / (1 + np.exp(-(w * X[:, 0] + b)))
    threshold = 0.5
    for cand in np.unique(np.round(conf, 3)):
        accept = conf >= cand
        if accept.sum() == 0:
            continue
        precision = (y[accept] == 1).mean()
        if precision >= target_precision:
            threshold = float(cand); break
    k = {"w": w, "b": b, "threshold": threshold, "target_precision": target_precision}
    with open(CALIBRATION_FILE, "w", encoding="utf-8") as f:
        json.dump(k, f, ensure_ascii=False, indent=2)
    return k


_cal = None


def calibration() -> dict:
    global _cal
    if _cal is None:
        if os.path.exists(CALIBRATION_FILE):
            with open(CALIBRATION_FILE, encoding="utf-8") as f:
                _cal = json.load(f)
        else:
            _cal = calibrate()
    return _cal


def confidence_score(lm_score: float) -> float:
    """Turn a language score into a [0,1] confidence: P(real Turkish | language score)."""
    k = calibration()
    return float(1 / (1 + math.exp(-(k["w"] * lm_score + k["b"]))))


# --- Breakers ----------------------------------------------------------------

def caesar_break(text: str):
    dm = language_model.model()
    x = language_model.to_numbers(text)
    k = max(range(26), key=lambda k: dm.score((x - k) % 26))
    return k, classic.caesar_decrypt(text, k)


def vigenere_break(text: str, max_len: int = 12, tolerance: float = 0.04):
    """For each candidate length: column shifts are set first by chi-square, then
    improved column by column to raise the whole text's trigram score (coordinate ascent).
    When frequency analysis is not enough on short text, the language model takes over.
    Among candidates within `tolerance` of the best score, the shortest key is chosen."""
    dm = language_model.model()
    x = language_model.to_numbers(text)
    n = len(x)
    p = dm.letter_prob
    candidates = []
    for L in range(1, max(1, min(max_len, n // 6)) + 1):
        shift = np.zeros(L, dtype=np.int64)
        for i in range(L):
            col = np.bincount(x[i::L], minlength=26).astype(float)
            m = col.sum()
            shift[i] = min(range(26), key=lambda k: _chi_square(np.roll(col, -k), m * p))
        pos = np.arange(n) % L
        for _ in range(2):
            for i in range(L):
                best_k, best_s = shift[i], -math.inf
                for k in range(26):
                    shift[i] = k
                    s = dm.score((x - shift[pos]) % 26)
                    if s > best_s:
                        best_k, best_s = k, s
                shift[i] = best_k
        key = classic._shortest_period("".join(classic.ALPHABET[k] for k in shift))
        candidates.append((dm.score((x - shift[pos]) % 26), len(key), key))
    best = max(a[0] for a in candidates)
    _, _, key = min((a for a in candidates if a[0] >= best - tolerance), key=lambda a: (a[1], -a[0]))
    return key, classic.vigenere_decrypt(text, key)


def substitution_break(text: str, restarts: int = 8, steps: int = 4000,
                       seed: int = 1, start_T: float = 2.0, fixed: dict | None = None):
    """Simulated annealing: swap two letters in the decryption key; accept if the score
    rises, else accept with probability exp(delta/T). T is lowered step by step. Reduces
    getting stuck in local optima; on short text it beats plain hill climbing. Start:
    match the letters by frequency rank.

    fixed: {cipher letter: plain letter} pairs that are locked (e.g. confirmed by the
    LLM repair loop in llm_repair.py); the search only moves the other letters."""
    dm = language_model.model()
    rnd = random.Random(seed)
    x = language_model.to_numbers(text)
    n = max(1, len(x))
    counts = np.bincount(x, minlength=26)
    fixed = {classic.ALPHABET.index(c): classic.ALPHABET.index(p) for c, p in (fixed or {}).items()}
    free_cipher = [s for s in np.argsort(-counts, kind="stable") if s not in fixed]
    free_plain = [d for d in np.argsort(-dm.letter_prob, kind="stable") if d not in fixed.values()]
    # only the free cipher letters may be swapped (all 26 when nothing is locked)
    free = [int(v) for v in free_cipher] if fixed else list(range(26))
    if len(free) < 2:
        free = list(range(26))
    best_key, best_score = None, -math.inf
    for r in range(restarts):
        dec = np.zeros(26, dtype=np.int64)  # cipher letter -> plain letter
        for s, d in fixed.items():
            dec[s] = d
        for s, d in zip(free_cipher, free_plain):
            dec[s] = d
        if r:
            for _ in range(r * 3):
                i, j = rnd.choice(free), rnd.choice(free)
                dec[i], dec[j] = dec[j], dec[i]
        score = dm.score(dec[x]) * n
        local_key, local_score = dec.copy(), score
        for t in range(steps):
            T = start_T * (1 - t / steps) + 1e-3
            i, j = rnd.choice(free), rnd.choice(free)
            dec[i], dec[j] = dec[j], dec[i]
            new = dm.score(dec[x]) * n
            if new > score or rnd.random() < math.exp((new - score) / T):
                score = new
                if new > local_score:
                    local_score, local_key = new, dec.copy()
            else:
                dec[i], dec[j] = dec[j], dec[i]
        if local_score > best_score:
            best_score, best_key = local_score, local_key
    cipher = [""] * 26
    for s in range(26):
        cipher[best_key[s]] = classic.ALPHABET[s]
    key = "".join(cipher)
    return key, classic.substitution_decrypt(text, key)


def affine_break(text: str):
    """Tries all (a, b) keys (12 x 26 = 312), picks the highest trigram score."""
    dm = language_model.model()
    x = language_model.to_numbers(text)
    best = (-math.inf, 1, 0)
    for a in classic.AFFINE_A:
        ai = classic._mod_inverse(a)
        for b in range(26):
            score = dm.score((ai * (x - b)) % 26)
            if score > best[0]:
                best = (score, a, b)
    _, a, b = best
    return f"a={a}, b={b}", classic.affine_decrypt(text, a, b)


def playfair_break(text: str, restarts: int = 10, steps: int = 3000,
                   seed: int = 1, start_T: float = 1.5):
    """Simulated annealing: swap two letters on the 25-letter key square, scored by the
    decrypted text's trigram score. Needs long text (200+ letters)."""
    dm = language_model.model()
    rnd = random.Random(seed)
    cleaned = classic.clean(text).replace("J", "I")
    if len(cleaned) < 40:
        square = "ABCDEFGHIKLMNOPQRSTUVWXYZ"
        return _square_key(square), classic.playfair_decrypt(text, square)

    def score_sq(square):
        return dm.score_text(classic.playfair_decrypt(cleaned, square))

    best_sq, best_score = None, -math.inf
    base = list("ABCDEFGHIKLMNOPQRSTUVWXYZ")
    for r in range(restarts):
        square = base[:]
        rnd.shuffle(square)
        square_s = "".join(square)
        score = score_sq(square_s)
        local_sq, local_score = square_s, score
        for t in range(steps):
            T = start_T * (1 - t / steps) + 1e-3
            i, j = rnd.randrange(25), rnd.randrange(25)
            kl = list(square_s)
            kl[i], kl[j] = kl[j], kl[i]
            cand = "".join(kl)
            new = score_sq(cand)
            if new > score or rnd.random() < math.exp((new - score) / T):
                square_s, score = cand, new
                if new > local_score:
                    local_score, local_sq = new, cand
        if local_score > best_score:
            best_score, best_sq = local_score, local_sq
    return _square_key(best_sq), classic.playfair_decrypt(text, best_sq)


def _square_key(square: str) -> str:
    return square  # 25-letter key square, row by row


def transposition_break(text: str, max_cols: int = 7):
    """Tries all column orders for 2..max_cols columns (7! = 5040), picks the highest trigram score."""
    dm = language_model.model()
    m = classic.clean(text)
    best = (-math.inf, None)
    for L in range(2, min(max_cols, len(m) // 4) + 1):
        for order in itertools.permutations(range(L)):
            key = [0] * L
            for rank, col in enumerate(order):
                key[col] = rank
            score = dm.score_text(classic.transposition_decrypt(m, key))
            if score > best[0] + 1e-9:
                best = (score, key)
    key = best[1]
    return "-".join(str(a + 1) for a in key), classic.transposition_decrypt(m, key)


BREAKERS = {"caesar": caesar_break, "vigenere": vigenere_break,
            "substitution": substitution_break, "transposition": transposition_break,
            "affine": affine_break, "playfair": playfair_break}


# --- Modern cipher: SIF1 packet and dictionary attack ------------------------

def is_sif1_packet(text: str) -> bytes | None:
    h = "".join(text.split()).lower()
    if len(h) >= 2 * 48 and len(h) % 2 == 0 and all(c in "0123456789abcdef" for c in h):
        packet = bytes.fromhex(h)
        if packet[:4] == encrypt.MAGIC:
            return packet
    return None


def passwords() -> list[str]:
    with open(PASSWORD_LIST, encoding="utf-8") as f:
        return [s.strip() for s in f if s.strip() and not s.startswith("#")]


def dictionary_attack(packet: bytes, wordlist=None) -> dict:
    """Try to decrypt with each password (PBKDF2 + AES-GCM); found if the tag verifies."""
    wordlist = wordlist or passwords()
    t = time.perf_counter()
    for i, p in enumerate(wordlist, 1):
        try:
            data = encrypt.decrypt_data(packet, p)
            return {"found": True, "password": p, "tries": i, "seconds": time.perf_counter() - t,
                    "plaintext": data.decode("utf-8", errors="replace")}
        except ValueError:
            pass
    return {"found": False, "tries": len(wordlist), "seconds": time.perf_counter() - t}


# --- All together ------------------------------------------------------------

CHEAP = ("caesar", "affine", "vigenere", "transposition")  # fast; always tried
# simple to complex: number of free key parameters (plain 0, Caesar 1, affine 2,
# transposition <= 7 columns, Vigenere <= 12 letters, substitution 25, Playfair 25)
COMPLEXITY = ("plain", "caesar", "affine", "transposition", "vigenere", "substitution", "playfair")
# Substitution and Playfair have 25 free key parameters: on short texts their search finds a
# meaningless plaintext that scores HIGHER than the true one (measured on the calibration
# text: up to +0.66 at 50 letters, +0.29 at 100). The gain shrinks with length, so they must beat the other
# candidates by OVERFIT_C / sqrt(letters) (0.45 at 50, 0.23 at 200), and below
# MIN_LETTERS_25 letters their solution is not accepted.
HIGH_PARAM = ("substitution", "playfair")
OVERFIT_C = 3.2  # 95th percentile of the needed margin at 50 letters, measured on the CALIBRATION text
MIN_LETTERS_25 = 200


def _select(cand: dict, n_letters: int) -> str:
    """Pick the winning type: best penalized score; within 0.05 of it, the simplest."""
    pen = OVERFIT_C / max(n_letters, 1) ** 0.5
    adj = {t: s - (pen if t in HIGH_PARAM else 0.0) for t, (s, _, _) in cand.items()}
    best = max(adj.values())
    return next(t for t in COMPLEXITY if t in adj and adj[t] >= best - 0.05)


def _accept(ctype: str, confidence: float, n_letters: int, plaintext: str = "") -> tuple[bool, str | None]:
    # A repeating pattern ("ILERILERILER...") can score high in the trigram model; real
    # Turkish text of 20+ letters uses far more than 8 distinct letters.
    if plaintext and len(set(plaintext)) < 8:
        return False, "Çözüm tekrar eden bir örüntü; gerçek bir Türkçe metin değil."
    if confidence < calibration()["threshold"]:
        return False, ("Çözülen metin Türkçeye yeterince benzemiyor; "
                       "güven eşiğin altında. En olası tahmin gösteriliyor ama güvenilmez.")
    if ctype in HIGH_PARAM and n_letters < MIN_LETTERS_25:
        return False, (f"{TYPE_NAMES[ctype]} şifresinin anahtarında 25 serbest harf var; "
                       f"{MIN_LETTERS_25} harften kısa metinde bulunan çözüm güvenilir değil.")
    return True, None


def _candidates(text: str, ctype: str, dm) -> dict:
    """Run the breakers worth trying; return {type: (lm_score, key, plaintext)}."""
    to_try = set(CHEAP)
    if ctype in MONO:
        to_try.add("substitution")  # monoalphabetic ciphers are confused with each other
    if ctype in ("substitution", "playfair"):  # expensive; only if predicted
        to_try.add(ctype)
    cand = {}
    for t in to_try:
        try:
            k, c = BREAKERS[t](text)
            cand[t] = (dm.score_text(c), k, c)
        except Exception:
            pass
    plain = classic.clean(text)
    cand["plain"] = (dm.score_text(plain), None, plain)
    return cand


def auto_break(text: str, aes_attack: bool = True) -> dict:
    # 1) Modern encrypted packet (AES-256-GCM): hex but starts with the SIF1 magic,
    #    so it is filtered out BEFORE general format recognition.
    packet = is_sif1_packet(text)
    if packet is not None:
        result = {"layer": "modern", "type": "aes", "type_name": TYPE_NAMES["aes"], "probs": {"aes": 1.0},
                  "confidence": 1.0, "accepted": True}
        if aes_attack:
            result["attack"] = dictionary_attack(packet)
        return result
    # 2) Backend data format: Base64, hex, JWT, URL encoding, bcrypt/MD5/SHA digests.
    b = formats.identify(text)
    if b is not None:
        return {"layer": "format", "confidence": 1.0, "accepted": True, **b}
    # 3) Classic cipher: statistical type recognition + breaking with the language model.
    if len(classic.clean(text)) < 20:
        raise ValueError("Not a recognized format and at least 20 letters are required.")
    t = time.perf_counter()
    probs = predict_type(text)
    ctype = next(iter(probs))
    result = {"layer": "classic", "type": ctype, "type_name": TYPE_NAMES[ctype], "probs": probs}
    dm = language_model.model()
    # The classifier is not used as a hard decision: on short texts it is often wrong, and the
    # breaker of a wrong type (e.g. substitution, 25 free parameters) can fit a meaningless
    # Turkish-looking text. So the cheap breakers always run, the expensive ones only when
    # predicted, and the most language-like plaintext wins (with an overfitting penalty for
    # the 25-parameter ciphers; near-ties go to the SIMPLEST cipher, see _select).
    n_letters = len(classic.clean(text))
    cand = _candidates(text, ctype, dm)
    predicted = ctype
    ctype = _select(cand, n_letters)
    accepted, reason = _accept(ctype, confidence_score(cand[ctype][0]), n_letters, cand[ctype][2])
    if not accepted and predicted in cand and predicted != ctype:
        # Nothing was solved: report the classifier's type (best available type information)
        # rather than the type of whichever failed breaker happened to score highest.
        ctype = predicted
        accepted, reason = _accept(ctype, confidence_score(cand[ctype][0]), n_letters, cand[ctype][2])
    _, key, plaintext = cand[ctype]
    result.update(type=ctype, type_name=TYPE_NAMES[ctype], key=key, plaintext=plaintext)
    result["lm_score"] = dm.score_text(result["plaintext"])
    result["type_confidence"] = float(next(iter(probs.values())))  # classifier top probability
    result["confidence"] = confidence_score(result["lm_score"])
    result["accepted"] = accepted
    if reason:
        result["reject_reason"] = reason
    try:
        result["segmented"] = segment.split(result["plaintext"])  # split space-less plaintext into words
    except Exception:
        pass
    result["seconds"] = time.perf_counter() - t
    return result


# --- N-best: in ambiguity, ranked candidates instead of a single answer ------

def nbest(text: str, n: int = 3, aes_attack: bool = True) -> dict:
    """Rank the most likely `n` solutions by language score instead of a single one.
    Useful especially in ambiguous cases like monoalphabetic (Caesar/affine/substitution)
    and short Vigenere; each candidate gets a confidence score and an accepted flag.
    Expensive breakers (substitution, Playfair) run only when the classifier predicts
    them; the cheap ones (Caesar, affine, Vigenere, transposition, plain) always run."""
    packet = is_sif1_packet(text)
    if packet is not None:
        s = {"layer": "modern", "type": "aes", "type_name": TYPE_NAMES["aes"], "confidence": 1.0, "accepted": True}
        if aes_attack:
            s["attack"] = dictionary_attack(packet)
        return {"layer": "modern", "candidates": [s]}
    b = formats.identify(text)
    if b is not None:
        return {"layer": "format", "candidates": [{"layer": "format", "confidence": 1.0, "accepted": True, **b}]}
    if len(classic.clean(text)) < 20:
        raise ValueError("Not a recognized format and at least 20 letters are required.")
    dm = language_model.model()
    probs = predict_type(text)
    ctype = next(iter(probs))
    cand = _candidates(text, ctype, dm)
    # among types giving the same plaintext keep the simplest
    simplicity = {t: i for i, t in enumerate(COMPLEXITY)}
    best_type = {}
    for t, (score, k, c) in cand.items():
        if c not in best_type or simplicity.get(t, 99) < simplicity.get(best_type[c], 99):
            best_type[c] = t
    # rank by the same penalized score as auto_break (25-parameter ciphers overfit short texts)
    n_letters = len(classic.clean(text))
    pen = OVERFIT_C / max(n_letters, 1) ** 0.5
    selected = [(cand[t][0], t, cand[t][1], c) for c, t in best_type.items()]
    rank = lambda z: z[0] - (pen if z[1] in HIGH_PARAM else 0.0)
    selected.sort(key=lambda z: (-rank(z), simplicity.get(z[1], 99)))
    out = []
    for score, t, k, c in selected[:n]:
        conf = confidence_score(score)
        item = {"type": t, "type_name": TYPE_NAMES[t], "key": k, "plaintext": c,
                "lm_score": score, "rank_score": rank((score, t)), "confidence": conf,
                "accepted": _accept(t, conf, n_letters, c)[0],
                "prob": float(probs.get(t, 0.0))}
        try:
            item["segmented"] = segment.split(c)
        except Exception:
            pass
        out.append(item)
    return {"layer": "classic", "probs": probs, "candidates": out}
