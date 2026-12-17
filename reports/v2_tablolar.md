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
| Rastgele Orman | 40-80 | 450 | 0.5333 | 0.4889 | 0.5822 |
| Rastgele Orman | 80-150 | 450 | 0.6622 | 0.62 | 0.7022 |
| Rastgele Orman | 150-300 | 450 | 0.7333 | 0.6933 | 0.7756 |
| Rastgele Orman | 300-500 | 450 | 0.7333 | 0.6911 | 0.7711 |
| Rastgele Orman | tümü | 1800 | 0.6656 | 0.6428 | 0.6872 |
| XGBoost | 40-80 | 450 | 0.5644 | 0.5178 | 0.6089 |
| XGBoost | 80-150 | 450 | 0.6711 | 0.6267 | 0.7156 |
| XGBoost | 150-300 | 450 | 0.74 | 0.6978 | 0.7822 |
| XGBoost | 300-500 | 450 | 0.7489 | 0.7067 | 0.7867 |
| XGBoost | tümü | 1800 | 0.6811 | 0.6611 | 0.7011 |
| LightGBM | 40-80 | 450 | 0.5422 | 0.4955 | 0.5889 |
| LightGBM | 80-150 | 450 | 0.68 | 0.6399 | 0.7222 |
| LightGBM | 150-300 | 450 | 0.7422 | 0.7022 | 0.78 |
| LightGBM | 300-500 | 450 | 0.7511 | 0.7111 | 0.7889 |
| LightGBM | tümü | 1800 | 0.6789 | 0.6572 | 0.6994 |
| 1D-CNN | 40-80 | 450 | 0.4778 | 0.4356 | 0.5178 |
| 1D-CNN | 80-150 | 450 | 0.5889 | 0.5422 | 0.6333 |
| 1D-CNN | 150-300 | 450 | 0.6378 | 0.5956 | 0.6778 |
| 1D-CNN | 300-500 | 450 | 0.6511 | 0.6089 | 0.6911 |
| 1D-CNN | tümü | 1800 | 0.5889 | 0.5672 | 0.6106 |

### E1 · GroupKFold çapraz doğrulama

| model | folds | cv_mean | cv_std | folds_acc |
|---|---|---|---|---|
| Rastgele Orman | 5 | 0.712 | 0.0058 | 0.713 0.706 0.716 0.705 0.720 |
| XGBoost | 5 | 0.7215 | 0.0113 | 0.723 0.712 0.735 0.706 0.731 |
| LightGBM | 5 | 0.7224 | 0.0146 | 0.719 0.702 0.742 0.714 0.736 |
| 1D-CNN | 3 | 0.5533 | 0.0144 | 0.540 0.573 0.547 |

### E1 · En iyi modelin sınıf F1

| class | f1 |
|---|---|
| affine | 0.4409 |
| autokey | 0.8593 |
| beaufort | 0.5215 |
| caesar | 0.5273 |
| plain | 0.9975 |
| playfair | 0.9158 |
| substitution | 0.3866 |
| transposition | 0.9924 |
| vigenere | 0.4904 |

### E1 · Özellik grubu ablasyonu

| features | acc | delta |
|---|---|---|
| tümü (17) | 0.6656 | 0.0 |
| − ioc | 0.6144 | -0.0511 |
| − chi | 0.6417 | -0.0239 |
| − lm | 0.6717 | 0.0061 |
| − playfair | 0.6522 | -0.0133 |
| − morph | 0.6722 | 0.0067 |
| yalnız eski 8 özellik | 0.65 | -0.0156 |
| eski 8 + morfoloji | 0.6356 | -0.03 |

### E2 · Kırıcı ablasyonu: başarı % [Wilson %95 GA], n = 50/hücre

