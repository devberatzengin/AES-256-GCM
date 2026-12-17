# Sunum konuşma metni (v2)

Toplam süre: yaklaşık 14–16 dakika, canlı gösterim dahil. Önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.

Terim: Sunumda "çözücü" diyoruz; İngilizce literatürdeki karşılığı "solver".

Genel tavır: Sakin, emin ve hocaya hitap ederek konuşun. "Ölçtük", "gösterdik", "doğruladık" gibi fiiller kullanın.

Bütün sayılar `reports/v2_sonuclar.md` ve makaledeki tablolarla aynıdır.

---

## Giriş ve problem (1. konuşmacı, ~3 dk)

### Slayt 1: Kapak

> **Hocam merhaba.** Bugün Türkçe klasik şifrelerin yapay zekâ desteğiyle çözülmesi üzerine yaptığımız araştırmayı sunacağız.
>
> Arkada gördüğünüz harfler rastgele değil; sistemimizin çözdüğü gerçek şifreli Türkçe metinler.
>
> Çalışmamızın sorusu şu: **Yapay zekâ şifre çözmeye katkı sağlayabilir mi, ve katkısına nasıl güvenebiliriz?** Bunun için yapay zekânın her önerisini matematiksel olarak doğrulayan bir sistem geliştirdik ve 804 bin harflik bir Türkçe derlemde ölçtük.

### Slayt 2: Klasik şifre nedir, anahtar neden önemli?

> Önce kısaca klasik şifreden bahsedelim, çünkü sunum boyunca hep "anahtar" diyeceğiz.
>
> Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmı **anahtardır**. Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı tahmin etmek zorundadır.
>
> Sistemimiz **dokuz türü** kapsıyor: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme ve Playfair. Örneğin yerine koymada olası anahtar sayısı 26 basamaklı bir sayı; hepsini denemek imkânsız.
>
> Kritik nokta şu: **Anahtarın tek bir harfi yanlışsa, çözülen metnin bir kısmı da yanlış çıkar. Ama hata rastgele değil, anahtarın yapısını izler.** Yöntemimiz tam olarak bu özelliği kullanıyor.

### Slayt 3: Yapay zekâ tek başına şifre çözemiyor

> Herkesin aklına ilk gelen şu: "ChatGPT'ye, Claude'a, Gemini'ye verelim, çözsün."
>
> Biz bunu ölçtük.
> - Ön çalışmamızda Claude Opus 5.5, 50 Türkçe şifreden yalnızca **3'ünü** çözdü.
> - Bu çalışmada Gemini 3.8 Flash **40 şifrenin hiçbirini**, Gemini Flash-Lite **80 şifrenin hiçbirini** çözemedi.
>
> Literatürde de aynı tablo var: CipherBank ölçümünde en iyi model Vigenère'de yalnızca %7,25 başarıya ulaşıyor.
>
> Üstelik yapay zekâ "bilmiyorum" demiyor: **akıcı, inandırıcı ama tamamen uydurma bir Türkçe metin yazıyor.** Asıl tehlike bu.

### Slayt 4: İki yarım çözüm

> Peki klasik yöntemler? İstatistiğe dayalı çözücüler güçlü, ama kısa metinlerde bir zaafları var.
>
> Soldaki örneğe bakın. Çözücü bu çıktıyı yüksek güvenle veriyor: "BİLGİSAPAR GUZENLİĞİ", "YAPIH VAROLALARIN". Bir insan bunun "bilgisayar güvenliği" ve "zayıf parolaların" olduğunu bir saniyede anlar; ama program anlamaya değil harf istatistiğine baktığı için anlayamaz.
>
> Sağda yapay zekâ: Türkçeyi çok iyi biliyor ama şifreyi çözemiyor ve uyduruyor.
>
> **Elimizde iki yarım çözüm var:** istatistik yapan ama dil bilmeyen bir çözücü, dil bilen ama şifre çözemeyen bir yapay zekâ. Fikrimiz bu ikisini birleştirmek ve aradaki **hakemi** anahtar yapmak.

## Fikir ve sistem (2. konuşmacı, ~3 dk)

### Slayt 5: Mevcut çalışmalar ve farkımız

