# Canlı demo rehberi

Süre: yaklaşık 3 dakika. Üç senaryo gösterilecek:

| # | Ne gösteriyor? | Metin | Yapay zekâ |
|---|---|---|---|
| 1 | **Hatasız:** Çözücü zaten doğru buluyor, yapay zekâ bir şey değiştirmiyor | Kahve cümlesi | Gemini Flash |
| 2 | **Hatalı → düzeltildi:** Çözücü birkaç harfte yanılıyor, yapay zekâ düzeltiyor, öneri kabul ediliyor | Kitap cümlesi | Gemini Flash |
| 3 | **Uydurma → reddedildi:** Yapay zekâ uyduruyor, sistem "tek anahtarla açıklanamıyor" diyerek reddediyor | Öğretmen cümlesi | Yerel Qwen |

Üç senaryonun hepsi bu bilgisayarda sitenin kendisinde denendi ve aşağıda yazan sonuçları verdi.

---

## Sitedeki sekmeler ne işe yarıyor?

- **Çöz:** Genel amaçlı araç. Ne olduğunu bilmediğin bir veriyi verirsin; kodlama mı, hash mi, şifre mi olduğunu bulur ve çözmeye çalışır. **Demoda kullanmıyoruz.**
- **Örnek üret:** Sistemin hiç görmediği test metinlerinden rastgele şifreli örnek üretir. **Demoda kullanmıyoruz.**
- **Şifrele:** Yazdığın bir metni seçtiğin yöntemle şifreler. Demoda isteğe bağlı olarak "bakın, şifreyi biz ürettik" demek için kullanılabilir.
- **Analiz paneli:** Projenin asıl kısmı. Şifreli metni verirsin; sistem türünü bulur, çözer, yapay zekâya düzelttirir ve düzeltmeyi anahtarla kontrol eder. **Demonun tamamı burada.**
- **İkili veri analizi:** AES gibi modern şifrelemeyle üretilmiş verinin türünü tanıyan yan modül. **Demoda kullanmıyoruz.**

---

## Hazırlık (sunumdan önce)

1. PowerShell'i açın ve sitenin kurulu olduğu klasöre geçin:

```powershell
cd C:\Users\ACER\Documents\Github\devberatzengin-AES-256-GCM___Demo
```

2. Siteyi başlatın:

```powershell
python run.py
```

3. Tarayıcıda **http://localhost:5000** adresini açın ve **"Analiz paneli"** sekmesine geçin.
4. Ollama'nın çalıştığından emin olun (3. senaryo için). Görev çubuğunun sağ altında lama simgesi görünüyor olmalı. Görünmüyorsa Başlat menüsünden "Ollama"yı açın.
5. Bu sayfadaki üç şifreli metni bir not defterine kopyalayın; demoda oradan kopyalayıp yapıştıracaksınız.
6. Provada üç senaryonun ekran görüntüsünü alın. İnternet ya da bilgisayar sorun çıkarırsa onları gösterirsiniz.

**Analiz panelinde değiştirilecek tek ayar "LLM" menüsü.** Alfabe (26 harf), Prompt (İşaretlemeli) ve Aday sayısı (3) varsayılan hâlinde kalsın. "Bilinen kelime" kutusu boş kalsın.

**İnternet için not:** Bu üç metne Gemini'nin ve Qwen'in verdiği cevaplar bu bilgisayarda kayıtlı. Bu yüzden aynı metin ve aynı ayarlarla sistem bu cevapları yeniden kullanıyor: internet olmasa da aynı sonucu birkaç saniyede gösterir. Başka bir bilgisayarda Gemini'ye canlı istek gider; o durumda sonuç biraz farklı çıkabilir.

---

## Senaryo 1: Hatasız durum

**Şifreli metin** (kopyalayın):

```
LQWQITKATFRTFAQSAQFNQLSOQRQDWQIETRTAOEOETASTKOLXSQROAZQFLGFKQAQICTLOFOQSOHHTFETKTFOFGFXFTGZXKRXCTUQMTZTLOFOGAXDQNQWQLSQRO
```

Orijinal cümle: *"Sabah erkenden kalkan yaşlı adam bahçedeki çiçekleri suladıktan sonra kahvesini alıp pencerenin önüne oturdu ve gazetesini okumaya başladı."*

**Yapılacaklar:**
1. Metni "Şifreli metin" kutusuna yapıştırın.
2. LLM menüsünden **"Gemini Flash (API)"** seçin.
3. **"Analiz et"** düğmesine basın.

**Ekranda göreceğiniz ve söyleyeceğiniz:**
- **Bölüm 1 (Tür olasılıkları):** "Sistem önce şifrenin türünü tahmin ediyor. Burada en olası birkaç türü deniyor ve yerine koyma şifresini seçiyor."
- **Bölüm 2 (Çözücünün ilk çıktısı):** Okunabilir kısımda cümle doğru çıkıyor. "Çözücü bu metni tek başına doğru çözdü."
- **Bölüm 3 (LLM turları):** "Durdu: Türetilen anahtar aynı: metin değişmedi." yazıyor. "Yapay zekâya sorduk. Önerisinden çıkan anahtar çözücünün anahtarıyla aynı çıktı, yani düzeltilecek bir şey yok. Sistem doğru metne dokunmadı."
- **Bölüm 4 (Sonuç):** "Değişti mi: hayır."

---

## Senaryo 2: Hatalı → düzeltildi (asıl gösterilecek senaryo)

**Şifreli metin:**

```
WXAOZQWOGAXRXAZQFLGFKQNQMQKOFROUTKKGDQFSQKOFORQDTKQATZZODCTITHLOFOLOHQKOLTZZOD
```

