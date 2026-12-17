# v2 deney tabloları (otomatik)

Bu dosya `src/experiments/report.py` tarafından `output/v2/` CSV'lerinden üretilir; elle düzenlemeyin.

### E0 · Derlem ve bölmeler

| split | domain | documents | letters_tr29 | letters_tr26 |
|---|---|---|---|---|
| train | ansiklopedi | 37 | 140664 | 140624 |
| train | edebiyat | 68 | 97796 | 97796 |
| train | haber | 98 | 104605 | 104586 |
| train | tarih | 29 | 89803 | 89803 |
| train | teknik | 18 | 82587 | 82557 |
| calibration | ansiklopedi | 5 | 19028 | 19022 |
| calibration | edebiyat | 10 | 11222 | 11222 |
| calibration | haber | 14 | 16423 | 16421 |
| calibration | tarih | 4 | 16935 | 16935 |
| calibration | teknik | 3 | 16858 | 16842 |
| test | ansiklopedi | 11 | 40490 | 40469 |
| test | edebiyat | 19 | 43270 | 43270 |
| test | haber | 28 | 30969 | 30969 |
| test | tarih | 8 | 25594 | 25593 |
| test | teknik | 5 | 21621 | 21616 |
| ood | ood_eski | 16 | 24887 | 24887 |
| ood | ood_teknik | 11 | 22053 | 22028 |

### E0 · Dil modeli çapraz entropisi (bit/harf)

| alphabet | split | model | cross_entropy_bits |
|---|---|---|---|
| TR26 | calibration | kn3 | 3.2311 |
| TR26 | calibration | kn4 | 2.9134 |
| TR26 | calibration | kn5 | 2.6807 |
| TR26 | calibration | legacy3 | 3.512 |
| TR26 | test | kn3 | 3.24 |
| TR26 | test | kn4 | 2.9852 |
| TR26 | test | kn5 | 2.785 |
| TR26 | test | legacy3 | 3.5036 |
| TR26 | ood | kn3 | 3.3883 |
| TR26 | ood | kn4 | 3.288 |
| TR26 | ood | kn5 | 3.257 |
| TR26 | ood | legacy3 | 3.5842 |
| TR29 | calibration | kn3 | 3.3117 |
| TR29 | calibration | kn4 | 2.9014 |
| TR29 | calibration | kn5 | 2.6637 |
| TR29 | test | kn3 | 3.3416 |
| TR29 | test | kn4 | 2.9976 |
| TR29 | test | kn5 | 2.7865 |
| TR29 | ood | kn3 | 3.5179 |
| TR29 | ood | kn4 | 3.3602 |
| TR29 | ood | kn5 | 3.3032 |

### E1 · Tür tanıma doğruluğu (test belgeleri, %95 bootstrap GA)

| model | bucket | n | acc | ci_low | ci_high |
|---|---|---|---|---|---|
| Rastgele Orman | 40-80 | 72 | 0.4861 | 0.375 | 0.5972 |
| Rastgele Orman | 80-150 | 72 | 0.625 | 0.5139 | 0.7365 |
| Rastgele Orman | 150-300 | 72 | 0.7778 | 0.6806 | 0.875 |
| Rastgele Orman | 300-500 | 72 | 0.7222 | 0.6111 | 0.8194 |
| Rastgele Orman | tümü | 288 | 0.6528 | 0.6007 | 0.7083 |
| LightGBM | 40-80 | 72 | 0.4028 | 0.3056 | 0.5139 |
| LightGBM | 80-150 | 72 | 0.6111 | 0.4861 | 0.7222 |
| LightGBM | 150-300 | 72 | 0.7639 | 0.6663 | 0.8611 |
| LightGBM | 300-500 | 72 | 0.6944 | 0.5833 | 0.792 |
| LightGBM | tümü | 288 | 0.6181 | 0.5625 | 0.6736 |
| 1D-CNN | 40-80 | 72 | 0.25 | 0.1528 | 0.3472 |
| 1D-CNN | 80-150 | 72 | 0.2778 | 0.1806 | 0.3889 |
| 1D-CNN | 150-300 | 72 | 0.3194 | 0.2083 | 0.4306 |
| 1D-CNN | 300-500 | 72 | 0.2778 | 0.1806 | 0.375 |
| 1D-CNN | tümü | 288 | 0.2812 | 0.2292 | 0.3333 |

### E1 · GroupKFold çapraz doğrulama

| model | folds | cv_mean | cv_std | folds_acc |
|---|---|---|---|---|
| Rastgele Orman | 5 | 0.6944 | 0.0362 | 0.639 0.694 0.681 0.750 0.708 |
| LightGBM | 5 | 0.7083 | 0.0351 | 0.681 0.681 0.681 0.736 0.764 |
| 1D-CNN | 3 | 0.1889 | 0.0039 | 0.183 0.192 0.192 |