> Bu fikrin daha önce yapılıp yapılmadığını araştırdık. Literatürde yapay zekâ şifre çözmede üç şekilde kullanılmış:
>
> - **Şifreyi doğrudan yapay zekâya çözdürmek:** CipherBank ve Maskey ve arkadaşları. Sonuç başarısız.
> - **Yapay zekâya şifre türünü tahmin ettirmek:** Bastian ve arkadaşları. Bu dar işte bile özel eğitilmiş modeller daha başarılı.
> - **Yapay zekâyı süreci yöneten ajan yapmak:** Bu yıl Cryptologia'da yayımlanan DescryptTool. Yapay zekâya geniş yetki veriliyor.
>
> **Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Yalnızca çözücünün hatalı çıktısına düzeltme öneriyor. Öneri sonuca doğrudan girmiyor; ondan anahtar hesaplanıyor ve tek bir anahtarla açıklanamıyorsa reddediliyor.
>
> Türkçe tarafında da Dalkılıç'ın istatistikleri, Sabonchi ve Akay'ın, Erfidan'ın çalışmaları var; ama Türkçe şifrelerde yapay zekâyı doğrulanmış biçimde bir çözücüyle birleştiren bir çalışma bulamadık.

### Slayt 6: Fikrimiz: Düzeltme sonuç değil, ipucu

> Fikrimizi tek cümleyle özetleyebiliriz: **Yapay zekânın düzeltmesi sonuç değil, ipucu.**
>
> Dört adımda çalışıyor:
> 1. Çözücü şifreyi çözüyor; kısmen hatalı bir metin çıkıyor.
> 2. Yapay zekâ bu metni okuyup Türkçe olarak düzeltiyor.
> 3. Biz bu metni kullanıcıya vermiyoruz. Şunu soruyoruz: "Bu düzeltme doğruysa anahtar ne olmalı?" Anahtarı hesaplıyoruz ve **tutarlılığı** ölçüyoruz: düzeltilmiş harflerin kaçta kaçını tek bir anahtar açıklıyor?
> 4. Tutarlılık %70'in üstündeyse ve Türkçe dil puanı da artıyorsa şifreyi bu anahtarla **baştan** çözüyoruz.
>
> **Son metni yapay zekâ değil, anahtar yazar.** İki faydası var: Yapay zekâ bazı harfleri kaçırsa bile anahtar doğruysa metnin tamamı düzelir. Yapay zekâ uydurursa tutarlı bir anahtar çıkmaz ve öneri reddedilir.

### Slayt 7: Sistem nasıl çalışıyor

> Sistemin tamamı beş adımdan oluşuyor ve hepsini Python ile sıfırdan yazdık.
>
> - **Tür tanıma:** Kendi eğittiğimiz XGBoost modeli 17 istatistiksel özelliğe bakarak dokuz türden hangisi olduğunu tahmin ediyor. Rastgele orman, LightGBM ve derin öğrenme (1D-CNN) ile de karşılaştırdık.
> - **Çözücü:** Türkçe metinlerden öğrenilmiş Kneser-Ney 5-gram dil modeli, sözlük kapsaması ve Türkçe biçimbilim puanıyla anahtarı arıyor; benzetimli tavlama kullanıyor.
> - **Düzeltme:** Gemini 3.8 Flash, Gemini Flash-Lite ve bilgisayarımızda çalışan yerel modeller Qwen2.5 ve Gemma 2. Yöntem modele bağlı değil.
> - **Doğrulama:** Anahtar tutarlılığı ve dil puanı.
>
> Bir de web arayüzü geliştirdik: Açıklanabilir analiz paneli her kararı gerekçesiyle gösteriyor. Birazdan canlı göstereceğiz.

## Altyapı ve çözücü (3. konuşmacı, ~3 dk)

### Slayt 8: 804 bin harflik Türkçe derlem

> Ölçümlerin güvenilir olması için önce veriyi sağlamlaştırdık.
>
> Vikipedi, Vikihaber ve Vikikaynak'tan **384 belge, yaklaşık 804 bin harf** topladık; ansiklopedi, edebiyat, haber, tarih ve teknik olmak üzere beş alandan. Bu, ön çalışmadaki 15 KB'lık tek dosyanın kat kat üstünde.
>
> En önemlisi: Veriyi **belge düzeyinde** eğitim, kalibrasyon ve test olarak ayırdık. Aynı belgeden hem eğitimde hem testte parça yok. Sızıntı denetiminde kümeler arasında ortak belge **sıfır** çıktı.
>
> Bir de hiç eğitimde kullanılmayan **alan dışı** bir küme ayırdık: eski edebî Türkçe ve teknik metinler. Sistemi görmediği türden metinlerde de sınadık.

