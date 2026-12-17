# -*- coding: utf-8 -*-
"""Makale v2 içeriği. Atıflar metinde [@anahtar] biçimindedir; numaralar ilk geçiş sırasına göre verilir.
Satır içi biçim: *italik*, **kalın**, ^üst^ , ~alt~ ."""

TITLE_TR = ("Türkçe Klasik Şifrelerin Çözümünde Büyük Dil Modeli Önerilerinin Anahtar Tutarlılığıyla "
            "Doğrulanması")
TITLE_EN = ("Verifying Large Language Model Suggestions with Key Consistency for Breaking Turkish "
            "Classical Ciphers")

OZET = [
    "Büyük dil modellerinin (LLM) klasik şifre çözmeye katkısı çoğunlukla modelin tek başına çözücü olarak "
    "ölçüldüğü deneylerle değerlendirilmektedir. Bu çalışmada LLM, güçlü bir istatistiksel çözücünün çıktısını "
    "düzelten bir öneri kaynağı olarak ele alınmış ve her önerisi anahtar düzeyinde doğrulanmıştır. Önerilen "
    "düzeltmeden şifreli metinle en uyumlu anahtar türetilir; bu anahtarın açıkladığı harf oranı (tutarlılık, T) "
    "ve düzeltmenin Türkçe dil puanına katkısı birlikte sınanır. Kabul edilen düzeltmelerde son metni LLM değil, "
    "anahtar üretir.",
    "Sistem; Vikipedi, Vikihaber ve Vikikaynak'tan derlenen 384 belgelik (yaklaşık 804 bin harf) bir derlemde, "
    "belge düzeyinde ayrılmış eğitim, kalibrasyon ve test kümeleriyle değerlendirilmiştir. Kneser-Ney 5-gram dil "
    "modeli, sözlük kapsaması ve biçimbilim puanıyla çalışan çözücü, 150 harflik yerine koyma metinlerinde başarıyı "
    "trigram tabanlı önceki çözücüdeki %8'den %86'ya, 400 harflik Playfair metinlerinde %44'ten %70'e çıkarmıştır. "
    "Dokuz sınıflı şifre türü tanımada XGBoost %68,1 test doğruluğuna ulaşmıştır. Kabul kuralı gerçek LLM "
    "halüsinasyonları üzerinde kalibre edilmiş (T ≥ 0,70 ve dil puanı kazancı > 0,04) ve ayrı test belgelerinde "
    "hiçbir uydurmayı kabul etmeden ve hiçbir doğru metni bozmadan, kısmen doğru 13 çözümü kurtarmıştır.",
    "Çözücünün en çok zorlandığı dört deney hücresinde ise Gemini Flash-Lite ve Gemini 3.8 Flash modelleri tek "
    "başına hiçbir şifreyi çözememiş (0/80 ve 0/40), çözücüye eklendiklerinde de başarı oranını değiştirmemiştir "
    "(eşleştirilmiş McNemar testinde kazanılan ve kaybedilen örnek sayısı 0). Sonuçlar, LLM katkısının çözücünün "
    "kısmen doğru bir çıktı ürettiği durumlarla sınırlı olduğunu ve anahtar doğrulamasının bu katkıyı halüsinasyon "
    "riski taşımadan kullanmayı sağladığını göstermektedir. Çalışmada ayrıca 26 ve 29 harfli Türkçe alfabeler, "
    "gürültülü şifreli metin, alan dışı metin ve bilinen düz metin parçası (crib) senaryoları karşılaştırılmıştır.",
]
KW_TR = ("Klasik şifreler, kriptanaliz, büyük dil modelleri, halüsinasyon tespiti, Kneser-Ney dil modeli, "
         "Türkçe doğal dil işleme")

ABSTRACT = [
    "The contribution of large language models (LLMs) to breaking classical ciphers is usually assessed by "
    "measuring the model as a stand-alone solver. In this study the LLM is treated instead as a source of "
    "suggestions that repair the output of a strong statistical solver, and every suggestion is verified at the "
    "level of the key. The key that best agrees with the ciphertext is derived from the suggested repair; the "
    "share of letters this key explains (consistency, T) and the gain of the repair in the Turkish language score "
    "are tested together. For an accepted repair, the final text is produced by the key, not by the LLM.",
    "The system was evaluated on a corpus of 384 documents (about 804 thousand letters) collected from the Turkish "
    "Wikipedia, Wikinews and Wikisource, with training, calibration and test sets separated at the document "
    "level. The solver, which uses a Kneser–Ney 5-gram language model together with dictionary coverage and a "
    "morphology score, raised the success rate on 150-letter simple substitution texts from 8% with the previous "
    "trigram-based solver to 86%, and on 400-letter Playfair texts from 44% to 70%. XGBoost reached 68.1% test "
    "accuracy in nine-class cipher type recognition. The acceptance rule was calibrated on real LLM "
    "hallucinations (T ≥ 0.70 and a language-score gain > 0.04); on separate test documents it recovered 13 "
    "partially correct solutions without accepting any fabrication and without damaging any correct text.",
    "In the four experimental cells where the solver struggles most, however, Gemini Flash-Lite and Gemini 3.8 "
    "Flash solved no cipher on their own (0/80 and 0/40), and adding them to the solver did not change its "
    "success rate (zero samples gained or lost in a paired McNemar test). The results show that the "
    "contribution of an LLM is limited to cases in which the solver produces a partially correct output, and "
    "that key verification makes it possible to use this contribution without the risk of hallucination. The "
    "study also compares 26- and 29-letter Turkish alphabets, noisy ciphertexts, out-of-domain texts and "
    "known-plaintext (crib) scenarios.",
]
KW_EN = ("Classical ciphers, cryptanalysis, large language models, hallucination detection, Kneser–Ney language "
         "model, Turkish natural language processing")

# Gövde: ("h1"|"h2"|"h3"|"p"|"eq"|"tab"|"fig", ...)
BODY = []
def H1(t): BODY.append(("h1", t))
def H2(t): BODY.append(("h2", t))
def H3(t): BODY.append(("h3", t))
def P(t): BODY.append(("p", t))
def EQ(name, num): BODY.append(("eq", name, num))
def TAB(cap, header, rows, widths, note=None): BODY.append(("tab", cap, header, rows, widths, note))
def FIG(path, width_cm, cap): BODY.append(("fig", path, width_cm, cap))

# ------------------------------------------------------------------ 1. Giriş
H1("1. Giriş")
P("Sezar, Vigenère ve yerine koyma gibi klasik şifreler bugün bilgi güvenliği için kullanılmaz; ancak "
  "kriptoloji eğitiminde, siber güvenlik yarışmalarında ve tarihî belgelerin çözümünde hâlâ karşılaşılan bir "
  "problemdir. Anahtar bilinmediğinde şifreli metin, olası anahtarlar arasında arama yapılarak ve her aday çözüm "
  "bir dil ölçütüyle puanlanarak çözülür [@jakobsen; @lasry]. Otomatik bir çözücünün başarısı bu nedenle hem arama "
  "yönteminin gücüne hem de dilin istatistiğini ne kadar iyi tanıdığına bağlıdır. Metin kısaldıkça istatistiksel "
  "puan doğru çözümü yanlışlardan ayırmakta zorlanır ve çözücü çoğu zaman tamamen yanlış değil, kısmen doğru bir "
  "sonuçta durur [@shannon; @lasry].")
P("Büyük dil modelleri (LLM) bu konuda tersine bir profile sahiptir. Bozuk bir metni okuyup hangi kelimelerin "
  "kastedildiğini tahmin edebilirler, fakat anahtar uzayında sistemli bir arama yapamazlar. CipherBank ölçümünde "
  "Vigenère şifresinde en iyi modelin başarısı %7,25'te kalmıştır [@cipherbank]; klasik şifrelerde yapılan başka "
  "ölçümler de benzer sınırlara işaret etmektedir [@maskey]. Ayrıca LLM'lerin akıcı ama kaynağa dayanmayan içerik "
  "üretebildiği bilinmektedir [@ji]. Şifre çözmede bu, Türkçe olarak doğru görünen ama şifreli metinle uyuşmayan "
  "bir sonuç anlamına gelir.")
P("Bu iki gözlem, LLM'i çözücünün yerine değil yanına koyan bir tasarımı akla getirir: çözücü anahtarı arar, LLM "
  "kısmen doğru çıktıyı Türkçe olarak düzeltir, düzeltme ise ancak tek bir anahtarla açıklanabiliyorsa kullanılır. "
  "Bu tasarımda kullanıcıya verilen metni her zaman bir anahtar üretir; LLM'in uydurduğu, anahtarla "
  "açıklanamayan harfler sonuca giremez. Ancak böyle bir düzeltme döngüsünün gerçekten işe yarayıp yaramadığı üç "
  "koşula bağlıdır: (i) karşılaştırılan çözücü güçlü olmalıdır, aksi hâlde LLM'in katkısı zayıf bir bazın "
  "eksiklerini kapatmaktan ibaret kalır; (ii) değerlendirme verisi eğitim verisinden belge düzeyinde ayrılmış "
  "olmalıdır; (iii) halüsinasyonu ayıklayan kabul ölçütü, LLM'lerin gerçek hatalı çıktıları üzerinde "
  "ayarlanmış olmalıdır.")
P("Bu çalışmada bu üç koşul sağlanarak Türkçe klasik şifrelerde LLM destekli düzeltmenin değeri ölçülmüştür. "
  "Çalışmanın katkıları şunlardır: (1) Dokuz şifre türünün tamamı için tanımlanan ve LLM önerisini anahtara geri "
  "çeviren birleşik bir tutarlılık ölçütü ile bu ölçütü dil puanı kazancıyla birleştiren bir kabul kuralı; "
  "(2) kabul kuralının, LLM'lerin kasıtlı olarak bozulmuş başlangıç çözümleri üzerinde ürettiği gerçek "
  "halüsinasyonlarla kalibre edilmesi ve ayrı test belgelerinde doğrulanması; (3) Türkçe için belge düzeyinde "
  "ayrılmış bir derlem, Kneser-Ney 5-gram dil modeli, sözlük ve biçimbilim puanıyla güçlendirilmiş bir çözücü ve "
  "bu çözücünün 26 ile 29 harfli alfabelerde karşılaştırılması; (4) güçlü çözücünün zorlandığı hücrelerde LLM'in "
  "tek başına ve düzeltici olarak başarısının eşleştirilmiş ölçümü.")
