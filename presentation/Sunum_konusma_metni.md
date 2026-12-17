# Sunum konuşma metni

Toplam süre: yaklaşık 13–15 dakika, canlı gösterim dahil. 4 kişi için önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.

Terim: Sunumda "çözücü" diyoruz. İngilizce literatürdeki karşılığı "solver". Hoca sorarsa: "Şifreyi anahtarsız çözen otomatik program; literatürde solver deniyor."

Genel tavır: Sakin, emin ve hocaya hitap ederek konuşun. "Denedik", "ölçtük", "gösterdik" gibi fiiller kullanın. "Galiba", "sanırım" demeyin.

---

## Bölüm 1: Giriş ve problem (1. konuşmacı, ~3 dk)

### Slayt 1: Kapak

> Hocam merhaba. Bugün size Türkçe klasik şifrelerin yapay zekâ desteğiyle çözülmesi üzerine yaptığımız araştırmayı sunacağız.
>
> Arkada gördüğünüz harfler rastgele değil; birazdan canlı olarak çözeceğimiz gerçek şifreli metinler.
>
> Çalışmamızın temel sorusu şu: **Yapay zekâ, şifre çözmede gerçekten işe yarar mı? Yarıyorsa, ona ne kadar güvenebiliriz?**

### Slayt 2: Klasik şifre nedir, anahtar neden önemli?

> Önce kısaca klasik şifreden bahsedelim, çünkü sunumun geri kalanında hep "anahtar" diyeceğiz.
>
> Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmına **anahtar** diyoruz. Anahtarı bilen, metni bir saniyede geri çevirir. Bilmeyen ise anahtarı tahmin etmek zorundadır.
>
> Üç örnek:
> - **Sezar:** Her harf alfabede aynı sayıda kaydırılır. Anahtar 3 ise A, D olur; B, E olur. Sadece 25 olası anahtar var.
> - **Vigenère:** Kaydırma miktarı bir anahtar kelimeye göre her harfte değişir. Anahtar KALEM ise birinci harf K kadar, ikinci harf A kadar kaydırılır ve böyle devam eder.
> - **Yerine koyma:** Her harfin yerine başka bir harf konur; A yerine Q, B yerine W gibi. Anahtar, 26 harfin karışık bir sırası. Olası anahtar sayısı 26 basamaklı bir sayı; hepsini denemek imkânsız.
>
> Buradaki kritik nokta şu: **Anahtarın tek bir harfi bile yanlışsa, çözülen metnin bir kısmı da yanlış çıkar.** Birazdan göreceğiniz hataların sebebi tam olarak bu.

### Slayt 3: Yapay zekâ tek başına yetersiz

> Herkesin aklına ilk gelen şey şu oluyor: "ChatGPT'ye, Claude'a verelim, çözsün."
>
> Biz bunu denedik. Bugün erişilebilen en güçlü modellerden biri olan Claude Opus 5.5'e 50 Türkçe şifreli metin verdik.
>
> **Sadece 3'ünü çözebildi. Yani %6.**
>
> Bu sadece Türkçeye özgü değil. Literatürdeki İngilizce ölçümlerde de en iyi model Vigenère şifresinde %7 civarında kalıyor.
>
> Yani yapay zekâ ne kadar akıllı görünse de bu işi tek başına yapamıyor.

### Slayt 4: Klasik çözücü de yanılıyor

> Peki klasik yöntemler? Biz istatistiğe dayalı bir şifre çözücü geliştirdik. Güçlü bir araç, ama kısa metinlerde bir zaafı var.
>
> Ekrandaki örneğe bakın. Program bu çözümü **%99 güvenle** veriyor: "BİLGİSAPAR GUZENLİĞİ", "YAPIH VAROLALARIN".
>
> Bir insan bunun "bilgisayar güvenliği" ve "zayıf parolaların" olduğunu bir saniyede anlar. Ama program anlamaya değil harf istatistiğine baktığı için anlayamaz.
>
> **Yani elimizde iki yarım çözüm var:** İstatistik yapan ama dil bilmeyen bir çözücü, dil bilen ama şifre çözemeyen bir yapay zekâ. Bizim fikrimiz, bu ikisini doğru şekilde bir araya getirmek.
>
> Nasıl bir araya getirdiğimizi kısaca söyleyeyim, ayrıntısını birazdan arkadaşım anlatacak: Önce çözücü şifreyi çözüyor. Hatalı kalan metni yapay zekâ Türkçe olarak düzeltiyor. Ama biz yapay zekânın yazdığına doğrudan güvenmiyoruz: Onun düzeltmesinden **doğru anahtarı** hesaplıyoruz ve şifreyi o anahtarla baştan çözüyoruz. Yani yapay zekâ cevabı değil, cevaba giden ipucunu veriyor.

