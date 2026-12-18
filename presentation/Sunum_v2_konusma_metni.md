# Sunum konuşma metni (v2)

Toplam süre: yaklaşık 10–12 dakika, canlı gösterim dahil. Önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.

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

### Slayt 2: İçindekiler

> Sunumumuz altı bölümden oluşuyor.
>
> Önce problemi anlatacağız: klasik şifre nedir ve yapay zekâ neden tek başına yetmiyor. Sonra fikrimizi ve sistemimizi, ardından sistemin altyapısını göstereceğiz. Sonuçlardan sonra sistemi canlı olarak çalıştıracağız ve son olarak mevcut çalışmalarla farkımızı anlatacağız.

### Slayt 3: Klasik şifre nedir, anahtar neden önemli?

> Önce kısaca klasik şifreden bahsedelim, çünkü sunum boyunca hep "anahtar" diyeceğiz.
>
> Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmı **anahtardır**. Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı tahmin etmek zorundadır.
>
> Klasik şifre tarafında sistemimiz **dokuz türü** kapsıyor: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme ve Playfair. (Uygulamamız bunların dışında AES, JWT, Base64 gibi modern biçimleri de tanıyor; ona altyapıda değineceğiz.) Örneğin yerine koymada olası anahtar sayısı o kadar büyük ki hepsini denemek imkânsız.
>
> Kritik nokta şu: **Anahtarın tek bir harfi yanlışsa, çözülen metnin bir kısmı da yanlış çıkar. Ama hata rastgele değil, anahtarın yapısını izler.** Yöntemimiz tam olarak bu özelliği kullanıyor.

### Slayt 4: Yapay zekâ tek başına şifre çözemiyor

> Herkesin aklına ilk gelen şu: "ChatGPT'ye, Gemini'ye verelim, çözsün."
>
> Biz bunu ölçtük: Zor şifreleri doğrudan Gemini modellerine verdik. **Hiçbirini çözemediler.**
>
> Literatürde de durum aynı: İngilizce ölçümlerde de en iyi modeller klasik şifrelerin çoğunu çözemiyor.
>
> Üstelik yapay zekâ "bilmiyorum" demiyor: **akıcı, inandırıcı ama tamamen uydurma bir Türkçe metin yazıyor.** Asıl tehlike bu.

### Slayt 5: İki yarım çözüm

> Peki klasik yöntemler? İstatistiğe dayalı çözücüler güçlü, ama kısa metinlerde bir zaafları var.
>
> Soldaki örneğe bakın. Çözücü bu çıktıyı yüksek güvenle veriyor: "BİLGİSAPAR GUZENLİĞİ", "YAPIH VAROLALARIN". Bir insan bunun "bilgisayar güvenliği" ve "zayıf parolaların" olduğunu bir saniyede anlar; ama program anlamaya değil harf istatistiğine baktığı için anlayamaz.
>
> Sağda yapay zekâ: Türkçeyi çok iyi biliyor ama şifreyi çözemiyor ve uyduruyor.
>
> **Elimizde iki yarım çözüm var:** istatistik yapan ama dil bilmeyen bir çözücü, dil bilen ama şifre çözemeyen bir yapay zekâ. Fikrimiz bu ikisini birleştirmek ve aradaki **hakemi** anahtar yapmak.

## Fikir ve sistem (2. konuşmacı, ~2 dk)

### Slayt 6: Sistem: yapay zekâ önerir, anahtar karar verir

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

## Altyapı (3. konuşmacı, ~2 dk)

### Slayt 7: Altyapı: veri, çözücü, tür tanıma