P("Makalenin ikinci bölümünde ilgili çalışmalar özetlenmiştir. Üçüncü bölümde derlem, dil modeli, çözücüler, "
  "düzeltme döngüsü ve deney düzeni anlatılmıştır. Dördüncü bölümde bulgular verilmiş, beşinci bölümde "
  "tartışılmış, altıncı bölümde sonuçlar ve öneriler sunulmuştur.")

# ------------------------------------------------------------------ 2. Arka plan
H1("2. Arka Plan ve İlgili Çalışmalar")
H2("2.1. Klasik Şifreler ve Teklik Uzaklığı")
P("Bu çalışmada dokuz sınıf ele alınmıştır: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, "
  "sütunlu yer değiştirme ve Playfair. Sezar ve afin şifrelerinin anahtar uzayı küçüktür ve bütün anahtarlar "
  "denenebilir. Vigenère şifresinde L uzunluğundaki bir anahtar kelime tekrar tekrar yazılır ve i. harf, anahtarın "
  "(i mod L). harfi kadar kaydırılır; Beaufort şifresi kaydırma yerine anahtardan çıkarma kullanır. Autokey "
  "şifresinde anahtar akışı kısa bir başlangıç anahtarından (primer) sonra düz metnin kendisiyle sürer, bu nedenle "
  "periyodik yapı görünmez. Yerine koyma şifresinin anahtarı alfabenin bir permütasyonudur (26! ≈ 4·10^26^). Sütunlu "
  "yer değiştirme harfleri değiştirmez, yalnızca sıralarını değiştirir; Playfair ise harfleri ikişer ikişer, "
  "5×5 boyutunda bir harf karesi üzerinden şifreler.")
P("Önerilen yöntem açısından önemli olan, anahtardaki bir hatanın düz metne nasıl yansıdığıdır. Vigenère "
  "şifresinde anahtarın j. harfi yanlışsa j, j + L, j + 2L, … konumlarındaki bütün harfler aynı miktarda bozulur; "
  "yerine koyma şifresinde yanlış eşlenen her şifre harfi metinde geçtiği her yerde aynı yanlış harfe dönüşür. "
  "Hatalar rastgele dağılmaz, anahtarın yapısını izler. Bu yapı, bir düzeltme önerisinin tek bir anahtarla "
  "açıklanıp açıklanamayacağını sınamayı mümkün kılar. Bir şifreli metnin tek bir anlamlı çözümü olması için "
  "gereken en az uzunluk Shannon'ın teklik uzaklığıyla ifade edilir [@shannon]:")
EQ("unicity", 1)
EQ("redundancy", 2)
P("Burada H(K) anahtar uzayının bit cinsinden entropisini, D dilin harf başına fazlalığını, |A| alfabedeki harf "
  "sayısını, H~L~ ise dilin harf başına entropi hızını gösterir. Pratikte istatistiksel puanın doğru çözümü "
  "ayırabildiği uzunluk teklik uzaklığından belirgin biçimde büyüktür [@lasry]; LLM ile düzeltmenin hedeflediği "
  "bölge de bu aralıktır.")

H2("2.2. Dil Modeline Dayalı Otomatik Kırma")
P("Anahtarsız kırmada yaygın yaklaşım, bir anahtar adayını küçük adımlarla değiştirip çözülen metnin dil "
  "puanını artıran değişiklikleri tutmaktır. Jakobsen yerine koyma şifresi için ikili harf istatistiğine dayanan "
  "hızlı bir tepe tırmanma yöntemi önermiştir [@jakobsen]. Benzetilmiş tavlama, puanı düşüren adımları da belirli "
  "bir olasılıkla kabul ederek aramanın yerel tepelerde takılmasını önler [@kirkpatrick]; Cowan bu yöntemle kısa "
  "Playfair şifrelerini çözmüştür [@cowan]. Lasry arama yöntemlerini n-gram puanlamasıyla birleştirerek birçok "
  "klasik ve tarihî şifre için sistemli bir kriptanaliz metodolojisi geliştirmiştir [@lasry].")
P("Doğal dil işleme alanında Ravi ve Knight düşük dereceli n-gram modelleriyle yerine koyma şifresinin en iyi "
  "çözümünü tamsayı programlamayla bulmuş [@ravi], Hauer ve arkadaşları harf ve kelime düzeyindeki dil "
  "modellerini birleştirmiş [@hauer], Kambhatla ve arkadaşları aday çözümleri sinir ağı tabanlı bir dil modeliyle "
  "puanlamıştır [@kambhatla]. Aldarrab ve May ise yerine koyma şifrelerini çözen, uçtan uca eğitilmiş bir diziden "
  "diziye model önermiştir [@aldarrab]. Karakter n-gram modellerinde seyrek bağlamlar için Kneser-Ney yumuşatması "
  "yaygın olarak kullanılan ve deneysel olarak en başarılı bulunan yöntemlerden biridir [@kneser; @chengoodman].")
P("Türkçe için yapılan çalışmalar daha sınırlıdır. Dalkılıç ve Dalkılıç basılı Türkçenin harf ve harf dizisi "
  "istatistiklerini, entropi ve fazlalık değerlerini çıkarmıştır [@dalkilic]. Sabonchi ve Akay Vigenère şifresini "
  "diferansiyel gelişim algoritmasıyla İngilizce ve Türkçe metinlerde kırmış [@sabonchi], Erfidan ise anahtar "
  "uzayı taramasında doğru çözümü ayırmak için Türkçe ve İngilizce n-gram listelerine dayanan bir açık metin "
  "tanıma yöntemi geliştirmiştir [@erfidan]. Türkçenin eklemeli yapısı ve ünlü uyumu, biçimbilimsel çözümlemede "
  "uzun süredir kullanılan güçlü düzenlilikler sunar [@oflazer]; bu düzenliliklerin şifre çözmede puanlama sinyali "
  "olarak değeri ise ölçülmemiştir.")

H2("2.3. Şifre Türü Tanıma")
P("Gerçek bir durumda şifre türü de çoğu zaman bilinmez. Nuhn ve Knight şifreli metinden çıkarılan istatistiksel "
  "özelliklerle 50 farklı Amerikan Kriptogram Derneği (ACA) şifre türünü sınıflandırmıştır [@nuhn]. Kopal klasik "
  "şifre türlerini yapay sinir ağlarıyla ayırmış [@kopal2020], Leierzopf ve arkadaşları özellik mühendisliği ve "
  "makine öğrenmesi yöntemlerini 56 ACA türüne genişletmiştir [@leierzopf]. Bastian ve arkadaşları yaygın "
  "LLM'lere istem mühendisliğiyle tür tahmini yaptırmış ve bu iş için eğitilmiş özel modellerin LLM'lerden "
  "belirgin biçimde daha başarılı olduğunu göstermiştir [@bastian]. Türkçe literatürde Türk ve Şamlı klasik "
  "şifreleme algoritmalarını şifreli veriler üzerinden yapay sinir ağlarıyla sınıflandırmıştır [@turk]. İndis "
  "çakışması (IoC) gibi periyodiklik ölçütleri bu özellik setlerinin temelini oluşturur [@friedman].")

H2("2.4. Büyük Dil Modelleri ile Şifre Çözme ve Halüsinasyon")
P("LLM'lerin şifre çözme yeteneği son yıllarda ayrı ölçüm setleriyle incelenmiştir. CipherBank dokuz "
  "algoritmadan oluşan 2.358 problemde modellerin örnek çiftlerinden kuralı çıkarıp yeni bir metni çözmesini "
  "ister [@cipherbank]; Maskey ve arkadaşları klasik ve modern şifrelerde İngilizce düz metinler üzerinde "
  "LLM'lerin çözme başarısını ölçmüştür [@maskey]. Kopal ve Megyesi'nin DescryptTool sistemi ise tarihî şifreler "
  "için LLM tabanlı bir ajan çalışma ortamıdır; ajan istatistiksel araçlarla türü belirler, çözücüleri çalıştırır "
  "ve sonuçları belgeler [@descrypt]. Bu çalışmada LLM'e daha dar bir görev verilmiştir: model yalnızca "
  "çözücünün çıktısını düzeltir ve bu düzeltme sonuca girmeden önce anahtar düzeyinde sınanır.")
P("LLM halüsinasyonlarının tespiti genel doğal dil üretimi bağlamında geniş biçimde çalışılmıştır [@ji]. "
  "SelfCheckGPT, aynı istemden alınan birden fazla örneğin birbiriyle tutarlılığına bakarak dış kaynak "
  "kullanmadan halüsinasyon tespit eder [@manakul]; öz-tutarlılık (self-consistency) yaklaşımı da birden çok "
  "yanıt arasında oylamayla akıl yürütme başarısını artırır [@wang]. Şifre çözmede ise dış ve kesin bir doğrulayıcı "
  "vardır: şifreli metnin kendisi. Bir düzeltmenin tek bir anahtarla üretilip üretilemeyeceği hesaplanabilir. "
  "Bu çalışmadaki top-k istemi öz-tutarlılık fikrini kullanır, fakat adaylar arasında oylama yerine her aday "
  "anahtar tutarlılığıyla sınanır. Sınıflandırıcının emin olmadığı durumda karar vermekten kaçınması, Chow'un "
  "hata ile reddetme arasındaki denge olarak tanımladığı ilkeye dayanır [@chow]. İncelenen çalışmalar Tablo 1'de "
  "özetlenmiştir.")
