"""Build the v2 Turkish corpus from openly licensed Wikimedia projects.

Domains (in-domain, split train / calibration / test BY DOCUMENT, see corpus.py):
  ansiklopedi : Turkish Wikipedia, random articles                     (CC BY-SA 4.0)
  teknik      : Turkish Wikipedia, science / technology categories     (CC BY-SA 4.0)
  tarih       : Turkish Wikipedia history categories + Nutuk (Vikikaynak, public domain)
  haber       : Turkish Wikinews, random articles                      (CC BY 2.5)
  edebiyat    : Vikikaynak, Ömer Seyfettin stories, folk tales         (public domain)
Out-of-domain (never used for training or tuning):
  ood_eski    : Vikikaynak, Servet-i Fünun / early Republic poetry (Cenab Şahabeddin, M. Âkif, M. E. Yurdakul)
  ood_teknik  : Vikikitap programming books (C#, C++)                  (CC BY-SA 4.0)

Pages are fetched 50 at a time as wikitext (generator + revisions) and converted to plain text
here, which keeps the number of API requests small; requests are sequential, honour
Retry-After and carry a descriptive User-Agent (Wikimedia API etiquette).

Output: src/data/corpus/corpus.jsonl, one JSON object per document:
  {doc_id, domain, source, title, url, license, text}
Run:  python src/corpus/build_corpus.py [--scale 1.0]
"""
import argparse
import html
import json
import os
import random
import re
import sys
import time

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from alphabet import TR29  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(os.path.dirname(HERE), "data", "corpus")
OUT = os.path.join(OUT_DIR, "corpus.jsonl")
UA = "TurkceSifreAnalizi/2.0 (educational cryptanalysis research; python-requests)"
DELAY = 1.0

LICENSE = {"tr.wikipedia.org": "CC BY-SA 4.0", "tr.wikinews.org": "CC BY 2.5",
           "tr.wikisource.org": "Kamu malı (public domain)", "tr.wikibooks.org": "CC BY-SA 4.0"}

# Letter targets per domain (TR29 letters after cleaning)
TARGETS = {"ansiklopedi": 200_000, "teknik": 120_000, "tarih": 130_000, "haber": 150_000,
           "edebiyat": 150_000, "ood_eski": 20_000, "ood_teknik": 20_000}

WP_TECH_CATS = ["Bilgisayar bilimi", "Fizik", "Kimya", "Elektronik", "Mühendislik", "Biyoloji",
                "Matematik", "Yazılım", "Astronomi", "Tıp", "Kriptografi", "Programlama dilleri",
                "Genetik", "Jeoloji", "Telekomünikasyon", "Yapay zekâ"]
WP_HIST_CATS = ["Osmanlı İmparatorluğu tarihi", "Türkiye tarihi", "Selçuklu İmparatorluğu", "Antik Yunan",
                "Roma İmparatorluğu", "Birinci Dünya Savaşı", "Türk Kurtuluş Savaşı", "Orta Çağ",
                "İkinci Dünya Savaşı", "Osmanlı padişahları", "Bizans İmparatorluğu"]
WS_LIT_CATS = ["Ömer Seyfettin hikayeleri", "Türkü hikâyeleri", "Nasreddin Hoca fıkraları", "Hikâyeler"]
WS_OOD_CATS = ["Cenab Şahabeddin şiirleri", "Mehmet Âkif Ersoy şiirleri", "Mehmet Emin Yurdakul şiirleri"]
WB_OOD_CATS = ["C Sharp Programlama Dili", "C++"]

STOP_SECTIONS = re.compile(r"^\s*=*\s*(Kaynakça|Kaynaklar|Dış bağlantılar|Ayrıca bakınız|Notlar|Dipnotlar|"
                           r"Ek okumalar|Konuyla ilgili yayınlar|Ayrıca bakın)\s*=*\s*$", re.I | re.M)

session = requests.Session()
session.headers["User-Agent"] = UA


def api(host: str, **params) -> dict:
    params.setdefault("format", "json")
    params.setdefault("formatversion", 2)
    for attempt in range(8):
        try:
            r = session.get(f"https://{host}/w/api.php", params=params, timeout=60)
            if r.status_code == 429:
                wait = int(r.headers.get("retry-after", "10") or 10) + 5 * attempt
                print(f"  429 from {host}, waiting {wait}s", flush=True)
                time.sleep(wait)
                continue
            r.raise_for_status()
            time.sleep(DELAY)
            return r.json()
        except (requests.RequestException, ValueError):
            time.sleep(3 * (attempt + 1))
    return {}


