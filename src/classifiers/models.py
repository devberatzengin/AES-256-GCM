"""Cipher-type classifiers (v2): Random Forest, XGBoost, LightGBM on the feature vector and a
character-level 1D-CNN on the raw ciphertext.

Samples are generated from corpus windows; every sample keeps the id of its source DOCUMENT so
cross-validation can be grouped by document (GroupKFold) - no document ever appears on both sides.
"""
from __future__ import annotations

import os
import pickle
import random

import numpy as np

import alphabet as alph
import ciphers
from classifiers import features as F

FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_DIR = os.environ.get("V2_MODELS") or os.path.join(FOLDER, "data", "models")
MODELS = ("rf", "xgb", "lgbm", "cnn")


def types_for(a: alph.Alphabet) -> list[str]:
    return [t for t in ciphers.CIPHER_TYPES if ciphers.supported(t, a.m)]


def make_samples(split: str, a: alph.Alphabet, n_per_type: int, seed: int, lengths=(40, 500)):
    """Returns (cipher sequences, labels, groups=document ids, lengths)."""
    from corpus import corpus as cp
    docs = [(d, t) for d, _, t in cp.cleaned(split, a.name) if len(t) >= lengths[0]]
    weights = np.array([len(t) for _, t in docs], dtype=float)
    weights /= weights.sum()
    rnd = random.Random(seed)
    nprnd = np.random.default_rng(seed)
    seqs, y, groups, lens = [], [], [], []
    for t in types_for(a):
        for _ in range(n_per_type):
            n = rnd.randint(*lengths)
            while True:
                d, text = docs[int(nprnd.choice(len(docs), p=weights))]
                if len(text) >= n:
                    break
                n = len(text)
            b = rnd.randrange(0, len(text) - n + 1)
            x = a.to_numbers(text[b:b + n], cleaned=True)
            c = ciphers.encrypt(x, t, ciphers.random_key(t, a.m, rnd), a.m)
            seqs.append(c)
            y.append(t)
            groups.append(d)
            lens.append(len(c))
    return seqs, np.array(y), np.array(groups), np.array(lens)


# ------------------------------------------------------------------ feature models

def make_feature_model(name: str, seed: int = 7):
    if name == "rf":
        from sklearn.ensemble import RandomForestClassifier
        return RandomForestClassifier(n_estimators=400, min_samples_leaf=2, random_state=seed, n_jobs=-1)
    if name == "xgb":
        from xgboost import XGBClassifier
        return _Encoded(XGBClassifier(n_estimators=400, max_depth=6, learning_rate=0.08, subsample=0.9,
                                      colsample_bytree=0.9, random_state=seed, n_jobs=-1, verbosity=0))
    if name == "lgbm":
        from lightgbm import LGBMClassifier
        return _Encoded(LGBMClassifier(n_estimators=400, num_leaves=31, learning_rate=0.05,
                                       subsample=0.9, colsample_bytree=0.9, random_state=seed, verbose=-1))
    raise ValueError(name)


class _Encoded:
    """Label-encoding wrapper so string labels work with xgboost / lightgbm like with sklearn."""

    def __init__(self, model):
        self.model = model

    def fit(self, X, y):
        self.classes_ = np.array(sorted(set(y)))
        self.model.fit(X, np.searchsorted(self.classes_, y))
        return self

    def predict_proba(self, X):
        return self.model.predict_proba(X)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(1)]

    @property
    def feature_importances_(self):
        return self.model.feature_importances_


# ------------------------------------------------------------------ 1D-CNN

MAXLEN = 512

try:  # torch is optional (requirements-dl.txt); the CNN is defined at module level so it pickles
    import torch
    import torch.nn as nn

    class _Net(nn.Module):
        def __init__(self, m, n_classes):
            super().__init__()
            self.emb = nn.Embedding(m + 1, 32, padding_idx=0)
            self.convs = nn.ModuleList([
                nn.Conv1d(32, 96, 5, padding=2),
                nn.Conv1d(96, 96, 5, padding=4, dilation=2),
                nn.Conv1d(96, 96, 5, padding=8, dilation=4)])
            self.act = nn.ReLU()
            self.drop = nn.Dropout(0.2)
            self.fc = nn.Linear(192 + 1, n_classes)

        def forward(self, x, lengths):
            mask = (x > 0).float().unsqueeze(1)
            h = self.emb(x).transpose(1, 2)
            for c in self.convs:
                h = self.act(c(h)) * mask
            mx = (h - (1 - mask) * 1e4).max(dim=2).values
            mean = h.sum(dim=2) / mask.sum(dim=2).clamp(min=1)
            z = torch.cat([mx, mean, (lengths.float() / MAXLEN).unsqueeze(1)], dim=1)
            return self.fc(self.drop(z))