### Slayt 9: Çözücü 10 kat güçlendi

> Sistemin temelindeki çözücüyü baştan geliştirdik ve her bileşenin katkısını tek tek ölçtük. Her hücrede 50 test metni var.
>
> Grafikte yerine koyma şifresi görülüyor. Gri çizgi ilk sürümdeki trigram çözücü, pembe çizgi bugünkü çözücü.
> - **150 harflik metinlerde başarı %8'den %86'ya çıktı; yani yaklaşık 10 kat.**
> - 200 harfte %28'den %94'e.
>
> Diğer türlerde de büyük kazanç var: Playfair 400 harfte %44'ten %70'e, uzun anahtarlı Vigenère'de %78'den %98'e, sütunlu yer değiştirmede %76'dan %96'ya, afin şifresinde %100.
>
> Kazancın büyük kısmı Kneser-Ney 5-gram dil modelinden geliyor; dil modelinin belirsizliği harf başına 0,72 bit azaldı.

### Slayt 10: Şifre türü tanıma: dört model, dokuz tür

> Gerçek hayatta şifrenin türünü de bilmiyoruz. Bunun için dört farklı makine öğrenmesi modelini karşılaştırdık.
>
> Değerlendirmeyi sıkı yaptık: Aynı belgeden gelen örnekler eğitim ve doğrulamaya bölünmesin diye **belge gruplu çapraz doğrulama** kullandık; nihai sonuç ayrı test belgelerinde.
>
> - XGBoost dokuz sınıfta **%68,1**, uzun metinlerde **%74,9** doğruluğa ulaştı.
> - Düz metin, sütunlu yer değiştirme ve Playfair neredeyse hatasız ayrılıyor (F1 0,92–1,00).
> - Karışan türler, harf sıklığını aynı biçimde koruyan şifreler: Sezar, afin ve yerine koyma. Ama bu sorun değil, çünkü sistem en olası üç türü ve bütün tek alfabelileri birlikte deniyor; kararı dil puanı veriyor.
>
> Açıklanabilirlik analizi de yaptık: SHAP ve özellik grubu ablasyonu. En önemli özellik grubu indis çakışması (IoC); çıkarılınca doğruluk 5 puan düşüyor.

## Sonuçlar (4. konuşmacı, ~5 dk)

### Slayt 11: Uydurma düzeltmeler nasıl yakalanıyor

> Şimdi en kritik soruya geliyoruz: **Yapay zekâ uydurursa ne olur?**
>
> Bunu varsayımla değil, **gerçek halüsinasyonlarla** ölçtük. Kalibrasyon belgelerinde altı şifre türünde, kasıtlı olarak bozulmuş başlangıç çözümleri verdik ve modellerin gerçek düzeltme önerilerini topladık. Model başına 216 istem.
>
> Grafikte her nokta bir öneri:
> - Soldaki kırmızı noktalar **uydurmalar**: Tutarlılıkları hiçbir zaman **0,61'in** üstüne çıkmıyor.
> - Sağdaki yeşil noktalar **yardım eden gerçek düzeltmeler**: Hepsi **0,70 ve üstünde**.
>
> Arada net bir boşluk var; eşiği bu yüzden 0,70 koyduk. Ortadaki turuncu noktalar doğru metne çok yakın küçük bozulmalar; onları da ikinci koşul olan dil puanı yakalıyor.
>
> Bu eşiği belirlerken test verisine hiç dokunmadık.

### Slayt 12: Ana sonuç: 0 uydurma, 0 bozulma, 13 kurtarılan metin

> Bizce en önemli sonuç bu slaytta.
>
> Kalibrasyonda belirlediğimiz kuralı hiç görmediği **test belgelerinde** sınadık:
> - Kabul edilen **uydurma sayısı: sıfır.**
> - Bozulan **doğru metin sayısı: sıfır.**
> - Kısmen doğru **13 çözüm, %90 doğruluk sınırının üstüne çıkarıldı**, yani kurtarıldı.
> - Toplamda **235 harf** düzeltildi.
>
> Bu neden önemli? Yapay zekâyı bir sisteme eklemenin en büyük riski, doğru olanı da bozması. Doğrulama adımımız sayesinde bu hiç yaşanmadı: **Yapay zekâ ya yardım etti ya da hiç dokunmadı.**
>
> Kabul edilen önerilerin %70'i gerçekten iyileştiren öneriler; iyileştiren önerilerin de %84'ünü yakaladık.