TAB("İncelenen çalışmaların özeti",
    ["Çalışma", "Yıl", "Problem", "Yöntem"],
    [["Nuhn ve Knight [@nuhn]", "2014", "Şifre türü tanıma", "İstatistiksel özelliklerle sınıflandırma (50 ACA türü)"],
     ["Leierzopf ve ark. [@leierzopf]", "2021", "Şifre türü tanıma", "Özellik mühendisliği ve makine öğrenmesi (56 ACA türü)"],
     ["Sabonchi ve Akay [@sabonchi]", "2020", "Vigenère kırma", "Diferansiyel gelişim; İngilizce ve Türkçe metin"],
     ["Bastian ve ark. [@bastian]", "2025", "Şifre türü tanıma", "LLM istemleri ile özel modellerin karşılaştırılması"],
     ["Li ve ark. [@cipherbank]", "2025", "LLM ile şifre çözme", "9 algoritma, örnek çiftlerinden kural çıkarma"],
     ["Maskey ve ark. [@maskey]", "2025", "LLM ile şifre çözme", "Klasik ve modern şifrelerde sıfır/az örnekli çözme"],
     ["Kopal ve Megyesi [@descrypt]", "2026", "Tarihî şifre çözme", "LLM ajanının çözücüleri yönettiği çalışma ortamı"],
     ["Bu çalışma", "2026", "Türkçe klasik şifre çözme", "Güçlü çözücü, LLM düzeltmesi, anahtar tutarlılığıyla doğrulama"]],
    [2608, 680, 2041, 3402])
H2("2.5. Araştırma Soruları")
P("İncelenen çalışmalarda LLM ya tek başına bir çözücü olarak ölçülmüş ya da çözüm sürecini yöneten bir ajan "
  "olarak kullanılmıştır; LLM önerisini güçlü bir çözücünün çıktısı üzerinde, kesin bir doğrulayıcıyla sınayan ve "
  "bunu Türkçe metinlerde ölçen bir çalışmaya rastlanmamıştır. Bu çalışmada dört soru yanıtlanmıştır: "
  "(S1) Türkçe için güçlü bir istatistiksel çözücü, zayıf bir trigram bazına göre ne kazandırır? "
  "(S2) Anahtar tutarlılığı, LLM'in gerçek halüsinasyonlarını gerçek düzeltmelerden ayırabilir mi? "
  "(S3) Güçlü çözücünün zorlandığı durumlarda LLM, tek başına ya da düzeltici olarak başarıyı artırır mı? "
  "(S4) 26 ve 29 harfli alfabe, gürültü, alan dışı metin ve crib bu sonuçları nasıl etkiler?")

# ------------------------------------------------------------------ 3. Materyal ve yöntem
H1("3. Materyal ve Yöntem")
H2("3.1. Materyal")
H3("3.1.1. Derlem ve Sızıntısız Veri Bölmesi")
P("Derlem, Türkçe Vikipedi, Vikihaber ve Vikikaynak'tan MediaWiki arayüzüyle indirilen 384 belgeden "
  "oluşmaktadır (lisans CC BY-SA ya da kamu malı). Belgeler beş alana ayrılmıştır: ansiklopedi, edebiyat, haber, "
  "tarih ve teknik yazı. Viki biçimlendirmesi temizlenmiş, kısa ve liste niteliğindeki sayfalar elenmiş, harf "
  "8-gram'larının Jaccard benzerliğine göre birbirinin kopyası olan belgeler çıkarılmıştır. Bölme belge "
  "düzeyinde ve alan katmanlı olarak yapılmıştır (Tablo 2). Eğitimde hiç kullanılmayan alan dışı (OOD) küme, eski "
  "edebî Türkçe metinlerden ve teknik (programlama) yazılarından oluşur.")
TAB("Derlemin bölünmesi (TR26 alfabesinde harf sayısı)",
    ["Küme", "Belge", "Harf", "Kullanım"],
    [["Eğitim", "250", "515 bin", "Dil modeli, sözlük, sınıflandırıcı eğitimi"],
     ["Kalibrasyon", "36", "80 bin", "λ ve μ ağırlıkları, kabul kuralı seçimi"],
     ["Test", "71", "162 bin", "Bütün raporlanan sonuçlar"],
     ["Alan dışı", "27", "47 bin", "Genelleme denemesi (Bölüm 4.7)"],
     ["Toplam", "384", "804 bin", ""]],
    [1800, 1000, 1300, 4631])
P("Deney örnekleri test belgelerinden, belge içinde birbiriyle örtüşmeyen pencereler olarak ve yerine koymadan "
  "alınmıştır. Sızıntı denetiminde kümeler arasında ortak belge sayısı, 400 test penceresi arasındaki örtüşme ve "
  "300 test penceresinin eğitim metninde birebir geçme sayısı sıfır bulunmuştur. Sistemin ilk sürümünde 15 KB'lık "
  "tek bir dosyadan oluşan derlemde test pencereleri birbiriyle örtüşüyordu; bu sorun yeni düzenle "
  "giderilmiştir.")
H3("3.1.2. Alfabeler")
P("İki alfabe kullanılmıştır. TR26, Türkçe harflerin ASCII karşılıklarına katlandığı 26 harflik alfabedir "
  "(ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U). TR29 ise Ç, Ğ, I, İ, Ö, Ş ve Ü harflerini koruyan 29 harflik Türk alfabesidir. "
  "Bütün şifreler iki alfabe için de tanımlanmıştır; Playfair'in 5×5 karesi yalnızca TR26'da tanımlı olduğu için "
  "TR29 deneylerinde Playfair yer almaz. Aksi belirtilmedikçe sonuçlar TR26 içindir.")
H3("3.1.3. Yazılım ve Kullanılan Modeller")
P("Sistem Python 3.12 ile yazılmıştır. Sınıflandırıcılar için scikit-learn [@pedregosa], XGBoost [@xgboost] ve "
  "LightGBM [@lightgbm], açıklanabilirlik için SHAP [@shap] kullanılmıştır. LLM olarak Gemini ailesinden [@gemini] "
  "Gemini 3.8 Flash ve Gemini Flash-Lite (API üzerinden), yerel olarak da Ollama ile çalıştırılan Qwen2.5-3B "
  "[@qwen] ve Gemma2-2B [@gemma] modelleri kullanılmıştır. Bütün çağrılarda sıcaklık 0'dır ve görünür yanıt "
  "için en çok 4.096 token ayrılmıştır. Gemini 3.8 Flash'ın düşünme bütçesi ayarına uymadığı görüldüğünden bu "
  "modele ayrıca 8.192 tokenlik düşünme payı verilmiştir. Her çağrı; istem, ham yanıt, token sayısı, süre ve "
  "durum bilgisiyle kaydedilmiş, aynı ayarlarla yapılan tekrar koşular bu kayıttan okunmuştur. Kod, veri bölmesi "
  "ve bütün deney çıktıları tek komutla yeniden üretilebilecek biçimde düzenlenmiştir.")

H2("3.2. Yöntemler")
H3("3.2.1. Sistemin Genel Yapısı")
P("Sistemin akışı Şekil 1'de gösterilmiştir. Şifreli metin önce tür sınıflandırıcısına verilir. Sınıflandırıcının "
  "en olası üç türü (aralarında tek alfabeli bir şifre varsa bütün tek alfabeli şifrelerle birlikte) türe özel çözücülerle çözülür. Adaylar arasından, dil puanından "
  "anahtar karmaşıklığı cezası düşülerek en iyisi seçilir. Çözücünün çıktısı ve harf başına güven değerleri "
  "düzeltme döngüsüne girer; LLM'in önerisi ancak anahtar düzeyinde doğrulanırsa sonuç değişir.")
FIG("sekil1_akis.png", 15.5, "Önerilen sistemin akışı")
H3("3.2.2. Dil Modeli ve Puanlama")
P("Aday çözümler eğitim belgelerinden ayrı ayrı her alfabe ve 3, 4, 5 dereceleri için öğrenilen, enterpolasyonlu "
  "Kneser-Ney yumuşatmalı karakter n-gram modelleriyle puanlanır [@kneser; @chengoodman]. N. derece için koşullu "
  "olasılık şöyledir:")
EQ("kn", 3)
P("Burada c(hw) bağlamdan sonra w harfinin görülme sayısı, D~N~ = n~1~/(n~1~ + 2n~2~) indirim, N~1+~(h•) h "
  "bağlamından sonra görülen farklı harf sayısı, h′ ise bir harf kısaltılmış bağlamdır. Alt derecelerde ham sayılar "
  "yerine devam sayıları kullanılır. n-gram'lar belge sınırını aşmaz. Hesap hızı için koşullu olasılık tablosunun "
  "tamamı yoğun bir dizi olarak tutulur. Bir aday metnin tam puanı, dil modelinin ortalama log-olasılığına sözlük "
  "kapsaması ve biçimbilim puanının eklenmesiyle bulunur:")
EQ("score", 4)
P("Cov(x), metin sözlükle kelimelere ayrıldığında sözlükte bulunan kelimelerin harf payıdır. M(x) ise kelime içi "
  "ünlü uyumu ihlallerini, sık eklerin kelime sonunda görülme oranını ve Türkçede nadir olan üçlü ünsüz "
  "kümelerini birleştirir [@oflazer]. λ ve μ ağırlıkları kalibrasyon belgelerinde ızgara aramasıyla seçilmiştir "
  "(TR26 için λ = 1, μ = 0,15; TR29 için λ = 1, μ = 0,6). Yüksek dereceli modellerin arama yüzeyi engebeli "
  "olduğundan arama yumuşatılmış bir trigram üzerinde yapılmış, adayların son sıralaması ve seçimi tam puanla "
  "yapılmıştır.")
H3("3.2.3. Şifre Türü Tanıma")
P("Sınıflandırıcı dokuz sınıfı 17 özellikle ayırır (Tablo 3). Özelliklerin sekizi sistemin ilk sürümünden "
  "gelir; Beaufort, autokey ve Playfair ayırıcıları ile Türkçe biçimbilim özellikleri bu çalışmada eklenmiştir. "
  "Rastgele orman [@breiman], XGBoost [@xgboost], LightGBM [@lightgbm] ve karakter dizisi üzerinde çalışan bir "
  "1D evrişimli ağ [@zhang] karşılaştırılmıştır. Eğitim için her türden, eğitim belgelerinden alınmış 40–500 harf "
  "uzunluğunda 600 pencere kullanılmıştır. Çapraz doğrulama, aynı belgeden gelen pencerelerin hem eğitimde hem "
  "doğrulamada yer almaması için belge kimliğine göre gruplanmış beş katlı GroupKFold ile yapılmıştır. Nihai test, "
  "dört uzunluk aralığında (40–80, 80–150, 150–300, 300–500) her türden 50 olmak üzere 1.800 test örneğinde "
  "yapılmıştır.")
