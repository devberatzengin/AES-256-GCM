# Projenin kendi ölçümleri (bu oturumda yapıldı)

Kaynak: projenin kodu, `src/breaker.py`, `src/language_model.py`, deney betikleri `src/experiment2.py`, `src/evaluation.py`. Başarı tanımı: çözülen harflerin en az %90'ı doğru.

## Veri bölmesi (sızıntı düzeltmesi)
- Derlem: `src/data/turkish_corpus.txt`, 34 paragraf.
- Eski bölme: eğitim 27 paragraf (9.460 harf) / test 7 paragraf (2.451 harf). Güven eşiği TEST metninden kalibre ediliyordu (sızıntı; orijinal kodda da vardı).
- Yeni bölme: eğitim 22 paragraf (7.803 harf; dil modeli + sınıflandırıcı) / kalibrasyon 5 paragraf (1.657 harf; yalnızca eşik ve ceza sabiti) / test 7 paragraf (2.451 harf; yalnızca deney). Test metni hiçbir ayarda kullanılmıyor.

## Yapılan iyileştirme (kodda uygulandı)
1. Sınıflandırıcı kesin karar değil aday üretici: ucuz kırıcıların hepsi (Sezar, afin, Vigenère, sütunlu yer değiştirme) her zaman çalışır; pahalılar (yer değiştirme, Playfair) tahmin edilirse.
2. En yüksek dil modeli puanı kazanır; 25 parametreli şifrelere (yer değiştirme, Playfair) C/√n cezası; 0,05 içinde en basit şifre seçilir.
3. C = 3,2: kalibrasyon metninde, gerçek çözümü geçmek için yer değiştirme kırıcısının ürettiği fazla-uyum farkının 50 harfte %95'lik dilimi. Gereken fark (C cinsinden, kalibrasyon metni): 50 harf maks 4,64 / %95 3,17; 100 harf maks 2,93 / %95 1,48; 200 harf maks 1,05 / %95 0,39. Yani fazla uyum 1/√n'den HIZLI azalıyor (biçim sorusu açık: 1/√n, 1/n, log n / n).
4. Yer değiştirme/Playfair çözümü 200 harften kısa metinde kabul edilmez (elle konmuş kural).
5. 8'den az farklı harf içeren çözüm reddedilir (tekrar eden örüntü "ILERILER..." dil modelini kandırıyordu).
6. Güven eşiği yeniden kalibre edildi: sert negatiflere kırıcıların OPTİMİZE edilmiş yanlış çıktıları eklendi (çözülemeyen Playfair metnine Vigenère ve yer değiştirme kırıcısı). Eşik dil skoru −3,34 → −2,96 (kalibrasyon metniyle).

## Uçtan uca doğrulama (630 test örneği: 7 tür × 3 uzunluk × 30, test metni, tohum 5000)
Toplam: doğru / yanlış-ama-kabul / reddedilen
- Orijinal kod: 394 / 191 / 45
- Yeni kod (sızıntısız): 474 / 17 / 139

Türe göre (doğru, yanlış-kabul, red) — orijinal → yeni:
- Sezar 50: 6,24,0 → 30,0,0 | 100: 21,9,0 → 30,0,0 | 200: 28,2,0 → 30,0,0
- Afin 50: 10,19,1 → 29,0,1 | 100: 19,11,0 → 30,0,0 | 200: 28,1,1 → 30,0,0
- Vigenère 50: 15,15,0 → 28,2,0 | 100: 25,1,4 → 30,0,0 | 200: 30,0,0 → 30,0,0
- Yer değiştirme 50: 3,27,0 → 2,1,27 | 100: 10,19,1 → 5,0,25 | 200: 24,6,0 → 25,5,0
- Sütunlu 50: 29,1,0 → 29,1,0 | 100: 26,4,0 → 27,3,0 | 200: 30,0,0 → 30,0,0
- Playfair 50: 0,30,0 → 0,4,26 | 100: 0,19,11 → 0,0,30 | 200: 0,3,27 → 0,0,30
- Düz metin: 90/90 → 89/90 (1 yanlış kabul, 50 harf)

