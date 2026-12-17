"""v2 tests: alphabets, ciphers, corpus splits, n-gram LM, solver, key fit, prompts, repair loop
(with a fake LLM), binary analyzer and the web API. Fast enough for CI (trigram models only);
tests that need the network, an API key or Ollama are marked `network`."""
import json
import random

import numpy as np
import pytest

import alphabet as alph
import ciphers
import morphology
import ngram
import scoring
import solver
from corpus import corpus as cp
from llm import providers
from repair import confidence, keyfit, loop, prompts

TEXT = ("Türkiye'nin en büyük şehirlerinden biri olan İstanbul, tarih boyunca birçok medeniyete ev sahipliği "
        "yapmıştır. Şehrin iki kıtayı birbirine bağlayan konumu ticaretin gelişmesini sağlamıştır.")


@pytest.fixture(scope="module")
def sc():
    return scoring.preset("kn3", "TR26")


# ------------------------------------------------------------ alphabets and ciphers

def test_alphabets():
    assert alph.TR26.m == 26 and alph.TR29.m == 29
    assert alph.TR26.clean("çığır İŞ") == "CIGIRIS"
    assert alph.TR29.clean("çığır İŞ") == "ÇIĞIRİŞ"
    assert alph.TR29.clean("Quiz Wax") == "KUİZVAKS"  # Q→K, W→V, X→KS
    for a in (alph.TR26, alph.TR29):
        x = a.to_numbers(TEXT)
        assert a.to_text(x) == a.clean(TEXT)


@pytest.mark.parametrize("a", [alph.TR26, alph.TR29], ids=["TR26", "TR29"])
@pytest.mark.parametrize("ctype", ciphers.CIPHER_TYPES)
def test_cipher_roundtrip(a, ctype):
    if not ciphers.supported(ctype, a.m):
        pytest.skip("Playfair needs a 5x5 square (TR26 only)")
    rnd = random.Random(1)
    x = a.to_numbers(TEXT)
    for _ in range(3):
        key = ciphers.random_key(ctype, a.m, rnd)
        c = ciphers.encrypt(x, ctype, key, a.m)
        assert len(c) == len(ciphers.canonical_plain(x, ctype, key, a.m))
        assert np.array_equal(ciphers.decrypt(c, ctype, key, a.m), ciphers.canonical_plain(x, ctype, key, a.m))


def test_beaufort_autokey_known_values():
    a = alph.TR26
    x = a.to_numbers("SALDIRI")
    k = a.to_numbers("KEY")
    b = ciphers.encrypt(x, "beaufort", k, 26)
    assert np.array_equal(ciphers.encrypt(b, "beaufort", k, 26), x)  # Beaufort is an involution
    ak = ciphers.encrypt(x, "autokey", k, 26)
    assert a.to_text(ak)[:3] == a.to_text((x[:3] + k) % 26)
    assert a.to_text(ak)[3] == a.to_text([(x[3] + x[0]) % 26])


def test_noise_rate():
    rnd = random.Random(2)
    x = np.arange(1000) % 26
    y = ciphers.add_noise(x, 0.05, 26, rnd)
    assert 930 <= len(y) <= 1000
    assert ciphers.add_noise(x, 0.0, 26, rnd).tolist() == x.tolist()


# ------------------------------------------------------------ corpus

def test_splits_have_no_document_leak():
    s = cp.splits()
    sets = {k: set(v) for k, v in s.items()}
    names = list(sets)
    for i, p in enumerate(names):
        for q in names[i + 1:]:
            assert not sets[p] & sets[q], (p, q)


def test_window_sampler_disjoint():
    smp = cp.WindowSampler("test", "TR26", seed=5)
    w1 = smp.sample(80, 40)
    w2 = smp.sample(120, 20)
    spans = [(w["doc_id"], w["start"], w["start"] + len(w["text"])) for w in w1 + w2]
    for i, (d, s, e) in enumerate(spans):
        for d2, s2, e2 in spans[i + 1:]:
            assert d != d2 or e <= s2 or e2 <= s