except ImportError:  # pragma: no cover
    _Net = None


class CNNClassifier:
    """Embedding -> 3 dilated Conv1d blocks -> global max+mean pooling -> linear. Sees only the
    raw letter sequence (no hand-made features)."""

    def __init__(self, m: int, epochs: int = 12, seed: int = 7, batch: int = 64, lr: float = 2e-3):
        self.m, self.epochs, self.seed, self.batch, self.lr = m, epochs, seed, batch, lr

    def _net(self, n_classes):
        return _Net(self.m, n_classes)

    def _tensor(self, seqs):
        import torch
        X = np.zeros((len(seqs), MAXLEN), dtype=np.int64)
        L = np.zeros(len(seqs), dtype=np.int64)
        for i, s in enumerate(seqs):
            s = np.asarray(s)[:MAXLEN]
            X[i, :len(s)] = s + 1
            L[i] = len(s)
        return torch.from_numpy(X), torch.from_numpy(L)

    def fit(self, seqs, y):
        import torch
        torch.manual_seed(self.seed)
        torch.set_num_threads(max(1, (os.cpu_count() or 2) - 1))
        self.classes_ = np.array(sorted(set(y)))
        yy = torch.from_numpy(np.searchsorted(self.classes_, y))
        X, L = self._tensor(seqs)
        self.net = self._net(len(self.classes_))
        opt = torch.optim.AdamW(self.net.parameters(), lr=self.lr, weight_decay=1e-4)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=self.lr, total_steps=self.epochs * ((len(X) + self.batch - 1) // self.batch))
        lossf = torch.nn.CrossEntropyLoss()
        g = torch.Generator().manual_seed(self.seed)
        self.net.train()
        for _ in range(self.epochs):
            perm = torch.randperm(len(X), generator=g)
            for i in range(0, len(X), self.batch):
                idx = perm[i:i + self.batch]
                opt.zero_grad()
                loss = lossf(self.net(X[idx], L[idx]), yy[idx])
                loss.backward()
                opt.step()
                sched.step()
        self.net.eval()
        return self

    def predict_proba(self, seqs):
        import torch
        X, L = self._tensor(seqs)
        out = []
        with torch.no_grad():
            for i in range(0, len(X), 256):
                out.append(torch.softmax(self.net(X[i:i + 256], L[i:i + 256]), dim=1).numpy())
        return np.concatenate(out) if out else np.zeros((0, len(self.classes_)))

    def predict(self, seqs):
        return self.classes_[self.predict_proba(seqs).argmax(1)]


# ------------------------------------------------------------------ production model

class TypeClassifier:
    """Production wrapper: a fitted feature model (or CNN) + alphabet; predict(text) -> {type: p}."""

    def __init__(self, kind: str, model, a: alph.Alphabet):
        self.kind, self.model, self.alphabet = kind, model, a.name

    def proba(self, x) -> dict:
        a = alph.get(self.alphabet)
        x = np.asarray(x, dtype=np.int64)
        if self.kind == "cnn":
            p = self.model.predict_proba([x])[0]
        else:
            p = self.model.predict_proba(F.matrix([x], a))[0]
        return dict(sorted(zip(self.model.classes_, map(float, p)), key=lambda kv: -kv[1]))


def path(kind: str, alphabet: str) -> str:
    return os.path.join(MODEL_DIR, f"type_{kind}_{alphabet}.pkl")


def save(clf: TypeClassifier):
    os.makedirs(MODEL_DIR, exist_ok=True)
    with open(path(clf.kind, clf.alphabet), "wb") as f:
        pickle.dump(clf, f)


_loaded = {}


def load(kind: str = "rf", alphabet: str = "TR26", train_if_missing: bool = True) -> TypeClassifier:
    key = (kind, alphabet)
    if key not in _loaded:
        p = path(kind, alphabet)
        if os.path.exists(p):
            with open(p, "rb") as f:
                _loaded[key] = pickle.load(f)
        elif train_if_missing:
            _loaded[key] = train_production(kind, alphabet)
        else:
            raise FileNotFoundError(p)
    return _loaded[key]


def train_production(kind="rf", alphabet="TR26", n_per_type=600, seed=7) -> TypeClassifier:
    a = alph.get(alphabet)
    seqs, y, _, _ = make_samples("train", a, n_per_type, seed)
    if kind == "cnn":
        m = CNNClassifier(a.m).fit(seqs, y)
    else:
        m = make_feature_model(kind, seed).fit(F.matrix(seqs, a), y)
    clf = TypeClassifier(kind, m, a)
    save(clf)
    return clf
