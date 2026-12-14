# Türkçe Şifreli Metinlerde Otomatik Şifre Türü Tanıma ve Kırma

Eline geçen bir veri parçasının ne olduğunu tanıyan ve mümkünse çözen üç katmanlı bir sistem:

1. **Backend biçimi** (`formats.py`): Base64 / Base64URL, Base32, onaltılık (hex), JWT, URL kodlaması, Mors kodu, ROT47, bcrypt / MD5 / SHA-1 / SHA-256 özetleri. Kodlama ise anahtarsız geri açılır; özet tek yönlüdür.
2. **Modern şifre:** SIF1 (AES-256-GCM + PBKDF2) paketinde anahtar kırılamaz; yalnızca zayıf parolalar için Türkçe sözlük saldırısı denenir.
3. **Klasik şifre:** Türkçe metnin hangi klasik şifreyle (Sezar, Affine, Vigenère, yerine koyma, sütunlu yer değiştirme, Playfair) şifrelendiği makine öğrenmesiyle tanınır ve Türkçe trigram dil modeliyle anahtar bilinmeden çözülür. Tek alfabeli şifreler (Sezar, Affine, yerine koyma) istatistiksel olarak benzediğinden kırma aşamasında üçü de denenip dile en çok benzeyen, en basit çözüm seçilir. Çözümler boşluksuz çıktığından Türkçe kelimelere bölünür (`segment.py`).

Yazılım mühendisliği dersi proje konusu: **Şifreleme sistemleri** (konu 2).

## Kurulum
```
pip install -r requirements.txt
```

## Klasör yapısı
```
src/         tüm Python modülleri + data/ (derlem, parola listesi, sınıflandırıcı) + templates/
tests/       birim testler
output/      üretilen CSV/PNG raporları
presentation/ sunum dosyası (.pptx)
run.py       kök başlatıcı (web arayüzünü açar)
```

## Kullanım
Komutlar proje kökünden çalıştırılır:
```
python run.py                              # web arayüzü: http://127.0.0.1:5000
python -m pytest tests/                    # birim testler (31)

python src/encrypt.py encrypt rapor.pdf    # rapor.pdf.enc üretir
python src/secret_scanner.py <klasör>      # sır tarayıcı
python src/hashes.py <hash>                # hash türü tanı + sözlükle kır
python src/layers.py "<metin>"             # çok katmanlı (Base64→hex→Sezar) çöz
python src/scan.py <klasör> --csv rapor.csv # toplu şifre tarama
python src/benchmark.py                    # output/results.csv + comparison.png
python src/evaluation.py                   # output/eval_*.csv
python src/experiment2.py                  # tür tanıma + kırma deneyi (~5 dk) → output/
```

## Web arayüzü
`python run.py` çalıştırıp tarayıcıda `http://127.0.0.1:5000` adresini aç. Sekmeler:
- **Otomatik kırıcı:** metnin türünü tanır ve kırar; güven skoru, "en olası 3 çözüm" (N-en iyi).
- **Sır tarayıcı:** yapıştırılan metinde sızmış anahtar/parola/hash bulur (maskeli).
- **Hash kır:** özet türünü tanır, Türkçe sözlükle kırar.
- **Anahtar uzunluğu:** Vigenère için Kasiski + Friedman + sütun IoC.
- **Çok katmanlı:** üst üste kodlanmış metni katman katman çözer.
- **Bütünlük demosu:** şifreli paketin baytlarını bozup çözmeyi dene (salt/nonce/veri/etiket renkli).
- **Dosya şifrele / çöz:** dosya yükle, `.enc` indir / çöz.
- **Klasik şifreler:** Sezar/Vigenère ile şifrele, anahtarsız kır.
- **Birim testler:** `tests/test_all.py` testlerini çalıştırır.
- **Benchmark:** hız/anahtar uzayı/kırılabilirlik tablosu + grafik.

Sunucu yalnızca bu bilgisayardan erişilebilir (127.0.0.1); yüklenen dosyalar saklanmaz.

