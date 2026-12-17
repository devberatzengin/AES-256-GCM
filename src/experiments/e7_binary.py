"""E7 - Binary data / encryption-mode analysis (binary/analyzer.py).

(a) Classifier: synthetic blobs from TRAIN documents for training, TEST documents for evaluation;
    accuracy, confusion matrix (CBC vs CTR/GCM vs ECB-without-repetition are expected to be
    confused: they are all uniformly random - the honest limit of key-less analysis).
(b) ECB detection by block repetition, per plaintext kind (natural text vs structured records) and
    size: detection rate, and false alarms on CBC / CTR / GCM.
(c) Nonce reuse: pairs of SIF1 packets with and without a reused (salt, nonce); detection rate and
    false alarms; XOR "textness" separating reused keystreams from independent ones.
Outputs: output/v2/e7/*.csv|png
"""
from __future__ import annotations

import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

from binary import analyzer as B  # noqa: E402
from corpus import corpus as cp  # noqa: E402


def main():
    m = B.train(n_per=400, seed=1)
    X, y, sizes = B.dataset(150, seed=99, split="test")
    pred = m.predict(X)
    from sklearn.metrics import confusion_matrix
    classes = list(B.CLASSES)
    cm = confusion_matrix(y, pred, labels=classes)
    acc = float((pred == y).mean())
    C.write_csv(C.out("e7", "confusion.csv"), [{"true": c, **{p: int(v) for p, v in zip(classes, row)}} for c, row in zip(classes, cm)])
    plots.heatmap(C.out("e7", "confusion.png"), cm / cm.sum(1, keepdims=True), classes, classes,
                  f"İkili veri sınıflandırıcı (doğruluk {acc:.3f})")
    by_size = [{"size": int(s), "acc": round(float((pred[sizes == s] == y[sizes == s]).mean()), 4)} for s in sorted(set(sizes))]
    C.write_csv(C.out("e7", "accuracy_by_size.csv"), by_size)

    # ECB detection by repetition
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    rnd = random.Random(5)
    texts = [d["text"] for d in cp.docs("test")]
    long_texts = [t.encode("utf-8") for t in texts if len(t.encode("utf-8")) > 2100]
    rows = []
    for size in (128, 512, 2048):
        for kind in ("doğal metin", "yapısal kayıt (73 B)", "hizalı kayıt (32 B)"):
            for mode in ("ECB", "CBC", "CTR", "GCM"):
                hits = 0
                for _ in range(100):
                    if kind == "doğal metin":  # only documents long enough: no artificial padding
                        t = rnd.choice([x for x in long_texts if len(x) > size])
                        s = rnd.randrange(0, len(t) - size)
                        p = t[s:s + size]
                    elif kind.startswith("yapısal"):
                        p = B._structured(rnd, size)
                    else:  # fixed 32-byte rows (e.g. database records), 16-byte aligned
                        p = b"".join((b"kullanici:%06d|aktif|" % rnd.randrange(20)).ljust(32, b"_") for _ in range(size // 32 + 1))[:size]
                    key = os.urandom(32)
                    if mode == "ECB":
                        e = Cipher(algorithms.AES(key), modes.ECB()).encryptor()
                        c = e.update(p) + e.finalize()
                    elif mode == "CBC":
                        e = Cipher(algorithms.AES(key), modes.CBC(os.urandom(16))).encryptor()
                        c = e.update(p) + e.finalize()
                    elif mode == "CTR":
                        e = Cipher(algorithms.AES(key), modes.CTR(os.urandom(16))).encryptor()
                        c = e.update(p) + e.finalize()
                    else:
                        n = os.urandom(12)
                        c = n + AESGCM(key).encrypt(n, p, None)
                    hits += B.block_repetition(c) > 0
                rows.append({"size": size, "plaintext": kind, "mode": mode, "flagged_ecb_rate": hits / 100})
    C.write_csv(C.out("e7", "ecb_detection.csv"), rows)
    plots.assign(["ECB", "CBC", "CTR", "GCM"])
    labels = [f"{r['plaintext']} {r['size']}B" for r in rows if r["mode"] == "ECB"]
    plots.grouped_bars(C.out("e7", "ecb_detection.png"), labels,
                       {mode: [r["flagged_ecb_rate"] for r in rows if r["mode"] == mode] for mode in ("ECB", "CBC", "CTR", "GCM")},
                       "Blok tekrarı ile ECB tespiti (oran)", "ECB işaretlenme oranı")

    # nonce reuse
    import encrypt
    res = []
    for reuse in (True, False):
        det, textness = 0, []
        for i in range(60):
            t1, t2 = rnd.sample(texts, 2)
            p1, p2 = t1[:200].encode(), t2[:200].encode()
            salt, nonce = os.urandom(16), os.urandom(12)
            k = encrypt.derive_key("ortak-parola", salt)
            pk1 = encrypt.MAGIC + salt + nonce + AESGCM(k).encrypt(nonce, p1, encrypt.MAGIC)
            if reuse:
                pk2 = encrypt.MAGIC + salt + nonce + AESGCM(k).encrypt(nonce, p2, encrypt.MAGIC)
            else:
                s2, n2 = os.urandom(16), os.urandom(12)
                pk2 = encrypt.MAGIC + s2 + n2 + AESGCM(encrypt.derive_key("ortak-parola", s2)).encrypt(n2, p2, encrypt.MAGIC)
            r = B.analyze_many([pk1, pk2])
            det += r["verdict"] == "Nonce tekrarı VAR"
            textness.append(B.xor_textness(B._xor(pk1[32:-16], pk2[32:-16])))
        res.append({"nonce_reuse": reuse, "n": 60, "flagged": det, "rate": round(det / 60, 4),
                    "xor_textness_mean": round(float(np.mean(textness)), 4), "xor_textness_min": round(float(np.min(textness)), 4),
                    "xor_textness_max": round(float(np.max(textness)), 4)})
    C.write_csv(C.out("e7", "nonce_reuse.csv"), res)
    C.write_json(C.out("e7", "summary.json"), {"classifier_accuracy": acc, "by_size": by_size, "nonce": res})
    print("acc", acc, by_size, res)


if __name__ == "__main__":
    main()
