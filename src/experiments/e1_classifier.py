"""E1 - Cipher-type recognition: RF vs XGBoost vs LightGBM vs character 1D-CNN.

  * training samples come from TRAIN documents only, each tagged with its document id;
  * cross-validation is GroupKFold by DOCUMENT (5 folds for feature models, 3 for the CNN);
  * the main number is accuracy on samples from the held-out TEST documents, per length bucket,
    with bootstrap 95% CIs;
  * explanations: SHAP (LightGBM, TreeExplainer), permutation importance (RF, test set) and a
    feature-group ablation (retrain RF without each group; also the original 8 features only);
  * the best model on the test documents is saved as the production classifier.
Outputs: output/v2/e1/*.csv|png, src/data/models/type_*_TR26.pkl, src/data/models/best.json
"""
from __future__ import annotations

import argparse
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402
from experiments import plots  # noqa: E402

import alphabet as alph  # noqa: E402
from classifiers import features as F  # noqa: E402
from classifiers import models as M  # noqa: E402

BUCKETS = [(40, 80), (80, 150), (150, 300), (300, 500)]
NAMES = {"rf": "Rastgele Orman", "xgb": "XGBoost", "lgbm": "LightGBM", "cnn": "1D-CNN"}


def bootstrap_ci(correct: np.ndarray, B: int = 1000, seed: int = 0):
    rng = np.random.default_rng(seed)
    n = len(correct)
    means = [correct[rng.integers(0, n, n)].mean() for _ in range(B)]
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def group_cv(kind, seqs, X, y, groups, folds, a):
    from sklearn.model_selection import GroupKFold
    accs = []
    for tr, te in GroupKFold(n_splits=folds).split(X, y, groups):
        if kind == "cnn":
            m = M.CNNClassifier(a.m, epochs=8).fit([seqs[i] for i in tr], y[tr])
            pred = m.predict([seqs[i] for i in te])
        else:
            m = M.make_feature_model(kind).fit(X[tr], y[tr])
            pred = m.predict(X[te])
        accs.append(float((pred == y[te]).mean()))
    return accs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-train", type=int, default=1200, help="training samples per type")
    ap.add_argument("--n-test", type=int, default=100, help="test samples per type and length bucket")
    ap.add_argument("--alphabet", default="TR26")
    ap.add_argument("--models", default="rf,xgb,lgbm,cnn")
    args = ap.parse_args()
    a = alph.get(args.alphabet)
    kinds = args.models.split(",")
    plots.assign([NAMES[k] for k in M.MODELS])
    t0 = time.time()
    seqs, y, groups, _ = M.make_samples("train", a, args.n_train, seed=7)
    X = F.matrix(seqs, a)
    print(f"train features {X.shape} in {time.time() - t0:.0f}s", flush=True)
    test = {b: M.make_samples("test", a, args.n_test, seed=100 + i, lengths=b) for i, b in enumerate(BUCKETS)}
    Xt = {b: F.matrix(v[0], a) for b, v in test.items()}

    cv_rows, test_rows, fitted = [], [], {}
    for kind in kinds:
        folds = 3 if kind == "cnn" else 5
        accs = group_cv(kind, seqs, X, y, groups, folds, a)
        cv_rows.append({"model": NAMES[kind], "folds": folds, "cv_mean": round(np.mean(accs), 4),
                        "cv_std": round(np.std(accs), 4), "folds_acc": " ".join(f"{v:.3f}" for v in accs)})
        print(cv_rows[-1], flush=True)
        model = M.CNNClassifier(a.m, epochs=10).fit(seqs, y) if kind == "cnn" else M.make_feature_model(kind).fit(X, y)
        fitted[kind] = model
        all_ok = []
        for b in BUCKETS:
            ts, ty, _, _ = test[b]
            pred = model.predict(ts) if kind == "cnn" else model.predict(Xt[b])
            ok = (pred == ty).astype(float)
            all_ok.append(ok)
            lo, hi = bootstrap_ci(ok)
            test_rows.append({"model": NAMES[kind], "bucket": f"{b[0]}-{b[1]}", "n": len(ok),
                              "acc": round(ok.mean(), 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4)})
        ok = np.concatenate(all_ok)
        lo, hi = bootstrap_ci(ok)
        test_rows.append({"model": NAMES[kind], "bucket": "tümü", "n": len(ok), "acc": round(ok.mean(), 4),
                          "ci_low": round(lo, 4), "ci_high": round(hi, 4)})
        print(test_rows[-1], flush=True)
    C.write_csv(C.out("e1", "cv_groupkfold.csv"), cv_rows)
    C.write_csv(C.out("e1", "test_accuracy.csv"), test_rows)

    # accuracy vs length
    labels = [f"{b[0]}-{b[1]}" for b in BUCKETS]
    series, bands = {}, {}
    for kind in kinds:
        rs = [r for r in test_rows if r["model"] == NAMES[kind] and r["bucket"] != "tümü"]
        series[NAMES[kind]] = [r["acc"] for r in rs]
        bands[NAMES[kind]] = ([r["ci_low"] for r in rs], [r["ci_high"] for r in rs])
    plots.lines(C.out("e1", "accuracy_by_length.png"), labels, series,
                "Şifre türü tanıma doğruluğu (test belgeleri)", "metin uzunluğu (harf)", "doğruluk", bands=bands)

    # best model: confusion matrix + per-class F1, saved as production
    overall = {r["model"]: r["acc"] for r in test_rows if r["bucket"] == "tümü"}
    best_kind = max(kinds, key=lambda k: overall[NAMES[k]])
    model = fitted[best_kind]
    ts = sum((test[b][0] for b in BUCKETS), [])
    ty = np.concatenate([test[b][1] for b in BUCKETS])
    Xall = np.vstack([Xt[b] for b in BUCKETS])
    pred = model.predict(ts) if best_kind == "cnn" else model.predict(Xall)
    from sklearn.metrics import confusion_matrix, f1_score
    classes = list(model.classes_)
    cm = confusion_matrix(ty, pred, labels=classes)
    cmn = cm / cm.sum(1, keepdims=True)
    C.write_csv(C.out("e1", "confusion_best.csv"), [{"true": c, **{p: int(v) for p, v in zip(classes, row)}} for c, row in zip(classes, cm)])
    plots.heatmap(C.out("e1", "confusion_best.png"), cmn, classes, classes, f"Karışıklık matrisi ({NAMES[best_kind]}, satır = gerçek)")
    f1 = f1_score(ty, pred, labels=classes, average=None)
    C.write_csv(C.out("e1", "f1_best.csv"), [{"class": c, "f1": round(float(v), 4)} for c, v in zip(classes, f1)])
    for kind, m in fitted.items():
        M.save(M.TypeClassifier(kind, m, a))
    C.write_json(os.path.join(M.MODEL_DIR, "best.json"), {args.alphabet: best_kind})

    # explanations (feature models)
    expl = {}
    if "lgbm" in fitted:
        try:
            import shap
            ex = shap.TreeExplainer(fitted["lgbm"].model)
            sv = ex.shap_values(Xall[:600])
            sv = np.abs(np.array(sv))
            # (classes, n, f) or (n, f, classes) -> mean |SHAP| per feature
            imp = sv.mean(axis=tuple(i for i in range(sv.ndim) if sv.shape[i] != X.shape[1]))
            expl["shap_lgbm"] = imp
            plots.hbars(C.out("e1", "shap_lgbm.png"), F.FEATURE_NAMES, imp, "Ortalama |SHAP| (LightGBM)", "ortalama |SHAP|", entity="LightGBM")
        except Exception as e:  # shap/lightgbm version mismatch: keep going, report it
            print("SHAP skipped:", e)
    if "rf" in fitted:
        from sklearn.inspection import permutation_importance
        pi = permutation_importance(fitted["rf"], Xall, ty, n_repeats=5, random_state=0, n_jobs=-1)
        expl["permutation_rf"] = pi.importances_mean
        plots.hbars(C.out("e1", "permutation_rf.png"), F.FEATURE_NAMES, pi.importances_mean,
                    "Permütasyon önemi (Rastgele Orman, test)", "doğruluk düşüşü", entity="Rastgele Orman")
        C.write_csv(C.out("e1", "feature_importance.csv"),
                    [{"feature": n, **{k: round(float(v[i]), 5) for k, v in expl.items()}} for i, n in enumerate(F.FEATURE_NAMES)])
        # group ablation
        rows = []
        full = float((fitted["rf"].predict(Xall) == ty).mean())
        rows.append({"features": "tümü (17)", "acc": round(full, 4), "delta": 0.0})
        variants = {f"− {g}": [i for i in range(X.shape[1]) if i not in idx] for g, idx in F.GROUPS.items()}
        variants["yalnız eski 8 özellik"] = F.LEGACY
        variants["eski 8 + morfoloji"] = F.LEGACY + F.GROUPS["morph"]
        for name, cols in variants.items():
            m = M.make_feature_model("rf").fit(X[:, cols], y)
            acc = float((m.predict(Xall[:, cols]) == ty).mean())
            rows.append({"features": name, "acc": round(acc, 4), "delta": round(acc - full, 4)})
            # length-bucket view of the short-text effect
        C.write_csv(C.out("e1", "feature_group_ablation.csv"), rows)
        print(rows)
    print(f"done in {time.time() - t0:.0f}s; best = {best_kind}")


if __name__ == "__main__":
    main()