TAB("Şifre türü tanımada kullanılan özellik grupları",
    ["Grup", "Özellikler", "Ayırt ettiği yapı"],
    [["IoC", "IoC [@friedman], periyodik IoC artışı, autokey zincir IoC'si", "Tek/çok alfabeli, periyodiklik, autokey"],
     ["Ki-kare", "Ham, sıralı, en iyi Sezar ki-karesi, Beaufort−Vigenère farkı", "Harf dağılımının Türkçeye benzerliği"],
     ["Dil modeli", "5-gram puanı, harf entropisi, ünlü oranı", "Düz metin ve yer değiştirme"],
     ["Playfair", "Çift uzunluk, aynı harfli digraf oranı, hiç geçmeyen harf oranı", "Digraf şifreleme"],
     ["Biçimbilim", "Ünlü uyumu ve küçük ünlü uyumu ihlali, ek sıklığı, üçlü ünsüz kümesi", "Türkçe kelime yapısı"]],
    [1300, 4500, 2931])
H3("3.2.4. Çözücüler ve Aday Seçimi")
P("Sezar ve afin şifrelerinde bütün anahtarlar denenir. Vigenère, Beaufort ve autokey şifrelerinde 20'ye kadar "
  "her anahtar uzunluğu için sütun başına en iyi kaydırma bulunur, ardından sütun çiftleri üzerinde yerel "
  "iyileştirme yapılır. Yerine koyma çözücüsü benzetilmiş tavlamadır [@kirkpatrick]: sekiz yeniden başlatma, "
  "her birinde 4.000 adım ve sonunda tam puanla açgözlü harf takası. Sütunlu yer değiştirmede dokuz sütuna kadar "
  "sütun sıraları tepe tırmanmayla aranır. Playfair çözücüsü, Cowan'ın yaklaşımına benzer biçimde 5×5 kare "
  "üzerinde çoğunlukla harf takası, seyrek olarak satır/sütun takası ve kare yansıtma hamleleriyle çalışan bir tavlamadır [@cowan]; "
  "altı yeniden başlatma ve her birinde 30.000 adım kullanılır, başlangıç sıcaklığı 0,012·n'dir. Türü bilinmeyen "
  "bir metinde aday türler arasında seçim için dil puanından anahtar uzayının tanım uzunluğuna dayalı bir ceza "
  "düşülür:")
EQ("select", 5)
P("Burada b~t~, t türünün anahtarını tanımlamak için gereken bit sayısıdır (örneğin Vigenère için L·log~2~|A|). "
  "Bu ceza, büyük anahtar uzaylı bir türün kısa metinde her metne uyabilmesinin getirdiği avantajı dengeler. "
  "Bilinen bir düz metin parçası (crib) verildiğinde periyodik şifrelerde crib'in olası her konumu ilgili anahtar "
  "sütunlarını sabitler, yerine koymada ise ilgili harf eşleşmeleri kilitlenir.")
H3("3.2.5. Anahtar Tutarlılığıyla Doğrulanan Düzeltme Döngüsü")
P("Düzeltme döngüsü çözücünün çıktısı p~0~ ile başlar. Her turda LLM'den metni düzeltmesi istenir. Düz istemde "
  "yalnızca metin verilir. İşaretli istemde, çözücünün harf başına güveni düşük olan konumlar küçük harfle "
  "yazılır ve bu konumlar için olası alternatif harfler listelenir. Top-k isteminde modelden k farklı aday "
  "istenir. Her aday r için şifreli metin c ile en uyumlu anahtar türetilir ve tutarlılık hesaplanır:")
EQ("consistency", 6)
P("Burada D(c, K), c'nin K anahtarıyla çözülmesi, 1[·] gösterge fonksiyonudur. Gerçek bir düzeltme gerçek "
  "anahtarla açıklanır ve T 1'e yakın çıkar; anahtarın yapısına uymayan uydurma bir metin ise anahtar uzayı keyfî "
  "harfleri üretemediği için düşük T alır. En iyi anahtar türe göre tam olarak ya da aramayla bulunur: Sezar ve "
  "afin için bütün anahtarlar denenir; Vigenère, Beaufort ve autokey için her konum bir anahtar değeri ima eder "
  "ve her sütunda çoğunluk alınır; yerine koymada bire bir çoğunluk eşlemesi kurulur ve güçlü desteklenen "
  "eşlemeler kilitlenerek tavlama kalan harfler için yeniden çalıştırılır; sütunlu yer değiştirmede yedi sütuna "
  "kadar bütün sıralar denenir; Playfair'de desteklenen digraf eşlemeleri kısıt olarak kilitlenir ve kare "
  "tavlamayla aranır. Bir aday şu kuralla kabul edilir:")
EQ("accept", 7)
P("Kabul edilen adayda son metin D(c, K̂)'dir, yani metni LLM değil anahtar yazar. Birden çok aday kuralı "
  "sağlıyorsa T ile dil güveninin çarpımı en yüksek olan seçilir. Döngü bir aday reddedildiğinde, LLM bir değişiklik "
  "önermediğinde ya da anahtar değişmediğinde durur; en çok iki ya da üç tur çalışır. Her ret, gerekçesiyle "
  "birlikte kaydedilir.")
H3("3.2.6. Kabul Kuralının Gerçek Halüsinasyonlarla Kalibrasyonu")
P("İlk sürümde tutarlılık eşiği 0,60 olarak belirlenmiş, ancak gerçek LLM çıktılarında hiç tetiklenmemişti; "
  "gözlenen en düşük T 0,83'tü. Bu nedenle kalibrasyon, LLM'leri bilerek halüsinasyona zorlayan bir düzenle "
  "yeniden yapılmıştır. Kalibrasyon belgelerinden alınan 80–150 harflik metinler altı şifre türüyle (yerine "
  "koyma, Vigenère, Beaufort, autokey, afin, sütunlu yer değiştirme) şifrelenmiş, doğru anahtarın q ∈ {0; 0,1; "
  "0,3; 0,5; 0,7; 0,9} oranı bozularak kısmen doğru başlangıç çözümleri üretilmiştir. Her model bu çözümler için "
  "üç düzeltme adayı önermiştir (her tür ve q düzeyi için altı metin, model başına 216 istem). Her adayın "
  "anahtarı uydurulmuş ve aday, anahtarla yeniden çözülen metnin doğruluğu başlangıca göre arttıysa yardım "
  "eden, azaldıysa zarar veren, değişmediyse etkisiz olarak etiketlenmiştir. Uydurma (halüsinasyon), metnin en "
  "az %30'unu yeniden yazan ve büyük ölçüde yanlış (%50'den az doğru) olan aday olarak tanımlanmıştır.")
P("Eşik τ ∈ [0,30; 0,95] ve dil kazancı sınırı δ ∈ {yok; 0; 0,002; 0,005; 0,01; 0,02; 0,04} için bütün "
  "kombinasyonlar taranmıştır. Seçim ölçütü önce kesinliği en az 0,95 olan kurallar arasında en yüksek duyarlılık "
  "olarak belirlenmiş; hiçbir kural bu kesinliğe ulaşamadığından net kazanılan harf sayısını en çoklayan kural "
  "seçilmiştir. Seçilen kural kalibrasyon belgelerinde belirlenmiş ve ayrı test belgelerinde (model başına 108 "
  "istem) doğrulanmıştır.")
H3("3.2.7. Deney Düzeni ve Ölçütler")
P("Bir çözüm, düz metnin en az %90'ı doğru bulunduğunda başarılı sayılmıştır. Başarı oranları için %95 Wilson "
  "güven aralıkları [@wilson], aynı örnekler üzerinde koşulların karşılaştırılması için eşleştirilmiş McNemar "
  "testi [@mcnemar] kullanılmıştır. Çözücü ablasyonunda (Bölüm 4.3) her hücrede 50 test penceresi ve verili şifre "
  "türü kullanılmıştır. Güçlü çözücünün %20–80 başarı gösterdiği hücreler zor sınır olarak belirlenmiş ve LLM "
  "deneyi bu hücrelerde yapılmıştır. LLM deneyinde tür bilinmez; sınıflandırıcı ve çözücü uçtan uca çalışır. "
  "Koşullar şunlardır: LLM tek başına (şifreli metin, olası türlerin listesiyle verilir; 120 s sınır), yalnızca "
  "çözücü, çözücü + düz istem (k = 1), çözücü + işaretli istem (k = 1) ve çözücü + işaretli istem (top-3); "
  "düzeltme çağrılarında süre sınırı 90 s'dir. Süre dolması, biçim hatası, güvenlik reddi ve yanlış çözüm ayrı "
  "sayılmıştır. Zaman ve bütçe nedeniyle LLM deneyinde hücre başına 20 örnek kullanılmıştır. Gemini Flash-Lite "
  "bütün koşullarda; düşünme süresi uzun ve maliyeti yüksek olan Gemini 3.8 Flash ise yalnızca iki ana koşulda "
  "ve her hücrenin aynı ilk 10 örneğinde çalıştırılmıştır. Alfabe karşılaştırması ve dayanıklılık deneylerinde "
  "de hücre başına 20 örnek kullanılmıştır.")

# ------------------------------------------------------------------ 4. Bulgular
H1("4. Bulgular")
H2("4.1. Dil Modeli")
P("Tablo 4'te dil modellerinin test ve alan dışı belgelerdeki çapraz entropisi verilmiştir. Kneser-Ney 5-gram "
  "modeli, ilk sürümün 15 KB'lık derlemle eğitilmiş trigram modeline göre harf başına 0,72 bit daha az belirsizlik "
  "bırakmaktadır. Alan dışı metinlerde fark 0,32 bite inmektedir; model eski edebî dile ve teknik yazıya daha az "
  "uymaktadır.")