---

## Bölüm 2: Literatür ve fikir (2. konuşmacı, ~3 dk)

### Slayt 5: Mevcut çalışmalar ve bizim farkımız

> Bu fikrin daha önce yapılıp yapılmadığını araştırdık. Literatürde yapay zekâ şifre çözmede üç şekilde kullanılmış. Tabloda her çalışma için tek bir soruya bakıyoruz: **Yapay zekâ ne iş yapıyor?**
>
> - **Birincisi, şifreyi doğrudan yapay zekâya çözdürmek.** CipherBank ve Maskey ve arkadaşlarının 2025 çalışmaları bunu ölçüyor. Sonuç başarısız; bizim ölçümümüzde de %6 çıktı.
> - **İkincisi, yapay zekâya sadece şifre türünü tahmin ettirmek.** Bastian ve arkadaşları bunu denemiş. Bu kadar dar bir işte bile özel eğitilmiş modeller yapay zekâdan daha başarılı çıkmış.
> - **Üçüncüsü, yapay zekâyı süreci yöneten taraf yapmak.** Bize en yakın çalışma bu: Bu yıl Cryptologia dergisinde yayımlanan DescryptTool. Orada yapay zekâ bir ajan; şifre türünü belirliyor, çözücüleri çalıştırıyor, sonuçları değerlendiriyor. Yani yapay zekâya geniş bir yetki veriliyor.
>
> **Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Sadece çözücünün hatalı çıktısını okuyup düzeltme öneriyor. Ve bu öneri sonuca doğrudan girmiyor: Ondan anahtar hesaplanıyor. Öneri tek bir anahtarla açıklanamıyorsa reddediliyor.
>
> Bunu bir benzetmeyle söyleyeyim: Yapay zekâ cevabı söyleyen bir öğrenci gibi. Biz cevabı ezbere kabul etmiyoruz, işlemi kontrol ediyoruz. İşlem tutuyorsa alıyoruz, tutmuyorsa atıyoruz.
>
> Özgünlüğümüzü iki cümleyle özetleyeyim:
> 1. **Yapay zekânın her önerisini anahtar üzerinden doğrulayan bir düzeltme döngüsü.** Reddetme eşiğini de test verisinden ayrı bir veride, uydurma ve gerçek düzeltmeleri ölçerek belirledik.
> 2. **Bunu Türkçe için yapıyoruz.** Türkçe metinlerle şifre çözen çalışmalar var, ama Türkçe şifrelerde yapay zekâyı bir çözücüyle birleştiren bir çalışma bulamadık. Türkçe dil modelini, şifre türü tanımayı ve düzeltmeyi aynı sistemde birlikte ölçtük.

### Slayt 6: Fikrimiz

> Fikrimizi tek cümleyle özetleyebiliriz: **Yapay zekânın düzeltmesi sonuç değil, ipucu.**
>
> Dört adımda çalışıyor:
> 1. Çözücü şifreyi çözüyor ve kısmen hatalı bir metin çıkıyor.
> 2. Claude bu metni okuyup Türkçe olarak düzeltiyor.
> 3. Biz Claude'un yazdığı metni kullanıcıya vermiyoruz. Onun yerine şunu soruyoruz: "Bu düzeltme doğruysa, anahtar ne olmalı?" Ve anahtarı hesaplıyoruz.
> 4. Şifreyi bu yeni anahtarla **baştan** çözüyoruz.
>
> Ekranın altındaki cümle çalışmamızın özü: **Son metni yapay zekâ değil, anahtar üretir.**
>
> Bunun iki faydası var. Birincisi, Claude bazı harfleri gözden kaçırsa bile anahtar doğru olduğu için metnin tamamı düzeliyor. İkincisi, Claude bir şey uydurduysa tutarlı bir anahtar çıkmıyor ve biz bunu yakalıyoruz.

### Slayt 7: Sistem nasıl çalışıyor