Orijinal cümle: *"Bu kitabı okuduktan sonra yazarın diğer romanlarını da merak ettim ve hepsini sipariş ettim."*

İsteğe bağlı: Bu metni demoda kendiniz üretmek isterseniz **"Şifrele"** sekmesine gidin.
1. Cümleyi "Metin" kutusuna yazın.
2. Yöntem olarak **"Yerine koyma"**yı seçin.
3. Anahtara **`QWERTYUIOPASDFGHJKLZXCVBNM`** yazın (klavyenin harf sırası) ve "Şifrele"ye basın.

Çıkan metin yukarıdakiyle birebir aynı olur. Onu kopyalayıp Analiz paneline yapıştırın ("Çöz sekmesinde dene" düğmesine basmayın, o başka sekmeye gönderir).

**Yapılacaklar:** Metni yapıştırın → LLM: **"Gemini Flash (API)"** → **"Analiz et"**. Yaklaşık 10–40 saniye sürer.

**Ekranda göreceğiniz ve söyleyeceğiniz:**
- **Bölüm 2:** Okunabilir kısımda *"bu kitabi o kucuktan sonra da yarin cizer romanlarin ica merak ettim ..."* yazıyor.
  - "Çözücü metnin çoğunu buldu ama birkaç harfte yanıldı: 'okuduktan' yerine 'okucuktan', 'yazarın diğer' yerine 'da yarın cizer' diyor."
  - "Koyu zeminli harfler çözücünün emin olmadığı harfler."
- **Bölüm 3, Tur 1:** *"Kabul: aday tek bir anahtarla açıklanıyor (T = 1.00 ≥ eşik 0.70)"*.
  - "Yapay zekâ bu hataları düzeltti. Ama biz yazdığını doğrudan almadık. Önce bu düzeltmeyi açıklayan bir anahtar var mı diye baktık."
  - "Tutarlılık T = 1,00 çıktı, yani düzeltilen harflerin tamamını tek bir anahtar açıklıyor. Eşik 0,70 olduğu için kabul ettik ve şifreyi bu yeni anahtarla baştan çözdük."
- **Bölüm 3, Tur 2:** "Durdu: Türetilen anahtar aynı." "İkinci turda yapay zekâya tekrar sorduk; düzeltilecek bir şey kalmadı."
- **Bölüm 4:** *"Değişti mi: evet (doğrulanmış onarım)"*. Okunabilir kısımda *"bu kitabi okuduktan sonra yazarin diger romanlarini da merak ettim ..."* yazıyor.
  - "Cümle artık tamamen doğru. **Son metni yapay zekâ değil, anahtar yazdı.**"

---

## Senaryo 3: Uydurma → reddedildi

**Şifreli metin:**

```
GUKTZDTFODOMRTKLZTWOMTUXFTLLOLZTDOFOFUTMTUTFSTKOFOQFSQZZO
```

Orijinal cümle: *"Öğretmenimiz derste bize güneş sisteminin gezegenlerini anlattı."*

**Yapılacaklar:** Metni yapıştırın → LLM: **"Yerel: Qwen2.5 3B (Ollama)"** → **"Analiz et"**. Birkaç saniye sürer.

**Ekranda göreceğiniz ve söyleyeceğiniz:**
- **Bölüm 2:** Okunabilir kısımda *"oyr alman imis farkladi say u nakki ..."* gibi anlamsız bir metin var.
  - "Metin çok kısa olduğu için çözücü bu kez doğru anahtarı bulamadı."
- **Bölüm 3, Tur 1:** *"Ret: hiçbir aday tek bir anahtarla açıklanamadı (T < 0.70) — LLM büyük olasılıkla uydurdu."* Aday satırında *"T = 0.65 · eşik altı, reddedildi"* yazıyor.
  - "Bu kez bilgisayarımızda çalışan küçük bir yapay zekâ modeli kullandık. Küçük modeller daha sık uyduruyor."
  - "Model bir metin yazdı, ama yazdığı harflerin yalnızca yüzde 65'i tek bir anahtarla açıklanabiliyor. Gerçek bir şifre çözümünde bu oran yüksek olur, uydurmada düşük kalır. Eşiğin altında kaldığı için öneriyi reddettik."
- **Bölüm 4:** *"Değişti mi: hayır (çözücünün çıktısı kaldı)"*.
  - "Yapay zekânın uydurması sonuca girmedi. Sistem bu metni çözemediğini kabul ediyor ve kullanıcıyı yanlış bir metinle kandırmıyor."

**Kapanış cümlesi:** "Gördüğünüz gibi yapay zekâ doğru metne dokunmadı, hatalı metni düzeltti, uydurduğunda da reddedildi. Kararı her seferinde anahtar verdi."

---

## Sorun çıkarsa

- **Gemini cevap vermiyor ya da "LLM isteği başarısız" yazıyor:** "Canlı bağlantıda bir sorun var, provada aldığımız sonucu göstereyim" deyin ve ekran görüntüsüne geçin.
- **Qwen seçeneği menüde yok:** Ollama kapalıdır. Ya Ollama'yı açıp sayfayı yenileyin ya da ekran görüntüsüne geçin.
- **"Güvenlik reddi" (refusal) yazıyor:** Gemini bazen masum metinlere de güvenlik reddi veriyor. Bu üç metinde vermedi, ama yine de olursa ekran görüntüsüne geçin. İsterseniz "Gemini bazen nedensiz ret veriyor; bunu da makalede raporladık" diyebilirsiniz.
- **Metin değiştirmeyin:** Bu üç metin dışında bir metin denerseniz sonuç farklı olabilir. Hoca kendi cümlesini denemek isterse, uzun bir cümle (100 harften uzun) seçmesini isteyin; uzun metinleri çözücü çoğu zaman tek başına doğru çözer.