TAB("Dil modellerinin çapraz entropisi (bit/harf, TR26)",
    ["Model", "Eğitim verisi", "Test", "Alan dışı"],
    [["Trigram (ilk sürüm)", "15 KB, tek dosya", "3,50", "3,58"],
     ["KN 3-gram", "515 bin harf", "3,24", "3,39"],
     ["KN 4-gram", "515 bin harf", "2,99", "3,29"],
     ["KN 5-gram", "515 bin harf", "2,79", "3,26"]],
    [2600, 2300, 1900, 1931])
H2("4.2. Şifre Türü Tanıma")
P("Sınıflandırıcıların sonuçları Tablo 5'te verilmiştir. Üç ağaç tabanlı modelin güven aralıkları üst üste "
  "bindiğinden aralarındaki fark istatistiksel olarak ayırt edilemez; XGBoost sistemde kullanılan model olarak "
  "seçilmiştir. 1D evrişimli ağ bu veri büyüklüğünde elle tasarlanmış 17 özelliğin gerisinde kalmıştır. "
  "Doğruluk metin uzunluğuyla artmaktadır: XGBoost 40–80 harfte %56,4, 300–500 harfte %74,9 doğruluğa "
  "ulaşmıştır.")
TAB("Dokuz sınıflı şifre türü tanıma sonuçları (%)",
    ["Model", "GroupKFold doğruluğu", "Test doğruluğu [%95 GA]", "40–80 harf", "300–500 harf"],
    [["Rastgele orman", "71,2 ± 0,6", "66,6 [64,3–68,7]", "53,3", "73,3"],
     ["XGBoost", "72,2 ± 1,1", "68,1 [66,1–70,1]", "56,4", "74,9"],
     ["LightGBM", "72,2 ± 1,5", "67,9 [65,7–69,9]", "54,2", "75,1"],
     ["1D-CNN", "55,3 ± 1,4", "58,9 [56,7–61,1]", "47,8", "65,1"]],
    [1900, 1700, 2100, 1500, 1531])
P("Düz metin, sütunlu yer değiştirme ve Playfair neredeyse hatasız ayrılmaktadır (F1 0,92–1,00); autokey de iyi "
  "ayrılmaktadır (0,86). Karışan sınıflar, harf sıklığını aynı biçimde koruyan tek alfabeli şifreler (Sezar 0,53, "
  "afin 0,44, yerine koyma 0,39) ve aynı periyodik yapıyı paylaşan Vigenère ile Beaufort'tur (0,49 ve 0,52). Bu "
  "nedenle çözücü sınıflandırıcının ilk üç türünü, aralarında tek alfabeli bir şifre varsa bütün tek alfabelilerle birlikte dener; kararı Eşitlik 5 verir. "
  "Özellik grubu ablasyonunda IoC grubunun çıkarılması rastgele orman doğruluğunu 5,1 puan, ki-kare grubunun "
  "çıkarılması 2,4 puan düşürmüştür. Biçimbilim (+0,7) ve dil modeli (+0,6) grupları ise tür tanımaya ölçülebilir "
  "bir katkı yapmamıştır; bu sinyaller şifreli metinde zaten bozulmuş durumdadır.")
H2("4.3. Güçlü Çözücünün Katkısı ve Zor Sınır")
P("Tablo 6'da çözücü bileşenlerinin ablasyonu, Şekil 2'de yerine koyma ve Playfair için başarı eğrileri "
  "verilmiştir. Kazancın büyük kısmı trigramdan 5-gram'a geçişten gelmektedir: 150 harflik yerine koyma "
  "metinlerinde başarı ilk sürümün trigram modeliyle %8 iken KN 5-gram ile %84'e çıkmıştır. Sözlük ve biçimbilim "
  "yerine koymada küçük ama tutarlı bir katkı yapmaktadır (+2 ile +6 puan); bu fark güven aralıkları içindedir. "
  "Diğer türlerde ek bir katkıları görülmemiştir.")
TAB("Çözücü ablasyonu: başarı oranı (%) ve %95 Wilson güven aralığı, hücre başına n = 50, tür verili",
    ["Şifre ve uzunluk", "İlk sürüm trigramı", "KN 5-gram", "KN 5-gram + sözlük + biçimbilim"],
    [["Yerine koyma, 60", "4 [1–13]", "28 [17–42]", "30 [19–44]"],
     ["Yerine koyma, 80", "2 [0–10]", "42 [29–56]", "44 [31–58]"],
     ["Yerine koyma, 100", "4 [1–13]", "52 [39–65]", "58 [44–71]"],
     ["Yerine koyma, 150", "8 [3–19]", "84 [71–92]", "86 [74–93]"],
     ["Yerine koyma, 200", "28 [17–42]", "92 [81–97]", "94 [84–98]"],
     ["Vigenère, 30", "50 [37–63]", "58 [44–71]", "58 [44–71]"],
     ["Vigenère, 50", "90 [79–96]", "100 [93–100]", "98 [90–100]"],
     ["Vigenère (10–14 harflik anahtar), 80", "78 [65–87]", "98 [90–100]", "98 [90–100]"],
     ["Beaufort, 30", "56 [42–69]", "62 [48–74]", "62 [48–74]"],
     ["Autokey, 30", "58 [44–71]", "70 [56–81]", "70 [56–81]"],
     ["Sütunlu yer değiştirme, 30", "76 [63–86]", "96 [87–99]", "96 [87–99]"],
     ["Afin, 15", "84 [71–92]", "100 [93–100]", "100 [93–100]"],
     ["Playfair, 300", "8 [3–19]", "46 [33–60]", "46 [33–60]"],
     ["Playfair, 400", "44 [31–58]", "70 [56–81]", "70 [56–81]"]],
    [3000, 1800, 1700, 2231])
FIG("sekil2_kirici.png", 15.5, "Metin uzunluğuna göre çözücü başarısı: (a) yerine koyma, (b) Playfair (gölgeler "
    "%95 Wilson güven aralığıdır; Playfair'de üç KN kolu aynı aramayı kullandığından eğrileri çakışmaktadır)")
P("Ablasyon sırasında iki arama hatası bulunmuş ve düzeltilmiştir. İlk koşuda yüksek dereceli KN modelleri "
  "trigramdan kötü sonuç vermiş, ancak doğru metnin daha yüksek puan aldığı görülmüştür; hata modelde değil "
  "aramadaydı ve kaba-ince arama ile giderilmiştir. Ayrıca uzun anahtarlı Vigenère'de anahtar uzunluğu üst sınırı "
  "(12) 13–14 harflik anahtarları dışarıda bırakıyordu; sınır 20'ye çıkarılınca 80 harfte başarı %64'ten %98'e "
  "yükselmiştir. Tablo 6'daki değerler düzeltilmiş çözücüye aittir. Güçlü çözücünün %20–80 başardığı zor sınır "
  "hücreleri Playfair 300 (%46), yerine koyma 80 (%44) ve 100 (%58), Vigenère 30 (%58), Beaufort 30 (%62) ve "
  "autokey 30 (%70) olarak belirlenmiştir.")
H2("4.4. Kabul Kuralının Kalibrasyonu")
P("Tablo 7'de kalibrasyon belgelerinde modellerin davranışı özetlenmiştir. Küçük yerel modeller metni çoğunlukla "
  "olduğu gibi geri vermiş ya da istenen uzunluğa uymayan metin yazmıştır. Bu nedenle değerlendirmeye giren "
  "adayların büyük kısmı Gemini 3.8 Flash'tan gelmektedir.")
TAB("Kalibrasyon belgelerinde LLM davranışı (model başına 216 istem, top-3)",
    ["Model", "Kullanılabilir aday", "Değişiklik yok", "Biçim hatası", "Kesilme", "Güvenlik reddi"],
    [["Gemini 3.8 Flash", "347", "23", "0", "19", "15"],
     ["Qwen2.5-3B (yerel)", "44", "143", "29", "6", "0"],
     ["Gemma2-2B (yerel)", "5", "211", "0", "0", "0"]],
    [2300, 1500, 1400, 1200, 1100, 1231])
P("Şekil 3'te adayların tutarlılık değerleri gösterilmiştir. Uydurmaların hiçbiri 0,61'in üstüne çıkmazken "
  "yardım eden düzeltmelerin tamamı 0,70 ve üstündedir; kalibrasyon belgelerinde uydurmaların %95'i "
  "T ≤ 0,44, gerçek düzeltmelerin %95'i T ≥ 0,90 aralığındadır. Bir metni baştan yazan LLM'in metnini tek bir "
  "anahtar açıklayamamaktadır. Buna karşın zarar veren düzeltmelerin T değeri de yüksektir (çoğu 0,95'in "
  "üstünde). Bunlar, yerine koymada doğruya yakın bir metinde LLM'in bir iki harfi yanlış değiştirdiği "
  "durumlardır; yanlış değişiklik de bir anahtarla tutarlıdır. Bu tür küçük bozulmalar hiçbir T eşiğiyle "
  "ayıklanamaz ve hiçbir kural 0,95 kesinliğe ulaşamamıştır. Dil puanı kazancı koşulu bu boşluğu doldurmak için "
  "eklenmiştir.")
FIG("sekil3_tutarlilik.png", 12.5, "Kalibrasyon ve test belgelerinde LLM düzeltme adaylarının anahtar "
    "tutarlılığı (kesikli çizgi seçilen eşik τ = 0,70)")
P("Test belgelerindeki sonuçlar Tablo 8'de verilmiştir. Seçilen ortak kural (τ = 0,70, δ = 0,04) hiçbir uydurmayı "
  "kabul etmemiş, hiçbir doğru metni bozmamış ve kısmen doğru 13 çözümü %90 doğruluğun üstüne taşımıştır. Kalan "
  "zararlar, yerine koymada en çok 5 harf-puanlık küçük bozulmalardır. Daha düşük bir eşik (0,30) üç metni daha "
  "kurtarmakta, fakat üç uydurmayı kabul etmekte ve üç doğru metni bozmaktadır.")