### Slayt 13: Neden iki koşul? Kural karşılaştırması

> Kuralın neden iki koşuldan oluştuğunu bu tablo gösteriyor. Hepsi test belgelerinde.
>
> - Eşiği düşük tutarsak (0,30) daha çok metin kurtarıyoruz, ama **üç uydurma** içeri giriyor ve **üç doğru metin** bozuluyor.
> - Eşiği 0,70'e çıkarınca uydurmalar tamamen eleniyor; ama doğru metne çok yakın küçük bozulmalar hâlâ geçebiliyor.
> - İkinci koşul olan dil puanı kazancını ekleyince bozulan doğru metin de **sıfıra** iniyor, kurtarılan 13 metin korunuyor ve kesinlik en yükseğe çıkıyor.
>
> Yani iki koşul birbirini tamamlıyor: Tutarlılık uydurmaları, dil puanı küçük bozulmaları yakalıyor.

### Slayt 14: En zor durumda bile güvenli

> Son olarak sistemi en zor koşulda sınadık: Güçlü çözücünün yalnızca %25–60 başarabildiği **zor sınır** hücreleri. Kısa yerine koyma, 30 harflik Vigenère ve 300 harflik Playfair. Şifre türü de bilinmiyor.
>
> - Yapay zekâ tek başına: Flash-Lite **80'de 0**, 3.8 Flash **40'ta 0.**
> - Çözücü + doğrulanmış yapay zekâ döngüsü: Çözücünün çözdüğü şifrelerin **hiçbirini kaybetmedi.** Eşleştirilmiş McNemar testinde kaybedilen örnek sayısı **sıfır.**
>
> Bu, sistemin en önemli güvenlik özelliğini gösteriyor: Yapay zekâ en zorlandığı yerde bile doğrulayıcı sayesinde zarar veremiyor. Doğrulamasız bir sistemde bu metinlerin yerine yapay zekânın uydurduğu akıcı metinler geçecekti.
>
> Bu hücrelerde yapay zekânın katkısını artırmak, sonraki çalışmamızın konusu; özellikle bilinen kelime ipucuyla birleştirmek. Bir sonraki slaytta onun ne kadar etkili olduğunu göreceksiniz.

### Slayt 15: Bilinen kelime, gürültü ve görülmemiş metin

> Sistemi gerçek hayata yakın senaryolarda da sınadık. Her hücrede 20 test metni.
>
> - **Bilinen kelime (crib):** Metinde geçen 7 harflik bir kelimeyi biliyorsak, konumunu bilmesek bile 30 harflik Vigenère'de başarı **%65'ten %95'e**, kısa yerine koymada **%45'ten %60'a** çıkıyor. Yapay zekânın bir sonraki rolü tam olarak bu: olası kelimeleri önermek; yanlış öneriler yine anahtarla elenecek.
> - **Gürültü:** Şifreli metne %3 bozuk harf eklendiğinde yerine koyma **%95** başarıda kalıyor.
> - **Alan dışı metin:** Sütunlu yer değiştirme, eğitimde hiç görülmeyen eski edebî ve teknik metinlerde **%88**; Sezar, afin, Vigenère ve autokey **%100.**
>
> Ayrıca 26 ve 29 harfli Türkçe alfabeyi karşılaştırdık; 26 harfli katlanmış alfabe kısa metinlerde daha başarılı, çünkü anahtar uzayı daha küçük.

### Slayt 16: Canlı gösterim: Açıklanabilir analiz paneli