### E1 · En iyi modelin sınıf F1

| class | f1 |
|---|---|
| affine | 0.4375 |
| autokey | 0.8358 |
| beaufort | 0.5484 |
| caesar | 0.4242 |
| plain | 1.0 |
| playfair | 0.8197 |
| substitution | 0.4384 |
| transposition | 0.9697 |
| vigenere | 0.3774 |

### E1 · Özellik grubu ablasyonu

| features | acc | delta |
|---|---|---|
| tümü (17) | 0.6528 | 0.0 |
| − ioc | 0.559 | -0.0938 |
| − chi | 0.6389 | -0.0139 |
| − lm | 0.6319 | -0.0208 |
| − playfair | 0.625 | -0.0278 |
| − morph | 0.625 | -0.0278 |
| yalnız eski 8 özellik | 0.5556 | -0.0972 |
| eski 8 + morfoloji | 0.5833 | -0.0694 |

### E2 · Kırıcı ablasyonu: başarı % [Wilson %95 GA], n = 50/hücre

| hücre | legacy3 | kn3 | kn4 | kn5 | kn5+dict | kn5+dict+morph |
|---|---|---|---|---|---|---|
| affine 15 | 84 [71–92] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| affine 20 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| affine 30 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 98 [90–100] | 98 [90–100] |
| autokey 30 | 50 [37–63] | 40 [28–54] | 22 [13–35] | 14 [7–26] | 20 [11–33] | 18 [10–31] |
| autokey 50 | 86 [74–93] | 68 [54–79] | 56 [42–69] | 36 [24–50] | 48 [35–61] | 48 [35–61] |
| autokey 80 | 94 [84–98] | 90 [79–96] | 82 [69–90] | 70 [56–81] | 80 [67–89] | 84 [71–92] |
| autokey 120 | 100 [93–100] | 98 [90–100] | 98 [90–100] | 90 [79–96] | 94 [84–98] | 96 [87–99] |
| beaufort 30 | 46 [33–60] | 32 [21–46] | 18 [10–31] | 18 [10–31] | 24 [14–37] | 24 [14–37] |
| beaufort 50 | 82 [69–90] | 74 [60–84] | 64 [50–76] | 36 [24–50] | 44 [31–58] | 46 [33–60] |
| beaufort 80 | 98 [90–100] | 86 [74–93] | 70 [56–81] | 64 [50–76] | 78 [65–87] | 78 [65–87] |
| beaufort 120 | 100 [93–100] | 100 [93–100] | 98 [90–100] | 94 [84–98] | 100 [93–100] | 100 [93–100] |
| caesar 15 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| caesar 20 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| caesar 30 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| playfair 100 | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] |
| playfair 200 | 2 [0–10] | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] |
| playfair 300 | 0 [0–7] | 2 [0–10] | 0 [0–7] | 0 [0–7] | 0 [0–7] | 0 [0–7] |
| playfair 400 | 2 [0–10] | 2 [0–10] | 2 [0–10] | 0 [0–7] | 0 [0–7] | 0 [0–7] |
| substitution 60 | 4 [1–13] | 10 [4–21] | 4 [1–13] | 4 [1–13] | 4 [1–13] | 4 [1–13] |
| substitution 80 | 2 [0–10] | 8 [3–19] | 10 [4–21] | 2 [0–10] | 2 [0–10] | 2 [0–10] |
| substitution 100 | 4 [1–13] | 18 [10–31] | 20 [11–33] | 10 [4–21] | 12 [6–24] | 12 [6–24] |
| substitution 150 | 8 [3–19] | 52 [39–65] | 56 [42–69] | 38 [26–52] | 38 [26–52] | 38 [26–52] |
| substitution 200 | 28 [17–42] | 70 [56–81] | 68 [54–79] | 50 [37–63] | 50 [37–63] | 50 [37–63] |
| transposition 30 | 76 [63–86] | 92 [81–97] | 94 [84–98] | 96 [87–99] | 96 [87–99] | 96 [87–99] |
| transposition 50 | 84 [71–92] | 90 [79–96] | 90 [79–96] | 88 [76–94] | 88 [76–94] | 88 [76–94] |
| transposition 80 | 90 [79–96] | 96 [87–99] | 96 [87–99] | 92 [81–97] | 92 [81–97] | 92 [81–97] |
| vigenere 30 | 32 [21–46] | 22 [13–35] | 16 [8–29] | 14 [7–26] | 16 [8–29] | 16 [8–29] |
| vigenere 50 | 82 [69–90] | 64 [50–76] | 36 [24–50] | 28 [17–42] | 32 [21–46] | 32 [21–46] |
| vigenere 80 | 98 [90–100] | 92 [81–97] | 78 [65–87] | 68 [54–79] | 78 [65–87] | 78 [65–87] |
| vigenere 120 | 100 [93–100] | 100 [93–100] | 92 [81–97] | 92 [81–97] | 98 [90–100] | 98 [90–100] |
| vigenere_long 80 | 52 [39–65] | 22 [13–35] | 6 [2–16] | 12 [6–24] | 18 [10–31] | 20 [11–33] |
| vigenere_long 120 | 54 [40–67] | 42 [29–56] | 36 [24–50] | 34 [22–48] | 42 [29–56] | 40 [28–54] |
| vigenere_long 200 | 64 [50–76] | 62 [48–74] | 64 [50–76] | 64 [50–76] | 64 [50–76] | 64 [50–76] |