> Sistemin tamamı beş adımdan oluşuyor.
>
> - **Tür tanıma:** Burada yapay zekâ değil, kendi eğittiğimiz bir makine öğrenmesi modeli var. 8 istatistiksel özelliğe bakan bir Random Forest.
> - **Çözücü:** Türkçe metinlerden öğrenilmiş bir dil modeliyle anahtarı arıyor.
> - **Düzeltme:** Claude devreye giriyor.
> - **Doğrulama:** Düzeltmeyi anahtar üzerinden kontrol ediyoruz.
>
> Hepsini Python ile sıfırdan yazdık ve Flask ile bir web arayüzü geliştirdik. Uygulama sadece klasik şifrelerle sınırlı da değil: AES-256-GCM, Base64, hash gibi modern biçimleri de tanıyıp çözebiliyor. Ama araştırma katkımız klasik şifre tarafında.

---

## Bölüm 3: Yöntem ve altyapı (3. konuşmacı, ~3 dk)

### Slayt 8: Uydurma düzeltmeler nasıl eleniyor

> Şimdi en kritik soruya geliyoruz: Yapay zekâ uydurursa ne olur?
>
> Bunun için **tutarlılık** diye bir ölçü tanımladık. Basitçe şu: Düzeltilmiş harflerin kaçta kaçı tek bir anahtarla açıklanabiliyor?
>
> Bunu ayrı bir veri setinde ölçtük:
> - Uydurma ama akıcı Türkçe metinler en fazla **%55** tutarlılığa ulaşıyor.
> - Gerçek düzeltmeler, harflerinin %30'u hatalı olsa bile, en az **%60** tutarlılığa ulaşıyor.
>
> Arada net bir boşluk var. Eşiğimizi bu yüzden %60 koyduk. Bu eşiği ayarlarken test verisine hiç dokunmadık. Böylece sonuçlarımız şişirilmiş olmuyor.

### Slayt 9: Türkçe dil modeli çözücüyü güçlendiriyor

> Sistemin temelindeki çözücü de başlı başına güçlü.
>
> Klasik yöntem olan frekans analizi, 50 harflik bir Vigenère şifresini **hiç** çözemiyor. Bizim Türkçe dil modelimiz aynı metinleri **%85** oranında çözüyor.
>
> Şifre türünü tanıyan modelimiz de 7 farklı türde **%83,8** doğruluğa ulaşıyor. Bu, literatürdeki benzer çalışmalarla aynı seviyede.
>
> Veriyi eğitim, kalibrasyon ve test olmak üzere üçe ayırdık. Modelin test sırasında gördüğü metinleri daha önce hiç görmediğinden emin olduk.

### Slayt 10: Deney düzeni

> Yöntemimizi test etmek için bir deney tasarladık.
>
> Aynı 50 Türkçe şifreli metni üç farklı yöntemle çözdük: sadece Claude, sadece çözücü ve ikisi birlikte.
>
> Başarı ölçütümüz katı: Harflerin en az %90'ı doğru değilse "çözülemedi" saydık.
>
> Sezar şifresini deneye almadık, çünkü orada düzeltilecek bir şey yok: Sadece 25 olası anahtar olduğu için çözücümüz hepsini tek tek deniyor. Önceki ölçümlerimizde 50, 100 ve 200 harflik 90 Sezar şifresinin **90'ını da** doğru çözdü. Yapay zekânın katkı yapabileceği yer, çözücünün zorlandığı Vigenère ve yerine koyma.
>
> Şifre uzunluklarını bilinçli seçtik. Çözücünün metnin bir kısmını bulabildiği, yani yapay zekânın gerçekten fark yaratabileceği uzunluklar bunlar.

---

## Bölüm 4: Sonuçlar ve gösterim (4. konuşmacı, ~4 dk)

### Slayt 11: Ana sonuç

> Ve sonuç:
> - Claude tek başına: **%6**
> - Çözücü tek başına: **%52**
> - İkisi birlikte: **%70**
>
> Yani yöntemimiz, çözücünün başarısını **18 puan** artırdı. Çözücünün çözemediği şifrelerin üçte birinden fazlasını kurtardı.
>
> İlginç bir detay da şu: Kurtarılan 9 şifrenin 3'ünde çözücü şifre türünü bile yanlış tanımıştı. Sistemimiz buna rağmen doğru sonuca ulaştı.

