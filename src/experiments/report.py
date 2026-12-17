"""Report stage: turns the experiment CSVs into Markdown tables (reports/v2_tablolar.md, or
<V2_OUTPUT>/tablolar.md for quick runs). The narrative report (reports/v2_sonuclar.md) quotes these
tables; regenerate them after re-running any experiment. Missing experiments are listed, not fatal."""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from experiments import common as C  # noqa: E402

ROOT = C.ROOT


def table(rows, cols, headers=None, fmt=None) -> str:
    if not rows:
        return "_(veri yok)_\n"
    headers = headers or cols
    fmt = fmt or {}
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for r in rows:
        cells = []
        for c in cols:
            v = r.get(c, "")
            f = fmt.get(c)
            try:
                cells.append(f(v) if f and v not in ("", None) else str(v))
            except (TypeError, ValueError):
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out) + "\n"


def pct(v):
    return f"{100 * float(v):.1f}"


def ci(r):
    return f"{100 * float(r['success']):.0f} [{100 * float(r['ci_low']):.0f}–{100 * float(r['ci_high']):.0f}]"


def read(*parts):
    p = C.out(*parts)
    return C.read_csv(p) if os.path.exists(p) else None


def section_e0(md):
    for name, title in (("corpus_stats.csv", "Derlem ve bölmeler"), ("lm_entropy.csv", "Dil modeli çapraz entropisi (bit/harf)")):
        rows = read("e0", name)
        if rows:
            md.append(f"### E0 · {title}\n\n" + table(rows, list(rows[0])))


def section_e1(md):
    for name, title in (("test_accuracy.csv", "Tür tanıma doğruluğu (test belgeleri, %95 bootstrap GA)"),
                        ("cv_groupkfold.csv", "GroupKFold çapraz doğrulama"), ("f1_best.csv", "En iyi modelin sınıf F1"),
                        ("feature_group_ablation.csv", "Özellik grubu ablasyonu")):
        rows = read("e1", name)
        if rows:
            md.append(f"### E1 · {title}\n\n" + table(rows, list(rows[0])))


def e2_figures(rows):
    from experiments import plots
    arms = ["legacy3", "kn3", "kn5", "kn5+dict+morph"]
    names = {"legacy3": "v1 trigram", "kn3": "KN 3-gram", "kn5": "KN 5-gram", "kn5+dict+morph": "5-gram + sözlük + biçimbilim"}
    plots.assign([names[a] for a in arms])
    for v in ("substitution", "vigenere", "playfair", "autokey"):
        Ls = sorted({int(r["length"]) for r in rows if r["variant"] == v})
        if not Ls:
            continue
        series, bands = {}, {}
        for arm in arms:
            rr = [next((x for x in rows if x["variant"] == v and int(x["length"]) == L and x["arm"] == arm), None) for L in Ls]
            if all(rr):
                series[names[arm]] = [float(x["success"]) for x in rr]
                bands[names[arm]] = ([float(x["ci_low"]) for x in rr], [float(x["ci_high"]) for x in rr])
        plots.lines(C.out("e2", f"success_{v}.png"), Ls, series, f"Kırıcı başarısı — {v}", "metin uzunluğu (harf)",
                    "başarı oranı (≥%90 doğru harf)", bands=bands, direct_labels=False)


def section_e2(md):
    rows = read("e2", "summary.csv")
    if not rows:
        return
    e2_figures(rows)
    arms = list(dict.fromkeys(r["arm"] for r in rows))
    cells = list(dict.fromkeys((r["variant"], r["length"]) for r in rows))
    out = []
    for v, L in cells:
        row = {"hücre": f"{v} {L}"}
        for arm in arms:
            r = next((x for x in rows if x["variant"] == v and x["length"] == L and x["arm"] == arm), None)
            row[arm] = ci(r) if r else ""
        out.append(row)
    md.append("### E2 · Kırıcı ablasyonu: başarı % [Wilson %95 GA], n = 50/hücre\n\n" + table(out, ["hücre"] + arms))
    fr = C.out("e2", "frontier.json")
    if os.path.exists(fr):
        f = C.read_json(fr)
        md.append("Zor sınır hücreleri (güçlü kırıcı %20–80): " + ", ".join(f"{c['variant']} {c['length']}" for c in f) + "\n")


def section_e3(md):
    rows = read("e3", "summary.csv")
    if rows:
        cols = ["model", "variant", "length", "cond", "n", "success", "ci_low", "ci_high", "mean_acc", "solved", "wrong",
                "timeout", "format", "error"]
        md.append("### E3 · LLM deneyi (başarı = ≥%90 doğru harf)\n\n" + table(rows, cols, fmt={k: pct for k in ("success", "ci_low", "ci_high", "mean_acc")}))
    rows = read("e3", "mcnemar.csv")
    if rows:
        md.append("### E3 · Güçlü kırıcıya göre eşleşmiş McNemar testi\n\n" + table(rows, list(rows[0])))
    rows = read("e3", "costs.csv")
    if rows:
        md.append("### E3 · Çağrı, token ve maliyet\n\n" + table(rows, list(rows[0])))


def section_e4(md):
    for name, title in (("threshold_sweep_calibration.csv", "Eşik taraması (kalibrasyon)"),
                        ("threshold_sweep_test.csv", "Eşik taraması (test belgeleri)"),
                        ("per_model.csv", "Model başına halüsinasyon ve T")):
        rows = read("e4", name)
        if rows:
            md.append(f"### E4 · {title}\n\n" + table(rows, list(rows[0])))


def section_simple(md, exp, files):
    for name, title in files:
        rows = read(exp, name)
        if rows:
            md.append(f"### {exp.upper()} · {title}\n\n" + table(rows, list(rows[0])))


def main():
    md = ["# v2 deney tabloları (otomatik)\n",
          "Bu dosya `src/experiments/report.py` tarafından `output/v2/` CSV'lerinden üretilir; elle düzenlemeyin.\n"]
    section_e0(md)
    section_e1(md)
    section_e2(md)
    section_e4(md)
    section_e3(md)
    section_simple(md, "e5", [("information.csv", "Bilgi kuramsal karşılaştırma"), ("break_summary.csv", "Kırıcı başarısı"),
                              ("llm_summary.csv", "LLM onarımı")])
    section_simple(md, "e6", [("noise_summary.csv", "Gürültü"), ("ood_summary.csv", "Alan dışı"), ("crib_summary.csv", "Crib")])
    section_simple(md, "e7", [("confusion.csv", "Karışıklık matrisi"), ("accuracy_by_size.csv", "Boyuta göre doğruluk"),
                              ("ecb_detection.csv", "ECB tespiti"), ("nonce_reuse.csv", "Nonce tekrarı")])
    quick = os.environ.get("V2_OUTPUT")
    path = os.path.join(quick, "tablolar.md") if quick else os.path.join(ROOT, "reports", "v2_tablolar.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(path)


if __name__ == "__main__":
    main()
