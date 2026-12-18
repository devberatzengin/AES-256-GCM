// Sunum v2 üreticisi: node presentation/v2/sunum_olustur.js
// Çıktılar: presentation/Sunum_v2.pptx ve presentation/Sunum_v2_konusma_metni.md
// Bütün sayılar reports/v2_sonuclar.md ve paper/v2/icerik.py ile aynıdır.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..", "..");
const OUT_PPTX = path.join(ROOT, "presentation", "Sunum_v2.pptx");
const OUT_MD = path.join(ROOT, "presentation", "Sunum_v2_konusma_metni.md");
const FIG = (f) => path.join(ROOT, "paper", "v2", "sekil", f);

// Eski sunumun paleti
const BG = "2F2D2D", CARD = "3A3838", CARD2 = "434040", PINK = "F20374", WHITE = "FFFFFF",
  LIGHT = "E5E0DF", MUTED = "C8C8C8", GRAY = "828282", DARKGRAY = "615F5F";
const FONT = "Arial";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
pres.title = "Türkçe Klasik Şifrelerde Doğrulanmış Yapay Zekâ Desteği";
pres.author = "Mehmet Bozkurt, Berat Zengin, Murat Bayrak, Ebubekir Ömer Yeniçağ";
pres.theme = { headFontFace: FONT, bodyFontFace: FONT };

pres.defineSlideMaster({
  title: "ICERIK",
  background: { color: BG },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.45, w: 12.1, h: 0.8,
      fontSize: 32, bold: true, color: WHITE, fontFace: FONT, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: GRAY, fontFace: FONT, align: "right" },
});
pres.defineSlideMaster({ title: "KAPAK", background: { color: BG } });

const notes = []; // [başlık, bölüm, metin]
let section = "";
function slide(title, note, master = "ICERIK") {
  const s = pres.addSlide({ masterName: master, sectionTitle: section });
  if (master === "ICERIK") s.addText(title, { placeholder: "title" });
  s.addNotes(note.replace(/\*\*/g, ""));
  notes.push([title, section, note]);
  return s;
}
function sec(t) { section = t; pres.addSection({ title: t }); }
const T = (s, text, o) => s.addText(text, Object.assign({ isTextBox: true, fontFace: FONT, color: LIGHT, fontSize: 16, margin: 0 }, o));
function card(s, x, y, w, h, fill = CARD) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill }, rectRadius: 0.08 });
}
function stat(s, x, y, w, big, label, sub, color = PINK) {
  card(s, x, y, w, 1.95);
  T(s, big, { x: x + 0.2, y: y + 0.2, w: w - 0.4, h: 0.9, fontSize: 44, bold: true, color, align: "center", valign: "middle" });
  T(s, label, { x: x + 0.2, y: y + 1.1, w: w - 0.4, h: 0.4, fontSize: 15, bold: true, color: WHITE, align: "center" });
  if (sub) T(s, sub, { x: x + 0.2, y: y + 1.48, w: w - 0.4, h: 0.35, fontSize: 12, color: MUTED, align: "center" });
}
function chip(s, x, y, w, text, hot) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.42, fill: { color: hot ? PINK : BG },
    line: { color: hot ? PINK : DARKGRAY, width: 1 }, rectRadius: 0.06 });
  T(s, text, { x, y, w, h: 0.42, fontSize: 12, bold: true, color: WHITE, align: "center", valign: "middle" });
}
function lead(s, text, y = 1.45, h = 0.6) { T(s, text, { x: 0.6, y, w: 12.1, h, fontSize: 17, color: MUTED }); }

const CIPHER = [
  "O R V T U S M D F K O A D L R Y L E V J M J U S M E E L Y N E Y E P Y R P R R Y O O V",
  "K A B T A H M Q M G T X I L N B A T A M B M N A N U M F M B A H M N M G M H Z A G R M",
  "F A B M G V M Q A J O M G Y B M B M G A N H A H Z L R B L G A N L W M U M G H M I X N R",
  "M H A V K A G M W Z A T A N A U L J M B M G F M T Y H Z L G R A H Z A G K X Q X V U L N"];