TAB("Kabul kurallarının test belgelerindeki sonuçları",
    ["Kural", "Kabul", "Kesinlik", "Duyarlılık", "Kabul edilen uydurma", "Bozulan doğru metin", "Kurtarılan metin", "Kazanılan / kaybedilen harf-puanı"],
    [["T ≥ 0,30", "37", "0,65", "0,96", "3", "3", "16", "367 / 22,8"],
     ["T ≥ 0,70", "34", "0,62", "0,84", "0", "3", "13", "235 / 22,8"],
     ["T ≥ 0,70 ve ΔS > 0,04", "30", "0,70", "0,84", "0", "0", "13", "235 / 18,8"]],
    [1900, 750, 950, 1050, 1150, 1100, 1050, 1281])
H2("4.5. Zor Sınırda LLM'in Katkısı")
P("Ana deneyin sonuçları Tablo 9'da ve Şekil 4'te verilmiştir. Her iki model de şifreleri tek başına "
  "çözememiştir. Gemini Flash-Lite neredeyse her örnekte akıcı fakat uydurma bir Türkçe metin döndürmüş, ortalama doğru harf "
  "oranı %0,3–0,6'da kalmıştır. Gemini 3.8 Flash 40 örneğin 15'inde 120 saniyelik sınırı doldurmuş, 12'sinde token "
  "sınırında kesilmiş, birinde güvenlik reddi vermiş, kalanlarında da yanlış çözüm üretmiştir.")
TAB("Zor sınır hücrelerinde başarı oranı (%); tür bilinmiyor",
    ["Hücre", "Çözücü (n = 20)", "Flash-Lite tek başına", "Çözücü + Flash-Lite (düz k1 / işaretli k1 / işaretli k3)",
     "Çözücü, ilk 10 örnek", "3.8 Flash tek başına (n = 10)", "Çözücü + 3.8 Flash, işaretli k3 (n = 10)"],
    [["Yerine koyma, 80", "50", "0", "50 / 50 / 50", "70", "0", "70"],
     ["Yerine koyma, 100", "60", "0", "60 / 60 / 60", "50", "0", "50"],
     ["Vigenère, 30", "25", "0", "25 / 25 / 25", "30", "0", "30"],
     ["Playfair, 300", "30", "0", "30 / 30 / 30", "40", "0", "40"],
     ["Toplam", "41,3 (33/80)", "0 (0/80)", "41,3 / 41,3 / 41,3", "47,5 (19/40)", "0 (0/40)", "47,5 (19/40)"]],
    [1500, 1100, 1100, 1700, 1100, 1100, 1131])
FIG("sekil4_llm.png", 15.0, "Zor sınır hücrelerinde çözücü, Gemini Flash-Lite tek başına ve çözücü + Flash-Lite "
    "düzeltmesi (hata çubukları %95 Wilson güven aralığıdır)")
P("Hiçbir düzeltme koşulu çözücünün çözemediği bir örneği çözmemiş, çözdüğü bir örneği de kaybetmemiştir "
  "(eşleştirilmiş McNemar testinde b~01~ = b~10~ = 0). LLM-tek-başına koşulu ise çözücüye göre anlamlı biçimde "
  "kötüdür (Flash-Lite için 33, 3.8 Flash için 19 kayıp; p < 0,001). Kabul edilen düzeltmeler beş örnek-koşul çiftinde doğruluğu "
  "artırmıştır (yerine koymada 0,49 → 0,56, 0,96 → 1,00, 0,93 → 0,98, 0,15 → 0,47 ve 0,96 → 1,00), ancak hiçbiri "
  "başarısız bir örneği %90 eşiğinin üstüne taşımamış ve hiçbir örnekte doğruluk düşmemiştir.")
P("Başarısızlıklar iki türlüdür. Birincisinde çözücü tamamen yanlış bir anahtarda takılmıştır: başarısız "
  "örneklerde ortalama doğru harf oranı yerine koymada %15–50, Vigenère 30'da %30 civarındadır. Bu metinlerde "
  "LLM'in tanıyabileceği Türkçe kelimeler oluşmamakta, önerilen metin ya anahtarla açıklanamamakta ya da dil "
  "puanını artırmamaktadır. İkincisinde sınıflandırıcı türü yanlış seçmiştir: 30 harflik Vigenère örneklerinin "
  "yalnızca 8/20'si Vigenère olarak tanınmış, 8'i Beaufort, 4'ü tek alfabeli bir şifre sanılmıştır; Playfair "
  "300'de bu oran 15/20'dir. Bu durumu harf düzeltmesi onaramaz. İşaretli istem ve top-k başarıyı değiştirmemiş, "
  "örnek başına ortalama süreyi ise düz istemdeki 16 saniyeden işaretli k1'de 41, işaretli k3'te 75 saniyeye "
  "çıkarmıştır. Gemini 3.8 Flash düzeltme çağrılarının 11/43'ünde süre sınırını doldurmuş, 9/43'ünde güvenlik "
  "reddi vermiştir; Flash-Lite'ın 324 çağrısında ret görülmemiştir. Bu deneyin API maliyeti 3.8 Flash için "
  "1,06 ABD doları (83 çağrı), Flash-Lite için 0,10 ABD dolarıdır (324 çağrı).")
H2("4.6. 26 ve 29 Harfli Alfabeler")
P("Tablo 10'da iki alfabenin bilgi kuramsal değerleri ve çözücü başarısı karşılaştırılmıştır. Katlama bilgiyi yok "
  "etmemekte, yeniden dağıtmaktadır: entropi hızı iki alfabede neredeyse aynıdır (2,785 ve 2,787 bit). TR29'daki "
  "ek fazlalık tamamen alfabenin büyümesinden gelir. Yerine koymada anahtar uzayı da büyüdüğü için (29! > 26!) "
  "TR29 kuramsal olarak daha fazla metin ister; deneyde de 200 harflik yerine koymada TR29 başarısı %75'te "
  "kalmıştır. 29 harflik n-gram tablolarının aynı eğitim metninden daha seyrek tahmin edilmesi de bu farka katkı "
  "yapmaktadır. Biçimbilim puanı iki alfabede de başarıyı değiştirmemiştir. Flash-Lite ve 3.8 Flash ile yapılan "
  "düzeltme denemesinde (yerine koyma 150 ve autokey 50) her iki alfabede de sonuç çözücüyle aynı kalmıştır.")
TAB("TR26 ve TR29 alfabelerinin karşılaştırılması (çözücü başarısı %, n = 20, tür verili)",
    ["Ölçüt", "TR26", "TR29"],
    [["log~2~|A| (bit)", "4,70", "4,86"],
     ["Harf entropisi H~1~ (bit)", "4,09", "4,36"],
     ["Doğal metin IoC", "0,0717", "0,0604"],
     ["Entropi hızı H~L~ (KN 5-gram, bit/harf)", "2,785", "2,787"],
     ["Fazlalık D (bit/harf)", "1,92 (%40,8)", "2,07 (%42,6)"],
     ["Teklik uzaklığı U: yerine koyma / Vigenère (L = 6)", "46,1 / 14,7", "49,6 / 14,1"],
     ["Kelime içi ünlü uyumu ihlali (doğal metin)", "%20,7", "%23,5"],
     ["Yerine koyma 100 / 150 / 200", "40 / 70 / 100", "20 / 65 / 75"],
     ["Vigenère 30 / 50", "80 / 100", "50 / 95"],
     ["Autokey 50 / Beaufort 50", "100 / 95", "90 / 100"],
     ["Sütunlu yer değiştirme 30 / Afin 15", "85 / 100", "95 / 100"]],
    [4700, 2000, 2031])
H2("4.7. Gürültü, Alan Dışı Metin ve Crib")
P("Dayanıklılık deneylerinin sonuçları Tablo 11'de verilmiştir. Şifreli metne eklenen gürültüde her bozuk konum "
  "ya rastgele bir harfle değiştirilmiş ya da silinmiştir; doğruluk hizalama ile ölçülmüştür. Yerine koyma "
  "gürültüye dayanıklıdır, çünkü bozuk bir harf yalnızca kendisini etkiler. Vigenère ise silmeye karşı çok "
  "kırılgandır: tek bir silme sonraki bütün harflerin anahtar sütununu kaydırmaktadır. LLM düzeltmesi gürültülü "
  "metinlerde de sonucu değiştirmemiştir; anahtar doğrulaması şifreli metnin hatasız olduğunu varsaydığından, "
  "sütun kayması sonrası metne uyan tek bir anahtar bulunamamaktadır.")
TAB("Dayanıklılık deneyleri: başarı oranı (%), n = 20",
    ["Senaryo", "Koşul", "Sonuç"],
    [["Gürültü %0 / %1 / %3 / %5", "Yerine koyma 200", "85 / 95 / 95 / 70"],
     ["", "Vigenère 80", "95 / 75 / 50 / 5"],
     ["Alan dışı metin (tür verili kırma)", "Yerine koyma: test / alan dışı", "90 / 48"],
     ["", "Sütunlu yer değiştirme: test / alan dışı", "95 / 88"],
     ["", "Sezar, afin, Vigenère, autokey", "100 / 100"],
     ["7 harflik crib (konumu bilinmiyor)", "Vigenère 30: crib yok / var", "65 / 95"],
     ["", "Yerine koyma 80: crib yok / var", "45 / 60"],
     ["", "Yerine koyma 100: crib yok / var", "45 / 60"]],
    [3200, 3500, 2031])
P("Alan dışı metinde en büyük düşüş yerine koymadadır (%90'dan %48'e). Bu şifre, anahtar uzayı en büyük olduğu "
  "için dil modeline en çok dayanan türdür ve alan dışı metnin çapraz entropisi daha yüksektir (3,26'ya karşı "
  "2,79 bit/harf). Kısa anahtarlı şifreler alan değişikliğinden etkilenmemiştir. Tür tanıma doğruluğu alan dışı "
  "metinlerde birkaç puan düşmüştür. Konumu bilinmeyen 7 harflik bir crib, periyodik şifrelerde crib'in olası her "
  "konumu ilgili anahtar sütunlarını kesin olarak belirlediği için 30 harflik Vigenère'de başarıyı %65'ten %95'e "
  "çıkarmıştır. Yerine koymada kazanç daha küçüktür (+15 puan, güven aralığı içinde), çünkü 7 harf 26 eşlemenin "
  "yalnızca 5–7'sini sabitler.")

