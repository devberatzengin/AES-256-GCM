# Sunum konuşma metni (v2)

Toplam süre: yaklaşık 12–14 dakika, canlı gösterim dahil. Önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.

Terim: Sunumda "çözücü" diyoruz; İngilizce literatürdeki karşılığı "solver".

Genel tavır: Sakin, emin ve hocaya hitap ederek konuşun. "Ölçtük", "gösterdik", "doğruladık" gibi fiiller kullanın.

Slaytlar bilerek az sayı içeriyor; ayrıntılı sayılar soru gelirse diye aşağıdaki cevaplarda ve makalede. Hepsi `reports/v2_sonuclar.md` ile aynıdır.

---

## Giriş ve problem (1. konuşmacı, ~3 dk)

### Slayt 1: Kapak

> **Hocam merhaba.** Bugün Türkçe klasik şifrelerin yapay zekâ desteğiyle çözülmesi üzerine yaptığımız araştırmayı sunacağız.
>
> Arkada gördüğünüz harfler rastgele değil; sistemimizin çözdüğü gerçek şifreli Türkçe metinler.
>
> Çalışmamızın sorusu şu: **Yapay zekâ şifre çözmeye katkı sağlayabilir mi, ve katkısına nasıl güvenebiliriz?** Bunun için yapay zekânın her önerisini matematiksel olarak doğrulayan bir sistem geliştirdik ve geniş bir Türkçe derlemde ölçtük.

### Slayt 2: Klasik şifre nedir, anahtar neden önemli?

> Önce kısaca klasik şifreden bahsedelim, çünkü sunum boyunca hep "anahtar" diyeceğiz.
>
> Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmı **anahtardır**. Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı tahmin etmek zorundadır.
>
> Sistemimiz **dokuz türü** kapsıyor: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme ve Playfair. Örneğin yerine koymada olası anahtar sayısı o kadar büyük ki hepsini denemek imkânsız.
>
> Kritik nokta şu: **Anahtarın tek bir harfi yanlışsa, çözülen metnin bir kısmı da yanlış çıkar. Ama hata rastgele değil, anahtarın yapısını izler.** Yöntemimiz tam olarak bu özelliği kullanıyor.

### Slayt 3: Yapay zekâ tek başına şifre çözemiyor

> Herkesin aklına ilk gelen şu: "ChatGPT'ye, Gemini'ye verelim, çözsün."
>
> Biz bunu ölçtük: Zor şifreleri doğrudan Gemini modellerine verdik. **Hiçbirini çözemediler.**
>
> Literatürde de durum aynı: İngilizce ölçümlerde de en iyi modeller klasik şifrelerin çoğunu çözemiyor.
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

## Fikir ve sistem (2. konuşmacı, ~2 dk)

### Slayt 5: Sistem: yapay zekâ önerir, anahtar karar verir

> Fikrimizi tek cümleyle özetleyebiliriz: **Yapay zekânın düzeltmesi sonuç değil, ipucu.** Sistemin tamamını Python ile sıfırdan yazdık; beş adımdan oluşuyor:
>
> 1. **Tür tanıma:** Kendi eğittiğimiz XGBoost modeli 17 istatistiksel özelliğe bakarak dokuz türden hangisi olduğunu tahmin ediyor.
> 2. **Çözücü:** Türkçe metinlerden öğrenilmiş Kneser-Ney 5-gram dil modeli, sözlük kapsaması ve Türkçe biçimbilim puanıyla anahtarı arıyor. Çıktı kısmen hatalı olabiliyor.
> 3. **Yapay zekâ düzeltmesi:** Gemini 3.8 Flash, Gemini Flash-Lite ya da bilgisayarımızda çalışan Qwen2.5 ve Gemma 2 bu metni Türkçe olarak düzeltiyor. Yöntem modele bağlı değil.
> 4. **Anahtar doğrulama:** Bu metni kullanıcıya vermiyoruz. Şunu soruyoruz: "Bu düzeltme doğruysa anahtar ne olmalı?" Anahtarı hesaplıyor ve **tutarlılığı** ölçüyoruz: düzeltilmiş harflerin kaçta kaçını tek bir anahtar açıklıyor? Tutarlılık 0,70'in üstündeyse ve Türkçe dil puanı da artıyorsa öneriyi kabul ediyoruz.
> 5. **Çözüm:** Şifreyi bu anahtarla **baştan** çözüyoruz. Metin değiştiyse yeni bir tur; en çok üç tur.
>
> **Son metni yapay zekâ değil, anahtar yazar.** İki faydası var: Yapay zekâ bazı harfleri kaçırsa bile anahtar doğruysa metnin tamamı düzelir. Yapay zekâ uydurursa tutarlı bir anahtar çıkmaz ve öneri reddedilir.
>
> Sistemi bir web arayüzüyle de kullanılabilir hâle getirdik; birazdan canlı göstereceğiz.