// ======================================================================== 1. GİRİŞ
sec("Giriş ve problem");
{
  const s = slide("", `**Hocam merhaba.** Bugün Türkçe klasik şifrelerin yapay zekâ desteğiyle çözülmesi üzerine yaptığımız araştırmayı sunacağız.

Arkada gördüğünüz harfler rastgele değil; sistemimizin çözdüğü gerçek şifreli Türkçe metinler.

Çalışmamızın sorusu şu: **Yapay zekâ şifre çözmeye katkı sağlayabilir mi, ve katkısına nasıl güvenebiliriz?** Bunun için yapay zekânın her önerisini matematiksel olarak doğrulayan bir sistem geliştirdik ve geniş bir Türkçe derlemde ölçtük.`, "KAPAK");
  T(s, CIPHER.join("\n"), { x: 0.6, y: 4.6, w: 12.1, h: 2.2, fontSize: 13, color: "4A4747", charSpacing: 2, fontFace: "Courier New" });
  T(s, "Türkçe klasik şifreler · Kriptanaliz · Büyük dil modelleri", { x: 0.6, y: 0.9, w: 10, h: 0.4, fontSize: 14, bold: true, color: PINK });
  T(s, "Yapay Zekâ Önerir, Anahtar Karar Verir", { x: 0.6, y: 1.55, w: 12, h: 0.9, fontSize: 44, bold: true, color: WHITE });
  T(s, "Türkçe klasik şifrelerin çözümünde büyük dil modeli önerilerinin anahtar tutarlılığıyla doğrulanması",
    { x: 0.6, y: 2.5, w: 11, h: 0.5, fontSize: 18, color: MUTED });
  T(s, "Mehmet Bozkurt · Berat Zengin · Murat Bayrak · Ebubekir Ömer Yeniçağ", { x: 0.6, y: 3.35, w: 11, h: 0.4, fontSize: 16, bold: true, color: WHITE });
  T(s, "Manisa Celal Bayar Üniversitesi · Yazılım Mühendisliği", { x: 0.6, y: 3.75, w: 11, h: 0.35, fontSize: 13, color: MUTED });
}
{
  const s = slide("İçindekiler", `Sunumumuz altı bölümden oluşuyor.

Önce problemi anlatacağız: klasik şifre nedir ve yapay zekâ neden tek başına yetmiyor. Sonra fikrimizi ve sistemimizi, ardından sistemin altyapısını göstereceğiz. Sonuçlardan sonra sistemi canlı olarak çalıştıracağız ve son olarak mevcut çalışmalarla farkımızı anlatacağız.`);
  const items = [["Problem", "Klasik şifre ve yapay zekânın sınırı"],
    ["Fikir ve sistem", "Yapay zekâ önerir, anahtar karar verir"],
    ["Altyapı", "Veri, çözücü ve tür tanıma"],
    ["Sonuç", "Yapay zekânın uydurmasını yakalıyor muyuz?"],
    ["Canlı gösterim", "Hatasız, düzeltilen ve reddedilen üç durum"],
    ["Mevcut çalışmalar ve farkımız", "Literatürde nerede duruyoruz?"]];
  items.forEach(([h, d], i) => {
    const x = 0.6 + (i % 2) * 6.2, y = 1.6 + Math.floor(i / 2) * 1.6;
    card(s, x, y, 5.9, 1.3);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: y + 0.3, w: 0.7, h: 0.7, fill: { color: PINK }, line: { color: PINK } });
    T(s, String(i + 1), { x: x + 0.3, y: y + 0.3, w: 0.7, h: 0.7, fontSize: 22, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, h, { x: x + 1.25, y: y + 0.22, w: 4.4, h: 0.45, fontSize: 19, bold: true, color: WHITE });
    T(s, d, { x: x + 1.25, y: y + 0.68, w: 4.4, h: 0.4, fontSize: 14, color: MUTED });
  });
}
{
  const s = slide("Klasik şifre nedir, anahtar neden önemli?", `Önce kısaca klasik şifreden bahsedelim, çünkü sunum boyunca hep "anahtar" diyeceğiz.

Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmı **anahtardır**. Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı tahmin etmek zorundadır.

Klasik şifre tarafında sistemimiz **dokuz türü** kapsıyor: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme ve Playfair. (Uygulamamız bunların dışında AES, JWT, Base64 gibi modern biçimleri de tanıyor; ona altyapıda değineceğiz.) Örneğin yerine koymada olası anahtar sayısı o kadar büyük ki hepsini denemek imkânsız.

Kritik nokta şu: **Anahtarın tek bir harfi yanlışsa, çözülen metnin bir kısmı da yanlış çıkar. Ama hata rastgele değil, anahtarın yapısını izler.** Yöntemimiz tam olarak bu özelliği kullanıyor.`);
  lead(s, "Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı aramak zorundadır.");
  const types = [["Sezar", "harfleri kaydırır"], ["Afin", "kaydırma + çarpma"], ["Vigenère", "anahtar kelime"], ["Beaufort", "anahtar kelime"],
    ["Autokey", "metin kendini şifreler"], ["Yerine koyma", "harflerin karışık sırası"], ["Sütunlu yer değiştirme", "sütun sırası"], ["Playfair", "5×5 harf karesi"]];
  types.forEach(([n, k], i) => {
    const x = 0.6 + (i % 4) * 3.07, y = 2.3 + Math.floor(i / 4) * 1.35;
    card(s, x, y, 2.85, 1.1);
    T(s, n, { x: x + 0.2, y: y + 0.18, w: 2.5, h: 0.4, fontSize: 17, bold: true, color: i === 5 ? PINK : WHITE });
    T(s, k, { x: x + 0.2, y: y + 0.6, w: 2.5, h: 0.35, fontSize: 13, color: MUTED });
  });
  card(s, 0.6, 5.2, 12.1, 1.05, "4A1E33");
  T(s, [{ text: "Anahtarda tek hata → metinde düzenli hata. ", options: { bold: true, color: WHITE } },
    { text: "Hata rastgele dağılmaz, anahtarın yapısını izler; bu yüzden bir düzeltmenin doğru olup olmadığı anahtar üzerinden sınanabilir.", options: { color: LIGHT } }],
    { x: 0.9, y: 5.3, w: 11.5, h: 0.85, fontSize: 16, valign: "middle" });
}
{
  const s = slide("Yapay zekâ tek başına şifre çözemiyor", `Herkesin aklına ilk gelen şu: "ChatGPT'ye, Gemini'ye verelim, çözsün."

Biz bunu ölçtük: Zor şifreleri doğrudan Gemini modellerine verdik. **Hiçbirini çözemediler.**

Literatürde de durum aynı: İngilizce ölçümlerde de en iyi modeller klasik şifrelerin çoğunu çözemiyor.

Üstelik yapay zekâ "bilmiyorum" demiyor: **akıcı, inandırıcı ama tamamen uydurma bir Türkçe metin yazıyor.** Asıl tehlike bu.`);
  lead(s, "Aynı şifreleri doğrudan büyük dil modellerine verdik: akıcı ama uydurma Türkçe metinler yazdılar.");
  stat(s, 0.6, 2.3, 5.9, "0 / 40", "Gemini 3.8 Flash", "çözülen şifre");
  stat(s, 6.8, 2.3, 5.9, "0 / 80", "Gemini Flash-Lite", "çözülen şifre");
  card(s, 0.6, 4.6, 12.1, 1.4);
  T(s, "Literatür de aynı yerde", { x: 0.9, y: 4.75, w: 6, h: 0.4, fontSize: 16, bold: true, color: WHITE });
  T(s, "CipherBank ve Maskey vd. (2025): en iyi modeller bile klasik şifrelerin çoğunu çözemiyor.", { x: 0.9, y: 5.2, w: 11.5, h: 0.6, fontSize: 16, color: LIGHT });
}
{
  const s = slide("İki yarım çözüm", `Peki klasik yöntemler? İstatistiğe dayalı çözücüler güçlü, ama kısa metinlerde bir zaafları var.

Soldaki örneğe bakın. Çözücü bu çıktıyı yüksek güvenle veriyor: "BİLGİSAPAR GUZENLİĞİ", "YAPIH VAROLALARIN". Bir insan bunun "bilgisayar güvenliği" ve "zayıf parolaların" olduğunu bir saniyede anlar; ama program anlamaya değil harf istatistiğine baktığı için anlayamaz.

Sağda yapay zekâ: Türkçeyi çok iyi biliyor ama şifreyi çözemiyor ve uyduruyor.

**Elimizde iki yarım çözüm var:** istatistik yapan ama dil bilmeyen bir çözücü, dil bilen ama şifre çözemeyen bir yapay zekâ. Fikrimiz bu ikisini birleştirmek ve aradaki **hakemi** anahtar yapmak.`);
  card(s, 0.6, 1.55, 5.9, 4.7);
  T(s, "İstatistiksel çözücü", { x: 0.9, y: 1.75, w: 5.3, h: 0.45, fontSize: 20, bold: true, color: WHITE });
  T(s, "Anahtarı arar, dili anlamaz", { x: 0.9, y: 2.2, w: 5.3, h: 0.35, fontSize: 14, color: MUTED });
  [["BILGISAPAR", "BILGISAYAR"], ["GUZENLIGI", "GUVENLIGI"], ["YAPIH", "ZAYIF"], ["SAZUNMASIY", "SAVUNMASIZ"]].forEach(([a, b], i) => {
    const y = 2.8 + i * 0.78;
    chip(s, 0.9, y, 2.3, a, true);
    T(s, "→", { x: 3.25, y, w: 0.5, h: 0.42, fontSize: 18, color: MUTED, align: "center", valign: "middle" });
    chip(s, 3.8, y, 2.3, b, false);
  });
  card(s, 6.8, 1.55, 5.9, 4.7);
  T(s, "Büyük dil modeli", { x: 7.1, y: 1.75, w: 5.3, h: 0.45, fontSize: 20, bold: true, color: WHITE });
  T(s, "Dili anlar, anahtarı bulamaz", { x: 7.1, y: 2.2, w: 5.3, h: 0.35, fontSize: 14, color: MUTED });
  T(s, [{ text: "✓  Hatalı kelimeleri bir bakışta tanır", options: { breakLine: true } },
    { text: "✓  Türkçe ekleri ve kelime yapısını bilir", options: { breakLine: true } },
    { text: "✗  Şifreyi kendisi çözemez", options: { breakLine: true, color: PINK } },
    { text: "✗  Emin olmadığında akıcı bir metin uydurur", options: { color: PINK } }],
    { x: 7.1, y: 2.85, w: 5.3, h: 2.2, fontSize: 17, color: LIGHT, paraSpaceAfter: 10 });
  T(s, "Hakem: anahtar", { x: 7.1, y: 5.35, w: 5.3, h: 0.5, fontSize: 20, bold: true, color: PINK });
}