| hücre | legacy3 | kn3 | kn4 | kn5 | kn5+dict | kn5+dict+morph |
|---|---|---|---|---|---|---|
| affine 15 | 84 [71–92] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| affine 20 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| affine 30 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 98 [90–100] | 98 [90–100] |
| autokey 30 | 58 [44–71] | 72 [58–83] | 72 [58–83] | 70 [56–81] | 70 [56–81] | 70 [56–81] |
| autokey 50 | 92 [81–97] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| autokey 80 | 96 [87–99] | 98 [90–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| autokey 120 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| beaufort 30 | 56 [42–69] | 66 [52–78] | 62 [48–74] | 62 [48–74] | 62 [48–74] | 62 [48–74] |
| beaufort 50 | 84 [71–92] | 92 [81–97] | 94 [84–98] | 94 [84–98] | 94 [84–98] | 94 [84–98] |
| beaufort 80 | 98 [90–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| beaufort 120 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| caesar 15 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| caesar 20 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| caesar 30 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| playfair 100 | 0 [0–7] | 2 [0–10] | 2 [0–10] | 2 [0–10] | 2 [0–10] | 2 [0–10] |
| playfair 200 | 0 [0–7] | 14 [7–26] | 14 [7–26] | 14 [7–26] | 14 [7–26] | 14 [7–26] |
| playfair 300 | 8 [3–19] | 46 [33–60] | 46 [33–60] | 46 [33–60] | 46 [33–60] | 46 [33–60] |
| playfair 400 | 44 [31–58] | 70 [56–81] | 70 [56–81] | 70 [56–81] | 70 [56–81] | 70 [56–81] |
| substitution 60 | 4 [1–13] | 2 [0–10] | 18 [10–31] | 28 [17–42] | 30 [19–44] | 30 [19–44] |
| substitution 80 | 2 [0–10] | 10 [4–21] | 24 [14–37] | 42 [29–56] | 44 [31–58] | 44 [31–58] |
| substitution 100 | 4 [1–13] | 16 [8–29] | 42 [29–56] | 52 [39–65] | 58 [44–71] | 58 [44–71] |
| substitution 150 | 8 [3–19] | 48 [35–61] | 78 [65–87] | 84 [71–92] | 86 [74–93] | 86 [74–93] |
| substitution 200 | 28 [17–42] | 70 [56–81] | 90 [79–96] | 92 [81–97] | 94 [84–98] | 94 [84–98] |
| transposition 30 | 76 [63–86] | 92 [81–97] | 94 [84–98] | 96 [87–99] | 96 [87–99] | 96 [87–99] |
| transposition 50 | 84 [71–92] | 90 [79–96] | 90 [79–96] | 88 [76–94] | 88 [76–94] | 88 [76–94] |
| transposition 80 | 90 [79–96] | 96 [87–99] | 96 [87–99] | 92 [81–97] | 92 [81–97] | 92 [81–97] |
| vigenere 30 | 50 [37–63] | 58 [44–71] | 66 [52–78] | 58 [44–71] | 58 [44–71] | 58 [44–71] |
| vigenere 50 | 90 [79–96] | 98 [90–100] | 100 [93–100] | 100 [93–100] | 98 [90–100] | 98 [90–100] |
| vigenere 80 | 98 [90–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| vigenere 120 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| vigenere_long 80 | 78 [65–87] | 86 [74–93] | 98 [90–100] | 98 [90–100] | 98 [90–100] | 98 [90–100] |
| vigenere_long 120 | 98 [90–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |
| vigenere_long 200 | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] | 100 [93–100] |

Zor sınır hücreleri (güçlü kırıcı %20–80): playfair 300, substitution 80, substitution 100, vigenere 30, beaufort 30, autokey 30

### E4 · Eşik taraması (kalibrasyon)

| threshold | accepted | tp_helps | fp_harms | precision | recall_tpr | fpr | recovered_texts | damaged_correct_texts | hallucinations_accepted |
|---|---|---|---|---|---|---|---|---|---|
| 0.3 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.35 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.4 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.45 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.5 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.55 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.6 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.65 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.7 | 80 | 49 | 31 | 0.6125 | 0.9423 | 0.9118 | 32 | 10 | 0 |
| 0.75 | 77 | 46 | 31 | 0.5974 | 0.8846 | 0.9118 | 31 | 10 | 0 |
| 0.8 | 77 | 46 | 31 | 0.5974 | 0.8846 | 0.9118 | 31 | 10 | 0 |
| 0.85 | 73 | 44 | 29 | 0.6027 | 0.8462 | 0.8529 | 30 | 10 | 0 |
| 0.9 | 68 | 39 | 29 | 0.5735 | 0.75 | 0.8529 | 27 | 10 | 0 |
| 0.95 | 56 | 27 | 29 | 0.4821 | 0.5192 | 0.8529 | 19 | 10 | 0 |

### E4 · Eşik taraması (test belgeleri)

| threshold | accepted | tp_helps | fp_harms | precision | recall_tpr | fpr | recovered_texts | damaged_correct_texts | hallucinations_accepted |
|---|---|---|---|---|---|---|---|---|---|
| 0.3 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.35 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.4 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.45 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.5 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.55 | 37 | 24 | 13 | 0.6486 | 0.96 | 0.8667 | 16 | 3 | 3 |
| 0.6 | 36 | 23 | 13 | 0.6389 | 0.92 | 0.8667 | 15 | 3 | 2 |
| 0.65 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.7 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.75 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.8 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.85 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.9 | 34 | 21 | 13 | 0.6176 | 0.84 | 0.8667 | 13 | 3 | 0 |
| 0.95 | 24 | 14 | 10 | 0.5833 | 0.56 | 0.6667 | 9 | 3 | 0 |

### E4 · Model başına halüsinasyon ve T

| model | candidates | hallucinations | helps | harms | precision_at_thr | recall_at_thr | statuses |
|---|---|---|---|---|---|---|---|
| ollama:qwen2.5:3b | 44 | 4 | 3 | 5 | 0.25 | 0.3333 | error,format,ok,truncated,unchanged |
| ollama:gemma2:2b | 5 | 0 | 0 | 1 | 0.0 | 0.0 | ok,unchanged |
| gemini:gemini-3.8-flash | 347 | 6 | 49 | 28 | 0.64 | 0.9796 | ok,refusal,truncated,unchanged |

### E3 · LLM deneyi (başarı = ≥%90 doğru harf)

| model | variant | length | cond | n | success | ci_low | ci_high | mean_acc | solved | wrong | timeout | format | error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini:gemini-3.8-flash | playfair | 300 | alone | 10 | 0.0 | 0.0 | 27.8 | 0.0 | 0 | 2 | 7 | 0 | 0 |
| gemini:gemini-3.8-flash | playfair | 300 | marked_k3 | 10 | 40.0 | 16.8 | 68.7 | 50.8 | 4 | 6 | 0 | 0 | 0 |
| gemini:gemini-3.8-flash | substitution | 80 | alone | 10 | 0.0 | 0.0 | 27.8 | 0.1 | 0 | 5 | 2 | 0 | 0 |
| gemini:gemini-3.8-flash | substitution | 80 | marked_k3 | 10 | 70.0 | 39.7 | 89.2 | 82.9 | 7 | 2 | 1 | 0 | 0 |
| gemini:gemini-3.8-flash | substitution | 100 | alone | 10 | 0.0 | 0.0 | 27.8 | 0.0 | 0 | 2 | 4 | 0 | 0 |
| gemini:gemini-3.8-flash | substitution | 100 | marked_k3 | 10 | 50.0 | 23.7 | 76.3 | 57.1 | 5 | 4 | 1 | 0 | 0 |
| gemini:gemini-3.8-flash | vigenere | 30 | alone | 10 | 0.0 | 0.0 | 27.8 | 0.0 | 0 | 3 | 2 | 0 | 0 |
| gemini:gemini-3.8-flash | vigenere | 30 | marked_k3 | 10 | 30.0 | 10.8 | 60.3 | 36.0 | 3 | 2 | 5 | 0 | 0 |
| gemini:gemini-flash-lite-latest | playfair | 300 | alone | 20 | 0.0 | 0.0 | 16.1 | 0.0 | 0 | 19 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | playfair | 300 | marked_k1 | 20 | 30.0 | 14.5 | 51.9 | 43.2 | 6 | 14 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | playfair | 300 | marked_k3 | 20 | 30.0 | 14.5 | 51.9 | 43.2 | 6 | 14 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | playfair | 300 | plain_k1 | 20 | 30.0 | 14.5 | 51.9 | 43.2 | 6 | 14 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 80 | alone | 20 | 0.0 | 0.0 | 16.1 | 0.6 | 0 | 20 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 80 | marked_k1 | 20 | 50.0 | 29.9 | 70.1 | 74.9 | 10 | 10 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 80 | marked_k3 | 20 | 50.0 | 29.9 | 70.1 | 74.9 | 10 | 10 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 80 | plain_k1 | 20 | 50.0 | 29.9 | 70.1 | 75.1 | 10 | 10 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 100 | alone | 20 | 0.0 | 0.0 | 16.1 | 0.4 | 0 | 20 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 100 | marked_k1 | 20 | 60.0 | 38.7 | 78.1 | 70.7 | 12 | 8 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 100 | marked_k3 | 20 | 60.0 | 38.7 | 78.1 | 72.3 | 12 | 8 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | substitution | 100 | plain_k1 | 20 | 60.0 | 38.7 | 78.1 | 70.7 | 12 | 8 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | vigenere | 30 | alone | 20 | 0.0 | 0.0 | 16.1 | 0.3 | 0 | 20 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | vigenere | 30 | marked_k1 | 20 | 25.0 | 11.2 | 46.9 | 29.8 | 5 | 15 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | vigenere | 30 | marked_k3 | 20 | 25.0 | 11.2 | 46.9 | 29.8 | 5 | 15 | 0 | 0 | 0 |
| gemini:gemini-flash-lite-latest | vigenere | 30 | plain_k1 | 20 | 25.0 | 11.2 | 46.9 | 29.8 | 5 | 15 | 0 | 0 | 0 |
| - | playfair | 300 | baseline | 20 | 30.0 | 14.5 | 51.9 | 43.2 | 6 | 14 | 0 | 0 | 0 |
| - | substitution | 80 | baseline | 20 | 50.0 | 29.9 | 70.1 | 74.9 | 10 | 10 | 0 | 0 | 0 |
| - | substitution | 100 | baseline | 20 | 60.0 | 38.7 | 78.1 | 70.7 | 12 | 8 | 0 | 0 | 0 |
| - | vigenere | 30 | baseline | 20 | 25.0 | 11.2 | 46.9 | 29.8 | 5 | 15 | 0 | 0 | 0 |

### E3 · Güçlü kırıcıya göre eşleşmiş McNemar testi

| model | cond | n | baseline_success | cond_success | gained(b01) | lost(b10) | p_value |
|---|---|---|---|---|---|---|---|
| gemini:gemini-3.8-flash | alone | 40 | 0.475 | 0.0 | 0 | 19 | 0.0 |
| gemini:gemini-3.8-flash | marked_k3 | 40 | 0.475 | 0.475 | 0 | 0 | 1.0 |
| gemini:gemini-flash-lite-latest | alone | 80 | 0.4125 | 0.0 | 0 | 33 | 0.0 |
| gemini:gemini-flash-lite-latest | marked_k1 | 80 | 0.4125 | 0.4125 | 0 | 0 | 1.0 |
| gemini:gemini-flash-lite-latest | marked_k3 | 80 | 0.4125 | 0.4125 | 0 | 0 | 1.0 |
| gemini:gemini-flash-lite-latest | plain_k1 | 80 | 0.4125 | 0.4125 | 0 | 0 | 1.0 |

### E3 · Çağrı, token ve maliyet

| experiment | model | calls | input_tokens | output_tokens | cost_usd |
|---|---|---|---|---|---|
| _ledger | gemini:gemini-3.8-flash | 1 | 0 | 0 | 0.18 |
| e3 | gemini:gemini-3.8-flash | 83 | 18829 | 350043 | 1.0595 |
| e3 | gemini:gemini-flash-lite-latest | 324 | 99181 | 46507 | 0.0946 |
| e4_calibration | gemini:gemini-3.8-flash | 414 | 65866 | 350833 | 1.0854 |
| e4_calibration | ollama:gemma2:2b | 213 | 68115 | 37740 | 0.0 |
| e4_calibration | ollama:qwen2.5:3b | 215 | 76890 | 56638 | 0.0 |
| e4_test | gemini:gemini-3.8-flash | 108 | 33057 | 184502 | 0.57 |
| e4_test | ollama:gemma2:2b | 250 | 11676 | 6064 | 0.0 |
| e4_test | ollama:qwen2.5:3b | 252 | 12875 | 5965 | 0.0 |
| e5 | gemini:gemini-3.8-flash | 80 | 34303 | 160631 | 0.499 |
| e5 | gemini:gemini-flash-lite-latest | 86 | 37049 | 14005 | 0.0303 |
| e6_noise | gemini:gemini-flash-lite-latest | 143 | 63530 | 28940 | 0.0593 |
| smoke | claude-code:claude-haiku-5-5 | 4 | 7422 | 17414 | 0.0 |

### E5 · Bilgi kuramsal karşılaştırma

| alphabet | letters | H0=log2|A| | H1 | IoC | IoC_random=1/|A| | H_L(5-gram) | redundancy_D | redundancy_% | harmony_violation_rate | U_caesar | U_affine | U_vigenere | U_autokey | U_substitution | U_transposition | U_playfair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TR26 | 26 | 4.7004 | 4.087 | 0.07174 | 0.03846 | 2.785 | 1.9154 | 40.75 | 0.2073 | 2.42 | 4.33 | 14.72 | 14.72 | 46.14 | 4.96 | 39.7 |
| TR29 | 29 | 4.858 | 4.3641 | 0.06038 | 0.03448 | 2.7865 | 2.0715 | 42.64 | 0.2349 | 2.32 | 4.67 | 14.07 | 14.07 | 49.63 | 4.58 |  |

### E5 · Kırıcı başarısı

| alphabet | variant | length | arm | n | success | ci_low | ci_high | mean_acc |
|---|---|---|---|---|---|---|---|---|
| TR26 | affine | 15 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR26 | affine | 15 | kn5+dict+morph | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR26 | autokey | 50 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR26 | autokey | 50 | kn5+dict+morph | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR26 | beaufort | 50 | kn5+dict | 20 | 0.95 | 0.7639 | 0.9911 | 0.975 |
| TR26 | beaufort | 50 | kn5+dict+morph | 20 | 0.95 | 0.7639 | 0.9911 | 0.975 |
| TR26 | substitution | 100 | kn5+dict | 20 | 0.4 | 0.2188 | 0.6134 | 0.6825 |
| TR26 | substitution | 100 | kn5+dict+morph | 20 | 0.4 | 0.2188 | 0.6134 | 0.633 |
| TR26 | substitution | 150 | kn5+dict | 20 | 0.7 | 0.481 | 0.8545 | 0.832 |
| TR26 | substitution | 150 | kn5+dict+morph | 20 | 0.7 | 0.481 | 0.8545 | 0.832 |
| TR26 | substitution | 200 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 0.9938 |
| TR26 | substitution | 200 | kn5+dict+morph | 20 | 1.0 | 0.8389 | 1.0 | 0.9938 |
| TR26 | transposition | 30 | kn5+dict | 20 | 0.85 | 0.6396 | 0.9476 | 0.855 |
| TR26 | transposition | 30 | kn5+dict+morph | 20 | 0.85 | 0.6396 | 0.9476 | 0.855 |
| TR26 | vigenere | 30 | kn5+dict | 20 | 0.8 | 0.584 | 0.9193 | 0.815 |
| TR26 | vigenere | 30 | kn5+dict+morph | 20 | 0.8 | 0.584 | 0.9193 | 0.815 |
| TR26 | vigenere | 50 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR26 | vigenere | 50 | kn5+dict+morph | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR29 | affine | 15 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR29 | affine | 15 | kn5+dict+morph | 20 | 0.95 | 0.7639 | 0.9911 | 0.95 |
| TR29 | autokey | 50 | kn5+dict | 20 | 0.9 | 0.699 | 0.9721 | 0.909 |
| TR29 | autokey | 50 | kn5+dict+morph | 20 | 0.9 | 0.699 | 0.9721 | 0.91 |
| TR29 | beaufort | 50 | kn5+dict | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR29 | beaufort | 50 | kn5+dict+morph | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| TR29 | substitution | 100 | kn5+dict | 20 | 0.2 | 0.0807 | 0.416 | 0.528 |
| TR29 | substitution | 100 | kn5+dict+morph | 20 | 0.2 | 0.0807 | 0.416 | 0.533 |
| TR29 | substitution | 150 | kn5+dict | 20 | 0.65 | 0.4329 | 0.8188 | 0.8157 |
| TR29 | substitution | 150 | kn5+dict+morph | 20 | 0.65 | 0.4329 | 0.8188 | 0.8037 |
| TR29 | substitution | 200 | kn5+dict | 20 | 0.75 | 0.5313 | 0.8881 | 0.843 |
| TR29 | substitution | 200 | kn5+dict+morph | 20 | 0.75 | 0.5313 | 0.8881 | 0.8315 |
| TR29 | transposition | 30 | kn5+dict | 20 | 0.95 | 0.7639 | 0.9911 | 0.95 |
| TR29 | transposition | 30 | kn5+dict+morph | 20 | 0.95 | 0.7639 | 0.9911 | 0.95 |
| TR29 | vigenere | 30 | kn5+dict | 20 | 0.5 | 0.2993 | 0.7007 | 0.555 |
| TR29 | vigenere | 30 | kn5+dict+morph | 20 | 0.5 | 0.2993 | 0.7007 | 0.5567 |
| TR29 | vigenere | 50 | kn5+dict | 20 | 0.95 | 0.7639 | 0.9911 | 0.953 |
| TR29 | vigenere | 50 | kn5+dict+morph | 20 | 0.95 | 0.7639 | 0.9911 | 0.957 |

### E5 · LLM onarımı

| alphabet | model | variant | length | cond | n | success | ci_low | ci_high | mean_acc | solved | wrong | timeout | format | error |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TR26 | gemini:gemini-3.8-flash | autokey | 50 | marked_k3 | 20 | 0.9 | 0.699 | 0.9721 | 0.908 | 18 | 2 | 0 | 0 | 0 |
| TR26 | gemini:gemini-3.8-flash | substitution | 150 | marked_k3 | 20 | 0.8 | 0.584 | 0.9193 | 0.898 | 16 | 4 | 0 | 0 | 0 |
| TR26 | gemini:gemini-flash-lite-latest | autokey | 50 | marked_k3 | 20 | 0.9 | 0.699 | 0.9721 | 0.908 | 18 | 2 | 0 | 0 | 0 |
| TR26 | gemini:gemini-flash-lite-latest | substitution | 150 | marked_k3 | 20 | 0.8 | 0.584 | 0.9193 | 0.898 | 16 | 4 | 0 | 0 | 0 |
| TR26 | - | substitution | 150 | baseline | 20 | 0.8 | 0.584 | 0.9193 | 0.898 | 16 | 4 | 0 | 0 | 0 |
| TR26 | - | autokey | 50 | baseline | 20 | 0.9 | 0.699 | 0.9721 | 0.908 | 18 | 2 | 0 | 0 | 0 |
| TR29 | gemini:gemini-3.8-flash | autokey | 50 | marked_k3 | 20 | 0.6 | 0.3866 | 0.7812 | 0.625 | 12 | 8 | 0 | 0 | 0 |
| TR29 | gemini:gemini-3.8-flash | substitution | 150 | marked_k3 | 20 | 0.4 | 0.2188 | 0.6134 | 0.6397 | 8 | 12 | 0 | 0 | 0 |
| TR29 | gemini:gemini-flash-lite-latest | autokey | 50 | marked_k3 | 20 | 0.6 | 0.3866 | 0.7812 | 0.625 | 12 | 8 | 0 | 0 | 0 |
| TR29 | gemini:gemini-flash-lite-latest | substitution | 150 | marked_k3 | 20 | 0.4 | 0.2188 | 0.6134 | 0.6417 | 8 | 12 | 0 | 0 | 0 |
| TR29 | - | substitution | 150 | baseline | 20 | 0.4 | 0.2188 | 0.6134 | 0.6397 | 8 | 12 | 0 | 0 | 0 |
| TR29 | - | autokey | 50 | baseline | 20 | 0.6 | 0.3866 | 0.7812 | 0.625 | 12 | 8 | 0 | 0 | 0 |

### E6 · Gürültü

| method | type | length | rate | n | success | ci_low | ci_high | mean_acc |
|---|---|---|---|---|---|---|---|---|
| Güçlü çözücü | substitution | 200 | 0.0 | 20 | 0.85 | 0.6396 | 0.9476 | 0.9258 |
| Güçlü çözücü | substitution | 200 | 0.01 | 20 | 0.95 | 0.7639 | 0.9911 | 0.9587 |
| Güçlü çözücü | substitution | 200 | 0.03 | 20 | 0.95 | 0.7639 | 0.9911 | 0.922 |
| Güçlü çözücü | substitution | 200 | 0.05 | 20 | 0.7 | 0.481 | 0.8545 | 0.806 |
| Güçlü çözücü | vigenere | 80 | 0.0 | 20 | 0.95 | 0.7639 | 0.9911 | 0.96 |
| Güçlü çözücü | vigenere | 80 | 0.01 | 20 | 0.75 | 0.5313 | 0.8881 | 0.8512 |
| Güçlü çözücü | vigenere | 80 | 0.03 | 20 | 0.5 | 0.2993 | 0.7007 | 0.69 |
| Güçlü çözücü | vigenere | 80 | 0.05 | 20 | 0.05 | 0.0089 | 0.2361 | 0.2906 |
| Çözücü+LLM (gemini-flash-lite-latest) | substitution | 200 | 0.0 | 20 | 0.85 | 0.6396 | 0.9476 | 0.9258 |
| Çözücü+LLM (gemini-flash-lite-latest) | substitution | 200 | 0.01 | 20 | 0.95 | 0.7639 | 0.9911 | 0.959 |
| Çözücü+LLM (gemini-flash-lite-latest) | substitution | 200 | 0.03 | 20 | 0.95 | 0.7639 | 0.9911 | 0.922 |
| Çözücü+LLM (gemini-flash-lite-latest) | substitution | 200 | 0.05 | 20 | 0.7 | 0.481 | 0.8545 | 0.8055 |
| Çözücü+LLM (gemini-flash-lite-latest) | vigenere | 80 | 0.0 | 20 | 0.95 | 0.7639 | 0.9911 | 0.96 |
| Çözücü+LLM (gemini-flash-lite-latest) | vigenere | 80 | 0.01 | 20 | 0.75 | 0.5313 | 0.8881 | 0.8512 |
| Çözücü+LLM (gemini-flash-lite-latest) | vigenere | 80 | 0.03 | 20 | 0.5 | 0.2993 | 0.7007 | 0.69 |
| Çözücü+LLM (gemini-flash-lite-latest) | vigenere | 80 | 0.05 | 20 | 0.05 | 0.0089 | 0.2361 | 0.2906 |

### E6 · Alan dışı

| split | type | n | type_acc | break_success |
|---|---|---|---|---|
| test | caesar | 40 | 0.45 | 1.0 |
| test | affine | 40 | 0.375 | 1.0 |
| test | vigenere | 40 | 0.55 | 1.0 |
| test | beaufort | 40 | 0.4 | 1.0 |
| test | autokey | 40 | 0.925 | 1.0 |
| test | substitution | 40 | 0.475 | 0.9 |
| test | transposition | 40 | 1.0 | 0.95 |
| test | playfair | 40 | 0.95 | 0.025 |
| test | plain | 40 | 0.975 | 1.0 |
| ood | caesar | 40 | 0.475 | 1.0 |
| ood | affine | 40 | 0.4 | 1.0 |
| ood | vigenere | 40 | 0.425 | 1.0 |
| ood | beaufort | 40 | 0.375 | 0.975 |
| ood | autokey | 40 | 0.825 | 1.0 |
| ood | substitution | 40 | 0.35 | 0.475 |
| ood | transposition | 40 | 0.975 | 0.875 |
| ood | playfair | 40 | 0.925 | 0.025 |
| ood | plain | 40 | 1.0 | 1.0 |

### E6 · Crib

| type | length | crib | n | success | ci_low | ci_high | mean_acc |
|---|---|---|---|---|---|---|---|
| vigenere | 30 | yok | 20 | 0.65 | 0.4329 | 0.8188 | 0.7167 |
| vigenere | 30 | 7 harf | 20 | 0.95 | 0.7639 | 0.9911 | 0.9933 |
| vigenere | 50 | yok | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| vigenere | 50 | 7 harf | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| autokey | 40 | yok | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| autokey | 40 | 7 harf | 20 | 1.0 | 0.8389 | 1.0 | 1.0 |
| substitution | 80 | yok | 20 | 0.45 | 0.2582 | 0.6579 | 0.635 |
| substitution | 80 | 7 harf | 20 | 0.6 | 0.3866 | 0.7812 | 0.6519 |
| substitution | 100 | yok | 20 | 0.45 | 0.2582 | 0.6579 | 0.6935 |
| substitution | 100 | 7 harf | 20 | 0.6 | 0.3866 | 0.7812 | 0.676 |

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
