# turkce-sifre-analizi

**Türkçe klasik şifre analizi ve doğrulanmış LLM onarımı.** Türkçe bir şifreli metnin hangi klasik
şifreyle şifrelendiğini tanır, anahtarı bilmeden kırar. Kırıcının hatalı bıraktığı metni bir dil
modeline (LLM) düzelttirir, ama düzeltmeyi **ancak tek bir anahtarla açıklanabiliyorsa** kabul eder.
Yani LLM yalnız öneri getirir; kararı şifre verir.

Sonuçlar ve yöntem: [`reports/v2_sonuclar.md`](reports/v2_sonuclar.md). Şekiller ve CSV'ler: `output/v2/`.

> **Repo adı hakkında.** Bu depo bir AES-256-GCM dosya şifreleme demosu olarak başladı (`…AES-256-GCM___Demo`).
> Ana konu artık klasik şifre analizi. AES parçası iki yerde duruyor: "İkili veri analizi" modülü
> (şifreleme kipi ve nonce tekrarı tespiti) ve web arayüzündeki dosya şifreleme demosu. GitHub'da
> yeniden adlandırmak için: *Settings → General → Repository name →* `turkce-sifre-analizi`, sonra yerelde:
> `git remote set-url origin https://github.com/<hesap>/turkce-sifre-analizi.git`

## Ne yapıyor