// ======================================================================== 2. FİKİR
sec("Fikir ve sistem");
{
  const s = slide("Sistem: yapay zekâ önerir, anahtar karar verir", `Fikrimizi tek cümleyle özetleyebiliriz: **Yapay zekânın düzeltmesi sonuç değil, ipucu.** Sistemin tamamını Python ile sıfırdan yazdık; beş adımdan oluşuyor:

1. **Tür tanıma:** Kendi eğittiğimiz XGBoost modeli 17 istatistiksel özelliğe bakarak dokuz türden hangisi olduğunu tahmin ediyor.
2. **Çözücü:** Türkçe metinlerden öğrenilmiş Kneser-Ney 5-gram dil modeli, sözlük kapsaması ve Türkçe biçimbilim puanıyla anahtarı arıyor. Çıktı kısmen hatalı olabiliyor.
3. **Yapay zekâ düzeltmesi:** Gemini 3.8 Flash, Gemini Flash-Lite ya da bilgisayarımızda çalışan Qwen2.5 ve Gemma 2 bu metni Türkçe olarak düzeltiyor. Yöntem modele bağlı değil.
4. **Anahtar doğrulama:** Bu metni kullanıcıya vermiyoruz. Şunu soruyoruz: "Bu düzeltme doğruysa anahtar ne olmalı?" Anahtarı hesaplıyor ve **tutarlılığı** ölçüyoruz: düzeltilmiş harflerin kaçta kaçını tek bir anahtar açıklıyor? Tutarlılık 0,70'in üstündeyse ve Türkçe dil puanı da artıyorsa öneriyi kabul ediyoruz.
5. **Çözüm:** Şifreyi bu anahtarla **baştan** çözüyoruz. Metin değiştiyse yeni bir tur; en çok üç tur.

**Son metni yapay zekâ değil, anahtar yazar.** İki faydası var: Yapay zekâ bazı harfleri kaçırsa bile anahtar doğruysa metnin tamamı düzelir. Yapay zekâ uydurursa tutarlı bir anahtar çıkmaz ve öneri reddedilir.

Sistemi bir web arayüzüyle de kullanılabilir hâle getirdik; birazdan canlı göstereceğiz.`);
  const boxes = [["Tür tanıma", "XGBoost · 17 özellik\n9 şifre türü"], ["Çözücü", "Kneser-Ney 5-gram\n+ sözlük + biçimbilim"],
    ["Yapay zekâ düzeltmesi", "Gemini 3.8 Flash · Flash-Lite\nQwen2.5 · Gemma 2 (yerel)"], ["Anahtar doğrulama", "düzeltmeden anahtar\nve tutarlılık T"], ["Çözüm", "şifre bu anahtarla\nbaştan çözülür"]];
  boxes.forEach(([h, d], i) => {
    const x = 0.6 + i * 2.48, hot = i === 2 || i === 3;
    card(s, x, 1.55, 2.2, 0.75, hot ? PINK : CARD2);
    T(s, h, { x, y: 1.55, w: 2.2, h: 0.75, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, d, { x: x - 0.05, y: 2.42, w: 2.3, h: 0.65, fontSize: 12, color: MUTED, align: "center" });
    if (i < 4) T(s, "→", { x: x + 2.2, y: 1.65, w: 0.28, h: 0.5, fontSize: 18, color: MUTED, align: "center" });
  });
  card(s, 0.6, 3.3, 5.9, 1.2);
  T(s, [{ text: "Kabul kuralı  ", options: { bold: true, color: PINK } }, { text: "T ≥ 0,70  ve  ΔS > 0,04", options: { bold: true, color: WHITE } }],
    { x: 0.85, y: 3.4, w: 5.5, h: 0.5, fontSize: 17 });
  T(s, "ΔS: Türkçe dil puanı kazancı · eşikler ayrı kalibrasyon belgelerinde belirlendi.", { x: 0.85, y: 3.9, w: 5.5, h: 0.5, fontSize: 13, color: MUTED });
  card(s, 6.8, 3.3, 5.9, 1.2);
  T(s, "Metin değiştiyse yeni tur · en çok 3 tur", { x: 7.05, y: 3.4, w: 5.5, h: 0.5, fontSize: 17, bold: true, color: WHITE });
  T(s, "Her tur yeni bir öneri, yeni bir anahtar sınaması.", { x: 7.05, y: 3.9, w: 5.5, h: 0.5, fontSize: 13, color: MUTED });
  T(s, "Son metni yapay zekâ değil, anahtar yazar.", { x: 0.6, y: 4.75, w: 12.1, h: 0.6, fontSize: 24, bold: true, color: PINK });
  const chips = ["Python", "scikit-learn", "XGBoost", "PyTorch", "Flask", "Gemini API", "Ollama", "pytest"];
  chips.forEach((c, i) => chip(s, 0.6 + i * 1.53, 5.7, 1.4, c, false));
}

// ======================================================================== 3. ALTYAPI
sec("Altyapı");
{
  const s = slide("Altyapı: veri, çözücü, tür tanıma", `Sistemin altında üç parça var; kısaca anlatayım.

- **Veri:** Programın "bu metin Türkçeye benziyor mu?" diye karar verebilmesi için ona çok miktarda Türkçe metin okuttuk: Vikipedi, Vikihaber ve Vikikaynak'tan yaklaşık 800 bin harf. Eğitimde kullanılan metinlerle test metinlerini birbirinden tamamen ayırdık.
- **Çözücü:** Anahtarı deneyerek arayan program. Türkçe dil modeli, sözlük ve Türkçenin ek yapısını kullanıyor. Yaygın kullanılan temel yöntem 150 harflik metinlerin çok azını çözerken bizim çözücümüz çoğunu çözüyor.
- **Tür tanıma:** Gerçek hayatta elimize gelen verinin ne olduğunu da bilmiyoruz. Uygulamamız **40'tan fazla şifre ve veri biçimini** tanıyor:
  - **Klasik şifreler:** Kendi eğittiğimiz makine öğrenmesi modeli dokuz türden hangisi olduğunu tahmin ediyor; karar veremediğinde birkaç türü birlikte deniyoruz.
  - **Kodlamalar:** Base64, Base32, hex, URL kodlaması, Mors, ROT47 ve JWT anahtarsız açılıyor. Üst üste birkaç kez kodlanmışsa katmanları tek tek açıyor.
  - **Özetler (hash):** MD5, SHA ailesi ve bcrypt tanınıyor; zayıf parolalar Türkçe parola listesinde aranıyor.
  - **Modern şifreleme:** AES-256-GCM paketinde zayıf parola deneniyor; AES'in ECB, CBC ve CTR/GCM kipleri ile sıkıştırılmış veri ayırt ediliyor.

  Yapay zekâ destekli düzeltme klasik şifrelerde çalışıyor; diğer biçimleri uygulamanın "Çöz" sekmesi doğrudan çözüyor.`);
  const cols = [["Veri", "800 bin harf", "Vikipedi, Vikihaber ve Vikikaynak'tan Türkçe metin. Eğitim ve test metinleri tamamen ayrı."],
    ["Çözücü", "%8 → %86", "150 harflik metinlerde temel yönteme göre. Türkçe dil modeli, sözlük ve ek yapısı."],
    ["Tür tanıma", "40+ biçim", "9 klasik şifre türü + AES, JWT, Base64, hex, Mors, MD5/SHA, bcrypt, sıkıştırılmış veri…"]];
  cols.forEach(([h, b, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 3.6, i === 1 ? "4A1E33" : CARD);
    T(s, h, { x: x + 0.3, y: 1.85, w: 3.3, h: 0.5, fontSize: 20, bold: true, color: WHITE });
    T(s, b, { x: x + 0.3, y: 2.5, w: 3.3, h: 1.0, fontSize: 36, bold: true, color: PINK });
    T(s, d, { x: x + 0.3, y: 3.65, w: 3.3, h: 1.4, fontSize: 15, color: LIGHT, valign: "top" });
  });
}

// ======================================================================== 4. SONUÇLAR
sec("Sonuçlar");
{
  const s = slide("Sonuç: uydurmayı yakalıyor muyuz?", `Şimdi en kritik soru: **Yapay zekâ uydurursa kontrolümüz bunu yakalıyor mu?**

Bunu ölçmek için yapay zekâya bilerek bozuk metinler verdik ve uydurma yapmasını sağladık. Grafikte her nokta yapay zekânın bir önerisi:
- **Kırmızılar uydurmalar:** Hepsi aşağıda kalıyor; tek bir anahtarla açıklanamıyorlar.
- **Yeşiller gerçek düzeltmeler:** Hepsi yukarıda.

Aradaki boşluğa bir çizgi çektik. Sonra bu çizgiyi sistemin **hiç görmediği metinlerde** denedik:
- **Hiçbir uydurma içeri girmedi.**
- **Hiçbir doğru metin bozulmadı.**
- **Yarım kalmış 13 çözüm tamamlandı.**

Yani yapay zekâ ya yardım etti ya da hiç dokunmadı. En zor, çok kısa metinlerde bile doğru çözümlerden hiçbiri bozulmadı.`);
  card(s, 0.6, 1.5, 7.3, 4.95, WHITE);
  s.addImage({ path: FIG("sekil3_tutarlilik.png"), x: 0.8, y: 1.6, w: 6.9, h: 4.75, sizing: { type: "contain", w: 6.9, h: 4.75 } });
  const rows = [["0", "uydurma kabul edildi", PINK], ["0", "doğru metin bozuldu", PINK], ["13", "yarım çözüm tamamlandı", WHITE]];
  rows.forEach(([b, l, c], i) => {
    const y = 1.5 + i * 1.3;
    card(s, 8.2, y, 4.5, 1.1);
    T(s, b, { x: 8.4, y, w: 1.3, h: 1.1, fontSize: 40, bold: true, color: c, align: "center", valign: "middle" });
    T(s, l, { x: 9.8, y, w: 2.8, h: 1.1, fontSize: 17, bold: true, color: WHITE, valign: "middle" });
  });
  T(s, "Hiç görülmemiş test metinlerinde.", { x: 8.2, y: 5.45, w: 4.5, h: 0.4, fontSize: 14, color: MUTED });
  T(s, "Yapay zekâ ya yardım etti ya hiç dokunmadı.", { x: 8.2, y: 5.85, w: 4.5, h: 0.6, fontSize: 16, bold: true, color: PINK });
}
{
  const s = slide("Canlı gösterim: üç durum", `İzninizle sistemi canlı olarak gösterelim. Üç durum göstereceğiz.

(Ayrıntılı adımlar ve şifreli metinler presentation/Canli_demo_rehberi.md dosyasında. Site önceden "python run.py" ile açılmış, "Analiz paneli" sekmesi açık olsun.)

**1. Hatasız durum (kahve cümlesi, Gemini Flash):** "Çözücü bu metni tek başına doğru çözdü. Yapay zekâya sorduk; önerisinden çıkan anahtar aynı çıktı, yani düzeltilecek bir şey yok. Sistem doğru metne dokunmadı."

**2. Hatalı → düzeltildi (kitap cümlesi, Gemini Flash):** "Çözücü birkaç harfte yanıldı: 'okuduktan' yerine 'okucuktan' diyor. Yapay zekâ düzeltti. Biz yazdığını doğrudan almadık; düzeltmeyi açıklayan bir anahtar var mı diye baktık. Tutarlılık 1,00 çıktı, kabul ettik ve şifreyi yeni anahtarla baştan çözdük. Cümle artık tamamen doğru; son metni anahtar yazdı."

**3. Uydurma → reddedildi (öğretmen cümlesi, yerel Qwen):** "Metin kısa, çözücü bu kez bulamadı. Küçük bir yerel model uydurma bir metin yazdı. Yazdıklarının yalnızca yüzde 65'i tek bir anahtarla açıklanabiliyor; eşiğin altında olduğu için reddettik. Uydurma sonuca girmedi."

Kapanış: "Yapay zekâ doğru metne dokunmadı, hatalı metni düzeltti, uydurduğunda da reddedildi. Kararı her seferinde anahtar verdi."

Yedek plan: Bağlantı sorun çıkarırsa "provada aldığımız sonucu göstereyim" deyip ekran görüntülerine geçin.`);
  const sc = [["1", "Hatasız", "Çözücü doğru buldu; yapay zekânın önerisi aynı anahtarı verdi, metne dokunulmadı.", WHITE],
    ["2", "Hatalı → düzeltildi", "Yapay zekâ düzeltti, düzeltme tek bir anahtarla açıklandı (T = 1,00), kabul edildi.", PINK],
    ["3", "Uydurma → reddedildi", "Yapay zekânın yazdığı metin tek anahtarla açıklanamadı (T = 0,65), sonuca girmedi.", WHITE]];
  sc.forEach(([n, h, d, c], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 3.7, i === 1 ? "4A1E33" : CARD);
    s.addShape(pres.shapes.OVAL, { x: x + 0.3, y: 1.85, w: 0.75, h: 0.75, fill: { color: PINK }, line: { color: PINK } });
    T(s, n, { x: x + 0.3, y: 1.85, w: 0.75, h: 0.75, fontSize: 24, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, h, { x: x + 0.3, y: 2.85, w: 3.3, h: 0.5, fontSize: 21, bold: true, color: c });
    T(s, d, { x: x + 0.3, y: 3.45, w: 3.3, h: 1.6, fontSize: 15, color: LIGHT, valign: "top" });
  });
  T(s, "Sitede: Analiz paneli → şifreli metni yapıştır → yapay zekâ modelini seç → Analiz et", { x: 0.6, y: 5.65, w: 12.1, h: 0.45, fontSize: 15, color: MUTED });
}

// ======================================================================== 5. KAPANIŞ
sec("Kapanış");
{
  const s = slide("Mevcut çalışmalar ve farkımız", `Son olarak çalışmamızı literatürde konumlandıralım. Yapay zekâ şifre çözmede bugüne kadar üç şekilde kullanılmış:

- **Şifreyi doğrudan yapay zekâya çözdürmek:** CipherBank ve Maskey ve arkadaşları. Sonuç başarısız.
- **Yapay zekâya şifre türünü tahmin ettirmek:** Bastian ve arkadaşları. Bu dar işte bile özel eğitilmiş modeller daha başarılı.
- **Yapay zekâyı süreci yöneten ajan yapmak:** Bu yıl Cryptologia'da yayımlanan DescryptTool. Yapay zekâya geniş yetki veriliyor.

**Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Yalnızca çözücünün hatalı çıktısına düzeltme öneriyor. Öneri sonuca doğrudan girmiyor; ondan anahtar hesaplanıyor ve tek bir anahtarla açıklanamıyorsa reddediliyor.

Türkçe tarafında da harf istatistikleri ve şifre kırma üzerine çalışmalar var; ama Türkçe şifrelerde yapay zekâyı doğrulanmış biçimde bir çözücüyle birleştiren bir çalışma bulamadık. Katkımız tam olarak burada.`);
  const rows = [["Çalışma", "Yapay zekânın rolü", "Doğrulama", "Dil"],
    ["CipherBank (2025), Maskey vd. (2025)", "Şifreyi tek başına çözer", "Yok", "İngilizce"],
    ["Bastian vd. (2025)", "Şifre türünü tahmin eder", "Yok", "İngilizce"],
    ["DescryptTool (2026)", "Süreci yöneten ajan", "Yok", "İng., Alm., Latince"],
    ["Bu çalışma", "Düzeltme önerir", "Anahtar tutarlılığı", "Türkçe"]];
  const tr = rows.map((r, i) => r.map((c) => ({ text: c, options: {
    bold: i === 0 || i === 4, color: i === 4 ? WHITE : (i === 0 ? MUTED : LIGHT),
    fill: { color: i === 4 ? PINK : (i === 0 ? BG : CARD) } } })));
  s.addTable(tr, { x: 0.6, y: 1.6, w: 12.1, colW: [3.9, 3.2, 2.6, 2.4], fontFace: FONT, fontSize: 16, rowH: 0.62,
    border: { type: "solid", pt: 1, color: BG }, valign: "middle", margin: [0, 0.15, 0, 0.15] });
  T(s, "Yapay zekâya en geniş yetkiyi değil, en dar görevi verdik; her önerisi anahtar üzerinden sınanıyor.",
    { x: 0.6, y: 5.2, w: 12.1, h: 0.6, fontSize: 18, bold: true, color: WHITE });
}
{
  const s = slide("Kaynakça", `Yararlandığımız temel kaynaklar burada; tam liste makalede 39 kaynak olarak yer alıyor. En önemlisi, karşılaştırma yaptığımız DescryptTool çalışması.

(Bu slaytta uzun durmayın, 10 saniye yeter.)`);
  const refs = [
    ["Kopal, N., Megyesi, B. (2026). The DescryptTool: agentic LLM-based workbench for decipherment of historical ciphers. ", "Cryptologia", ". doi:10.1080/01611194.2026.2693460"],
    ["Li, Y. vd. (2025). CipherBank: Exploring the boundary of LLM reasoning capabilities through cryptography challenge. ", "Findings of ACL 2025", ", 5929–5965."],
    ["Maskey, U., Zhu, C., Naseem, U. (2025). Benchmarking LLMs for cryptanalysis and side-channel vulnerabilities. ", "Findings of EMNLP 2025", ", 19849–19865."],
    ["Bastian, M. vd. (2025). Enhancing classical cipher type detection. ", "HistoCrypt 2025", ", 1–11."],
    ["Manakul, P., Liusie, A., Gales, M. (2023). SelfCheckGPT: Zero-resource black-box hallucination detection. ", "EMNLP 2023", ", 9004–9017."],
    ["Lasry, G. (2018). ", "A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics", ". Kassel University Press."],
    ["Kneser, R., Ney, H. (1995). Improved backing-off for M-gram language modeling. ", "ICASSP 1995", ", 181–184."],
    ["Chen, T., Guestrin, C. (2016). XGBoost: A scalable tree boosting system. ", "KDD 2016", ", 785–794."],
    ["Dalkılıç, M. E., Dalkılıç, G. (2002). Basılı Türkçenin önemli bazı istatistiksel özellikleri. ", "İstatistik Araştırma Dergisi", ", 1(1), 113–130."],
    ["Shannon, C. E. (1949). Communication theory of secrecy systems. ", "Bell System Technical Journal", ", 28(4), 656–715."]];
  T(s, refs.map(([a, b, c], i) => [{ text: a, options: {} }, { text: b, options: { italic: true } }, { text: c, options: { breakLine: i < refs.length - 1 } }]).flat(),
    { x: 0.6, y: 1.5, w: 12.1, h: 5.0, fontSize: 13, color: LIGHT, paraSpaceAfter: 6, valign: "top" });
}
{
  const s = slide("", `Özetle: Yapay zekâ tek başına Türkçe şifreleri çözemiyor ve uyduruyor. Ama **her önerisi anahtarla doğrulandığında**, test belgelerinde **hiçbir uydurmayı kabul etmiyor, hiçbir doğru metni bozmuyor ve kısmen doğru çözümleri kurtarıyor.** Altındaki Türkçe çözücü de temel yöntemlerden çok daha güçlü.

Bildiğimiz kadarıyla bu, Türkçe klasik şifrelerde yapay zekâ önerilerini anahtar düzeyinde doğrulayan ilk çalışma.

Dinlediğiniz için teşekkür ederiz. Sorularınızı almaktan memnuniyet duyarız.`, "KAPAK");
  T(s, "Dinlediğiniz İçin Teşekkürler", { x: 0.6, y: 2.2, w: 12.1, h: 1.2, fontSize: 48, bold: true, color: WHITE, align: "center" });
  T(s, "Yapay zekâ önerir, anahtar karar verir.", { x: 0.6, y: 3.5, w: 12.1, h: 0.6, fontSize: 22, color: PINK, align: "center", bold: true });
  T(s, "Mehmet Bozkurt · Berat Zengin · Murat Bayrak · Ebubekir Ömer Yeniçağ", { x: 0.6, y: 4.5, w: 12.1, h: 0.4, fontSize: 15, color: MUTED, align: "center" });
}

// ======================================================================== Konuşma metni (Markdown)
const QA = [
  ["Bu zaten DescryptTool'un yaptığı şey değil mi?", "Hayır hocam. DescryptTool'da yapay zekâ bir ajan: Şifre türünü belirliyor, çözücüleri çalıştırıyor ve süreci yönetiyor. Bizde yapay zekâ hiçbir şeyi yönetmiyor; yalnızca çözücünün çıktısına düzeltme öneriyor. O öneri de sonuca doğrudan girmiyor: Ondan anahtar hesaplıyor, tutarlılığını ölçüyor ve şifreyi o anahtarla yeniden çözüyoruz. Onlarda yapay zekâ yönetici, bizde denetlenen bir yardımcı. Ayrıca onların çalışması İngilizce, Almanca ve Latince üzerine; bizimki Türkçe."],
  ["Özgünlüğünüz tam olarak ne?", "Üç şey hocam. Birincisi, yapay zekânın önerisini anahtar tutarlılığıyla doğrulayan düzeltme döngüsü, dokuz şifre türünün hepsi için. İkincisi, kabul kuralını gerçek halüsinasyonlarla kalibre edip ayrı test belgelerinde doğrulamamız: sıfır uydurma kabul edildi, sıfır doğru metin bozuldu, 13 metin kurtarıldı. Üçüncüsü, bunun Türkçe için, belge düzeyinde ayrılmış 804 bin harflik bir derlemde ölçülmesi."],
  ["Zor sınır deneyinde yapay zekâ başarıyı artırmamış; o zaman ne işe yarıyor?", "Hocam, o deney bilerek en zor koşulda yapıldı: çözücünün yalnızca bir kısmını çözebildiği kısa metinler ve tür bilinmiyor. Orada çözücünün çıktısı çoğunlukla ya tamamen doğru ya da tamamen yanlış anahtarda takılıyor; yapay zekânın düzeltebileceği 'büyük kısmı doğru' bir metin oluşmuyor. Kısmen doğru çözümler olduğunda ise, kalibrasyon ve test deneyinde gördüğünüz gibi, 13 metni kurtarıyor. Zor sınırdaki asıl bulgu güvenlik: Yapay zekâ en zorlandığı yerde bile doğrulayıcı sayesinde hiçbir çözümü bozamadı."],
  ["Örneklem küçük değil mi?", "Çözücü deneylerinde hücre başına 50, yapay zekâ deneylerinde 20 örnek kullandık; güven aralıklarını raporladık. Kabul kuralının güvenlik sonucu ise model başına 108 test istemine dayanıyor. Daha büyük örneklem sonraki adımlarımız arasında."],
  ["Neden Gemini? Neden Claude ya da ChatGPT değil?", "Yöntem modele bağlı değil; doğrulama adımı her modelde aynı çalışıyor. Kodda Claude, OpenAI uyumlu ve yerel model sağlayıcıları da var. Gemini'yi maliyet ve erişim nedeniyle seçtik; bütün deneylerin API maliyeti yaklaşık 3,6 dolar. Bilgisayarımızda çalışan iki yerel modeli de, Qwen2.5 ve Gemma 2, kalibrasyonda kullandık."],
  ["%70 eşiğini neye göre seçtiniz?", "Ayrı bir kalibrasyon kümesinde, gerçek yapay zekâ çıktılarıyla. Uydurmalar en fazla 0,61'e çıkıyor, yardım eden düzeltmelerin hepsi 0,70 ve üstünde. Eşiği bu boşluğa koyduk ve test verisini bu ayarda hiç kullanmadık."],
  ["Tür tanıma doğruluğu %68; bu düşük değil mi?", "Dokuz sınıf var ve bunların bazıları, Sezar, afin ve yerine koyma, harf sıklığını aynı şekilde koruduğu için istatistiksel olarak ayırt edilemiyor. Sistem bu yüzden tek tahmine güvenmiyor: en olası üç türü ve bütün tek alfabeli türleri birlikte deniyor, kararı Türkçe dil puanı veriyor. Uzun metinlerde doğruluk %75'e çıkıyor; düz metin, yer değiştirme ve Playfair neredeyse hatasız."],
  ["Bilinen bir kelime ipucu olursa ne oluyor?", "Metinde geçen 7 harflik bir kelimeyi biliyorsak, yerini bilmesek bile 30 harflik Vigenère'de başarı %65'ten %95'e çıkıyor. Yapay zekânın bir sonraki rolü bu olabilir: olası kelimeleri önermek; yanlış öneriler yine anahtarla elenir."],
  ["Gürültülü ya da farklı türde metinlerde çalışıyor mu?", "Evet. Şifreli metne %3 bozuk harf eklendiğinde yerine koyma %95 başarıda kalıyor. Eğitimde hiç görülmeyen eski edebî ve teknik metinlerde sütunlu yer değiştirme %88, Sezar, afin, Vigenère ve autokey %100 çözülüyor."],
  ["Derlem ne kadar büyük, nasıl ayırdınız?", "384 belge, yaklaşık 804 bin harf; beş alandan. Belgeleri eğitim, kalibrasyon, test ve alan dışı olarak belge düzeyinde ayırdık; kümeler arasında ortak belge yok."],
  ["Çözücü ne demek?", "Şifreyi anahtarı bilmeden çözen otomatik program; literatürde 'solver' deniyor. Bizimki Türkçe metinlerden öğrenilmiş bir dil modeliyle olası anahtarları deniyor ve Türkçeye en çok benzeyen sonucu seçiyor."],
  ["Neden Türkçe önemli?", "Türkçe eklemeli bir dil; harf istatistikleri İngilizceden çok farklı. İngilizce için geliştirilmiş araçlar Türkçede doğrudan çalışmıyor. Bu yüzden kendi Türkçe dil modelimizi, sözlüğümüzü ve biçimbilim puanımızı oluşturduk; 26 ve 29 harfli alfabeleri de karşılaştırdık."],
  ["Gerçek hayatta ne işe yarar?", "Tarihî belgelerdeki şifreli yazışmaların çözülmesinde, siber güvenlik eğitiminde ve yarışmalarında kullanılabilir. Daha genel olarak, yapay zekânın çıktısını dış bir matematiksel ölçütle doğrulama fikri, yapay zekâya güvenmenin zor olduğu başka alanlara da uygulanabilir: kod üretiminde testler, çeviride hizalama gibi."],
];
const parts = ["# Sunum konuşma metni (v2)", "",
  "Toplam süre: yaklaşık 10–12 dakika, canlı gösterim dahil. Önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.", "",
  "Terim: Sunumda \"çözücü\" diyoruz; İngilizce literatürdeki karşılığı \"solver\".", "",
  "Genel tavır: Sakin, emin ve hocaya hitap ederek konuşun. \"Ölçtük\", \"gösterdik\", \"doğruladık\" gibi fiiller kullanın.", "",
  "Slaytlar bilerek az sayı içeriyor; ayrıntılı sayılar soru gelirse diye aşağıdaki cevaplarda ve makalede. Hepsi `reports/v2_sonuclar.md` ile aynıdır.", "", "---", ""];
const speakers = { "Giriş ve problem": "1. konuşmacı, ~3 dk", "Fikir ve sistem": "2. konuşmacı, ~2 dk", "Altyapı": "3. konuşmacı, ~2 dk",
  "Sonuçlar": "3. konuşmacı, ~4 dk", "Kapanış": "4. konuşmacı, ~2 dk" };
let last = null;
notes.forEach(([t, sc, n], i) => {
  if (sc !== last) { parts.push(`## ${sc} (${speakers[sc]})`, ""); last = sc; }
  const title = t || (i === 0 ? "Kapak" : "Teşekkürler");
  parts.push(`### Slayt ${i + 1}: ${title}`, "");
  n.split("\n").forEach((l) => parts.push(l.trim() === "" ? ">" : (l.startsWith("(") ? l : "> " + l)));
  parts.push("");
});
parts.push("---", "", "## Olası sorular ve cevaplar", "");
QA.forEach(([q, a]) => parts.push(`**"${q}"**`, `> ${a}`, ""));

fs.writeFileSync(OUT_MD, parts.join("\n").replace(/\n>\n\n/g, "\n\n"), "utf8");
pres.writeFile({ fileName: OUT_PPTX }).then(() => console.log("yazıldı:", OUT_PPTX, "| slayt:", notes.length));
