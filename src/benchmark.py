"""Comparison of classic and modern encryption -> results.csv + comparison.png

Measures: (1) encryption speed, (2) key space, (3) breakability by frequency analysis.

Note: on the AES side two times are measured separately:
  - pbkdf2_s  : deriving the key from the password (independent of text size, deliberately slow)
  - aes_gcm_s : only AES-256-GCM encryption (with a ready key)
So the "AES is slow" misconception does not arise; the slow part is PBKDF2.
"""
import csv
import math
import os
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

import classic
import encrypt
OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")

# Natural English text (long, repeated so that frequency analysis is meaningful)
SAMPLE = ("It was the best of times it was the worst of times it was the age of wisdom "
          "it was the age of foolishness it was the epoch of belief it was the epoch of incredulity "
          "it was the season of light it was the season of darkness it was the spring of hope "
          "it was the winter of despair we had everything before us we had nothing before us ")

# Natural Turkish text (to show Turkish frequency analysis)
SAMPLE_TR = ("Bilgisayar mühendisliği öğrencileri bu dönem şifreleme sistemleri üzerine bir proje "
             "hazırladılar. Proje dosyaları parola ile korunuyor ve yanlış parola girildiğinde çözme "
             "işlemi reddediliyor. Klasik yöntemler tarihsel olarak önemlidir ancak günümüzde birkaç "
             "saniye içinde kırılabilir. Modern şifreleme ise hem gizlilik hem bütünlük sağlar. ")

# NON-REPEATING long texts for Vigenere breaking. Repeating the same paragraph adds an
# artificial period to the text and misleads the key-length estimate (IoC spikes at all divisors).
UZUN_EN = ("Encryption protects information by transforming readable data into a form that only "
           "authorized parties can reverse. Early ciphers such as the shift cipher replaced every letter "
           "with another letter a fixed distance away in the alphabet, which made them easy to use by hand "
           "but also easy to break. A patient analyst only needed to count how often each symbol appeared "
           "and compare those counts with the usual frequencies of the language. Polyalphabetic ciphers "
           "tried to hide these patterns by changing the shift for every position according to a secret "
           "keyword. For several centuries people believed this method could not be broken, yet once the "
           "length of the keyword is known the message splits into separate columns, and each column "
           "behaves like a simple shift cipher again. Modern block ciphers follow a completely different "
           "design. They mix and substitute bits over many rounds so that changing one bit of the key or "
           "the input changes about half of the output, leaving no statistical trace for an attacker.")
UZUN_TR = ("Şifreleme, okunabilir bilgiyi yalnızca yetkili kişilerin geri çevirebileceği bir biçime "
           "dönüştürerek verileri korur. Eski dönemlerde kullanılan kaydırma yöntemleri her harfi alfabede "
           "belirli bir uzaklıktaki başka bir harfle değiştirirdi. Bu yöntemler elle kolayca uygulanabiliyordu "
           "fakat kırılmaları da bir o kadar kolaydı. Sabırlı bir çözümleyici her harfin metinde kaç kez "
           "geçtiğini sayar ve bu sayıları dilin bilinen harf sıklıklarıyla karşılaştırırdı. Çok alfabeli "
           "yöntemler gizli bir anahtar kelimeye göre her konumda farklı bir kaydırma kullanarak bu izleri "
           "saklamaya çalıştı. Uzun yıllar boyunca bu yöntemin kırılamayacağı düşünüldü. Ancak anahtar "
           "kelimenin uzunluğu bulunduğunda metin ayrı sütunlara bölünür ve her sütun yeniden basit bir "
           "kaydırma şifresi gibi davranır. Günümüzdeki blok şifreleri tamamen farklı bir tasarıma sahiptir. "
           "Bitleri birçok tur boyunca karıştırır ve yer değiştirir, böylece anahtarın tek bir biti "
           "değiştiğinde çıktının yaklaşık yarısı değişir ve saldırgana istatistiksel bir iz kalmaz.")


def timed(fn, reps=3):
    best = float("inf")
    for _ in range(reps):
        t = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - t)
    return best