| Katman | İçerik |
|---|---|
| **Alfabe** | TR26 (ç→C, ğ→G… katlanmış) ve TR29 (gerçek Türk alfabesi). Bütün şifreler ve modeller iki alfabede de çalışır (Playfair yalnız TR26'da, çünkü 5×5 tablo ister). |
| **Şifreler** | Sezar, Affine, Vigenère, Beaufort, Autokey, yerine koyma, sütunlu yer değiştirme, Playfair |
| **Derlem** | 384 açık lisanslı belge, ~805 bin harf (Vikipedi, Vikihaber, Vikikaynak; CC BY-SA / kamu malı). Belge düzeyinde eğitim / kalibrasyon / test bölmesi, ayrıca alan dışı (OOD) küme. Test pencereleri birbiriyle örtüşmez. |
| **Dil modeli** | Kneser-Ney yumuşatmalı 3/4/5-gram karakter modelleri, sözlük kapsaması, Türkçe biçimbilim (ünlü uyumu, ekler, hece yapısı) |
| **Kırıcı** | Kaba-ince arama: yumuşatılmış trigramla tavlama / tepe tırmanma, 5-gram + sözlük + biçimbilimle inceltme. Crib (bilinen kelime) desteği. |
| **Tür sınıflandırıcı** | Rastgele orman, XGBoost, LightGBM, 1D-CNN. Belge gruplu çapraz doğrulama (GroupKFold), SHAP, permütasyon önemi, özellik grubu ablasyonu. |
| **Onarım döngüsü** | Düz / güven-işaretlemeli prompt, top-k aday. Her tür için "onarım → anahtar" uydurma ve tutarlılık T. Kalibre edilmiş eşik. Seçim ölçütü: T × dil güveni. |
| **LLM'ler** | Yerel: Qwen2.5-3B, Gemma2-2B (Ollama, sıcaklık 0). API: Gemini Flash / Pro. Claude (CLI ya da API) isteğe bağlı. Her çağrı JSONL'e yazılır ve tekrar koşuda bu kayıttan yeniden kullanılır; harcama tavanı var. |
| **İkili veri analizi** | Düz metin / sıkıştırılmış / kodlama / özet / AES-ECB (blok tekrarı) / CBC / CTR-GCM ayrımı, GCM nonce tekrarı uyarısı ve crib sürükleme. AES'in kendisi kırılmaz; bunun nedeni [rapordadır](reports/v2_sonuclar.md). |
| **Web** | Açıklanabilir analiz paneli (olasılık çubukları, harf başına güven, tur tur fark, T ve eşik, kabul/ret gerekçesi) ve ikili veri sekmesi. Önceki çöz / şifrele sekmeleri de korunuyor. |

## Kurulum

```
pip install -r requirements.txt
pip install -r requirements-dl.txt --extra-index-url https://download.pytorch.org/whl/cpu   # isteğe bağlı: 1D-CNN, SHAP
```

Yerel LLM'ler için [Ollama](https://ollama.com) kurup modelleri çekin:

```
ollama pull qwen2.5:3b
ollama pull gemma2:2b
```

Gemini için `GEMINI_API_KEY` ortam değişkenini tanımlayın. Windows'ta kullanıcı ortamındaki
(`setx`) değer de okunur. Harcama tavanı `LLM_BUDGET_USD` ile ayarlanır (varsayılan 20).

Docker ile:

```
docker build -t turkce-sifre-analizi .
docker run -p 5000:5000 turkce-sifre-analizi
```

## Kullanım

```
python run.py                                   # web arayüzü: http://127.0.0.1:5000
python -m pytest                                # testler (ağ/LLM gerektirenler: -m network)
python scripts/reproduce.py --quick             # bütün deney hattının kısa duman koşusu → output/v2_quick/
python scripts/reproduce.py --full --stage e2   # tek bir deney, makaledeki n ile
```

| Deney | Betik | Soru |
|---|---|---|
| E0 | `e0_corpus.py` | Derlem istatistikleri, sızıntı denetimi, dil modeli çapraz entropisi |
| E1 | `e1_classifier.py` | RF / XGB / LGBM / 1D-CNN tür tanıma; SHAP, permütasyon, ablasyon |
| E2 | `e2_breakers.py` | Kırıcı ablasyonu: eski trigram → 5-gram + sözlük + biçimbilim; "zor sınır" hücreleri |
| E3 | `e3_llm.py` | LLM tek başına vs güçlü kırıcı vs kırıcı + LLM (düz / işaretlemeli / top-k), birkaç model, McNemar |
| E4 | `e4_threshold.py` | Gerçek halüsinasyonlarla T eşiği kalibrasyonu (ROC / PR) |
| E5 | `e5_alphabet.py` | 26 vs 29 harf: teklik uzaklığı, IoC, entropi, kırıcı ve LLM başarısı |
| E6 | `e6_robustness.py` | %1 / 3 / 5 gürültü, alan dışı metin, crib |
| E7 | `e7_binary.py` | İkili veri sınıflandırıcı, ECB tespiti, nonce tekrarı |

## Klasör yapısı

```
src/
  alphabet.py ciphers.py classic.py     alfabe ve şifreler
  corpus/                               derlem indirme, bölme, örtüşmesiz örnekleyici
  ngram.py lexicon.py morphology.py scoring.py   dil modeli ve puanlama
  solver.py                             kırıcılar
  classifiers/                          özellikler ve modeller
  llm/providers.py                      LLM arayüzü, günlük, bütçe
  repair/                               anahtar uydurma, güven, promptlar, döngü
  binary/analyzer.py                    ikili veri / şifreleme kipi analizi
  experiments/                          E0–E7, ortak araçlar, çizimler
  panel.py web.py templates/            web arayüzü
  breaker.py language_model.py …        v1 modülleri (web'in eski sekmeleri ve eski testler için)
scripts/reproduce.py                    tek komutluk deney hattı
tests/                                  test_all.py (v1), test_v2.py
output/v2/                              deney çıktıları (CSV, PNG); llm_logs/ git dışında
reports/v2_sonuclar.md                  sonuç raporu
```

## Derlem lisansı

`src/data/corpus/corpus.jsonl` içindeki metinler Wikimedia projelerinden alındı. Her belgenin kaynağı,
URL'si ve lisansı kaydında yazılı: Vikipedi ve Vikihaber için CC BY-SA, Vikikaynak'taki eski metinler
için kamu malı. Derlem yeniden üretilebilir: `python src/corpus/build_corpus.py`.

## Sınırlar

Eğitim ve araştırma amaçlıdır. Klasik şifreler 20. yüzyıl ortasından beri güvenli sayılmaz.
Modern şifreleme (AES) için yalnız kip ve kullanım hataları (ECB, nonce tekrarı, zayıf parola)
gösterilir. Anahtarın kendisini bulmak hedeflenmez.