## Dosyalar
| Dosya | Görev |
|---|---|
| `encrypt.py` | AES-256-GCM + PBKDF2 ile dosya şifreleme/çözme (komut satırı) |
| `classic.py` | Sezar, Vigenère, yerine koyma, yer değiştirme, affine, Playfair; Sezar'ı frekans analiziyle (İngilizce/Türkçe), Vigenère'i indeks-of-coincidence + frekans analiziyle kırma |
| `benchmark.py` | Hız (AES-GCM ve PBKDF2 ayrı ölçülür), anahtar uzayı (parola entropisi dahil) ve kırılabilirlik karşılaştırması |
| `formats.py` | Backend veri biçimi tanıma: Base64, hex, JWT, URL kodu, bcrypt/MD5/SHA özetleri |
| `breaker.py` | Üç katmanlı otomatik kırıcı: biçim + modern (AES) + klasik (7 sınıf) tanıma/kırma; güven skoru + reddetme, N-en iyi çözüm, Kasiski/Friedman |
| `language_model.py` | Türkçe trigram dil modeli (derlemin son 7 paragrafı yalnızca test) |
| `segment.py` | Çözülmüş boşluksuz metni Türkçe kelimelere bölme (Viterbi) |
| `evaluation.py` | Çapraz doğrulama, karışıklık matrisi, temel yöntemle karşılaştırma, özellik önemleri |
| `scan.py` | Komut satırı toplu tarama aracı (klasör/dosya → JSON/CSV rapor) |
| `data/` | Türkçe derlem, örnek zayıf parola listesi, eğitilmiş sınıflandırıcı |
| `experiment2.py` | Deney: tür tanıma doğruluğu ve kırma başarısı × metin uzunluğu |
| `web.py`, `templates/index.html` | Web arayüzü (Flask): 10 sekme, tarayıcıdan |
| `hashes.py` | Hash türü tanıma (MD5/SHA/bcrypt) + Türkçe sözlükle kırma |
| `secret_scanner.py` | Sır tarayıcı: dosya/klasörde sızmış kimlik bilgisi (maskeli) |
| `layers.py` | Çok katmanlı (özyinelemeli) kod/şifre çözme |
| `tests/test_all.py` | 31 birim test (şifreler, kırma, güven/reddetme, N-en iyi, biçim, sır, hash, katman, Kasiski) |

## Tasarım kararları
- **AES-256-GCM:** hem gizlilik hem bütünlük sağlar (AEAD). Dosyada tek bit değişirse çözme reddedilir.
- **PBKDF2-HMAC-SHA256, 600.000 iterasyon:** zayıf paroladan güçlü anahtar türetir, kaba kuvvet saldırısını yavaşlatır.
- **Rastgele salt (16 bayt) ve nonce (12 bayt):** aynı dosya aynı parolayla iki kez şifrelense de çıktı farklıdır.
- Dosya biçimi: `SIF1 | salt | nonce | şifreli veri + etiket`

## Sunum iskeleti (8 slayt)
1. Başlık ve amaç
2. Şifreleme neden gerekli? Klasik vs modern ayrımı
3. Klasik şifreler: Sezar, Vigenère (çalışma mantığı)
4. Klasik şifrelerin kırılması: frekans analizi (demo: Sezar ve Vigenère anahtarı otomatik bulunur, Türkçe metinde de)
5. Modern yaklaşım: AES-256-GCM, PBKDF2, salt/nonce
6. Uygulama mimarisi ve dosya biçimi
7. Sonuçlar: `output/comparison.png` (hız: AES-GCM'in kendisi hızlı, yavaş olan kasıtlı PBKDF2; anahtar uzayı: gerçek sınır parola entropisi), canlı demo (şifrele, yanlış parola, bozulmuş dosya)
8. Sonuç ve olası geliştirmeler (RSA ile hibrit şifreleme, Argon2, GUI)

## Sonuçları yorumlarken
- **Hız:** AES-256-GCM şifrelemenin kendisi saf Python'daki Sezar/Vigenère'den çok daha hızlıdır (donanım hızlandırması). Ölçülen ~0,1 sn PBKDF2 anahtar türetmesinden gelir, metin boyutundan bağımsızdır ve parola tahminini pahalı yapmak için bilinçli olarak yavaştır.
- **Anahtar uzayı:** AES anahtarı 256 bittir ama paroladan türetildiği için gerçek güvenlik parolanın entropisiyle sınırlıdır (8 küçük harf ≈ 38 bit, 12 karakter karışık ≈ 79 bit). PBKDF2 her denemeyi yavaşlatarak bu açığı kısmen kapatır.

## Sınırlar
Eğitim amaçlı bir projedir. Tüm dosyayı belleğe okur, büyük dosyalar (GB) için parçalı şifreleme gerekir. Klasik şifreler yalnızca A-Z harflerle çalışır.
