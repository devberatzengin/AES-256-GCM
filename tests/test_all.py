import os
import unittest

import classic
import encrypt


class Tests(unittest.TestCase):
    def test_caesar(self):
        self.assertEqual(classic.caesar_decrypt(classic.caesar_encrypt("Merhaba Dunya", 5), 5), "MERHABADUNYA")

    def test_vigenere(self):
        s = classic.vigenere_encrypt("ATTACKATDAWN", "LEMON")
        self.assertEqual(s, "LXFOPVEFRNHR")  # known test vector
        self.assertEqual(classic.vigenere_decrypt(s, "LEMON"), "ATTACKATDAWN")

    def test_caesar_break(self):
        text = "it was the best of times it was the worst of times " * 5
        k, _ = classic.caesar_break(classic.caesar_encrypt(text, 9))
        self.assertEqual(k, 9)

    def test_caesar_break_turkish(self):
        text = ("Bilgisayar mühendisliği öğrencileri bu dönem şifreleme sistemleri üzerine "
                "bir proje hazırladılar ve yanlış parola girildiğinde çözme reddediliyor. ") * 3
        k, _ = classic.caesar_break(classic.caesar_encrypt(text, 17), lang="tr")
        self.assertEqual(k, 17)

    def test_vigenere_break(self):
        from benchmark import UZUN_EN, UZUN_TR  # non-repeating long texts
        for text, true_key in [(UZUN_EN, "SECRET"), (UZUN_TR, "ANAHTAR")]:
            key, solved = classic.vigenere_break(classic.vigenere_encrypt(text, true_key))
            self.assertEqual(key, true_key)
            self.assertEqual(solved, classic.clean(text))

    def test_aes_round_trip(self):
        data = os.urandom(5000)
        self.assertEqual(encrypt.decrypt_data(encrypt.encrypt_data(data, "abc123"), "abc123"), data)

    def test_wrong_password(self):
        packet = encrypt.encrypt_data(b"gizli", "dogru")
        with self.assertRaises(ValueError):
            encrypt.decrypt_data(packet, "yanlis")

    def test_modified_file(self):
        packet = bytearray(encrypt.encrypt_data(b"gizli mesaj", "p"))
        packet[-1] ^= 1  # flip one bit
        with self.assertRaises(ValueError):
            encrypt.decrypt_data(bytes(packet), "p")

    def test_same_data_different_output(self):
        self.assertNotEqual(encrypt.encrypt_data(b"x", "p"), encrypt.encrypt_data(b"x", "p"))

    # --- Turkish auto breaker ---
    def test_transposition_test_vector(self):
        c = classic.transposition_encrypt("WEAREDISCOVEREDFLEEATONCE", "ZEBRAS")
        self.assertEqual(c, "EVLNACDTESEAROFODEECWIREE")  # known test vector
        self.assertEqual(classic.transposition_decrypt(c, "ZEBRAS"), "WEAREDISCOVEREDFLEEATONCE")

    def test_substitution_round_trip(self):
        key = "QWERTYUIOPASDFGHJKLZXCVBNM"
        self.assertEqual(classic.substitution_decrypt(classic.substitution_encrypt("Merhaba dünya", key), key),
                         "MERHABADUNYA")

    def test_auto_breaker_all_types(self):
        import random
        import breaker
        import language_model
        rnd = random.Random(5)
        text = language_model.test_text()[:400]  # text not in the model or the classifier
        for ctype in breaker.TYPES:
            c = breaker.encrypt_type(text, ctype, breaker.random_key(ctype, rnd))
            result = breaker.auto_break(c)
            plaintext = result["plaintext"]
            aligned = max(sum(a == b for a, b in zip(plaintext[s:] + plaintext[:s], text)) for s in range(-7, 8))
            if ctype in breaker.MONO:
                # Monoalphabetic ciphers may be confused with each other; the plaintext must be correct.
                self.assertIn(result["type"], breaker.MONO)
                self.assertGreaterEqual(aligned / len(text), 0.9, ctype)
            elif ctype == "playfair":
                # Playfair is recognized; breaking is unreliable with the small Turkish corpus (see the paper).
                self.assertEqual(result["type"], "playfair")
            else:
                self.assertEqual(result["type"], ctype)
                self.assertGreaterEqual(aligned / len(text), 0.9, ctype)

    def test_playfair_round_trip(self):
        c = classic.playfair_encrypt("HIDETHEGOLDINTHETREESTUMP", "PLAYFAIREXAMPLE")
        self.assertEqual(c, "BMODZBXDNABEKUDMUIXMMOUVIF")  # known test vector
        dec = classic.playfair_decrypt(c, "PLAYFAIREXAMPLE")
        self.assertTrue(dec.startswith("HIDETHEGOLD"))

    def test_affine_atbash_rot13(self):
        self.assertEqual(classic.affine_decrypt(classic.affine_encrypt("Deneme", 5, 8), 5, 8), "DENEME")
        self.assertEqual(classic.affine_encrypt("ABC", 25, 25), "ZYX")   # Atbash
        self.assertEqual(classic.affine_encrypt("HELLO", 1, 13), "URYYB")  # ROT13

    def test_format_recognition(self):
        import base64
        import hashlib
        import breaker
        b64 = base64.b64encode("Merhaba dünya".encode()).decode()
        self.assertEqual(breaker.auto_break(b64)["format"], "base64")
        self.assertEqual(breaker.auto_break(b64)["plaintext"], "Merhaba dünya")
        self.assertEqual(breaker.auto_break("Test".encode().hex())["format"], "hex")
        jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjMifQ.imza"
        self.assertEqual(breaker.auto_break(jwt)["format"], "jwt")
        sha = hashlib.sha256(b"parola").hexdigest()
        r = breaker.auto_break(sha)
        self.assertEqual(r["format"], "hash")
        self.assertFalse(r["decodable"])
        # a classic cipher must not be caught by the format layer
        import language_model
        c = classic.caesar_encrypt(language_model.test_text()[:200], 5)
        self.assertEqual(breaker.auto_break(c)["layer"], "classic")

    def test_aes_weak_password_dictionary(self):
        import breaker
        packet = encrypt.encrypt_data("gizli rapor".encode(), "galatasaray")
        result = breaker.auto_break(packet.hex())
        self.assertEqual(result["type"], "aes")
        self.assertTrue(result["attack"]["found"])
        self.assertEqual(result["attack"]["plaintext"], "gizli rapor")

    def test_confidence_accept_solvable(self):
        import breaker, language_model
        m = language_model.test_text()[:200]
        r = breaker.auto_break(classic.caesar_encrypt(m, 7), aes_attack=False)
        self.assertTrue(r["accepted"])
        self.assertGreater(r["confidence"], 0.5)
        self.assertNotIn("reject_reason", r)

    def test_confidence_reject_garbage(self):
        import random
        import breaker
        garbage = "".join(random.Random(3).choice(classic.ALPHABET) for _ in range(150))
        r = breaker.auto_break(garbage, aes_attack=False)
        self.assertFalse(r["accepted"])
        self.assertLess(r["confidence"], 0.5)
        self.assertIn("reject_reason", r)
        self.assertIn("plaintext", r)  # the most likely guess is still returned

    def test_scanner_detectors(self):
        import secret_scanner
        text = ('AWS_KEY=AKIAIOSFODNN7EXAMPLE\n'
                'DB="postgres://u:gizliParola@h:5432/db"\n'
                'password = "hunter2parola"\n'
                'jwt=eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.abc\n'
                'md5=5f4dcc3b5aa765d61d8327deb882cf99\n'
                'temiz satir sir yok')
        b = secret_scanner.scan_text(text)
        types = {x["type"] for x in b}
        self.assertIn("AWS erişim anahtarı", types)
        self.assertIn("JWT", types)
        self.assertTrue(any("MD5" in t for t in types))
        self.assertTrue(any(x["type"].startswith("Bağlantı") for x in b))
        self.assertTrue(any(x["type"].startswith("Kod içinde") for x in b))
        # high severity sorts to the top
        self.assertEqual(b[0]["severity"], "yuksek")

    def test_scanner_masking(self):
        import secret_scanner
        b = secret_scanner.scan_text("AWS_KEY=AKIAIOSFODNN7EXAMPLE")
        self.assertEqual(len(b), 1)
        # the raw secret must not appear in the output
        self.assertNotIn("AKIAIOSFODNN7EXAMPLE", b[0]["evidence"])
        self.assertIn("***", b[0]["evidence"])

    def test_scanner_clean(self):
        import secret_scanner
        self.assertEqual(secret_scanner.scan_text("merhaba dunya\nsiradan bir metin"), [])

    def test_hash_identify_and_crack(self):
        import hashlib, hashes, breaker
        p = breaker.passwords()[0]
        for algo, name in [("md5", "MD5"), ("sha1", "SHA-1"), ("sha256", "SHA-256")]:
            r = hashes.crack(hashlib.new(algo, p.encode()).hexdigest())
            self.assertIn(name, r["names"])
            self.assertTrue(r["found"])
            self.assertEqual(r["password"], p)

    def test_hash_unrecognized_and_not_found(self):
        import hashlib, hashes
        self.assertFalse(hashes.identify("xyz")["valid"])
        r = hashes.crack(hashlib.sha256(b"cokOlmayanParola!42").hexdigest())
        self.assertTrue(r["valid"])
        self.assertFalse(r["found"])

    def test_hash_custom_wordlist(self):
        import hashlib, hashes
        r = hashes.crack(hashlib.md5(b"ozelparola").hexdigest(), wordlist=["yanlis", "ozelparola"])
        self.assertTrue(r["found"])
        self.assertEqual(r["password"], "ozelparola")

    def test_kasiski_friedman(self):
        from benchmark import UZUN_TR
        for key in ["KOD", "GIZLI", "ANAHTAR"]:
            a = classic.vigenere_length_analysis(classic.vigenere_encrypt(UZUN_TR, key))
            self.assertEqual(a["kasiski_best"], len(key))
            self.assertGreater(a["friedman"], 0)
        self.assertGreater(classic.KP_TR, classic.KR)  # language kappa_p > random kappa_r

    def test_layers_chain(self):
        import base64, layers, language_model
        P = language_model.test_text()[:160]
        # hex <- base64 <- Turkish
        l = base64.b64encode(P.encode()).decode().encode().hex()
        r = layers.decode_layered(l)
        self.assertTrue(r["done"])
        self.assertEqual(r["solved_layers"], 2)
        self.assertEqual(classic.clean(r["result"]), classic.clean(P))

    def test_layers_cipher_chain(self):
        import base64, layers, language_model
        P = language_model.test_text()[:160]
        # base64 <- Caesar <- Turkish
        c = base64.b64encode(classic.caesar_encrypt(P, 7).encode()).decode()
        r = layers.decode_layered(c)
        self.assertTrue(r["done"])
        self.assertTrue(any(k["status"] == "kırıldı" for k in r["layers"]))

    def test_layers_stops(self):
        import layers
        r = layers.decode_layered("!!!...bu tanınmaz...!!!")
        self.assertFalse(r["done"])

    def test_nbest_ordering_and_correct(self):
        import breaker, language_model
        P = language_model.test_text()[:200]
        r = breaker.nbest(classic.caesar_encrypt(P, 7), n=3)
        self.assertEqual(r["layer"], "classic")
        self.assertLessEqual(len(r["candidates"]), 3)
        scores = [a["rank_score"] for a in r["candidates"]]
        # descending by language score (with the overfitting penalty for 25-parameter ciphers)
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(classic.clean(r["candidates"][0]["plaintext"]), classic.clean(P))
        self.assertTrue(r["candidates"][0]["accepted"])

    def test_nbest_format_single_candidate(self):
        import base64, breaker
        r = breaker.nbest(base64.b64encode("Merhaba dünya".encode()).decode())
        self.assertEqual(r["layer"], "format")
        self.assertEqual(len(r["candidates"]), 1)

    def test_nbest_short_text_error(self):
        import breaker
        with self.assertRaises(ValueError):
            breaker.nbest("KISA")

    # ---- hybrid loop (breaker + LLM repair); fake LLMs, no network ----

    def _repair_case(self, ctype, key, n):
        import breaker
        import language_model
        p = language_model.test_text()[200:200 + n]
        return p, breaker.encrypt_type(p, ctype, key)

    def test_repair_vigenere_perfect_llm(self):
        import llm_repair
        p, c = self._repair_case("vigenere", "KALEM", 45)
        wrong = classic.vigenere_decrypt(c, "KALEN")  # one key letter wrong: 80% correct
        r = llm_repair.repair_loop(c, "vigenere", wrong, llm=lambda prompt: p)
        self.assertEqual(r["plaintext"], p)
        self.assertEqual(r["key"], "KALEM")

    def test_repair_vigenere_noisy_llm_still_finds_key(self):
        import llm_repair
        p, c = self._repair_case("vigenere", "KALEM", 60)
        wrong = classic.vigenere_decrypt(c, "KALEN")
        noisy = "".join("A" if i % 6 == 0 else ch for i, ch in enumerate(p))  # LLM gets 1 in 6 letters wrong
        r = llm_repair.repair_loop(c, "vigenere", wrong, llm=lambda prompt: noisy, rounds=1)
        self.assertEqual(r["key"], "KALEM")
        self.assertEqual(r["plaintext"], p)  # the key, not the LLM text, decides the output

    def test_repair_rejects_invented_text(self):
        import language_model
        import llm_repair
        p, c = self._repair_case("vigenere", "KALEM", 60)
        wrong = classic.vigenere_decrypt(c, "KALEN")
        invented = language_model.training_text()[500:560]  # fluent Turkish, but not this message
        r = llm_repair.repair_loop(c, "vigenere", wrong, llm=lambda prompt: invented)
        self.assertFalse(r["changed"])
        self.assertEqual(r["plaintext"], wrong)

    def test_repair_rejects_wrong_length(self):
        import llm_repair
        p, c = self._repair_case("vigenere", "KALEM", 45)
        wrong = classic.vigenere_decrypt(c, "KALEN")
        r = llm_repair.repair_loop(c, "vigenere", wrong, llm=lambda prompt: p[:-3])
        self.assertFalse(r["changed"])

    def test_repair_substitution_locks_and_solves(self):
        import llm_repair
        key = "QWERTYUIOPASDFGHJKLZXCVBNM"
        p, c = self._repair_case("substitution", key, 120)
        import breaker
        r = llm_repair.repair_loop(c, "substitution", classic.substitution_decrypt(c, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
                                   llm=lambda prompt: p)
        self.assertTrue(r["changed"])
        self.assertGreaterEqual(sum(a == b for a, b in zip(r["plaintext"], p)) / len(p), 0.9)

    def test_repair_unsupported_type_unchanged(self):
        import llm_repair
        r = llm_repair.repair_loop("ABCDEF", "playfair", "XYZXYZ", llm=lambda prompt: "AAAAAA")
        self.assertFalse(r["changed"])
        self.assertEqual(r["plaintext"], "XYZXYZ")


    def test_repair_break_substitution_fallback(self):
        # the breaker called a substitution "affine": the substitution candidate is also repaired
        import llm_repair
        p, c = self._repair_case("substitution", "QWERTYUIOPASDFGHJKLZXCVBNM", 150)
        r = llm_repair.repair_break(c, "affine", "X" * len(p), llm=lambda prompt: p)
        self.assertEqual(r["tried"], ["substitution"])
        self.assertTrue(r["changed"])
        self.assertEqual(r["type"], "substitution")
        self.assertGreaterEqual(sum(a == b for a, b in zip(r["plaintext"], p)) / len(p), 0.9)

    def test_repair_break_keeps_breaker_answer_when_nothing_accepted(self):
        import language_model
        import llm_repair
        p, c = self._repair_case("substitution", "QWERTYUIOPASDFGHJKLZXCVBNM", 150)
        invented = language_model.training_text()[800:950]
        r = llm_repair.repair_break(c, "playfair", "B" * len(p), llm=lambda prompt: invented)
        self.assertFalse(r["changed"])
        self.assertEqual(r["plaintext"], "B" * len(p))
        self.assertEqual(r["type"], "playfair")


if __name__ == "__main__":
    unittest.main(verbosity=2)