> Sistemin altında üç parça var; kısaca anlatayım.
>
> - **Veri:** Programın "bu metin Türkçeye benziyor mu?" diye karar verebilmesi için ona çok miktarda Türkçe metin okuttuk: Vikipedi, Vikihaber ve Vikikaynak'tan yaklaşık 800 bin harf. Eğitimde kullanılan metinlerle test metinlerini birbirinden tamamen ayırdık.
> - **Çözücü:** Anahtarı deneyerek arayan program. Türkçe dil modeli, sözlük ve Türkçenin ek yapısını kullanıyor. Yaygın kullanılan temel yöntem 150 harflik metinlerin çok azını çözerken bizim çözücümüz çoğunu çözüyor.
> - **Tür tanıma:** Gerçek hayatta elimize gelen verinin ne olduğunu da bilmiyoruz. Uygulamamız **40'tan fazla şifre ve veri biçimini** tanıyor:
>   - **Klasik şifreler:** Kendi eğittiğimiz makine öğrenmesi modeli dokuz türden hangisi olduğunu tahmin ediyor; karar veremediğinde birkaç türü birlikte deniyoruz.
>   - **Kodlamalar:** Base64, Base32, hex, URL kodlaması, Mors, ROT47 ve JWT anahtarsız açılıyor. Üst üste birkaç kez kodlanmışsa katmanları tek tek açıyor.
>   - **Özetler (hash):** MD5, SHA ailesi ve bcrypt tanınıyor; zayıf parolalar Türkçe parola listesinde aranıyor.
>   - **Modern şifreleme:** AES-256-GCM paketinde zayıf parola deneniyor; AES'in ECB, CBC ve CTR/GCM kipleri ile sıkıştırılmış veri ayırt ediliyor.
>
>   Yapay zekâ destekli düzeltme klasik şifrelerde çalışıyor; diğer biçimleri uygulamanın "Çöz" sekmesi doğrudan çözüyor.

## Sonuçlar (3. konuşmacı, ~4 dk)

### Slayt 8: Sonuç: uydurmayı yakalıyor muyuz?

> Şimdi en kritik soru: **Yapay zekâ uydurursa kontrolümüz bunu yakalıyor mu?**
>
> Bunu ölçmek için yapay zekâya bilerek bozuk metinler verdik ve uydurma yapmasını sağladık. Grafikte her nokta yapay zekânın bir önerisi:
> - **Kırmızılar uydurmalar:** Hepsi aşağıda kalıyor; tek bir anahtarla açıklanamıyorlar.
> - **Yeşiller gerçek düzeltmeler:** Hepsi yukarıda.
>
> Aradaki boşluğa bir çizgi çektik. Sonra bu çizgiyi sistemin **hiç görmediği metinlerde** denedik:
> - **Hiçbir uydurma içeri girmedi.**
> - **Hiçbir doğru metin bozulmadı.**
> - **Yarım kalmış 13 çözüm tamamlandı.**
>
> Yani yapay zekâ ya yardım etti ya da hiç dokunmadı. En zor, çok kısa metinlerde bile doğru çözümlerden hiçbiri bozulmadı.

### Slayt 9: Canlı gösterim: üç durum

> İzninizle sistemi canlı olarak gösterelim. Üç durum göstereceğiz.
>
(Ayrıntılı adımlar ve şifreli metinler presentation/Canli_demo_rehberi.md dosyasında. Site önceden "python run.py" ile açılmış, "Analiz paneli" sekmesi açık olsun.)
>
> **1. Hatasız durum (kahve cümlesi, Gemini Flash):** "Çözücü bu metni tek başına doğru çözdü. Yapay zekâya sorduk; önerisinden çıkan anahtar aynı çıktı, yani düzeltilecek bir şey yok. Sistem doğru metne dokunmadı."
>
> **2. Hatalı → düzeltildi (kitap cümlesi, Gemini Flash):** "Çözücü birkaç harfte yanıldı: 'okuduktan' yerine 'okucuktan' diyor. Yapay zekâ düzeltti. Biz yazdığını doğrudan almadık; düzeltmeyi açıklayan bir anahtar var mı diye baktık. Tutarlılık 1,00 çıktı, kabul ettik ve şifreyi yeni anahtarla baştan çözdük. Cümle artık tamamen doğru; son metni anahtar yazdı."
>
> **3. Uydurma → reddedildi (öğretmen cümlesi, yerel Qwen):** "Metin kısa, çözücü bu kez bulamadı. Küçük bir yerel model uydurma bir metin yazdı. Yazdıklarının yalnızca yüzde 65'i tek bir anahtarla açıklanabiliyor; eşiğin altında olduğu için reddettik. Uydurma sonuca girmedi."
>
> Kapanış: "Yapay zekâ doğru metne dokunmadı, hatalı metni düzeltti, uydurduğunda da reddedildi. Kararı her seferinde anahtar verdi."
>
> Yedek plan: Bağlantı sorun çıkarırsa "provada aldığımız sonucu göstereyim" deyip ekran görüntülerine geçin.