# ------------------------------------------------------------------ 5. Tartışma
H1("5. Tartışma")
P("Bulgular LLM'in şifre çözmedeki katkısının çözücünün gücüne ve çıktısının niteliğine bağlı olduğunu "
  "göstermektedir. Kısmen doğru başlangıç çözümleri verildiğinde (Bölüm 4.4) LLM düzeltmesi, anahtar "
  "doğrulamasıyla birlikte test belgelerinde 13 metni kurtarmış ve 235 harf-puanı kazandırmıştır. Güçlü çözücünün "
  "zorlandığı hücrelerde ise (Bölüm 4.5) aynı döngü başarı oranını değiştirmemiştir. İki sonuç birbiriyle "
  "çelişmemektedir: güçlü çözücü bu hücrelerde çoğunlukla ya doğru anahtarı bulmakta ya da tamamen yanlış bir "
  "anahtarda takılmaktadır. LLM'in işe yarayacağı \"metnin büyük kısmı doğru, birkaç harf yanlış\" durumu "
  "seyrek oluşmaktadır.")
P("Sistemin ön sürümünde, 15 KB'lık derlemle eğitilmiş trigram çözücü ve Claude Opus 5.5 ile yapılan 50 metinlik "
  "bir denemede düzeltme döngüsü çözülen metin sayısını 26'dan 35'e çıkarmıştı. Bu denemede derlem küçüktü ve test "
  "pencereleri birbiriyle örtüşüyordu; dolayısıyla o sonuç doğrudan karşılaştırılamaz. Bununla birlikte, zayıf "
  "çözücünün çok sayıda kısmen doğru çıktı ürettiği ve bu çıktıların LLM düzeltmesine en uygun girdiler olduğu "
  "göz önüne alındığında, ön sürümdeki kazancın önemli bir kısmının çözücünün zayıflığından kaynaklandığı "
  "düşünülmektedir. Bu gözlem, LLM destekli şifre çözme çalışmalarında karşılaştırmanın güçlü bir çözücüye göre "
  "yapılmasının gerekliliğini göstermektedir.")
P("Çalışmanın en sağlam bulgusu doğrulayıcıya ilişkindir. Anahtar tutarlılığı uydurmaları gerçek düzeltmelerden "
  "açık bir boşlukla ayırmaktadır. Dil puanı kazancı koşulu ise tutarlılığın yakalayamadığı küçük, anahtarla "
  "tutarlı bozulmaları engellemektedir. Bu iki koşul birlikte, bütün deneylerde LLM'in hiçbir doğru metni "
  "bozmamasını sağlamıştır. Genel halüsinasyon tespiti yöntemleri dış kaynağın bulunmadığı durumlar için "
  "geliştirilmiştir [@manakul]. Şifre çözmede ise şifreli metin, kesin ve ucuz bir dış doğrulayıcı olarak "
  "kullanılabilmektedir. Bu yaklaşım, doğrulanabilir bir çıktı yapısının bulunduğu başka problemlere (örneğin "
  "kod üretiminde test, çeviride hizalama) de uyarlanabilir.")
P("Diğer bulgular şöyle özetlenebilir. Türkçe biçimbilim sinyalleri ne tür tanımaya ne de çözücü kararına "
  "ölçülebilir bir katkı yapmıştır; Kneser-Ney 5-gram modeli bu bilginin büyük kısmını zaten içermektedir. "
  "29 harfli alfabe bilgi bakımından daha zengin olsa da büyük anahtar uzaylı şifrelerde kırmayı zorlaştırmaktadır. "
  "Crib, kısa periyodik şifrelerde LLM düzeltmesinden çok daha etkili bir yardımcı bilgi kaynağıdır. Bu da LLM'in "
  "bir sonraki rolünün düzeltme yerine olası kelimeleri (crib adaylarını) önermek olabileceğini "
  "düşündürmektedir; yanlış bir crib önerisi anahtar doğrulamasından geçemeyeceği için bu rol de güvenli biçimde "
  "sınanabilir.")
P("Çalışmanın sınırlılıkları şunlardır. Zaman ve bütçe nedeniyle LLM, alfabe ve dayanıklılık deneylerinde hücre "
  "başına 20 örnek kullanılmıştır; güven aralıkları ±15–20 puana kadar genişlemektedir ve 10 puandan küçük farklar "
  "anlamlı sayılmamalıdır. Ana deneyde yalnızca Gemini Flash ailesi kullanılmış, Gemini 3.8 Flash yalnızca 10 "
  "örneklik eşleştirilmiş alt kümede çalıştırılmıştır; daha güçlü modellerin (örneğin Gemini Pro ya da Claude) "
  "sonucu değiştirip değiştirmediği açık bir sorudur. Gemini 3.8 Flash düşünme bütçesi ayarına uymamış, bazı "
  "Vikipedi metinlerinde bile rastgele güvenlik reddi vermiştir; kalibrasyondaki Flash çağrılarının bir kısmı ayrı düşünme payı eklenmeden önce yapıldığı için token sınırında kesilmiştir. Küçük yerel modeller istenen biçimde düzeltme "
  "yazmakta zorlanmış, bu nedenle kalibrasyondaki uydurma örneklerinin sayısı küçük kalmıştır. Sınıflandırıcının "
  "eğitim kümesi planlanandan küçük tutulmuştur (tür başına 600 pencere). Son olarak anahtar doğrulaması "
  "şifreli metnin hatasız olduğunu varsaymaktadır; silme içeren gürültüye dayanıklı bir sürüm, hizalamaya dayalı "
  "bir tutarlılık ölçüsü gerektirir.")

# ------------------------------------------------------------------ 6. Sonuç
H1("6. Sonuç")
P("Bu çalışmada Türkçe klasik şifrelerde LLM önerilerini anahtar tutarlılığıyla doğrulayan bir düzeltme döngüsü, "
  "belge düzeyinde ayrılmış bir derlem ve güçlü bir istatistiksel çözücü üzerinde değerlendirilmiştir. Kneser-Ney "
  "5-gram dil modeli, sözlük ve biçimbilim puanıyla çalışan çözücü, ilk sürümün trigram çözücüsüne göre "
  "150 harflik yerine koyma metinlerinde başarıyı %8'den %86'ya, 400 harflik Playfair metinlerinde %44'ten %70'e "
  "çıkarmıştır. Gerçek halüsinasyonlarla kalibre edilen kabul kuralı (T ≥ 0,70 ve dil puanı kazancı > 0,04), "
  "test belgelerinde hiçbir uydurmayı kabul etmeden ve hiçbir doğru metni bozmadan kısmen doğru 13 çözümü "
  "kurtarmıştır. Güçlü çözücünün zorlandığı hücrelerde ise Gemini Flash-Lite ve Gemini 3.8 Flash tek başına "
  "hiçbir şifreyi çözememiş, düzeltici olarak da başarı oranını değiştirmemiştir. LLM'in şifre çözmedeki yeri, "
  "çözücünün kısmen doğru bulduğu metni tamamlayan ve her önerisi şifreli metin tarafından denetlenen bir "
  "yardımcıdır.")
P("Çalışmanın devamı için şu adımlar önerilmektedir. LLM deneyi daha büyük örneklemlerle ve daha güçlü "
  "modellerle tekrarlanmalıdır. LLM'in düzeltme yerine olası kelimeleri önerdiği ve bu önerilerin crib saldırısıyla "
  "sınandığı bir düzen denenmelidir. Zaman sınırlı bir çözücünün ürettiği kısmen doğru çıktılar üzerinde, "
  "düzeltme döngüsünün hız-başarı dengesi ölçülmelidir. Son olarak silme içeren gürültüye dayanıklı bir tutarlılık "
  "ölçüsü geliştirilmeli ve yöntem tarihî Türkçe şifreli belgeler üzerinde denenmelidir.")

ACK = "Yazarlar, çalışma boyunca verdiği destek ve yönlendirmeler için Emin Borandağ'a teşekkür eder."
COI = "Yazarlar bu çalışmayla ilgili herhangi bir çıkar çatışması bildirmemektedir."
DATA = ("Derlem kaynakları (Vikipedi, Vikihaber, Vikikaynak) CC BY-SA lisanslı ya da kamu malıdır. Kod, veri "
        "bölmesi, deney çıktıları ve bütün LLM çağrı kayıtları çalışmanın yazılım deposunda yer almaktadır.")

APPENDIX_INTRO = ("Düzeltme döngüsünde kullanılan işaretli istem aşağıda verilmiştir (TR26). {n} yerine metnin "
                  "harf sayısı, {alts} yerine şüpheli konumlar için alternatif harf listesi, {text} yerine "
                  "düşük güvenli harfleri küçük harfle yazılmış çözücü çıktısı yazılır. Düz istemde işaretleme ve "
                  "alternatif satırları yer almaz; top-k isteminde sona k farklı düzeltmenin numaralı satırlar "
                  "hâlinde yazılması isteği eklenir.")
APPENDIX_PROMPT = [
    "Aşağıdaki metin, Türkçe bir mesajın şifresi kısmen çözülmüş hâlidir.",
    "Türkçe karakterler ASCII'ye çevrilmiş (ç→C, ğ→G, ı→I, ö→O, ş→S, ü→U), boşluklar ve noktalama silinmiş, tüm harfler büyük.",
    "Çözücü bazı harflerden emin değil: bu harfler KÜÇÜK harfle yazıldı. Büyük harfler büyük olasılıkla doğrudur.",
    "{alts}",
    "Metnin aslında hangi Türkçe metin olduğunu bul ve düzelt. Önce küçük harfli (şüpheli) yerlere odaklan.",
    "",
    "Kurallar:",
    "- Harf sayısını değiştirme: çıktın tam olarak {n} harf olmalı.",
    "- Büyük harfleri ancak çok eminsen değiştir.",
    "- Yalnızca düzeltilmiş metni yaz: aynı biçimde (büyük harf, boşluksuz, ASCII), açıklama ekleme.",
    "",
    "Metin:",
    "{text}",
]