> İzninizle bunu canlı olarak gösterelim.
>
(Önceden terminalde "python run.py" çalışmış ve tarayıcıda http://localhost:5000 açık olsun.)
>
> 1. "Analiz paneli" sekmesine geçin.
> 2. Örnek türü olarak "Yerine koyma", uzunluk olarak 150 seçin ve **"Test belgesinden örnek"** düğmesine basın. Bu metin sistemin eğitiminde hiç görmediği bir belgeden geliyor.
> 3. **"Analiz et"** düğmesine basın.
>
> Anlatın:
> - Birinci bölümde dört modelin tür olasılıkları görülüyor.
> - İkinci bölümde çözücünün ilk çıktısı; koyu zeminli harfler çözücünün emin olmadığı harfler.
> - Üçüncü bölümde her yapay zekâ turu: önerilen düzeltme, ondan türetilen anahtar, tutarlılık T, eşik çizgisi ve kabul veya ret gerekçesi.
>
> "Gördüğünüz gibi kararı yapay zekâ değil anahtar veriyor; ret durumunda da gerekçesi yazıyor."
>
> Yedek plan: İnternet ya da Gemini cevap vermezse LLM menüsünden demo modunu seçin ya da sakin kalıp "Canlı bağlantıda gecikme var, provada aldığımız sonucu göstereyim" deyin ve önceden aldığınız ekran görüntüsüne geçin.

## Kapanış (4. konuşmacı, ~1 dk)

### Slayt 17: Katkılarımız ve sonraki adımlar

> Toparlayalım. Çalışmamızın dört katkısı var:
> 1. Yapay zekânın her önerisini **anahtar tutarlılığıyla doğrulayan** bir düzeltme döngüsü; dokuz şifre türünün tamamı için.
> 2. Kabul kuralının **gerçek halüsinasyonlarla** kalibre edilmesi ve ayrı test belgelerinde doğrulanması: sıfır uydurma, sıfır bozulma, 13 kurtarılan metin.
> 3. Belge düzeyinde ayrılmış **804 bin harflik Türkçe derlem** ve çözücüyü yaklaşık 10 kat güçlendiren Kneser-Ney + sözlük + biçimbilim puanlaması.
> 4. Bütün sonuçların tek komutla yeniden üretilebildiği, testli bir kod tabanı ve açıklanabilir web paneli.
>
> Sonraki adımlar: Deneyleri daha büyük örneklemlerle ve daha güçlü modellerle tekrarlamak; yapay zekânın olası kelime önerilerini crib saldırısıyla birleştirmek; zaman sınırlı çözücülerle döngünün hız-başarı dengesini ölçmek; ve tarihî Türkçe şifreli belgeler üzerinde denemek.
>
> Bu sonuçlardan bir de makale hazırladık.

### Slayt 18: Kaynakça

> Yararlandığımız temel kaynaklar burada; tam liste makalede 39 kaynak olarak yer alıyor. En önemlisi, karşılaştırma yaptığımız DescryptTool çalışması.
>
(Bu slaytta uzun durmayın, 10 saniye yeter.)

### Slayt 19: Teşekkürler

> Özetle: Yapay zekâ tek başına Türkçe şifreleri çözemiyor ve uyduruyor. Ama **her önerisi anahtarla doğrulandığında**, test belgelerinde **hiçbir uydurmayı kabul etmeden ve hiçbir doğru metni bozmadan 13 metni kurtarıyor.** Altındaki çözücü de yerine koymada başarıyı %8'den %86'ya taşıyor.
>
> Bildiğimiz kadarıyla bu, Türkçe klasik şifrelerde yapay zekâ önerilerini anahtar düzeyinde doğrulayan ilk çalışma.
>
> Dinlediğiniz için teşekkür ederiz. Sorularınızı almaktan memnuniyet duyarız.

---

## Olası sorular ve cevaplar

**"Bu zaten DescryptTool'un yaptığı şey değil mi?"**
> Hayır hocam. DescryptTool'da yapay zekâ bir ajan: Şifre türünü belirliyor, çözücüleri çalıştırıyor ve süreci yönetiyor. Bizde yapay zekâ hiçbir şeyi yönetmiyor; yalnızca çözücünün çıktısına düzeltme öneriyor. O öneri de sonuca doğrudan girmiyor: Ondan anahtar hesaplıyor, tutarlılığını ölçüyor ve şifreyi o anahtarla yeniden çözüyoruz. Onlarda yapay zekâ yönetici, bizde denetlenen bir yardımcı. Ayrıca onların çalışması İngilizce, Almanca ve Latince üzerine; bizimki Türkçe.

**"Özgünlüğünüz tam olarak ne?"**
> Üç şey hocam. Birincisi, yapay zekânın önerisini anahtar tutarlılığıyla doğrulayan düzeltme döngüsü, dokuz şifre türünün hepsi için. İkincisi, kabul kuralını gerçek halüsinasyonlarla kalibre edip ayrı test belgelerinde doğrulamamız: sıfır uydurma kabul edildi, sıfır doğru metin bozuldu, 13 metin kurtarıldı. Üçüncüsü, bunun Türkçe için, belge düzeyinde ayrılmış 804 bin harflik bir derlemde ölçülmesi.

**"Zor sınır deneyinde yapay zekâ başarıyı artırmamış; o zaman ne işe yarıyor?"**
> Hocam, o deney bilerek en zor koşulda yapıldı: çözücünün yalnızca bir kısmını çözebildiği kısa metinler ve tür bilinmiyor. Orada çözücünün çıktısı çoğunlukla ya tamamen doğru ya da tamamen yanlış anahtarda takılıyor; yapay zekânın düzeltebileceği 'büyük kısmı doğru' bir metin oluşmuyor. Kısmen doğru çözümler olduğunda ise, kalibrasyon ve test deneyinde gördüğünüz gibi, 13 metni kurtarıyor. Zor sınırdaki asıl bulgu güvenlik: Yapay zekâ en zorlandığı yerde bile doğrulayıcı sayesinde hiçbir çözümü bozamadı.

**"Ön çalışmada %52'den %70'e demiştiniz; şimdi neden o sayıyı göstermiyorsunuz?"**
> Hocam, ön çalışmada derlem 15 KB'lık tek bir dosyaydı ve test pencereleri eğitim metniyle örtüşüyordu. Bu yüzden o sayıyı doğrudan karşılaştırılabilir saymıyoruz. Bu sürümde veriyi belge düzeyinde ayırdık, sızıntı sıfır; bütün sonuçlar hiç görülmemiş test belgelerinde. Makalede de bunu açıkça yazdık.

**"Örneklem küçük değil mi?"**
> Çözücü deneylerinde hücre başına 50, yapay zekâ deneylerinde 20 örnek kullandık; güven aralıklarını raporladık. Kabul kuralının güvenlik sonucu ise model başına 108 test istemine dayanıyor. Daha büyük örneklem sonraki adımlarımız arasında.

**"Neden Gemini? Neden Claude ya da ChatGPT değil?"**
> Yöntem modele bağlı değil; doğrulama adımı her modelde aynı çalışıyor. Kodda Claude, OpenAI uyumlu ve yerel model sağlayıcıları da var. Gemini'yi maliyet ve erişim nedeniyle seçtik; bütün deneylerin API maliyeti yaklaşık 3,6 dolar. Bilgisayarımızda çalışan iki yerel modeli de, Qwen2.5 ve Gemma 2, kalibrasyonda kullandık.

**"%70 eşiğini neye göre seçtiniz?"**
> Ayrı bir kalibrasyon kümesinde, gerçek yapay zekâ çıktılarıyla. Uydurmalar en fazla 0,61'e çıkıyor, yardım eden düzeltmelerin hepsi 0,70 ve üstünde. Eşiği bu boşluğa koyduk ve test verisini bu ayarda hiç kullanmadık.

**"Tür tanıma doğruluğu %68; bu düşük değil mi?"**
> Dokuz sınıf var ve bunların bazıları, Sezar, afin ve yerine koyma, harf sıklığını aynı şekilde koruduğu için istatistiksel olarak ayırt edilemiyor. Sistem bu yüzden tek tahmine güvenmiyor: en olası üç türü ve bütün tek alfabeli türleri birlikte deniyor, kararı Türkçe dil puanı veriyor. Uzun metinlerde doğruluk %75'e çıkıyor; düz metin, yer değiştirme ve Playfair neredeyse hatasız.

**"Çözücü ne demek?"**
> Şifreyi anahtarı bilmeden çözen otomatik program; literatürde 'solver' deniyor. Bizimki Türkçe metinlerden öğrenilmiş bir dil modeliyle olası anahtarları deniyor ve Türkçeye en çok benzeyen sonucu seçiyor.

**"Neden Türkçe önemli?"**
> Türkçe eklemeli bir dil; harf istatistikleri İngilizceden çok farklı. İngilizce için geliştirilmiş araçlar Türkçede doğrudan çalışmıyor. Bu yüzden kendi Türkçe dil modelimizi, sözlüğümüzü ve biçimbilim puanımızı oluşturduk; 26 ve 29 harfli alfabeleri de karşılaştırdık.

**"Gerçek hayatta ne işe yarar?"**
> Tarihî belgelerdeki şifreli yazışmaların çözülmesinde, siber güvenlik eğitiminde ve yarışmalarında kullanılabilir. Daha genel olarak, yapay zekânın çıktısını dış bir matematiksel ölçütle doğrulama fikri, yapay zekâya güvenmenin zor olduğu başka alanlara da uygulanabilir: kod üretiminde testler, çeviride hizalama gibi.
