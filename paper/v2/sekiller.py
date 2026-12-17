"""Makale v2 şekilleri: output/v2 CSV'lerinden üretilir (python paper/v2/sekiller.py)."""
import csv, os, math, random
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "paper", "v2", "sekil")
V2 = os.path.join(ROOT, "output", "v2")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#555", "axes.labelcolor": "#222",
                     "xtick.color": "#333", "ytick.color": "#333", "savefig.dpi": 300})
C = {"blue": "#2B6CB0", "orange": "#DD6B20", "green": "#2F855A", "gray": "#718096", "red": "#C53030"}


def rd(*p):
    return list(csv.DictReader(open(os.path.join(V2, *p), encoding="utf-8")))


def wilson(k, n, z=1.96):
    if n == 0:
        return 0, 0
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def fig_flow():
    fig, ax = plt.subplots(figsize=(7.0, 3.6)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(-2, 56)
    W, H = 22, 11
    def box(x, y, t, fc="#EDF2F7", ec="#4A5568", bold=False):
        ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.3,rounding_size=1.0", fc=fc, ec=ec, lw=0.9))
        ax.text(x + W / 2, y + H / 2, t, ha="center", va="center", fontsize=6.6, fontweight="bold" if bold else "normal", linespacing=1.25)
    def arr(x1, y1, x2, y2, t=None, tx=None, ty=None, **kw):
        ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="-|>", color=kw.get("c", "#4A5568"), lw=0.9,
                    ls=kw.get("ls", "-"), connectionstyle=kw.get("cs", "arc3")))
        if t: ax.text(tx, ty, t, ha="center", fontsize=6.3, color="#2D3748")
    X = [1, 26, 51, 76]
    box(X[0], 42, "Şifreli metin c")
    box(X[1], 42, "Tür sınıflandırıcı\n(XGBoost, 17 özellik)")
    box(X[2], 42, "Türe özel çözücüler\n(ilk 3 tür + tek alfabeliler)")
    box(X[3], 42, "Aday seçimi: KN 5-gram\n+ sözlük + biçimbilim\n− anahtar karmaşıklığı")
    for a in range(3): arr(X[a] + W + 0.4, 47.5, X[a + 1] - 0.4, 47.5)
    box(X[3], 23, "Çözücü çıktısı p₀\n+ harf başına güven", fc="#FFFFFF")
    arr(87, 41.6, 87, 34.4)
    box(X[2], 23, "LLM düzeltme önerisi r\n(düz / işaretli; top-k)", fc="#FEEBC8", ec=C["orange"])
    box(X[1], 23, "Anahtar uydurma: K̂\nT = K̂'nin açıkladığı\nharf oranı", fc="#E6FFFA", ec=C["green"])
    box(X[0], 23, "Kabul kuralı\nT ≥ 0,70 ve\nΔS > 0,04", fc="#E6FFFA", ec=C["green"], bold=True)
    for a in (3, 2, 1): arr(X[a] - 0.4, 28.5, X[a - 1] + W + 0.4, 28.5)
    box(X[0], 3, "Kabul: p = D(c, K̂)\nmetni anahtar yazar", fc="#F0FFF4", ec=C["green"])
    box(X[1], 3, "Ret: p₀ korunur,\ngerekçe kaydedilir", fc="#FFF5F5", ec=C["red"])
    arr(12, 22.6, 12, 14.4, "evet", 15, 17.5)
    arr(20, 22.6, 33, 14.4, "hayır", 29, 18.5)
    ax.plot([12, 12, 62], [2.6, -0.8, -0.8], color="#A0AEC0", lw=0.9, ls="--")
    arr(62, -0.8, 62, 22.6, c="#A0AEC0", ls="--")
    ax.text(63.5, 8, "kabulden sonra\nyeni tur (en çok 2–3)", fontsize=6.3, color="#4A5568", va="center")
    fig.savefig(os.path.join(OUT, "sekil1_akis.png"), bbox_inches="tight"); plt.close(fig)