## experiment2.py (yeni kod, sızıntısız bölme; her hücre 60-100 örnek)
- Tür tanıma doğruluğu: 30 harf %62,9; 50 %69,7; 100 %80,6; 200 %84,1; 400 %86,0. 5 katlı çapraz doğrulama %83,8 ± %1,1.
- Uçtan uca (tanı + kır): 30 %55 (orijinal %18); 50 %68 (orijinal %35); 100 %72 (orijinal %62); 200 %73 (orijinal %73); 400 %85 (orijinal %85).
- Vigenère kırma: frekans analizi 30/50/100/200/400 harf = %0/%0/%61/%99/%100; Türkçe dil modeli = %42/%85/%100/%100/%100.
- Yer değiştirme kırma (dil modeli): %2/%3/%27/%75/%100.
- evaluation.py (60 örnek/hücre): Vigenère 50 harf frekans %0 vs dil modeli %97; 100 harf %40 vs %100; 200 harf %97 vs %100 (orijinal koşuda %0 vs %88, %52 vs %100).
- Güven eşiği 0,101 değerlendirme setinde: kesinlik %100, duyarlılık %100 (160 kabul).

## Kullanıcının bulduğu vaka
- 48 harf Vigenère, anahtar EMIN ("Bilgisayar güvenliği alanında çalışan araştırmacılar"): orijinal kod "Yerine koyma, güven %95" ile yanlış çözümü kabul etti. Aynı metin 8 anahtarla: orijinal 3/8 doğru (5 yanlış kabul), yeni kod 8/8 doğru.

## experiment3.py: yapay zekâ tek başına / program / ikisi birlikte (16 Aralık 2026)
- Kurulum: Claude Opus 5.5 (claude-opus-5-5), Claude Code üzerinden (`claude -p`, Pro aboneliği), effort medium, araçlar kapalı (model sadece okuyup cevap veriyor). Test metni, tohum 2026, her hücre 10 örnek, toplam 50 şifre. Başarı = harflerin en az %90'ı doğru.
- Yöntemler: (1) tek başına Claude: tür ve anahtar söylenmeden çözmesi isteniyor, 180 sn süre sınırı, cevap yoksa "çözemedi"; (2) tek başına program: breaker.auto_break; (3) program + Claude: llm_repair.repair_break (Claude düzeltir, düzeltmeden anahtar çıkarılır, tutarlılık ≥ 0,60 ise kabul; program afin/Playfair derse yerine koyma adayı da denenir).
- Hücreler: programın metnin bir kısmını doğru bulduğu uzunluklar seçildi (Vigenère 30/50, yerine koyma 100/150/200).

| Şifre | Tek başına Claude | Tek başına program | Program + Claude |
|---|---|---|---|
| Vigenère 30 | 0/10 | 3/10 | 3/10 |
| Vigenère 50 | 1/10 | 8/10 | 9/10 |
| Yerine koyma 100 | 0/10 | 3/10 | 6/10 |
| Yerine koyma 150 | 0/10 | 4/10 | 7/10 |
| Yerine koyma 200 | 2/10 | 8/10 | 10/10 |
| Toplam | 3/50 (%6) | 26/50 (%52) | 35/50 (%70) |

- Tek başına Claude: 50 şifreden 37'sinde 180 sn içinde cevap yok.
- Program + Claude: programın çözemediği 9 şifreyi kurtardı; programın doğru çözdüğü 26 şifrenin hiçbirini bozmadı (0 kötüleşme).
- Kurtarılan 9 şifrenin 3'ünde program türü yanlış tanımıştı (afin/Playfair); yerine koyma yedek yolu sayesinde çözüldü.
- Vigenère 30 harfte düzeltme etkisiz: program bu uzunlukta metnin çok azını buluyor, düzeltilecek başlangıç yok.
- Sınırlama: hücre başına 10 örnek; satır farkları tesadüf olabilir. Toplam fark (26 → 35) ve sıfır kötüleşme ana bulgu.
- Maliyet: ücretsiz (abonelik), ama "tek başına Claude" kolu 5 saatlik kullanım limitini tüketti (koşu bir kez limitte durdu, kaldığı yerden devam etti). Düzeltme istekleri kısa (10–15 sn).
- Daha önce denenen Gemini (ücretsiz katman): gemini-3.8-flash düzeltme başına ~60 sn; lite modeller 1–2 sn ama düzeltmeyi yapamadı (harf sayısını bozdu ya da metni değiştirmedi); Gemini 4 Hydrogen yoğunluk hatası (503) ve günde 20 istek sınırı.
- Dosyalar: output/exp3_samples_n10_seed2026.csv, output/exp3_summary.csv.