### Slayt 12: Fark en çok yerine koymada

> Etki en çok yerine koyma şifresinde görülüyor. 100 ve 150 harflik metinlerde çözülen şifre sayısı **neredeyse iki katına** çıktı. 200 harfte ise **10 şifrenin 10'u da** çözüldü.
>
> Bunun sebebi şu: Yerine koymada Claude'un düzeltmesinden emin olduğumuz harfleri sabitleyip çözücüyü yeniden çalıştırıyoruz. Yani yapay zekâ ile çözücü gerçekten birlikte çalışıyor.

### Slayt 13: Doğru çözümler bozulmadı

> Bizce en önemli sonuç bu slaytta.
>
> Çözücünün doğru çözdüğü **26 şifrenin hiçbiri** yapay zekâ devreye girdikten sonra bozulmadı.
>
> Bu çok önemli, çünkü yapay zekâyı bir sisteme eklemenin en büyük riski, doğru olanı da bozmasıdır. Doğrulama adımımız sayesinde bu hiç yaşanmadı. **Yapay zekâ ya yardım etti ya da hiç dokunmadı. Hiçbir zaman zarar vermedi.**

### Canlı gösterim (slayt 13'ten sonra, ~2 dk)

> İzninizle bunu canlı olarak da gösterelim.

1. Web sayfasında "Çöz" sekmesine yerine koyma örneğini yapıştırın (BILGISAYAR GÜVENLİĞİ metni).
2. "Çöz"e basın.

> Gördüğünüz gibi program %99 güvenle çözdü, ama "BİLGİSAPAR", "VAROLA" gibi hatalar var.

3. "Yapay zekâ ile düzelt"e basın, 10–30 saniye bekleyin.

> Şimdi Claude metni okuyor... Tabloda Claude'un önerisini, tutarlılık oranını ve "kabul edildi" kararını görüyorsunuz. En altta da düzeltilmiş anahtar ve metnin tamamı doğru.

**Yedek plan:** İnternet ya da Claude cevap vermezse sakin kalın ve şöyle deyin:

> Canlı bağlantıda bir gecikme var, provada aldığımız sonucu göstereyim.

Ardından önceden aldığınız ekran görüntüsüne geçin.

### Slayt 14: Sınırlamalar

> Çalışmamızın sınırlarını da açıkça belirtmek istiyoruz:
> - Her grupta 10 şifre kullandık, yani sonuçlar ilk ölçüm niteliğinde. Ama fark tutarlı: Beş grubun dördünde yöntemimiz çözücüden daha iyi, hiçbirinde daha kötü değil.
> - Çok kısa metinlerde (30 harflik Vigenère) yöntem fark yaratmadı. Çünkü çözücü bu uzunlukta metnin çok azını doğru buluyor; yapay zekânın düzeltebileceği bir başlangıç noktası olmuyor.
> - Deneyi, yöntemin fark yaratabileceği Vigenère ve yerine koyma şifrelerinde yaptık.
> - Tek bir yapay zekâ modeli kullandık. Ama yöntem modele bağlı değil; doğrulama adımı her modelde aynı şekilde çalışır.

### Slayt 15: Kaynakça

> Yararlandığımız kaynaklar burada. En önemlisi, karşılaştırma yaptığımız DescryptTool çalışması.

(Bu slaytta uzun durmayın, 10 saniye yeter.)

### Slayt 16: Teşekkürler

> Özetle: Yapay zekâ tek başına Türkçe şifreleri çözemiyor. Ama doğru şekilde kontrol edildiğinde, klasik bir çözücüyü **%52'den %70'e** taşıyor ve **hiçbir doğru çözümü bozmuyor.**
>
> Bildiğimiz kadarıyla bu, Türkçe klasik şifrelerde yapay zekâ ile çözücüyü birleştiren ilk çalışma.
>
> Dinlediğiniz için teşekkür ederiz. Sorularınızı almaktan memnuniyet duyarız.

---

## Olası sorular ve cevaplar