## Kapanış (4. konuşmacı, ~2 dk)

### Slayt 10: Mevcut çalışmalar ve farkımız

> Son olarak çalışmamızı literatürde konumlandıralım. Yapay zekâ şifre çözmede bugüne kadar üç şekilde kullanılmış:
>
> - **Şifreyi doğrudan yapay zekâya çözdürmek:** CipherBank ve Maskey ve arkadaşları. Sonuç başarısız.
> - **Yapay zekâya şifre türünü tahmin ettirmek:** Bastian ve arkadaşları. Bu dar işte bile özel eğitilmiş modeller daha başarılı.
> - **Yapay zekâyı süreci yöneten ajan yapmak:** Bu yıl Cryptologia'da yayımlanan DescryptTool. Yapay zekâya geniş yetki veriliyor.
>
> **Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Yalnızca çözücünün hatalı çıktısına düzeltme öneriyor. Öneri sonuca doğrudan girmiyor; ondan anahtar hesaplanıyor ve tek bir anahtarla açıklanamıyorsa reddediliyor.
>
> Türkçe tarafında da harf istatistikleri ve şifre kırma üzerine çalışmalar var; ama Türkçe şifrelerde yapay zekâyı doğrulanmış biçimde bir çözücüyle birleştiren bir çalışma bulamadık. Katkımız tam olarak burada.

### Slayt 11: Kaynakça

> Yararlandığımız temel kaynaklar burada; tam liste makalede 39 kaynak olarak yer alıyor. En önemlisi, karşılaştırma yaptığımız DescryptTool çalışması.
>
(Bu slaytta uzun durmayın, 10 saniye yeter.)

### Slayt 12: Teşekkürler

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

**"Bilinen bir kelime ipucu olursa ne oluyor?"**
> Metinde geçen 7 harflik bir kelimeyi biliyorsak, yerini bilmesek bile 30 harflik Vigenère'de başarı %65'ten %95'e çıkıyor. Yapay zekânın bir sonraki rolü bu olabilir: olası kelimeleri önermek; yanlış öneriler yine anahtarla elenir.

**"Gürültülü ya da farklı türde metinlerde çalışıyor mu?"**
> Evet. Şifreli metne %3 bozuk harf eklendiğinde yerine koyma %95 başarıda kalıyor. Eğitimde hiç görülmeyen eski edebî ve teknik metinlerde sütunlu yer değiştirme %88, Sezar, afin, Vigenère ve autokey %100 çözülüyor.

**"Derlem ne kadar büyük, nasıl ayırdınız?"**
> 384 belge, yaklaşık 804 bin harf; beş alandan. Belgeleri eğitim, kalibrasyon, test ve alan dışı olarak belge düzeyinde ayırdık; kümeler arasında ortak belge yok.

**"Çözücü ne demek?"**
> Şifreyi anahtarı bilmeden çözen otomatik program; literatürde 'solver' deniyor. Bizimki Türkçe metinlerden öğrenilmiş bir dil modeliyle olası anahtarları deniyor ve Türkçeye en çok benzeyen sonucu seçiyor.

**"Neden Türkçe önemli?"**
> Türkçe eklemeli bir dil; harf istatistikleri İngilizceden çok farklı. İngilizce için geliştirilmiş araçlar Türkçede doğrudan çalışmıyor. Bu yüzden kendi Türkçe dil modelimizi, sözlüğümüzü ve biçimbilim puanımızı oluşturduk; 26 ve 29 harfli alfabeleri de karşılaştırdık.

**"Gerçek hayatta ne işe yarar?"**
> Tarihî belgelerdeki şifreli yazışmaların çözülmesinde, siber güvenlik eğitiminde ve yarışmalarında kullanılabilir. Daha genel olarak, yapay zekânın çıktısını dış bir matematiksel ölçütle doğrulama fikri, yapay zekâya güvenmenin zor olduğu başka alanlara da uygulanabilir: kod üretiminde testler, çeviride hizalama gibi.