## Altyapı ve çözücü (3. konuşmacı, ~3 dk)

### Slayt 6: Sağlam bir Türkçe derlem

> Ölçümlerin güvenilir olması için önce veriyi sağlamlaştırdık.
>
> Vikipedi, Vikihaber ve Vikikaynak'tan yaklaşık **800 bin harflik** bir derlem topladık; ansiklopedi, edebiyat, haber, tarih ve teknik olmak üzere beş alandan.
>
> En önemlisi: Veriyi **belge düzeyinde** eğitim, kalibrasyon ve test olarak ayırdık. Aynı belgeden hem eğitimde hem testte parça yok; sızıntı denetiminde ortak belge çıkmadı.
>
> Bir de eğitimde hiç kullanılmayan **alan dışı** bir küme ayırdık: eski edebî Türkçe ve teknik metinler. Sistemi görmediği türden metinlerde de sınadık.

### Slayt 7: Güçlü bir Türkçe çözücü

> Sistemin temelindeki çözücüyü Türkçeye özel olarak geliştirdik.
>
> Grafikte yerine koyma şifresi görülüyor. Gri çizgi literatürde yaygın kullanılan temel trigram çözücü, pembe çizgi bizim çözücümüz. Orta uzunluktaki metinlerde temel yöntem neredeyse hiç çözemezken bizim çözücümüz **çoğunu çözüyor.**
>
> Bunu üç şeyle sağladık: daha güçlü bir Kneser-Ney dil modeli, Türkçe sözlük ve Türkçenin ek yapısına bakan biçimbilim puanı.
>
> Diğer türlerde de belirgin kazanç var: Playfair, Vigenère ve yer değiştirme şifrelerinde de başarı açıkça yükseldi.

### Slayt 8: Şifre türü tanıma

> Gerçek hayatta şifrenin türünü de bilmiyoruz. Bunun için dört farklı makine öğrenmesi modelini karşılaştırdık; en iyisi XGBoost çıktı.
>
> Değerlendirmeyi sıkı yaptık: Aynı belgeden gelen örnekler eğitim ve teste bölünmesin diye **belge gruplu çapraz doğrulama** kullandık.
>
> - Düz metin, yer değiştirme ve Playfair neredeyse hatasız ayrılıyor.
> - Karışan türler, harf sıklığını aynı biçimde koruyan şifreler: Sezar, afin ve yerine koyma. Bu sorun değil; sistem en olası türleri birlikte deniyor ve kararı Türkçe dil puanı veriyor.
> - Açıklanabilirlik analizinde en önemli ipucunun indis çakışması (IoC) olduğunu gördük.

## Sonuçlar (4. konuşmacı, ~4 dk)

### Slayt 9: Uydurma düzeltmeler nasıl yakalanıyor

> Şimdi en kritik soruya geliyoruz: **Yapay zekâ uydurursa ne olur?**
>
> Bunu varsayımla değil, **gerçek halüsinasyonlarla** ölçtük. Modellere kasıtlı olarak bozulmuş çözümler verdik ve gerçek düzeltme önerilerini topladık.
>
> Grafikte her nokta bir öneri:
> - Soldaki kırmızı noktalar **uydurmalar**: Tutarlılıkları hep düşük kalıyor.
> - Sağdaki yeşil noktalar **gerçekten yardım eden düzeltmeler**: Hepsi yukarıda.
>
> Arada net bir boşluk var; eşiği tam bu boşluğa koyduk. Ortadaki turuncu noktalar doğru metne çok yakın küçük bozulmalar; onları da ikinci koşul olan dil puanı yakalıyor.
>
> Bu ayarı yaparken test verisine hiç dokunmadık.

### Slayt 10: Ana sonuç: yapay zekâ ya yardım etti ya hiç dokunmadı