# ------------------------------------------------------------------ wikitext -> text

def _strip_nested(text: str, open_: str, close: str) -> str:
    out, depth, i = [], 0, 0
    while i < len(text):
        if text.startswith(open_, i):
            depth += 1
            i += len(open_)
        elif text.startswith(close, i) and depth:
            depth -= 1
            i += len(close)
        else:
            if not depth:
                out.append(text[i])
            i += 1
    return "".join(out)


def wikitext_to_text(w: str) -> str:
    w = re.sub(r"<!--.*?-->", "", w, flags=re.S)
    w = re.sub(r"<ref[^>/]*/>", "", w)
    w = re.sub(r"<ref[^>]*>.*?</ref>", "", w, flags=re.S | re.I)
    w = re.sub(r"<(math|code|source|syntaxhighlight|pre|gallery|timeline|score)[^>]*>.*?</\1>", " ", w, flags=re.S | re.I)
    w = _strip_nested(w, "{{", "}}")
    w = _strip_nested(w, "{|", "|}")
    w = re.sub(r"\[\[(?:Dosya|Resim|File|Image|Kategori|Category)\s*:[^\[\]]*(?:\[\[[^\]]*\]\][^\[\]]*)*\]\]", "", w, flags=re.I)
    w = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", w)
    w = re.sub(r"\[https?://\S+\s([^\]]*)\]", r"\1", w)
    w = re.sub(r"\[https?://\S+\]", "", w)
    w = re.sub(r"'{2,}", "", w)
    w = re.sub(r"<[^>]+>", "", w)
    w = re.sub(r"^[*#:;]+\s*", "", w, flags=re.M)
    w = re.sub(r"__[A-ZÇĞİÖŞÜ]+__", "", w)
    return html.unescape(w)


def clean_document(text: str, min_line: int = 40) -> str:
    """Cut reference sections, drop short lines (headings, lists, captions), normalise space."""
    m = STOP_SECTIONS.search(text)
    if m:
        text = text[:m.start()]
    paras = []
    for line in text.splitlines():
        if line.strip().startswith("="):
            continue  # heading
        line = re.sub(r"\s+", " ", line).strip()
        if len(line) < min_line:
            continue
        letters = sum(ch.isalpha() for ch in line)
        if letters / max(1, len(line)) < 0.6:  # tables, numbers, code
            continue
        paras.append(line)
    return "\n".join(paras)


# ------------------------------------------------------------------ batched fetching

def pages(host: str, generator: dict, max_batches: int = 40):
    """Yield (title, wikitext) for pages produced by a MediaWiki generator, 50 per request."""
    cont = {}
    for _ in range(max_batches):
        j = api(host, action="query", prop="revisions", rvprop="content", rvslots="main",
                **generator, **cont)
        for p in j.get("query", {}).get("pages", []):
            revs = p.get("revisions") or []
            if p.get("ns", 0) == 0 and revs:
                yield p["title"], revs[0].get("slots", {}).get("main", {}).get("content", "")
        if "continue" not in j:
            return
        cont = {k: v for k, v in j["continue"].items()}


def subcategories(host: str, cat: str, limit: int = 30) -> list[str]:
    j = api(host, action="query", list="categorymembers", cmtitle=f"Kategori:{cat}",
            cmtype="subcat", cmlimit=limit)
    return [m["title"].split(":", 1)[1] for m in j.get("query", {}).get("categorymembers", [])]


def cat_gen(cat: str) -> dict:
    return {"generator": "categorymembers", "gcmtitle": f"Kategori:{cat}", "gcmtype": "page", "gcmlimit": 50}


def rand_gen() -> dict:
    return {"generator": "random", "grnnamespace": 0, "grnlimit": 50}