**"Bu zaten DescryptTool'un yaptığı şey değil mi?"**
> Hayır hocam. DescryptTool'da yapay zekâ bir ajan: Şifre türünü belirliyor, çözücüleri çalıştırıyor ve süreci yönetiyor. Bizde yapay zekâ hiçbir şeyi yönetmiyor; sadece çözücünün çıktısına düzeltme öneriyor. O öneri de sonuca doğrudan girmiyor: Ondan anahtar hesaplıyor, tutarlılığını ölçüyor ve şifreyi o anahtarla yeniden çözüyoruz. Tek bir anahtarla açıklanamayan öneri reddediliyor. Yani onlarda yapay zekâ yönetici, bizde yapay zekâ kontrol edilen bir yardımcı. Ayrıca onların çalışması İngilizce, Almanca ve Latince üzerine, bizimki Türkçe.

**"Özgünlüğünüz tam olarak ne?"**
> İki şey hocam. Birincisi, yapay zekânın önerisini anahtar tutarlılığıyla doğrulayan düzeltme döngüsü; kabul eşiğini test verisinden ayrı bir veride belirledik. İkincisi, bunun Türkçe şifrelerde, Türkçe dil modeliyle birlikte ölçülmesi. Sonuç olarak çözücünün başarısı %52'den %70'e çıktı ve doğru çözümlerin hiçbiri bozulmadı.

**"50 örnek az değil mi?"**
> Haklısınız hocam, bu bir ilk sonuç. Ama fark tutarlı: Beş grubun dördünde yöntemimiz çözücüden daha iyi, hiçbirinde daha kötü değil. Ve doğru çözümlerin hiçbiri bozulmadı. 

**"Neden Claude? Neden ChatGPT değil?"**
> Hocam, yöntemimiz belirli bir modele bağlı değil. Hangi model kullanılırsa kullanılsın, doğrulama adımı aynı şekilde çalışıyor. Claude'u seçtik, çünkü Türkçe düzeltmede iyi sonuç verdi. Gemini'nin ücretsiz modellerini de denedik; hızlı olanlar düzeltmeyi yapamadı, yapabilenler ise çok yavaştı.

**"Neden Sezar'ı denemediniz?"**
> Hocam, Sezar'ın sadece 25 olası anahtarı var. Çözücümüz hepsini deneyip Türkçeye en çok benzeyeni seçiyor. Önceki ölçümlerimizde 50, 100 ve 200 harflik 90 Sezar şifresinin hepsini doğru çözdü. Çözücü zaten hiç hata yapmadığı için yapay zekânın düzeltebileceği bir şey kalmıyor. Sistemimiz Sezar'ı da destekliyor, ama deneyi yöntemin fark yaratabileceği şifrelerde yaptık.

**"Çözücü ne demek?"**
> Şifreyi anahtarı bilmeden çözen otomatik program. İngilizce literatürde "solver" deniyor. Bizimki Türkçe metinlerden öğrenilmiş bir dil modeliyle olası anahtarları deniyor ve Türkçeye en çok benzeyen sonucu seçiyor.

**"%60 eşiğini neye göre seçtiniz?"**
> Ayrı bir kalibrasyon verisinde ölçtük. Uydurma metinler en fazla %55'e, gerçek düzeltmeler en az %60'a çıkıyor. Eşiği bu iki grubun arasına koyduk. Test verisini bu ayarda hiç kullanmadık.

**"Yapay zekâ şifreyi çözmüyorsa ne işe yarıyor?"**
> Hocam, çözücü anahtarı neredeyse doğru buluyor ama birkaç harfte yanılıyor. Yapay zekâ Türkçe bildiği için bu hataları fark ediyor. Biz de onun düzeltmesinden doğru anahtarı çıkarıyoruz. Yani yapay zekâ, çözücünün eksik kalan dil bilgisini tamamlıyor.

**"Neden Türkçe önemli?"**
> Türkçe eklemeli bir dil, harf istatistikleri İngilizceden çok farklı. İngilizce için geliştirilmiş araçlar Türkçede doğrudan çalışmıyor. Bu yüzden kendi Türkçe dil modelimizi oluşturduk. Türkçe metinle şifre kıran çalışmalar var, ama Türkçe şifrelerde yapay zekâyı bir çözücüyle birleştiren bir çalışma bulamadık.

**"Gerçek hayatta ne işe yarar?"**
> Tarihî belgelerdeki şifreli yazışmaların çözülmesinde, siber güvenlik eğitiminde ve yarışmalarında kullanılabilir. Daha genel olarak da yapay zekânın çıktısını matematiksel olarak doğrulama fikri, yapay zekâya güvenmenin zor olduğu başka alanlara da uygulanabilir.