def fig_e2():
    rows = rd("e2", "summary.csv")
    arms = [("legacy3", "v1 trigram (15 KB derlem)", C["gray"], "s"), ("kn3", "KN 3-gram", C["orange"], "^"),
            ("kn5", "KN 5-gram", C["blue"], "o"), ("kn5+dict+morph", "KN 5-gram + sözlük + biçimbilim", C["green"], "D")]
    fig, axs = plt.subplots(1, 2, figsize=(6.6, 2.7), sharey=True)
    for ax, v, ttl in ((axs[0], "substitution", "(a) Yerine koyma"), (axs[1], "playfair", "(b) Playfair")):
        Ls = sorted({int(r["length"]) for r in rows if r["variant"] == v})
        for arm, lab, col, mk in arms:
            rr = [next(x for x in rows if x["variant"] == v and int(x["length"]) == L and x["arm"] == arm) for L in Ls]
            y = [float(x["success"]) for x in rr]
            ax.fill_between(Ls, [float(x["ci_low"]) for x in rr], [float(x["ci_high"]) for x in rr], color=col, alpha=0.10, lw=0)
            ax.plot(Ls, y, color=col, marker=mk, ms=3.5, lw=1.4, label=lab)
        ax.set_title(ttl, fontsize=9, loc="left"); ax.set_xlabel("metin uzunluğu (harf)"); ax.set_xticks(Ls)
        ax.grid(axis="y", color="#E2E8F0", lw=0.6); ax.set_ylim(-0.02, 1.02)
    axs[0].set_ylabel("başarı oranı")
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=2, frameon=False, fontsize=7.5, bbox_to_anchor=(0.5, -0.12))
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "sekil2_kirici.png"), bbox_inches="tight"); plt.close(fig)


def fig_e4():
    rs = [r for r in rd("e4", "candidates_calibration.csv") + rd("e4", "candidates_test.csv") if r["status"] == "ok"]
    groups = [("Uydurma\n(halüsinasyon)", [float(r["T"]) for r in rs if r["hallucination"] == "True"], C["red"]),
              ("Zarar veren\ndüzeltme", [float(r["T"]) for r in rs if r["hallucination"] == "False" and r["label"] == "harms"], C["orange"]),
              ("Yardım eden\ndüzeltme", [float(r["T"]) for r in rs if r["hallucination"] == "False" and r["label"] == "helps"], C["green"])]
    rnd = random.Random(1)
    fig, ax = plt.subplots(figsize=(5.2, 2.7))
    for i, (lab, ys, col) in enumerate(groups):
        xs = [i + rnd.uniform(-0.18, 0.18) for _ in ys]
        ax.scatter(xs, ys, s=11, color=col, alpha=0.75, edgecolors="white", linewidths=0.4)
        ax.text(i, -0.17, f"n = {len(ys)}", ha="center", fontsize=7, color="#4A5568")
    ax.axhline(0.70, color="#2D3748", lw=0.9, ls="--"); ax.text(2.45, 0.715, "τ = 0,70", fontsize=7.5, ha="right")
    ax.set_xticks(range(3)); ax.set_xticklabels([g[0] for g in groups]); ax.set_ylim(-0.22, 1.05); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_ylabel("anahtar tutarlılığı T"); ax.grid(axis="y", color="#E2E8F0", lw=0.6)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "sekil3_tutarlilik.png"), bbox_inches="tight"); plt.close(fig)


def fig_e3():
    rows = rd("e3", "summary.csv")
    cells = [("substitution", "80", "Yerine koyma 80"), ("substitution", "100", "Yerine koyma 100"),
             ("vigenere", "30", "Vigenère 30"), ("playfair", "300", "Playfair 300")]
    conds = [("-", "baseline", "Çözücü", C["blue"]), ("gemini:gemini-flash-lite-latest", "alone", "LLM tek başına", C["red"]),
             ("gemini:gemini-flash-lite-latest", "plain_k1", "Çözücü + LLM (düz, k=1)", C["orange"]),
             ("gemini:gemini-flash-lite-latest", "marked_k3", "Çözücü + LLM (işaretli, top-3)", C["green"])]
    fig, ax = plt.subplots(figsize=(6.4, 2.8)); w = 0.2
    for j, (m, cond, lab, col) in enumerate(conds):
        ys, lo, hi = [], [], []
        for v, L, _ in cells:
            r = next(x for x in rows if x["model"] == m and x["variant"] == v and x["length"] == L and x["cond"] == cond)
            s = float(r["success"]); ys.append(s); lo.append(s - float(r["ci_low"])); hi.append(float(r["ci_high"]) - s)
        xs = [i + (j - 1.5) * w for i in range(len(cells))]
        ax.bar(xs, ys, w * 0.92, color=col, label=lab, yerr=[lo, hi], error_kw=dict(lw=0.7, capsize=1.6, ecolor="#4A5568"))
        for x, y in zip(xs, ys):
            if y == 0:
                ax.text(x, 0.015, "0", ha="center", fontsize=7, color=col, fontweight="bold")
    ax.set_xticks(range(len(cells))); ax.set_xticklabels([c[2] for c in cells]); ax.set_ylim(0, 1.0)
    ax.set_ylabel("başarı oranı (n = 20)"); ax.grid(axis="y", color="#E2E8F0", lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7.3, ncol=2, loc="upper center", bbox_to_anchor=(0.5, -0.13))
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "sekil4_llm.png"), bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_flow(); fig_e2(); fig_e4(); fig_e3(); print("ok")
