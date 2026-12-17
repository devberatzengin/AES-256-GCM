"""Plaintext scoring for the v2 breakers: n-gram LM + dictionary + Turkish morphology.

  search(x): smooth trigram score used to explore (coarse stage of coarse-to-fine)

  fast(x)  : mean full-order log-probability (inside the search loops)
  full(x)  : LM score + lam * dictionary coverage + mu * morphology score (reranking / selection)

Ablation configurations (experiment E2) are named presets, see PRESETS. lam and mu are tuned on
the CALIBRATION documents (experiments/e2_breakers.py --tune) and stored in data/scorer.json;
without that file the defaults below are used.
"""
from __future__ import annotations

import functools
import json
import os

import numpy as np

import alphabet as alph
import lexicon
import morphology
import ngram

FOLDER = os.path.dirname(os.path.abspath(__file__))
WEIGHTS_FILE = os.path.join(FOLDER, "data", "scorer.json")
DEFAULT_LAM, DEFAULT_MU = 0.6, 0.3

# name -> (lm spec, use dictionary, use morphology)
PRESETS = {
    "legacy3": ("legacy3", False, False),   # original trigram, original 15 KB corpus
    "kn3": ("kn3", False, False),
    "kn4": ("kn4", False, False),
    "kn5": ("kn5", False, False),
    "kn5+dict": ("kn5", True, False),
    "kn5+dict+morph": ("kn5", True, True),  # the strong v2 baseline
}
STRONG = "kn5+dict+morph"


def _weights(alphabet: str):
    if os.path.exists(WEIGHTS_FILE):
        with open(WEIGHTS_FILE) as f:
            w = json.load(f).get(alphabet)
        if w:
            return w["lam"], w["mu"]
    return DEFAULT_LAM, DEFAULT_MU


class Scorer:
    def __init__(self, alphabet="TR26", lm="kn5", use_dict=True, use_morph=True, lam=None, mu=None, name=None):
        self.a = alph.get(alphabet)
        self.lm = ngram.get_lm(lm, self.a.name)
        self.use_dict, self.use_morph = use_dict, use_morph
        dl, dm = _weights(self.a.name)
        self.lam = dl if lam is None else lam
        self.mu = dm if mu is None else mu
        self.lex = lexicon.lexicon(self.a.name) if use_dict else None
        self.name = name or f"{lm}{'+dict' if use_dict else ''}{'+morph' if use_morph else ''}"
        self.letter_prob = self.lm.letter_prob
        # coarse-to-fine: high-order models give a rugged search landscape (E2 diagnosis: their
        # failures are search errors, the true text scores higher), so searches run on a smoothed
        # (Jelinek-Mercer) trigram of the same corpus and are then refined / selected with the full-order model.
        self.search_lm = ngram.search_model(self.a.name) if lm.startswith("kn") else self.lm

    def fast(self, x: np.ndarray) -> float:
        return self.lm.score_fast(x) if len(x) >= self.lm.order else self.lm.score(x)

    def search(self, x: np.ndarray) -> float:
        lm = self.search_lm
        return lm.score_fast(x) if len(x) >= lm.order else lm.score(x)

    def lm_score(self, x: np.ndarray) -> float:
        return self.lm.score(x)

    def full(self, x: np.ndarray) -> float:
        s = self.lm.score(x)
        if self.use_dict:
            s += self.lam * self.lex.coverage(self.a.to_text(x))
        if self.use_morph:
            s += self.mu * morphology.morph_score(x, self.a)
        return float(s)

    def parts(self, x: np.ndarray) -> dict:
        t = self.a.to_text(x)
        return {"lm": round(self.lm.score(x), 4),
                "coverage": round(self.lex.coverage(t), 3) if self.lex else None,
                "morph": round(morphology.morph_score(x, self.a), 3),
                "full": round(self.full(x), 4)}


@functools.lru_cache(maxsize=16)
def preset(name: str = STRONG, alphabet: str = "TR26") -> Scorer:
    lm, d, m = PRESETS[name]
    return Scorer(alphabet, lm, d, m, name=name)