REFS = {
    "jakobsen": "Jakobsen, T. A fast method for cryptanalysis of substitution ciphers. Cryptologia. 1995, 19(3), 265–274. DOI:10.1080/0161-119591883944.",
    "lasry": "Lasry, G. A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics. Kassel University Press, Kassel, Almanya, 2018. DOI:10.19211/KUP9783737604598. (Doktora Tezi, Universität Kassel).",
    "shannon": "Shannon, C. E. Communication theory of secrecy systems. Bell System Technical Journal. 1949, 28(4), 656–715. DOI:10.1002/j.1538-7305.1949.tb00928.x.",
    "cipherbank": "Li, Y., Pei, Q., Sun, M., Lin, H., Ming, C., Gao, X., Wu, J., He, C., Wu, L. CipherBank: Exploring the boundary of LLM reasoning capabilities through cryptography challenge. Findings of the Association for Computational Linguistics: ACL 2025, 2025, Viyana, Avusturya (Bildiriler Kitabı, 5929–5965). DOI:10.18653/v1/2025.findings-acl.309.",
    "maskey": "Maskey, U., Zhu, C., Naseem, U. Benchmarking large language models for cryptanalysis and side-channel vulnerabilities. Findings of the Association for Computational Linguistics: EMNLP 2025, 2025, Suzhou, Çin (Bildiriler Kitabı, 19849–19865). DOI:10.18653/v1/2025.findings-emnlp.1082.",
    "ji": "Ji, Z., Lee, N., Frieske, R., Yu, T., Su, D., Xu, Y., Ishii, E., Bang, Y. J., Madotto, A., Fung, P. Survey of hallucination in natural language generation. ACM Computing Surveys. 2023, 55(12), 1–38. DOI:10.1145/3571730.",
    "kirkpatrick": "Kirkpatrick, S., Gelatt, C. D., Vecchi, M. P. Optimization by simulated annealing. Science. 1983, 220(4598), 671–680. DOI:10.1126/science.220.4598.671.",
    "cowan": "Cowan, M. J. Breaking short Playfair ciphers with the simulated annealing algorithm. Cryptologia. 2008, 32(1), 71–83. DOI:10.1080/01611190701743658.",
    "ravi": "Ravi, S., Knight, K. Attacking decipherment problems optimally with low-order n-gram models. Proceedings of the 2008 Conference on Empirical Methods in Natural Language Processing, 2008, Honolulu, Hawaii, ABD (Bildiriler Kitabı, 812–819).",
    "hauer": "Hauer, B., Hayward, R., Kondrak, G. Solving substitution ciphers with combined language models. Proceedings of COLING 2014, the 25th International Conference on Computational Linguistics: Technical Papers, 2014, Dublin, İrlanda (Bildiriler Kitabı, 2314–2325).",
    "kambhatla": "Kambhatla, N., Mansouri Bigvand, A., Sarkar, A. Decipherment of substitution ciphers with neural language models. Proceedings of the 2018 Conference on Empirical Methods in Natural Language Processing, 2018, Brüksel, Belçika (Bildiriler Kitabı, 869–874). DOI:10.18653/v1/D18-1102.",
    "aldarrab": "Aldarrab, N., May, J. Can sequence-to-sequence models crack substitution ciphers? Proceedings of the 59th Annual Meeting of the Association for Computational Linguistics and the 11th International Joint Conference on Natural Language Processing (Volume 1: Long Papers), 2021, Çevrimiçi (Bildiriler Kitabı, 7226–7235). DOI:10.18653/v1/2021.acl-long.561.",
    "kneser": "Kneser, R., Ney, H. Improved backing-off for M-gram language modeling. 1995 International Conference on Acoustics, Speech, and Signal Processing (ICASSP 1995), 1995, Detroit, Michigan, ABD (Bildiriler Kitabı, Cilt 1, 181–184). DOI:10.1109/ICASSP.1995.479394.",
    "chengoodman": "Chen, S. F., Goodman, J. An empirical study of smoothing techniques for language modeling. Computer Speech & Language. 1999, 13(4), 359–393. DOI:10.1006/csla.1999.0128.",
    "dalkilic": "Dalkılıç, M. E., Dalkılıç, G. Basılı Türkçe'nin önemli bazı istatistiksel özellikleri. İstatistik Araştırma Dergisi. 2002, 1(1), 113–130.",
    "sabonchi": "Sabonchi, A. K. S., Akay, B. Cryptanalysis of polyalphabetic cipher using differential evolution algorithm. Tehnički vjesnik. 2020, 27(4), 1101–1107. DOI:10.17559/TV-20190314095054.",
    "erfidan": "Erfidan, H. Anahtar Uzayı Taraması İçin, Açık Metin Tanıma ve Kelimelerine Ayrıştırma Üzerine Bir Çalışma. Ege Üniversitesi, Fen Bilimleri Enstitüsü, Uluslararası Bilgisayar Anabilim Dalı, İzmir, 2006. (Yüksek Lisans Tezi).",
    "oflazer": "Oflazer, K. Two-level description of Turkish morphology. Literary and Linguistic Computing. 1994, 9(2), 137–148. DOI:10.1093/llc/9.2.137.",
    "nuhn": "Nuhn, M., Knight, K. Cipher type detection. Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing (EMNLP), 2014, Doha, Katar (Bildiriler Kitabı, 1769–1773). DOI:10.3115/v1/D14-1185.",
    "kopal2020": "Kopal, N. Of ciphers and neurons – detecting the type of ciphers using artificial neural networks. Proceedings of the 3rd International Conference on Historical Cryptology (HistoCrypt 2020), 2020 (Linköping Electronic Conference Proceedings 171, 77–86). DOI:10.3384/ecp2020171011.",
    "leierzopf": "Leierzopf, E., Kopal, N., Esslinger, B., Lampesberger, H., Hermann, E. A massive machine-learning approach for classical cipher type detection using feature engineering. Proceedings of the 4th International Conference on Historical Cryptology (HistoCrypt 2021), 2021 (Linköping Electronic Conference Proceedings 183, 111–120). DOI:10.3384/ecp183164.",
    "bastian": "Bastian, M., Esslinger, B., Hermann, E., Kopal, N., Lampesberger, H. Enhancing classical cipher type detection: prompt engineering with common LLMs versus usage of custom AI models. Proceedings of the 8th International Conference on Historical Cryptology (HistoCrypt 2025), 16–18 Haziran, 2025, Poznań, Polonya (NEALT Proceedings Series 58, 1–11).",
    "turk": "Türk, S., Şamlı, R. Yapay sinir ağları ile klasik kriptografi algoritmalarının şifreli veriler üzerinden sınıflandırılması. Uludağ Üniversitesi Mühendislik Fakültesi Dergisi. 2020, 25(2), 651–664. DOI:10.17482/uumfd.695128.",
    "friedman": "Friedman, W. F. The Index of Coincidence and Its Applications in Cryptography. Riverbank Publication No. 22, Riverbank Laboratories, Geneva, Illinois, ABD, 1922.",
    "descrypt": "Kopal, N., Megyesi, B. The DescryptTool: agentic LLM-based workbench for decipherment of historical ciphers. Cryptologia. 2026, 1–36. DOI:10.1080/01611194.2026.2693460.",
    "manakul": "Manakul, P., Liusie, A., Gales, M. SelfCheckGPT: Zero-resource black-box hallucination detection for generative large language models. Proceedings of the 2023 Conference on Empirical Methods in Natural Language Processing, 2023, Singapur (Bildiriler Kitabı, 9004–9017). DOI:10.18653/v1/2023.emnlp-main.557.",
    "wang": "Wang, X., Wei, J., Schuurmans, D., Le, Q., Chi, E., Narang, S., Chowdhery, A., Zhou, D. Self-consistency improves chain of thought reasoning in language models. The Eleventh International Conference on Learning Representations (ICLR 2023), 2023, Kigali, Ruanda. arXiv:2203.11171.",
    "chow": "Chow, C. K. On optimum recognition error and reject tradeoff. IEEE Transactions on Information Theory. 1970, 16(1), 41–46. DOI:10.1109/TIT.1970.1054406.",
    "pedregosa": "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., Duchesnay, É. Scikit-learn: Machine learning in Python. Journal of Machine Learning Research. 2011, 12, 2825–2830.",
    "xgboost": "Chen, T., Guestrin, C. XGBoost: A scalable tree boosting system. Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining (KDD 2016), 2016, San Francisco, Kaliforniya, ABD (Bildiriler Kitabı, 785–794). DOI:10.1145/2939672.2939785.",
    "lightgbm": "Ke, G., Meng, Q., Finley, T., Wang, T., Chen, W., Ma, W., Ye, Q., Liu, T.-Y. LightGBM: A highly efficient gradient boosting decision tree. Advances in Neural Information Processing Systems 30 (NIPS 2017), 2017, Long Beach, Kaliforniya, ABD (Bildiriler Kitabı, 3146–3154).",
    "shap": "Lundberg, S. M., Lee, S.-I. A unified approach to interpreting model predictions. Advances in Neural Information Processing Systems 30 (NIPS 2017), 2017, Long Beach, Kaliforniya, ABD (Bildiriler Kitabı, 4765–4774).",
    "gemini": "Gemini Team, Google. Gemini: A family of highly capable multimodal models. arXiv ön baskısı, 2023. arXiv:2312.11805.",
    "qwen": "Qwen Team. Qwen2.5 technical report. arXiv ön baskısı, 2024. arXiv:2412.15115.",
    "gemma": "Gemma Team, Google DeepMind. Gemma 2: Improving open language models at a practical size. arXiv ön baskısı, 2024. arXiv:2408.00118.",
    "breiman": "Breiman, L. Random forests. Machine Learning. 2001, 45(1), 5–32. DOI:10.1023/A:1010933404324.",
    "zhang": "Zhang, X., Zhao, J., LeCun, Y. Character-level convolutional networks for text classification. Advances in Neural Information Processing Systems 28 (NIPS 2015), 2015, Montréal, Kanada (Bildiriler Kitabı, 649–657).",
    "wilson": "Wilson, E. B. Probable inference, the law of succession, and statistical inference. Journal of the American Statistical Association. 1927, 22(158), 209–212. DOI:10.1080/01621459.1927.10502953.",
    "mcnemar": "McNemar, Q. Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika. 1947, 12(2), 153–157. DOI:10.1007/BF02295996.",
}