# ------------------------------------------------------------ language model, morphology

def test_kn_distribution_sums_to_one():
    lm = ngram.model("TR26", 3)
    ctx = alph.TR26.to_numbers("BI")
    probs = [np.exp(lm.position_logprobs(np.concatenate([ctx, [k]]))[-1]) for k in range(26)]
    assert abs(sum(probs) - 1) < 1e-3


def test_lm_prefers_turkish(sc):
    a = alph.TR26
    x = a.to_numbers(TEXT)
    shuffled = x.copy()
    np.random.default_rng(0).shuffle(shuffled)
    assert sc.fast(x) > sc.fast(shuffled) + 0.5


def test_morphology_harmony():
    a = alph.TR29
    good = morphology.harmony_break(a.to_numbers("EVLERİMİZDEN KİTAPLARIMIZDAN"), a)
    bad = morphology.harmony_break(a.to_numbers("EVLARIMIZDEN KİTAPLERİMİZDAN"), a)
    assert good < bad


# ------------------------------------------------------------ solver

@pytest.mark.parametrize("ctype", ["caesar", "affine", "vigenere"])
def test_solver_breaks_easy_cases(sc, ctype):
    a = alph.TR26
    x = a.to_numbers(TEXT)
    key = ciphers.random_key(ctype, 26, random.Random(3), (4, 5))
    s = solver.break_as(ciphers.encrypt(x, ctype, key, 26), ctype, sc)
    assert solver.accuracy(s.plain, x) >= 0.9


# ------------------------------------------------------------ key fit and repair loop

@pytest.mark.parametrize("ctype", ["caesar", "affine", "vigenere", "beaufort", "autokey", "substitution", "transposition"])
def test_keyfit_true_vs_random(sc, ctype):
    a = alph.TR26
    rnd = random.Random(4)
    x = a.to_numbers(TEXT)
    key = ciphers.random_key(ctype, 26, rnd, (3, 5))
    c = ciphers.encrypt(x, ctype, key, 26)
    good = keyfit.fit(ctype, c, x, sc)
    assert good.T >= 0.99
    assert np.array_equal(keyfit.apply(ctype, c, good, sc)[0], x)
    junk = np.array([rnd.randrange(26) for _ in x])
    assert keyfit.fit(ctype, c, junk, sc).T < 0.6


def test_prompts_marking_and_parsing():
    a = alph.TR26
    x = a.to_numbers("MERHABADUNYA")
    sus = np.zeros(len(x), bool)
    sus[[2, 5]] = True
    marked = prompts.marked_text(x, sus, a)
    assert len(marked) == len(x) and marked[2].islower() and marked[0].isupper()
    p = prompts.build(x, a, "marked", 3, sus, None)
    assert "MERHABADUNYA".lower()[2] in p.lower()
    ans = "1) MERHABADUNYA\n2) MERHABADUNIA\n3) MARHABADUNYA"
    assert prompts.parse_candidates(ans, len(x), a, 3) == ["MERHABADUNYA", "MERHABADUNIA", "MARHABADUNYA"]
    assert prompts.align_to("MERHABADUNYAX", "MERHABADUNYA") == "MERHABADUNYA"