def main():
    os.makedirs(OUTPUT, exist_ok=True)
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    key = encrypt.derive_key("parola", os.urandom(encrypt.SALT_LEN))
    aes = AESGCM(key)
    nonce = os.urandom(encrypt.NONCE_LEN)  # speed measurement only; real use picks a fresh nonce each time

    rows = []
    for size in sizes:
        text = (SAMPLE * (size // len(SAMPLE) + 1))[:size]
        data = text.encode()
        rows.append({
            "size_chars": size,
            "caesar_s": timed(lambda: classic.caesar_encrypt(text, 7)),
            "vigenere_s": timed(lambda: classic.vigenere_encrypt(text, "KEY")),
            "aes_gcm_s": timed(lambda: aes.encrypt(nonce, data, encrypt.MAGIC), reps=10),
            "pbkdf2_s": timed(lambda: encrypt.derive_key("parola", b"\0" * encrypt.SALT_LEN)),
        })

    # Key space (bits). An AES key is 256 bits, but when derived from a password the
    # real security is limited by the password's entropy.
    key_space = {
        "Sezar": math.log2(26),
        "Vigenere\n(6 harf)": 6 * math.log2(26),
        "Parola\n(8 küçük harf)": 8 * math.log2(26),
        "Parola\n(12 karakter,\n94 sembol)": 12 * math.log2(94),
        "AES-256\nanahtarı": 256,
    }

    # Breakability: can the key be found without knowing it?
    caesar_en, _ = classic.caesar_break(classic.caesar_encrypt(SAMPLE * 2, 11))
    caesar_tr, _ = classic.caesar_break(classic.caesar_encrypt(SAMPLE_TR, 11))
    vig_en, _ = classic.vigenere_break(classic.vigenere_encrypt(UZUN_EN, "SECRET"))
    vig_tr, _ = classic.vigenere_break(classic.vigenere_encrypt(UZUN_TR, "ANAHTAR"))
    print(f"Caesar (EN)    true key=11      found={caesar_en}")
    print(f"Caesar (TR)    true key=11      found={caesar_tr}")
    print(f"Vigenere (EN)  true key=SECRET  found={vig_en}")
    print(f"Vigenere (TR)  true key=ANAHTAR found={vig_tr}")

    with open(os.path.join(OUTPUT, "results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 4.5))
    x = [s["size_chars"] for s in rows]
    for name, field, style in [("Sezar (saf Python)", "caesar_s", "-o"),
                               ("Vigenere (saf Python)", "vigenere_s", "-o"),
                               ("AES-256-GCM (yalnızca şifreleme)", "aes_gcm_s", "-o"),
                               ("PBKDF2 anahtar türetme (sabit)", "pbkdf2_s", "--s")]:
        a1.plot(x, [s[field] for s in rows], style, label=name)
    a1.set_xscale("log"); a1.set_yscale("log")
    a1.set_xlabel("Metin boyutu (karakter)"); a1.set_ylabel("Süre (sn)")
    a1.set_title("Şifreleme süresi"); a1.legend(fontsize=8); a1.grid(alpha=.3)

    colors = ["#c44", "#e90", "#999", "#6a9", "#2a7"]
    bars = a2.bar(list(key_space), list(key_space.values()), color=colors)
    a2.bar_label(bars, fmt="%.0f", fontsize=8)
    a2.set_ylabel("Anahtar uzayı (bit)"); a2.set_title("Anahtar uzayı")
    a2.tick_params(axis="x", labelsize=8)
    plt.tight_layout(); plt.savefig(os.path.join(OUTPUT, "comparison.png"), dpi=150)

    print(f"{'size':>9} {'caesar':>10} {'vigenere':>10} {'aes-gcm':>10} {'pbkdf2':>10}")
    for s in rows:
        print(f"{s['size_chars']:>9} {s['caesar_s']:>10.5f} {s['vigenere_s']:>10.5f} "
              f"{s['aes_gcm_s']:>10.5f} {s['pbkdf2_s']:>10.5f}")
    for k, v in key_space.items():
        print(f"{k.replace(chr(10), ' ')}: {v:.1f} bit")
    print("Note: AES-GCM encryption itself is faster than the classic ciphers (hardware acceleration).")
    print("      The slow part is PBKDF2; it is deliberately slow to make password guessing expensive.")
    print("      A password-encrypted file's real security is limited by the password's entropy.")


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