> Bizce en önemli sonuç bu slaytta.
>
> Kuralı hiç görmediği **test belgelerinde** sınadık:
> - **Hiçbir uydurma kabul edilmedi.**
> - **Hiçbir doğru metin bozulmadı.**
> - Kısmen doğru **13 çözüm kurtarıldı.**
>
> Bu neden önemli? Yapay zekâyı bir sisteme eklemenin en büyük riski, doğru olanı da bozması. Doğrulama adımımız sayesinde bu hiç yaşanmadı.
>
> Kuralın iki koşulu birbirini tamamlıyor: **Tutarlılık** uydurmaları eliyor, **dil puanı** da doğru metne çok yakın küçük bozulmaları. Yalnızca tutarlılığa baksaydık birkaç doğru metin bozulacaktı.

### Slayt 11: En zor durumda bile güvenli

> Son olarak sistemi en zor koşulda sınadık: çözücünün de zorlandığı kısa metinler, üstelik şifre türü bilinmiyor.
>
> - Yapay zekâ tek başına burada **hiçbir şifreyi çözemedi.**
> - Çözücü ve doğrulanmış yapay zekâ birlikteyken çözücünün çözdüğü şifrelerin **hiçbiri kaybolmadı.**
>
> Bu, sistemin en önemli güvenlik özelliğini gösteriyor: Yapay zekâ en zorlandığı yerde bile doğrulayıcı sayesinde zarar veremiyor. Doğrulamasız bir sistemde bu metinlerin yerine yapay zekânın uydurduğu akıcı metinler geçecekti.
>
> Bu en zor durumlarda yapay zekânın katkısını artırmak sonraki adımımız; özellikle bilinen kelime ipucuyla birleştirmek. Bir sonraki slaytta bu ipucunun ne kadar etkili olduğunu göreceksiniz.

### Slayt 12: Bilinen kelime, gürültü ve görülmemiş metin

> Sistemi gerçek hayata yakın senaryolarda da sınadık.
>
> - **Bilinen kelime:** Metinde geçen bir kelimeyi biliyorsak, yerini bilmesek bile kısa Vigenère şifrelerinde başarı büyük ölçüde artıyor. Yapay zekânın bir sonraki rolü tam olarak bu olabilir: olası kelimeleri önermek; yanlış öneriler yine anahtarla elenecek.
> - **Gürültü:** Şifreli metinde birkaç bozuk harf olsa da yerine koyma çözümü ayakta kalıyor.
> - **Görülmemiş metin:** Eğitimde hiç görülmeyen eski edebî ve teknik metinlerde de sistem çalışmaya devam ediyor.

### Slayt 13: Canlı gösterim: Açıklanabilir analiz paneli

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

## Kapanış (4. konuşmacı, ~2 dk)

### Slayt 14: Mevcut çalışmalar ve farkımız

> Son olarak çalışmamızı literatürde konumlandıralım. Yapay zekâ şifre çözmede bugüne kadar üç şekilde kullanılmış:
>
> - **Şifreyi doğrudan yapay zekâya çözdürmek:** CipherBank ve Maskey ve arkadaşları. Sonuç başarısız.
> - **Yapay zekâya şifre türünü tahmin ettirmek:** Bastian ve arkadaşları. Bu dar işte bile özel eğitilmiş modeller daha başarılı.
> - **Yapay zekâyı süreci yöneten ajan yapmak:** Bu yıl Cryptologia'da yayımlanan DescryptTool. Yapay zekâya geniş yetki veriliyor.
>
> **Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Yalnızca çözücünün hatalı çıktısına düzeltme öneriyor. Öneri sonuca doğrudan girmiyor; ondan anahtar hesaplanıyor ve tek bir anahtarla açıklanamıyorsa reddediliyor.
>
> Türkçe tarafında da harf istatistikleri ve şifre kırma üzerine çalışmalar var; ama Türkçe şifrelerde yapay zekâyı doğrulanmış biçimde bir çözücüyle birleştiren bir çalışma bulamadık. Katkımız tam olarak burada.

### Slayt 15: Kaynakça

> Yararlandığımız temel kaynaklar burada; tam liste makalede 39 kaynak olarak yer alıyor. En önemlisi, karşılaştırma yaptığımız DescryptTool çalışması.
>
(Bu slaytta uzun durmayın, 10 saniye yeter.)

### Slayt 16: Teşekkürler

> Özetle: Yapay zekâ tek başına Türkçe şifreleri çözemiyor ve uyduruyor. Ama **her önerisi anahtarla doğrulandığında**, test belgelerinde **hiçbir uydurmayı kabul etmiyor, hiçbir doğru metni bozmuyor ve kısmen doğru çözümleri kurtarıyor.** Altındaki Türkçe çözücü de temel yöntemlerden çok daha güçlü.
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