def test_repair_loop_accepts_truth_and_rejects_hallucination(sc):
    a = alph.TR26
    rnd = random.Random(6)
    x = a.to_numbers(TEXT)
    key = ciphers.random_key("substitution", 26, rnd)
    c = ciphers.encrypt(x, "substitution", key, 26)
    # a damaged start: swap a few letters of the true decryption table
    d = np.empty(26, dtype=np.int64)
    d[np.asarray(key)] = np.arange(26)
    d[[0, 1]] = d[[1, 0]]
    d[[4, 9]] = d[[9, 4]]
    start = d[c]
    sol = solver.Solution("substitution", start, None, sc.full(start), {"decrypt_table": d})
    cfg = loop.RepairConfig(model="fake:x", mode="marked", k=1, rounds=2, threshold=0.6)
    good = loop.repair(c, "substitution", sol, sc, cfg, llm=lambda p: a.to_text(x))
    assert solver.accuracy(good["plain"], x) == 1.0 and good["changed"]
    noise = "".join(rnd.choice("AEIKLMNRST") for _ in x)
    bad = loop.repair(c, "substitution", sol, sc, cfg, llm=lambda p: noise)
    assert not bad["changed"] and np.array_equal(bad["plain"], start)


def test_confidence_shape(sc):
    a = alph.TR26
    x = a.to_numbers(TEXT)
    c = ciphers.encrypt(x, "vigenere", a.to_numbers("KALEM"), 26)
    sol = solver.break_as(c, "vigenere", sc)
    conf, _ = confidence.position_confidence(c, "vigenere", sol, sc)
    assert conf.shape == (len(c),) and (0 <= conf).all() and (conf <= 1).all()
    assert 0 < confidence.suspicious(conf).sum() <= len(c) // 2


def test_fake_provider_and_log(tmp_path, monkeypatch):
    monkeypatch.setattr(providers, "LOG_DIR", str(tmp_path))
    providers.register_fake("echo", lambda p: "CEVAP")
    r = providers.complete("soru", "fake:echo", experiment="t")
    assert r.status == "ok" and r.text == "CEVAP"
    lines = list(tmp_path.rglob("*.jsonl"))
    assert lines and json.loads(lines[0].read_text(encoding="utf-8").splitlines()[0])["prompt"] == "soru"


# ------------------------------------------------------------ binary analyzer

def test_binary_analyzer():
    import os
    import zlib

    import encrypt
    from binary import analyzer as B
    from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
    rows = b"".join((b"kayit:%03d|aktif|" % (i % 4)).ljust(32, b"_") for i in range(32))
    e = Cipher(algorithms.AES(os.urandom(32)), modes.ECB()).encryptor()
    assert B.analyze(e.update(rows) + e.finalize())["class"] == "aes_ecb"
    assert B.analyze(zlib.compress(b"abc" * 300))["class"] == "compressed"
    assert B.analyze("TWVyaGFiYSBkw7xueWEgbmFzxLFsc8SxbsSxeg==")["class"] == "encoding"
    p1, p2 = encrypt.encrypt_data(b"bir", "a"), encrypt.encrypt_data(b"iki", "a")
    assert B.analyze_many([p1, p2])["verdict"] == "Nonce tekrarı YOK"
    reused = p1[:4 + 16 + 12] + p2[4 + 16 + 12:]  # same salt and nonce as p1
    assert B.analyze_many([p1, reused])["verdict"] == "Nonce tekrarı VAR"


# ------------------------------------------------------------ web API

@pytest.fixture(scope="module")
def client():
    import web
    web.app.testing = True
    return web.app.test_client()


def test_web_binary(client):
    r = client.post("/api/binary", json={"demo": "ecb"})
    assert r.status_code == 200 and r.get_json()["class"] == "aes_ecb"


@pytest.mark.slow
def test_web_analyze(client):
    a = alph.TR26
    c = a.to_text(ciphers.encrypt(a.to_numbers(TEXT), "vigenere", a.to_numbers("KALEM"), 26))
    r = client.post("/api/analyze", json={"text": c, "model": "demo", "truth": TEXT})
    j = r.get_json()
    assert r.status_code == 200 and j["type"] == "vigenere" and j["final"]["accuracy"] >= 0.9


@pytest.mark.network
def test_ollama_answers():
    r = providers.complete("Merhaba de.", "ollama:qwen2.5:3b", max_tokens=10, timeout=120, experiment="test")
    assert r.status == "ok"