Zor sınır hücreleri (güçlü kırıcı %20–80): substitution 200, autokey 50, beaufort 50, vigenere_long 120, substitution 150, vigenere_long 200

### E7 · Karışıklık matrisi

| true | text | compressed | encoding | aes_ecb | block_random | stream_random |
|---|---|---|---|---|---|---|
| text | 150 | 0 | 0 | 0 | 0 | 0 |
| compressed | 0 | 138 | 0 | 1 | 5 | 6 |
| encoding | 0 | 0 | 150 | 0 | 0 | 0 |
| aes_ecb | 0 | 0 | 0 | 110 | 40 | 0 |
| block_random | 0 | 1 | 0 | 46 | 103 | 0 |
| stream_random | 0 | 3 | 0 | 3 | 3 | 141 |

### E7 · Boyuta göre doğruluk

| size | acc |
|---|---|
| 64 | 0.8372 |
| 128 | 0.8367 |
| 256 | 0.8529 |
| 512 | 0.8133 |
| 1024 | 0.9671 |
| 2048 | 0.9671 |

### E7 · ECB tespiti

| size | plaintext | mode | flagged_ecb_rate |
|---|---|---|---|
| 128 | doğal metin | ECB | 0.0 |
| 128 | doğal metin | CBC | 0.0 |
| 128 | doğal metin | CTR | 0.0 |
| 128 | doğal metin | GCM | 0.0 |
| 128 | yapısal kayıt (73 B) | ECB | 0.0 |
| 128 | yapısal kayıt (73 B) | CBC | 0.0 |
| 128 | yapısal kayıt (73 B) | CTR | 0.0 |
| 128 | yapısal kayıt (73 B) | GCM | 0.0 |
| 128 | hizalı kayıt (32 B) | ECB | 1.0 |
| 128 | hizalı kayıt (32 B) | CBC | 0.0 |
| 128 | hizalı kayıt (32 B) | CTR | 0.0 |
| 128 | hizalı kayıt (32 B) | GCM | 0.0 |
| 512 | doğal metin | ECB | 0.01 |
| 512 | doğal metin | CBC | 0.0 |
| 512 | doğal metin | CTR | 0.0 |
| 512 | doğal metin | GCM | 0.0 |
| 512 | yapısal kayıt (73 B) | ECB | 0.0 |
| 512 | yapısal kayıt (73 B) | CBC | 0.0 |
| 512 | yapısal kayıt (73 B) | CTR | 0.0 |
| 512 | yapısal kayıt (73 B) | GCM | 0.0 |
| 512 | hizalı kayıt (32 B) | ECB | 1.0 |
| 512 | hizalı kayıt (32 B) | CBC | 0.0 |
| 512 | hizalı kayıt (32 B) | CTR | 0.0 |
| 512 | hizalı kayıt (32 B) | GCM | 0.0 |
| 2048 | doğal metin | ECB | 0.19 |
| 2048 | doğal metin | CBC | 0.0 |
| 2048 | doğal metin | CTR | 0.0 |
| 2048 | doğal metin | GCM | 0.0 |
| 2048 | yapısal kayıt (73 B) | ECB | 1.0 |
| 2048 | yapısal kayıt (73 B) | CBC | 0.0 |
| 2048 | yapısal kayıt (73 B) | CTR | 0.0 |
| 2048 | yapısal kayıt (73 B) | GCM | 0.0 |
| 2048 | hizalı kayıt (32 B) | ECB | 1.0 |
| 2048 | hizalı kayıt (32 B) | CBC | 0.0 |
| 2048 | hizalı kayıt (32 B) | CTR | 0.0 |
| 2048 | hizalı kayıt (32 B) | GCM | 0.0 |

### E7 · Nonce tekrarı

| nonce_reuse | n | flagged | rate | xor_textness_mean | xor_textness_min | xor_textness_max |
|---|---|---|---|---|---|---|
| True | 60 | 60 | 1.0 | 0.6834 | 0.5692 | 0.7581 |
| False | 60 | 0 | 0.0 | 0.3693 | 0.3096 | 0.4333 |