def shingles(text: str, k: int = 8) -> set:
    s = TR29.clean(text)
    return {s[i:i + k] for i in range(0, max(0, len(s) - k + 1), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=1.0, help="multiply letter targets (0.05 = quick)")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--max-letters-per-doc", type=int, default=6_000)
    args = ap.parse_args()
    rnd = random.Random(args.seed)
    os.makedirs(OUT_DIR, exist_ok=True)

    docs, sigs, seen = [], [], set()
    counts = {d: 0 for d in TARGETS}

    def full(domain):
        return counts[domain] >= TARGETS[domain] * args.scale

    def add(domain, host, title, wikitext, min_letters=600, min_line=40):
        if (host, title) in seen or full(domain) or wikitext.lstrip().upper().startswith("#YÖNLENDİRME") \
                or wikitext.lstrip().upper().startswith("#REDIRECT"):
            return
        seen.add((host, title))
        text = clean_document(wikitext_to_text(wikitext), min_line)
        out, n = [], 0  # cap very long documents at a paragraph boundary
        for p in text.split("\n"):
            k = len(TR29.clean(p))
            if n + k > args.max_letters_per_doc and out:
                break
            out.append(p)
            n += k
        text = "\n".join(out)
        if n < min_letters:
            return
        sig = shingles(text)
        for other in sigs:  # near-duplicate removal (Jaccard of letter 8-grams)
            if sig and other and len(sig & other) / len(sig | other) > 0.5:
                return
        sigs.append(sig)
        doc_id = f"{domain}-{sum(d['domain'] == domain for d in docs):04d}"
        docs.append({"doc_id": doc_id, "domain": domain, "source": host, "title": title,
                     "url": f"https://{host}/wiki/{title.replace(' ', '_')}",
                     "license": LICENSE[host], "text": text})
        counts[domain] += n
        print(f"{domain:12s} {counts[domain]:7d}/{int(TARGETS[domain] * args.scale)}  {title[:60]}", flush=True)

    def from_categories(domain, host, cats, depth=1, per_cat=3, min_letters=1500, min_line=40):
        queue = list(cats)
        rnd.shuffle(queue)
        expanded = []
        for c in queue:
            expanded.append(c)
            if depth:
                subs = subcategories(host, c)
                rnd.shuffle(subs)
                expanded += subs[:6]
        for c in expanded:
            if full(domain):
                return
            for title, wt in pages(host, cat_gen(c), max_batches=per_cat):
                add(domain, host, title, wt, min_letters, min_line)
                if full(domain):
                    return

    def from_random(domain, host, min_letters, max_batches=200):
        for title, wt in pages(host, rand_gen(), max_batches=1):
            add(domain, host, title, wt, min_letters)
        for _ in range(max_batches):
            if full(domain):
                return
            for title, wt in pages(host, rand_gen(), max_batches=1):
                add(domain, host, title, wt, min_letters)

    # edebiyat (Vikikaynak, public domain)
    from_categories("edebiyat", "tr.wikisource.org", WS_LIT_CATS, depth=1, per_cat=4, min_letters=400, min_line=25)
    # tarih: Nutuk (Vikikaynak) up to 40% of the target, then Wikipedia history categories
    saved = TARGETS["tarih"]
    TARGETS["tarih"] = int(saved * 0.4)
    for title, wt in pages("tr.wikisource.org", {"generator": "allpages", "gapprefix": "Nutuk/", "gaplimit": 50}, 3):
        add("tarih", "tr.wikisource.org", title, wt, 600)
    TARGETS["tarih"] = saved
    from_categories("tarih", "tr.wikipedia.org", WP_HIST_CATS, depth=1, per_cat=1)
    # teknik (Wikipedia science / technology)
    from_categories("teknik", "tr.wikipedia.org", WP_TECH_CATS, depth=1, per_cat=1)
    # haber (Wikinews), ansiklopedi (Wikipedia random)
    from_random("haber", "tr.wikinews.org", 500)
    from_random("ansiklopedi", "tr.wikipedia.org", 2000)
    # out-of-domain
    from_categories("ood_eski", "tr.wikisource.org", WS_OOD_CATS, depth=0, per_cat=3, min_letters=250, min_line=15)
    from_categories("ood_teknik", "tr.wikibooks.org", WB_OOD_CATS, depth=0, per_cat=3, min_letters=500)

    with open(OUT, "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    print("Letters per domain:", counts)
    print(f"{len(docs)} documents -> {OUT}")


if __name__ == "__main__":
    main()
