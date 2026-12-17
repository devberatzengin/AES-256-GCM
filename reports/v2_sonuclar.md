# Türkçe klasik şifre analizi ve doğrulanmış LLM onarımı: v2 sonuçları

Bu rapor, v1'in açık bıraktığı yöntem sorunlarını gidermek için yapılan v2 çalışmasının sonuçlarını özetler. v1'de derlem 15 KB'tı ve test pencereleri örtüşüyordu. Kırıcı zayıf bir trigramdı, yalnız tek bir kapalı model kullanılıyordu ve 0,60 eşiği hiç denenmemişti. Bütün sayılar `scripts/reproduce.py --full` ile yeniden üretilebilir. Tam tablolar [`v2_tablolar.md`](v2_tablolar.md) dosyasında, şekiller `output/v2/` altında.

**Başarı ölçütü:** Harflerin en az %90'ı doğruysa metin "çözüldü" sayılır. Oranların yanında Wilson %95 güven aralığı (GA) verilir.

## Sonuç özeti

| Soru | Cevap |
|---|---|
| Veri yeterli mi, sızıntı var mı? | 384 belge, 804 bin harf; belge düzeyinde eğitim / kalibrasyon / test / alan dışı bölmesi; pencere örtüşmesi ve belge sızıntısı 0 (E0). |
| Güçlü baz ne kadar güçlü? | KN 5-gram + sözlük kırıcı, yerine koymada 150 harfte %86 (v1: %8), Playfair 400'de %70 (v1: %44) (E2). |
| Tür tanıma ne kadar iyi? | 9 sınıfta %68 (XGBoost), 300+ harfte %75; Sezar/Affine/yerine koyma ve Vigenère/Beaufort birbirine karışıyor (E1). |
| LLM tek başına çözebiliyor mu? | Hayır: Flash-Lite 0/80, 3.8 Flash 0/40 (E3). |
| LLM onarımı zor sınırda yardım ediyor mu? | Başarı oranında hayır (4 hücre, iki model, McNemar b01 = b10 = 0). Kabul edilen onarımlar yalnız doğruluğu artırdı; hiçbir metni bozmadı (E3). |
| Halüsinasyon eşiği çalışıyor mu? | Evet, ama tek başına değil. T ≥ 0,70 ve dil kazancı > 0,04 kuralı test belgelerinde 0 uydurma ve 0 bozulan doğru metinle 13 metin kurtardı (E4). |
| 26 mı 29 harf mi? | 29 harf bilgi bakımından zengin (H1 4,36 bit), ama kırması daha zor: yerine koyma 200'de %75'e karşı %100 (E5). |
| Dayanıklılık? | Vigenère silmeye çok duyarlı (%5 gürültüde %5 başarı); yerine koyma alan dışı metinde %90'dan %48'e düşüyor; 7 harflik crib Vigenère 30'u %65'ten %95'e çıkarıyor (E6). |
| İkili veri? | ECB yalnız blok tekrarı varsa tespit ediliyor (hizalı kayıtlar %100, düz metin 2 KB'de %19); nonce tekrarı 60/60, yanlış alarm 0 (E7). |

Toplam API maliyeti: **$3,58** Gemini; yerel modeller ücretsiz; Claude kullanılmadı.


## E0. Veri ve sızıntı denetimi

| Bölme | Belge | Harf (TR26) |
|---|---|---|
| Eğitim | 250 | 515 k |
| Kalibrasyon | 36 | 80 k |
| Test | 71 | 162 k |
| Alan dışı (eski edebî Türkçe + teknik yazı) | 27 | 47 k |

- **Derlem:** 384 belge, beş alan (ansiklopedi, edebiyat, haber, tarih, teknik). Kaynak Vikipedi, Vikihaber ve Vikikaynak; lisans CC BY-SA ya da kamu malı.
- **Bölme:** Belge düzeyinde, alan katmanlı yapıldı.
- **Sızıntı denetimi (`output/v2/e0/leakage.json`):**
  - Bölmeler arasında ortak belge: 0.
  - 400 test penceresi arasında örtüşme: 0.
  - Test pencerelerinin eğitim metninde birebir geçmesi: 300 denemede 0.

Dil modelinin test belgelerindeki çapraz entropisi (bit/harf, TR26):

| Model | Test | Alan dışı |
|---|---|---|
| v1 trigram (eski 15 KB derlem) | 3,50 | 3,58 |
| KN 3-gram | 3,24 | 3,39 |
| KN 4-gram | 2,99 | 3,29 |
| KN 5-gram | **2,79** | 3,26 |

Kneser-Ney 5-gram, eski modelden harf başına 0,72 bit daha az belirsizlik bırakıyor. Alan dışında fark küçülüyor (0,32 bit); model eski edebî dile ve teknik yazıya daha az uyuyor.

## E1. Şifre türü tanıma

Sınıflandırıcıya 9 sınıf soruluyor: düz metin, Sezar, Affine, Vigenère, Beaufort, Autokey, yerine koyma, sütunlu yer değiştirme ve Playfair.

- **Eğitim verisi:** Her tür için eğitim belgelerinden 600 pencere, uzunluklar 40–500 harf. Örnekler belge kimliğiyle gruplandı ve çapraz doğrulama `GroupKFold(5)` ile yapıldı; aynı belge hem eğitimde hem doğrulamada yer almıyor.
- **Test verisi:** Ayrık test belgelerinden, her uzunluk kovasında tür başına 50 örnek; toplam 1 800.
- **Kısaltma:** Zaman nedeniyle eğitim kümesi planlanandan küçük tutuldu (tür başına 1 200 yerine 600, kova başına 100 yerine 50).

| Model | GroupKFold doğruluğu | Test doğruluğu [%95 GA] | 40–80 harf | 300–500 harf |
|---|---|---|---|---|
| Rastgele orman | 71,2 ± 0,6 | 66,6 [64,3–68,7] | 53,3 | 73,3 |
| **XGBoost** | 72,2 ± 1,1 | **68,1** [66,1–70,1] | 56,4 | 74,9 |
| LightGBM | 72,2 ± 1,5 | 67,9 [65,7–69,9] | 54,2 | 75,1 |
| 1D-CNN (karakter dizisi) | 55,3 ± 1,4 | 58,9 [56,7–61,1] | 47,8 | 65,1 |

- **Modeller arası fark:** Üç ağaç modeli istatistiksel olarak ayırt edilemiyor; GA'lar üst üste biniyor. XGBoost üretim modeli olarak seçildi.
- **1D-CNN:** Bu veri büyüklüğünde elle tasarlanmış 17 özelliğin gerisinde kalıyor.
- **Ayırt etmesi kolay sınıflar** (F1 0,92–1,00): düz metin, sütunlu yer değiştirme, Playfair (çift harf yapısı). Autokey de iyi ayrılıyor (0,86).
- **Karışan sınıflar:** Tek alfabeli şifreler (Sezar 0,53, Affine 0,44, yerine koyma 0,39) ve Vigenère/Beaufort (0,49/0,52). Bu şifreler harf sıklığını aynı biçimde koruyor ya da aynı periyodik yapıyı paylaşıyor. Kırıcı bu yüzden sınıflandırıcının ilk üç türünü ve bütün tek alfabeli şifreleri dener; uzunluk cezalı dil puanı kararı verir.

**Özellik grubu ablasyonu** (rastgele orman, test doğruluğu, tüm özelliklerle 66,6):

| Çıkarılan grup | Doğruluk | Δ |
|---|---|---|
| IoC grubu | 61,4 | **−5,1** |
| Ki-kare grubu | 64,2 | −2,4 |
| Playfair grubu | 65,2 | −1,3 |
| Dil modeli grubu | 67,2 | +0,6 |
| Biçimbilim grubu | 67,2 | +0,7 |
| Yalnız v1'in 8 özelliği | 65,0 | −1,6 |

Biçimbilim özellikleri (ünlü uyumu, ek sıklığı, hece yapısı) tür tanımaya katkı **yapmıyor**. Şifreli metinde bu sinyaller zaten bozuk. Biçimbilimin işe yaradığı yer kırıcının puanlaması (E2). SHAP ve permütasyon önemi şekilleri: `output/v2/e1/shap_lgbm.png`, `permutation_rf.png`.


## E2. Kırıcı ablasyonu ve "zor sınır"

Her hücrede 50 test penceresi var. Bir şifre türünün bütün örnekleri, hangi uzunlukta olursa olsun, birbiriyle örtüşmez. Şifre türü verildi; kırıcı yalnız anahtarı arar.

Altı kol karşılaştırıldı:
- v1 trigramı (eski 15 KB derlem),
- KN 3-gram,
- KN 4-gram,
- KN 5-gram,
- 5-gram + sözlük,
- 5-gram + sözlük + biçimbilim.

Başarı % [Wilson %95 GA]:

| Hücre | v1 trigram | KN 5-gram | 5-gram + sözlük + biçimbilim |
|---|---|---|---|
| Yerine koyma 60 | 4 [1–13] | 28 [17–42] | 30 [19–44] |
| Yerine koyma 80 | 2 [0–10] | 42 [29–56] | 44 [31–58] |
| Yerine koyma 100 | 4 [1–13] | 52 [39–65] | 58 [44–71] |
| Yerine koyma 150 | 8 [3–19] | 84 [71–92] | 86 [74–93] |
| Yerine koyma 200 | 28 [17–42] | 92 [81–97] | 94 [84–98] |
| Vigenère 30 | 50 | 58 | 58 |
| Vigenère 50 | 90 | 100 | 98 |
| Uzun anahtarlı Vigenère (10–14) 80 | 78 | 98 | 98 |
| Beaufort 30 | 56 | 62 | 62 |
| Autokey 30 | 58 | 70 | 70 |
| Sütunlu yer değiştirme 30 | 76 | 96 | 96 |
| Affine 15 | 84 | 100 | 100 |
| Playfair 300 | 8 [3–19] | 46 [33–60] | 46 [33–60] |
| Playfair 400 | 44 [31–58] | 70 [56–81] | 70 [56–81] |

Tablonun tamamı [`v2_tablolar.md`](v2_tablolar.md) dosyasında, eğriler `output/v2/e2/success_*.png` altında.

- **Güçlü baz zayıf bazdan çok daha iyi.**
  - Yerine koymada 100 harfte başarı %4'ten %58'e, 150 harfte %8'den %86'ya çıkıyor.
  - Kazancın büyük kısmı 3-gram'dan 5-gram'a geçişten geliyor. Sözlük ve biçimbilim yerine koymada küçük ama tutarlı bir katkı yapıyor (+2 ile +6 puan); GA'lar içinde.
- **İki ayrı sorun çıktı; bunlar model hatası değil, arama hatasıydı.**
  1. İlk koşuda KN modelleri v1'den kötü çıktı. Teşhis şuydu: doğru metin daha yüksek puan alıyordu, yani hata modelde değil aramadaydı. Kaba-ince aramayla (yumuşatılmış trigramla ara, 5-gramla incele) düzeldi.
  2. Uzun anahtarlı Vigenère'de anahtar uzunluğu sınırı (12) 13–14 harflik anahtarları dışarıda bırakıyordu. Sınır kaldırılınca 80 harfte başarı %64'ten %98'e çıktı.
- **Playfair:** Tavlama yeniden ayarlandı (30 bin adım, toplam ölçekte sıcaklık 0,012·n). 400 harfte başarı %0'dan %70'e çıktı. Playfair'de bütün KN kolları aynı yumuşatılmış trigramla arandığı için sonuçları birebir aynı; model sırası yalnız son seçimde fark yaratabiliyor, burada yaratmadı.
- **Zor sınır:** Güçlü bazın %20–80 başardığı hücreler (`frontier.json`):
  - Playfair 300 (%46),
  - yerine koyma 80 (%44) ve 100 (%58),
  - Vigenère 30 (%58),
  - Beaufort 30 (%62),
  - Autokey 30 (%70).

  E3 bunların ilk dördünde koşuldu. Düzeltilmeden önceki tablo `output/v2/e2/summary_before_fix.csv` dosyasında.


## E4. Tutarlılık eşiği gerçek halüsinasyonlarla kalibre edildi

v1'deki 0,60 eşiği hiç tetiklenmemişti, çünkü LLM'e verilen metinler zaten iyiydi.

**Kurulum:**
- Kalibrasyon belgelerinden 6 şifre türü için metinler alındı. Doğru anahtar q ∈ {0; 0,1; 0,3; 0,5; 0,7; 0,9} oranında bilerek bozuldu, böylece kısmen doğru başlangıç çözümleri üretildi.
- Her model bu çözümlere 3 düzeltme adayı önerdi.
- Her aday için anahtar uyduruldu ve T hesaplandı. Anahtarla yeniden çözülen metnin doğruluğu başlangıca göre yardım / zarar / etkisiz olarak etiketlendi.
- **Uydurma (halüsinasyon) tanımı:** LLM metnin en az %30'unu yeniden yazmış ve aday büyük ölçüde yanlış (<%50 doğru).
- Kural kalibrasyon belgelerinde seçildi, ayrık test belgelerinde doğrulandı. Şekiller: `output/v2/e4/roc.png`, `pr.png`.

**Modellerin davranışı (kalibrasyon, 216 istem/model):**

| Model | Kullanılabilir aday | "Değiştirecek bir şey yok" | Biçim hatası / kesilme / ret |
|---|---|---|---|
| Gemini 3.8 Flash | 347 aday | 23 | 0 / 19 / 15 |
| Qwen2.5-3B (yerel) | 44 aday | 143 | 29 / 6 / 0 |
| Gemma2-2B (yerel) | 5 aday | 211 | 0 / 0 / 0 |

Küçük yerel modeller metni neredeyse hiç değiştirmiyor ya da yanlış uzunlukta yazıyor. Bu yüzden halüsinasyon örneklerinin çoğu Flash'tan geliyor.

**Bulgular:**

1. **T uydurmayı onarımdan ayırıyor.** Kalibrasyonda uydurmaların %95'inde T ≤ 0,44, gerçek onarımların %95'inde T ≥ 0,90. Metni baştan yazan bir LLM'in metnini tek bir anahtar açıklayamıyor.

2. **T tek başına yetmiyor.** Yerine koymada LLM doğru ya da neredeyse doğru bir metinde bir iki harfi *yanlış* değiştirdiğinde, yanlış değişiklik de bir anahtarla tutarlı oluyor (T ≈ 0,99). Bu küçük bozulmalar hiçbir T eşiğiyle elenemiyor. Kesinlik %95'e hiçbir eşikte ulaşılamadı: en iyi değer %73. Seçim ölçütü bu yüzden "net kurtarılan harf" oldu.

3. **Kalibre edilen kural:** T ≥ 0,70 **ve** onarım sonrası dil puanı > önce + 0,04 (harf başına).

Test belgelerinde:

| Kural | Kabul | Kabul edilen uydurma | Bozulan doğru metin | Kurtarılan metin | Kazanılan / kaybedilen harf-puanı | En kötü kayıp |
|---|---|---|---|---|---|---|
| Yalnız T ≥ 0,30 | 37 | 3 | 3 | 16 | 367 / 22,8 | 5 puan |
| T ≥ 0,70 | 34 | 0 | 3 | 13 | 235 / 22,8 | 5 puan |
| **T ≥ 0,70 ve dil kazancı > 0,04** | 30 | **0** | **0** | 13 | 235 / 18,8 | 5 puan |

Ortak kural testte hiçbir uydurmayı kabul etmedi ve hiçbir doğru metni bozmadı. Geriye kalan zararlar yerine koymada en fazla 5 harf-puanlık kozmetik bozulmalar.

Bedeli: T ≥ 0,30 kuralına göre 3 metin daha az kurtarılıyor. Bu 3 kazanç, düşük T ile kabul edilen ama sonradan işe yarayan adaylardan geliyor; kalibrasyonda bu güvenilir değildi. Kural `src/data/calibration_v2.json` dosyasına yazılır; onarım döngüsü ve web paneli kuralı buradan okur.


## E3. LLM ana deneyi: zor sınırda LLM ne katıyor? (kısaltılmış)

**Hücreler:** E2'nin zor sınırından dört hücre: Playfair 300, yerine koyma 80 ve 100, Vigenère 30. Her hücrede 20 test örneği var. Tür bilinmiyor; sınıflandırıcı + kırıcı uçtan uca koşuyor.

**Koşullar:**
- **LLM tek başına:** Şifreli metin, yöntem ipuçlarıyla birlikte modele veriliyor.
- **Güçlü çözücü:** LLM yok.
- **Çözücü + LLM onarımı**, üç biçimde: düz istem k = 1, işaretlemeli istem k = 1, işaretlemeli istem top-3. Her biçimde en çok 2 tur; aday E4 kuralıyla kabul ediliyor (T ≥ 0,70 ve dil kazancı > 0,04).

**Modeller:**
- Gemini Flash-Lite: bütün koşullar.
- Gemini 3.8 Flash: yalnız iki ana koşul, her hücrenin ilk 10 örneğinde. Bu örnekler aynı olduğu için karşılaştırma eşleşmiş kalıyor.

**Kısaltma:** Plan 6 hücre, n = 30 ve 4 modeldi (Pro, Flash, 2 yerel). Zaman ve bütçe nedeniyle küçültüldü.

Başarı %, ≥%90 doğru harf:

| Hücre | Çözücü | Flash-Lite tek başına | Flash-Lite + onarım (düz k1 / işaretli k1 / işaretli k3) | 3.8 Flash tek başına (n = 10) | Çözücü, aynı 10 örnek | 3.8 Flash + işaretli k3 (n = 10) |
|---|---|---|---|---|---|---|
| Playfair 300 | 30 | 0 | 30 / 30 / 30 | 0 | 40 | 40 |
| Yerine koyma 80 | 50 | 0 | 50 / 50 / 50 | 0 | 70 | 70 |
| Yerine koyma 100 | 60 | 0 | 60 / 60 / 60 | 0 | 50 | 50 |
| Vigenère 30 | 25 | 0 | 25 / 25 / 25 | 0 | 30 | 30 |
| **Toplam** | 41,3 (33/80) | **0** (0/80) | 41,3 / 41,3 / 41,3 | **0** (0/40) | 47,5 (19/40) | 47,5 (19/40) |

**McNemar (eşleşmiş).** Hiçbir onarım koşulu çözücünün çözemediği bir örneği çözmedi, çözdüğü bir örneği de kaybetmedi. Bütün onarım koşullarında b01 = b10 = 0 ve p = 1. LLM-tek-başına koşulu çözücüye göre anlamlı biçimde kötü: Flash-Lite'ta 33 kayıp, 3.8 Flash'ta 19 kayıp, ikisinde de p < 0,001.

**Bulgular:**

1. **LLM'ler tek başına şifreyi çözemiyor.**
   - Flash-Lite her örnekte akıcı ama uydurma bir Türkçe metin döndürdü. Ortalama doğru harf %0,3–0,6, yani rastgeleden farksız.
   - 3.8 Flash 40 örneğin 15'inde 120 saniyelik süreyi doldurdu ve 12'sinde token sınırında kesildi. Geri kalanlar da yanlıştı.
   - Bu, E4'teki "T ile yakalanan uydurma" bulgusunun uçtan uca karşılığı.

2. **Onarım, ≥%90 eşiğinde başarıyı değiştirmedi, ama metni bozmadı da.** Kabul kuralından geçen birkaç onarım doğruluğu artırdı:

   | Model | Hücre | Doğruluk: önce → sonra |
   |---|---|---|
   | 3.8 Flash | yerine koyma 80 | 0,49 → 0,56 |
   | 3.8 Flash | yerine koyma 80 | 0,96 → 1,00 |
   | 3.8 Flash | yerine koyma 100 | 0,93 → 0,98 |
   | Flash-Lite, işaretli k3 | yerine koyma 100 | 0,15 → 0,47 |
   | Flash-Lite, düz k1 | yerine koyma 80 | 0,96 → 1,00 |

   Hiçbiri başarısız bir örneği eşiğin üstüne taşımadı. Hiçbir örnekte doğruluk düşmedi.

3. **Neden yardım etmiyor?** Zor sınırdaki başarısızlıklar iki türlü:
   - **Çözücü tamamen yanlış anahtarda takılmış.** Ortalama doğru harf yerine koymada %15–50, Vigenère 30'da %30. Bu durumda LLM'in görebileceği bir Türkçe ipucu yok. Önerdiği metin anahtarla açıklanamıyor (T düşük) ya da dil puanını artırmıyor.
   - **Sınıflandırıcı türü yanlış seçmiş.** Örneğin Vigenère 30 örneklerinin yalnız 8/20'si Vigenère olarak tanındı; 8'i Beaufort, 4'ü tek alfabeli bir şifre sanıldı. Playfair 300'de bu oran 15/20. Bunu harf düzeltmesi onaramaz.

   LLM'in işe yaradığı "%80–95 doğru, birkaç harf yanlış" durumu, güçlü çözücüyle zor sınırda nadiren oluşuyor. Kırıcı ya tamamen tutturuyor ya tamamen kaçırıyor.

4. **İşaretleme ve top-k fark yaratmadı.** Düz, işaretli k1 ve işaretli k3'ün başarısı birebir aynı. Ortalama doğru harfte işaretli k3 yerine koyma 100'de 0,707'den 0,723'e çıktı (tek bir örnek, 0,15 → 0,47). Maliyet ise üç katın üstünde: örnek başına ortalama süre düz k1'de 16 sn, işaretli k1'de 41 sn, işaretli k3'te 75 sn.

5. **Güvenilirlik.** 3.8 Flash onarım çağrılarının 11/43'ünde 90 saniyelik süreyi doldurdu, 9/43'ünde güvenlik reddi verdi. Flash-Lite'ın 324 çağrısında ret ya da kesilme yok (bir istisna, tek başına koşulda bir kesilme). Toplam maliyet: Flash $1,06 (83 çağrı), Flash-Lite $0,095 (324 çağrı). Bkz. `output/v2/e3/costs.csv`.

**Sonuç.** Bu kurulumda LLM onarımının değeri "çözücünün çözemediğini çözmek" değil, **"çözücünün bulduğunu bozmadan son birkaç harfi düzeltmek"**. Bunu da E4 kuralının güvencesiyle yapıyor. Daha güçlü modeller (Gemini Pro, Claude) ve daha büyük n ile bu sonucun değişip değişmediği açık bir soru.


## E5. 26 harf mi, 29 harf mi?

Değerler test belgelerinden hesaplandı:

| | TR26 (katlanmış) | TR29 (Türk alfabesi) |
|---|---|---|
| log2 \|A\| | 4,70 | 4,86 |
| Harf entropisi H1 | 4,09 | 4,36 |
| Doğal metin IoC (rastgele = 1/\|A\|) | 0,0717 (0,0385) | 0,0604 (0,0345) |
| Entropi hızı H_L (KN 5-gram) | 2,785 | 2,787 |
| Fazlalık D = log2\|A\| − H_L | 1,92 bit/harf (%40,8) | 2,07 bit/harf (%42,6) |
| Teklik uzaklığı U = H(K)/D: Sezar | 2,4 | 2,3 |
| Affine | 4,3 | 4,7 |
| Vigenère (6 harflik anahtar) | 14,7 | 14,1 |
| Yerine koyma | 46,1 | 49,6 |
| Sütunlu yer değiştirme (6 sütun) | 5,0 | 4,6 |
| Kelime içi ünlü uyumu ihlali (doğal metin) | %20,7 | %23,5 |

Katlama bilgi yok etmiyor, yalnız yeniden dağıtıyor. Entropi hızı iki alfabede neredeyse aynı (2,785 ve 2,787 bit). Bu yüzden TR29'daki ek fazlalık tamamen alfabenin büyümesinden geliyor. Teklik uzaklığında anahtar uzayı da büyüyor (29! > 26!), bu yüzden yerine koymada TR29 kuramsal olarak biraz *daha fazla* metin ister. Kısa anahtarlı şifrelerde (Sezar, Vigenère) ise biraz daha az ister.

TR29'da ünlü uyumu ihlali daha yüksek ölçülüyor. Bunun nedeni katlamanın ı/i, o/ö, u/ü ayrımını silmesi: TR26'da yuvarlaklık uyumu ölçülemiyor bile. Biçimbilim sinyali TR29'da daha zengin; kalibre edilen biçimbilim ağırlığı da buna uyuyor (TR26'da μ = 0,15, TR29'da μ = 0,6).

### Kırıcı ve LLM onarımı, 26 ve 29 harf (kısaltılmış: n = 20/hücre)

Zaman nedeniyle bu bölüm kısaltıldı: hücre başına 20 örnek, LLM olarak yalnız Gemini Flash ailesi. GA'lar bu yüzden geniş, ±20 puana varıyor. Şifre türü verildi.

Kırıcı başarısı %, 5-gram + sözlük kolu; parantezde biçimbilim eklenince:

| Hücre | TR26 | TR29 |
|---|---|---|
| Yerine koyma 100 | 40 (40) | 20 (20) |
| Yerine koyma 150 | 70 (70) | 65 (65) |
| Yerine koyma 200 | 100 (100) | 75 (75) |
| Vigenère 30 | 80 (80) | 50 (50) |
| Vigenère 50 | 100 (100) | 95 (95) |
| Autokey 50 | 100 (100) | 90 (90) |
| Beaufort 50 | 95 (95) | 100 (100) |
| Sütunlu yer değiştirme 30 | 85 (85) | 95 (95) |
| Affine 15 | 100 (100) | 100 (95) |

- **Uzun metinde TR29 daha zor.** Yerine koyma 200 harfte %100'e karşı %75, Vigenère 30'da %80'e karşı %50. Bu, teklik uzaklığı tablosuyla uyumlu: 29 harfte yerine koymanın anahtar uzayı daha büyük (29! > 26!). Ayrıca 29 harflik n-gram tabloları aynı eğitim metninden daha seyrek tahmin ediliyor.
- **Sütunlu yer değiştirmede TR29 biraz daha iyi** (%95'e karşı %85). Bu şifre harfleri değiştirmediği için yalnız dil modelinin ayırt ediciliği önemli; burada ı/i, ö/o ayrımı yardımcı oluyor olabilir. n = 20 ile bu fark anlamlı değil.
- **Biçimbilim başarıyı değiştirmedi.** Ortalama doğru harf oranı en fazla 0,05 oynadı ve yön tutarsızdı: TR26 yerine koyma 100'de 0,68 → 0,63, TR29 Vigenère 50'de 0,953 → 0,957. Kalibrasyon ızgarasındaki kazanç da küçüktü; sözlük ve biçimbilim birlikte ortalama doğruluğu TR26'da 0,559 → 0,569, TR29'da 0,400 → 0,420 artırdı (`tuning_*.csv`). Bu iki katmanın asıl etkisi yerine koymada birkaç puanlık başarı kazancı (E2); n = 20 bu kadar küçük bir farkı ölçemez.

**LLM onarımı** (yerine koyma 150 ve Autokey 50, işaretlemeli prompt, top-3):

| | Çözücü | + Gemini Flash-Lite | + Gemini 3.8 Flash |
|---|---|---|---|
| TR26 | 80 / 90 | 80 / 90 | 80 / 90 |
| TR29 | 40 / 60 | 40 / 60 | 40 / 60 |

Bu hücrelerde LLM onarımı hiçbir metni düzeltmedi, ama hiçbirini bozmadı da.

- **Flash-Lite:** Önerdiği adaylar başlangıçtan daha iyi değildi; örneğin %85,3 doğru bir metin için %84,7 doğru bir aday. Döngü bunları doğru şekilde reddetti: ya anahtar değişmedi ya dil puanı artmadı.
- **Gemini 3.8 Flash:** Sağlayıcı düzeltilmeden önce koşuldu. Çağrıların %25'i düşünme token'ları yüzünden kesildi, %25'i güvenlik filtresiyle boş döndü. Bu yüzden bu satır modelin gücünü değil, o koşudaki teknik sorunları yansıtıyor; aynı sorun E3'te giderildi.
- **TR29'daki düşük çözücü sonucu,** E5 kırıcı tablosundan (tür verili) farklı olarak sınıflandırıcıyı da içeriyor. 29 harflik sınıflandırıcı Autokey'in 8/20'sini Vigenère ya da Beaufort sandı.


## E6. Gürültü, alan dışı metin ve crib (kısaltılmış: n = 20)

### Gürültü

Şifreli metne %1, %3 ve %5 oranında gürültü eklendi. Gürültülü her konum ya rastgele bir harfle değiştirildi ya da silindi. Tür bilinmiyor; sınıflandırıcı + kırıcı. Başarı, hizalama sonrası en az %90 doğru harf. Her gürültü düzeyinde aynı 20 metin kullanıldı.

| | %0 | %1 | %3 | %5 |
|---|---|---|---|---|
| Yerine koyma 200, kırıcı | 85 | 95 | 95 | 70 |
| Yerine koyma 200, kırıcı + LLM (Flash-Lite) | 85 | 95 | 95 | 70 |
| Vigenère 80, kırıcı | 95 | 75 | 50 | **5** |
| Vigenère 80, kırıcı + LLM (Flash-Lite) | 95 | 75 | 50 | 5 |

- **Vigenère silmeye karşı kırılgan.** Tek bir silme, sonraki bütün harflerin anahtar sütununu kaydırıyor; metnin geri kalanı yanlış anahtarla çözülüyor.
- **Yerine koyma dayanıklı.** Bozuk harf yalnız kendisini etkiliyor. %1–3'teki küçük artış %0'a göre anlamlı değil (aynı GA).
- **LLM onarımı gürültüde de bir şey değiştirmedi.** Gürültünün asıl zararı Vigenère'deki sütun kayması, bunu harf düzeltmesi onaramıyor. Döngü kayma sonrası metne uyan tek bir anahtar bulamadığı için önerileri reddetti.
- Bu, tasarımın bir sınırını da gösteriyor: anahtar doğrulaması "şifreli metin hatasız" varsayımına dayanıyor. Silmeye dayanıklı bir sürüm, hizalamalı (düzenleme mesafeli) bir tutarlılık ölçüsü gerektirir.

### Alan dışı metin

Test belgeleri ile eğitimde hiç görülmemiş metinler karşılaştırıldı: eski edebî Türkçe (Vikikaynak) ve teknik yazı. Her türden 100 ve 200 harflik 40 örnek; kırmada tür verildi.

| Tür | Tür tanıma: test / alan dışı | Kırma: test / alan dışı |
|---|---|---|
| Yerine koyma | 48 / 35 | **90 / 48** |
| Sütunlu yer değiştirme | 100 / 98 | 95 / 88 |
| Beaufort | 40 / 38 | 100 / 98 |
| Autokey | 93 / 83 | 100 / 100 |
| Sezar, Affine, Vigenère | 38–55 / 40–48 | 100 / 100 |
| Playfair | 95 / 93 | 3 / 3 (100–200 harf, kırıcının sınırı) |

En büyük düşüş yerine koymada: %90'dan %48'e. Bu şifre, anahtar uzayı en büyük olduğu için dil modeline en çok dayanan tür. Alan dışı metnin entropisi daha yüksek (E0: 3,26 bit/harf, test 2,79), bu da dil modelinin ayırt ediciliğini azaltıyor. Kısa anahtarlı şifreler alan değişikliğinden etkilenmiyor.

### Crib (bilinen düz metin parçası)

Konumu bilinmeyen 7 harflik bir parça verildi.

| Hücre | Crib yok | 7 harflik crib |
|---|---|---|
| Vigenère 30 | 65 [43–82] | **95** [76–99] |
| Vigenère 50 | 100 | 100 |
| Autokey 40 | 100 | 100 |
| Yerine koyma 80 | 45 [26–66] | 60 [39–78] |
| Yerine koyma 100 | 45 [26–66] | 60 [39–78] |

- **Periyodik şifrelerde crib çok etkili.** Her olası konum, kapsadığı anahtar sütunlarını kesin olarak belirliyor.
- **Yerine koymada kazanç daha küçük** (+15 puan, GA içinde). 7 harf 26 eşlemenin yalnız 5–7'sini sabitliyor.


## E7. İkili veri ve şifreleme kipi modülü

Modülün yaptıkları:
- Anahtarsız olarak düz metin, sıkıştırılmış veri, kodlama (Base64/Base32/hex), özet, AES-ECB, tekrarsız blok şifre (CBC) ve akış kipi (CTR/GCM) arasında ayrım yapar.
- Birden çok paket verilirse GCM nonce tekrarını arar.

Eğitim verisi eğitim belgelerinden, değerlendirme verisi test belgelerinden üretildi (sınıf başına 150 örnek).

| Ölçüm | Sonuç |
|---|---|
| 6 sınıflı bayt-özellik sınıflandırıcı doğruluğu | %88 (64 bayt: %84 → 1–2 KB: %97) |
| Düz metin, kodlama | 150/150, 150/150 |
| AES-ECB ↔ CBC karışması | ECB'nin 40/150'si CBC sanıldı, CBC'nin 46/150'si ECB sanıldı |
| Blok tekrarıyla ECB tespiti (kural katmanı), 32 baytlık hizalı kayıtlar | %100 (128 B'tan itibaren) |
| Aynı yöntem, 73 baytlık hizasız kayıtlar | 128–512 B: %0 · 2 KB: %100 |
| Aynı yöntem, doğal Türkçe metin | 512 B: %1 · 2 KB: %19 |
| CBC / CTR / GCM'de yanlış ECB alarmı | 0 / 2 700 |
| Nonce tekrarı tespiti (60 tekrar, 60 temiz çift) | 60/60 yakalandı, 0 yanlış alarm |
| C1⊕C2 "metinsellik" puanı | tekrarda 0,57–0,76, bağımsızda 0,30–0,44 (ayrık) |

ECB'yi şifreli metinden tanımanın tek yolu blok tekrarıdır. Bu yüzden ECB yalnız düz metinde 16 bayta hizalı tekrar varsa görünür (kayıtlar, görüntüler). Doğal metinde 2 KB'ta bile beşte birden azında görünüyor. Tekrar yoksa ECB, CBC ve CTR/GCM istatistiksel olarak ayırt edilemez: hepsi tekdüze rastgele görünür. Sınıflandırıcının ECB/CBC karışması da bu sınırın ölçümüdür.

Aynı nedenle "AES'i makine öğrenmesiyle kırmak" denenmedi. Güvenli bir blok şifrenin çıktısı rastgeleden hesaplamaya dayalı olarak ayırt edilemez; öğrenilecek bir sinyal yoktur. Modülün gösterdiği güvenlik açıkları *kullanım* hatalarıdır:
- ECB kipi,
- nonce tekrarı (C1⊕C2 = P1⊕P2; bilinen bir parça diğer mesajı açar, `crib_drag`),
- zayıf parola (PBKDF2 sözlük saldırısı, v1 modülü).

## Sınırlar ve kısaltmalar

**Zaman ve bütçe nedeniyle yapılan kısaltmalar.** Bunlar planlanan tasarımdan sapmalardır:

| Deney | Plan | Yapılan |
|---|---|---|
| E1 | Tür başına 1 200 eğitim, kova başına 100 test | 600 / 50 |
| E3 | ≤6 hücre, n = 30, 4 model (Gemini Pro, Flash, 2 yerel) | 4 hücre, n = 20; Flash-Lite bütün koşullarda, Gemini 3.8 Flash yalnız iki ana koşulda ve ilk 10 örnekte; Pro ve yerel modeller koşulmadı |
| E5 | n = 50 kırıcı, n = 30 LLM, yerel + Flash | n = 20 / 20, yalnız Flash ailesi |
| E6 | n = 30, yerel model + Flash | n = 20, gürültü kolunda yalnız Flash-Lite |

Küçük n, GA'ların ±15–20 puana kadar genişlemesi demektir. Bu tablolarda 10 puandan küçük farklar anlamlı sayılmamalı.

**LLM'ler ve ölçme ayrıntıları:**

- **Claude koşulmadı.** Sağlayıcısı kodda var (`claude-code:` ve `anthropic:`), ama kullanıcının isteğiyle bu çalışmada kullanılmadı.
- **Gemini 3.8 Flash düşünme bütçesini yok sayıyor.** `thinkingBudget: 0` da 512 de uygulanmıyor; model çağrı başına 2 500–5 000 düşünme token'ı harcıyor. E4 ve E5'teki Flash koşularında bu, çağrıların bir kısmının 4 096 token sınırında kesilmesine yol açtı. Sağlayıcı artık görünür yanıt bütçesinin üstüne ayrıca 8 192 token'lık düşünme payı veriyor. Yine de "aynı token bütçesi" ilkesi bu model için yalnız görünür çıktı düzeyinde sağlanıyor.
- **Ret.** Gemini, Vikipedi metinlerinin bir kısmında bile rastgele güvenlik reddi veriyor (E4 kalibrasyonunda %4). `BLOCK_NONE` ayarı bunu önlemedi. Retler ayrı bir durum olarak sayıldı.
- **Küçük yerel modeller.** Qwen2.5-3B ve Gemma2-2B, istenen biçimde (boşluksuz, tam uzunlukta, büyük harf) düzeltme yazmakta zorlandı. Çoğunlukla metni olduğu gibi geri verdiler. Bu nedenle E3'te koşulmadılar; E4'te halüsinasyon kaynağı olarak katkıları küçük kaldı.
- **E4 halüsinasyon örneklemi küçük.** 10 uydurma. "T ≤ 0,44" gibi yüzdelik değerler bu küçük örneklemden geliyor.

**Kalan teknik sınırlar:**

- **Tür tanıma** 40–80 harflik metinde %56'da kalıyor. Kırıcı birkaç türü deneyerek bunu kısmen telafi ediyor.
- **Playfair kırıcısı** 300 harfin altında hâlâ zayıf (%14 / 200 harf).
- **AES'in kendisi kırılmaz.** İkili veri modülü yalnız kullanım hatalarını (ECB, nonce tekrarı, zayıf parola) gösteriyor.

## Tekrar üretme

```
python scripts/reproduce.py --quick                   # duman koşusu (CI'da da koşulur)
python scripts/reproduce.py --full --stage e0,e1,e2   # LLM gerektirmeyen deneyler
LLM_BUDGET_USD=5 python scripts/reproduce.py --full --stage e4,e3,e5,e6
python src/experiments/report.py                      # reports/v2_tablolar.md
```

Bütün LLM çağrıları (istem, ham yanıt, token, süre, durum) `output/v2/llm_logs/<deney>/<model>.jsonl` dosyalarında saklanır. Aynı ayarlarla yeniden koşmak bu kayıtlardan okur ve ücretsizdir. API anahtarları hiçbir günlüğe yazılmaz; hata metinleri otomatik temizlenir.

