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

Çalışmamızın sorusu şu: **Yapay zekâ şifre çözmeye katkı sağlayabilir mi, ve katkısına nasıl güvenebiliriz?** Bunun için yapay zekânın her önerisini matematiksel olarak doğrulayan bir sistem geliştirdik ve 804 bin harflik bir Türkçe derlemde ölçtük.`, "KAPAK");
  T(s, CIPHER.join("\n"), { x: 0.6, y: 4.6, w: 12.1, h: 2.2, fontSize: 13, color: "4A4747", charSpacing: 2, fontFace: "Courier New" });
  T(s, "Türkçe klasik şifreler · Kriptanaliz · Büyük dil modelleri", { x: 0.6, y: 0.9, w: 10, h: 0.4, fontSize: 14, bold: true, color: PINK });
  T(s, "Yapay Zekâ Önerir, Anahtar Karar Verir", { x: 0.6, y: 1.55, w: 12, h: 0.9, fontSize: 44, bold: true, color: WHITE });
  T(s, "Türkçe klasik şifrelerin çözümünde büyük dil modeli önerilerinin anahtar tutarlılığıyla doğrulanması",
    { x: 0.6, y: 2.5, w: 11, h: 0.5, fontSize: 18, color: MUTED });
  T(s, "Mehmet Bozkurt · Berat Zengin · Murat Bayrak · Ebubekir Ömer Yeniçağ", { x: 0.6, y: 3.35, w: 11, h: 0.4, fontSize: 16, bold: true, color: WHITE });
  T(s, "Manisa Celal Bayar Üniversitesi · Yazılım Mühendisliği", { x: 0.6, y: 3.75, w: 11, h: 0.35, fontSize: 13, color: MUTED });
}
{
  const s = slide("Klasik şifre nedir, anahtar neden önemli?", `Önce kısaca klasik şifreden bahsedelim, çünkü sunum boyunca hep "anahtar" diyeceğiz.

Klasik şifre, harfleri bir kurala göre başka harflere çevirir. Kuralın gizli kısmı **anahtardır**. Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı tahmin etmek zorundadır.

Sistemimiz **dokuz türü** kapsıyor: düz metin, Sezar, afin, Vigenère, Beaufort, autokey, yerine koyma, sütunlu yer değiştirme ve Playfair. Örneğin yerine koymada olası anahtar sayısı 26 basamaklı bir sayı; hepsini denemek imkânsız.

Kritik nokta şu: **Anahtarın tek bir harfi yanlışsa, çözülen metnin bir kısmı da yanlış çıkar. Ama hata rastgele değil, anahtarın yapısını izler.** Yöntemimiz tam olarak bu özelliği kullanıyor.`);
  lead(s, "Anahtarı bilen metni bir saniyede geri çevirir; bilmeyen anahtarı aramak zorundadır.");
  const types = [["Sezar", "26 anahtar"], ["Afin", "312 anahtar"], ["Vigenère", "anahtar kelime"], ["Beaufort", "anahtar kelime"],
    ["Autokey", "metin kendini şifreler"], ["Yerine koyma", "26! ≈ 4·10²⁶"], ["Sütunlu yer değiştirme", "sütun sırası"], ["Playfair", "5×5 harf karesi"]];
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
  const s = slide("Yapay zekâ tek başına şifre çözemiyor", `Herkesin aklına ilk gelen şu: "ChatGPT'ye, Claude'a, Gemini'ye verelim, çözsün."

Biz bunu ölçtük.
- Ön çalışmamızda Claude Opus 5.5, 50 Türkçe şifreden yalnızca **3'ünü** çözdü.
- Bu çalışmada Gemini 3.8 Flash **40 şifrenin hiçbirini**, Gemini Flash-Lite **80 şifrenin hiçbirini** çözemedi.

Literatürde de aynı tablo var: CipherBank ölçümünde en iyi model Vigenère'de yalnızca %7,25 başarıya ulaşıyor.

Üstelik yapay zekâ "bilmiyorum" demiyor: **akıcı, inandırıcı ama tamamen uydurma bir Türkçe metin yazıyor.** Asıl tehlike bu.`);
  lead(s, "Aynı şifreleri doğrudan büyük dil modellerine verdik: akıcı ama uydurma Türkçe metinler yazdılar.");
  stat(s, 0.6, 2.3, 3.85, "3 / 50", "Claude Opus 5.5", "ön çalışma");
  stat(s, 4.72, 2.3, 3.85, "0 / 40", "Gemini 3.8 Flash", "zor sınır hücreleri");
  stat(s, 8.85, 2.3, 3.85, "0 / 80", "Gemini Flash-Lite", "zor sınır hücreleri");
  card(s, 0.6, 4.6, 12.1, 1.6);
  T(s, "Literatür de aynı yerde", { x: 0.9, y: 4.75, w: 6, h: 0.4, fontSize: 16, bold: true, color: WHITE });
  T(s, [{ text: "CipherBank (ACL 2025): ", options: { bold: true, color: PINK } }, { text: "en iyi model Vigenère'de %7,25.   ", options: {} },
    { text: "Maskey vd. (EMNLP 2025): ", options: { bold: true, color: PINK } }, { text: "klasik şifrelerde modeller zorlanıyor.", options: {} }],
    { x: 0.9, y: 5.2, w: 11.5, h: 0.8, fontSize: 15, color: LIGHT });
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
  const s = slide("Mevcut çalışmalar ve farkımız", `Bu fikrin daha önce yapılıp yapılmadığını araştırdık. Literatürde yapay zekâ şifre çözmede üç şekilde kullanılmış:

- **Şifreyi doğrudan yapay zekâya çözdürmek:** CipherBank ve Maskey ve arkadaşları. Sonuç başarısız.
- **Yapay zekâya şifre türünü tahmin ettirmek:** Bastian ve arkadaşları. Bu dar işte bile özel eğitilmiş modeller daha başarılı.
- **Yapay zekâyı süreci yöneten ajan yapmak:** Bu yıl Cryptologia'da yayımlanan DescryptTool. Yapay zekâya geniş yetki veriliyor.

**Biz tersini yaptık: Yapay zekâya en dar görevi verdik.** Yalnızca çözücünün hatalı çıktısına düzeltme öneriyor. Öneri sonuca doğrudan girmiyor; ondan anahtar hesaplanıyor ve tek bir anahtarla açıklanamıyorsa reddediliyor.

Türkçe tarafında da Dalkılıç'ın istatistikleri, Sabonchi ve Akay'ın, Erfidan'ın çalışmaları var; ama Türkçe şifrelerde yapay zekâyı doğrulanmış biçimde bir çözücüyle birleştiren bir çalışma bulamadık.`);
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
  const s = slide("Fikrimiz: Düzeltme sonuç değil, ipucu", `Fikrimizi tek cümleyle özetleyebiliriz: **Yapay zekânın düzeltmesi sonuç değil, ipucu.**

Dört adımda çalışıyor:
1. Çözücü şifreyi çözüyor; kısmen hatalı bir metin çıkıyor.
2. Yapay zekâ bu metni okuyup Türkçe olarak düzeltiyor.
3. Biz bu metni kullanıcıya vermiyoruz. Şunu soruyoruz: "Bu düzeltme doğruysa anahtar ne olmalı?" Anahtarı hesaplıyoruz ve **tutarlılığı** ölçüyoruz: düzeltilmiş harflerin kaçta kaçını tek bir anahtar açıklıyor?
4. Tutarlılık %70'in üstündeyse ve Türkçe dil puanı da artıyorsa şifreyi bu anahtarla **baştan** çözüyoruz.

**Son metni yapay zekâ değil, anahtar yazar.** İki faydası var: Yapay zekâ bazı harfleri kaçırsa bile anahtar doğruysa metnin tamamı düzelir. Yapay zekâ uydurursa tutarlı bir anahtar çıkmaz ve öneri reddedilir.`);
  const steps = [["01", "Çözücü şifreyi çözer"], ["02", "Yapay zekâ hatalı metni düzeltir"], ["03", "Düzeltmeden anahtar ve tutarlılık T hesaplanır"], ["04", "Kabul edilirse şifre bu anahtarla baştan çözülür"]];
  steps.forEach(([n, t], i) => {
    const x = 0.6 + i * 3.1, hot = i === 2;
    card(s, x, 2.0, 2.75, 1.8, hot ? PINK : CARD);
    T(s, n, { x: x + 0.25, y: 2.15, w: 1, h: 0.4, fontSize: 14, bold: true, color: hot ? WHITE : PINK });
    T(s, t, { x: x + 0.25, y: 2.6, w: 2.3, h: 1.05, fontSize: 17, bold: true, color: WHITE, valign: "top" });
    if (i < 3) T(s, "→", { x: x + 2.75, y: 2.6, w: 0.35, h: 0.5, fontSize: 22, color: MUTED, align: "center" });
  });
  card(s, 0.6, 4.25, 5.9, 1.25);
  T(s, [{ text: "Kabul kuralı  ", options: { bold: true, color: PINK } }, { text: "T ≥ 0,70  ve  ΔS > 0,04", options: { bold: true, color: WHITE } }],
    { x: 0.85, y: 4.35, w: 5.5, h: 0.5, fontSize: 17 });
  T(s, "ΔS: Türkçe dil puanı kazancı · eşikler ayrı kalibrasyon belgelerinde belirlendi.", { x: 0.85, y: 4.85, w: 5.5, h: 0.5, fontSize: 13, color: MUTED });
  card(s, 6.8, 4.25, 5.9, 1.25);
  T(s, "Metin değiştiyse yeni tur · en çok 3 tur", { x: 7.05, y: 4.35, w: 5.5, h: 0.5, fontSize: 17, bold: true, color: WHITE });
  T(s, "Her tur yeni bir öneri, yeni bir anahtar sınaması.", { x: 7.05, y: 4.85, w: 5.5, h: 0.5, fontSize: 13, color: MUTED });
  T(s, "Son metni yapay zekâ değil, anahtar yazar.", { x: 0.6, y: 5.85, w: 12.1, h: 0.6, fontSize: 24, bold: true, color: PINK });
}
{
  const s = slide("Sistem nasıl çalışıyor", `Sistemin tamamı beş adımdan oluşuyor ve hepsini Python ile sıfırdan yazdık.

- **Tür tanıma:** Kendi eğittiğimiz XGBoost modeli 17 istatistiksel özelliğe bakarak dokuz türden hangisi olduğunu tahmin ediyor. Rastgele orman, LightGBM ve derin öğrenme (1D-CNN) ile de karşılaştırdık.
- **Çözücü:** Türkçe metinlerden öğrenilmiş Kneser-Ney 5-gram dil modeli, sözlük kapsaması ve Türkçe biçimbilim puanıyla anahtarı arıyor; benzetimli tavlama kullanıyor.
- **Düzeltme:** Gemini 3.8 Flash, Gemini Flash-Lite ve bilgisayarımızda çalışan yerel modeller Qwen2.5 ve Gemma 2. Yöntem modele bağlı değil.
- **Doğrulama:** Anahtar tutarlılığı ve dil puanı.

Bir de web arayüzü geliştirdik: Açıklanabilir analiz paneli her kararı gerekçesiyle gösteriyor. Birazdan canlı göstereceğiz.`);
  const boxes = [["Tür tanıma", "XGBoost · 17 özellik\n9 şifre türü"], ["Çözücü", "Kneser-Ney 5-gram\n+ sözlük + biçimbilim"],
    ["Yapay zekâ düzeltmesi", "Gemini 3.8 Flash · Flash-Lite\nQwen2.5 · Gemma 2 (yerel)"], ["Anahtar doğrulama", "tutarlılık T ≥ 0,70\n+ dil puanı kazancı"], ["Çözüm", "anahtar + düz metin\n+ gerekçe"]];
  boxes.forEach(([h, d], i) => {
    const x = 0.6 + i * 2.48, hot = i === 2 || i === 3;
    card(s, x, 1.8, 2.2, 0.75, hot ? PINK : CARD2);
    T(s, h, { x, y: 1.8, w: 2.2, h: 0.75, fontSize: 15, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, d, { x: x - 0.05, y: 2.7, w: 2.3, h: 0.8, fontSize: 12, color: MUTED, align: "center" });
    if (i < 4) T(s, "→", { x: x + 2.2, y: 1.9, w: 0.28, h: 0.5, fontSize: 18, color: MUTED, align: "center" });
  });
  T(s, "Kullanılan teknolojiler", { x: 0.6, y: 4.0, w: 6, h: 0.4, fontSize: 14, bold: true, color: PINK });
  const chips = ["Python 3.12", "NumPy", "scikit-learn", "XGBoost", "LightGBM", "PyTorch", "SHAP", "Flask", "Gemini API", "Ollama", "pytest", "Docker"];
  chips.forEach((c, i) => chip(s, 0.6 + (i % 6) * 2.05, 4.5 + Math.floor(i / 6) * 0.6, 1.85, c, false));
  T(s, "Tek komutla yeniden üretilebilir: scripts/reproduce.py · otomatik testler · CI", { x: 0.6, y: 5.85, w: 12.1, h: 0.45, fontSize: 15, color: LIGHT });
}

// ======================================================================== 3. ALTYAPI
sec("Altyapı ve çözücü");
{
  const s = slide("804 bin harflik Türkçe derlem", `Ölçümlerin güvenilir olması için önce veriyi sağlamlaştırdık.

Vikipedi, Vikihaber ve Vikikaynak'tan **384 belge, yaklaşık 804 bin harf** topladık; ansiklopedi, edebiyat, haber, tarih ve teknik olmak üzere beş alandan. Bu, ön çalışmadaki 15 KB'lık tek dosyanın kat kat üstünde.

En önemlisi: Veriyi **belge düzeyinde** eğitim, kalibrasyon ve test olarak ayırdık. Aynı belgeden hem eğitimde hem testte parça yok. Sızıntı denetiminde kümeler arasında ortak belge **sıfır** çıktı.

Bir de hiç eğitimde kullanılmayan **alan dışı** bir küme ayırdık: eski edebî Türkçe ve teknik metinler. Sistemi görmediği türden metinlerde de sınadık.`);
  stat(s, 0.6, 1.6, 2.85, "384", "belge", "Vikipedi · Vikihaber · Vikikaynak");
  stat(s, 3.68, 1.6, 2.85, "804 bin", "harf", "5 alan");
  stat(s, 6.76, 1.6, 2.85, "0", "sızıntı", "belge düzeyinde ayrım");
  stat(s, 9.84, 1.6, 2.86, "4", "ayrı küme", "eğitim · kalibrasyon · test · alan dışı");
  const rows = [["Küme", "Belge", "Harf", "Kullanım"], ["Eğitim", "250", "515 bin", "dil modeli, sözlük, sınıflandırıcı"],
    ["Kalibrasyon", "36", "80 bin", "kabul kuralı ve ağırlıklar"], ["Test", "71", "162 bin", "raporlanan bütün sonuçlar"], ["Alan dışı", "27", "47 bin", "genelleme denemesi"]];
  s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || j === 0, color: i === 0 ? MUTED : (j === 0 ? WHITE : LIGHT),
    fill: { color: i === 0 ? BG : CARD }, align: j === 1 || j === 2 ? "center" : "left" } }))),
  { x: 0.6, y: 3.9, w: 12.1, colW: [2.6, 1.6, 2.0, 5.9], fontFace: FONT, fontSize: 15, rowH: 0.46, border: { type: "solid", pt: 1, color: BG }, valign: "middle", margin: [0, 0.15, 0, 0.15] });
}
{
  const s = slide("Çözücü 10 kat güçlendi", `Sistemin temelindeki çözücüyü baştan geliştirdik ve her bileşenin katkısını tek tek ölçtük. Her hücrede 50 test metni var.

Grafikte yerine koyma şifresi görülüyor. Gri çizgi ilk sürümdeki trigram çözücü, pembe çizgi bugünkü çözücü.
- **150 harflik metinlerde başarı %8'den %86'ya çıktı; yani yaklaşık 10 kat.**
- 200 harfte %28'den %94'e.

Diğer türlerde de büyük kazanç var: Playfair 400 harfte %44'ten %70'e, uzun anahtarlı Vigenère'de %78'den %98'e, sütunlu yer değiştirmede %76'dan %96'ya, afin şifresinde %100.

Kazancın büyük kısmı Kneser-Ney 5-gram dil modelinden geliyor; dil modelinin belirsizliği harf başına 0,72 bit azaldı.`);
  const lens = ["60", "80", "100", "150", "200"];
  s.addChart(pres.charts.LINE, [
    { name: "İlk sürüm (trigram)", labels: lens, values: [4, 2, 4, 8, 28] },
    { name: "Bu çalışma (5-gram + sözlük + biçimbilim)", labels: lens, values: [30, 44, 58, 86, 94] }],
  { x: 0.6, y: 1.5, w: 7.2, h: 4.9, chartColors: [GRAY, PINK], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 9,
    showLegend: true, legendPos: "b", legendColor: LIGHT, legendFontSize: 12, legendFontFace: FONT,
    showTitle: true, title: "Yerine koyma: başarı oranı (%) / metin uzunluğu (harf)", titleColor: WHITE, titleFontSize: 14, titleFontFace: FONT,
    catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, catAxisLabelFontFace: FONT, valAxisLabelFontFace: FONT,
    valAxisMaxVal: 100, valAxisMinVal: 0, valAxisMajorUnit: 20, valGridLine: { color: "4A4747", size: 1 }, catGridLine: { style: "none" },
    catAxisLineColor: DARKGRAY, valAxisLineShow: false,
    showValue: true, dataLabelPosition: "t", dataLabelColor: WHITE, dataLabelFontSize: 11, dataLabelFontFace: FONT });
  const callouts = [["%8 → %86", "Yerine koyma, 150 harf"], ["%44 → %70", "Playfair, 400 harf"], ["%78 → %98", "Vigenère, uzun anahtar"]];
  callouts.forEach(([b, l], i) => {
    const y = 1.55 + i * 1.62;
    card(s, 8.15, y, 4.55, 1.42);
    T(s, b, { x: 8.4, y: y + 0.12, w: 4.1, h: 0.75, fontSize: 34, bold: true, color: i === 0 ? PINK : WHITE });
    T(s, l, { x: 8.4, y: y + 0.88, w: 4.1, h: 0.4, fontSize: 14, color: MUTED });
  });
}
{
  const s = slide("Şifre türü tanıma: dört model, dokuz tür", `Gerçek hayatta şifrenin türünü de bilmiyoruz. Bunun için dört farklı makine öğrenmesi modelini karşılaştırdık.

Değerlendirmeyi sıkı yaptık: Aynı belgeden gelen örnekler eğitim ve doğrulamaya bölünmesin diye **belge gruplu çapraz doğrulama** kullandık; nihai sonuç ayrı test belgelerinde.

- XGBoost dokuz sınıfta **%68,1**, uzun metinlerde **%74,9** doğruluğa ulaştı.
- Düz metin, sütunlu yer değiştirme ve Playfair neredeyse hatasız ayrılıyor (F1 0,92–1,00).
- Karışan türler, harf sıklığını aynı biçimde koruyan şifreler: Sezar, afin ve yerine koyma. Ama bu sorun değil, çünkü sistem en olası üç türü ve bütün tek alfabelileri birlikte deniyor; kararı dil puanı veriyor.

Açıklanabilirlik analizi de yaptık: SHAP ve özellik grubu ablasyonu. En önemli özellik grubu indis çakışması (IoC); çıkarılınca doğruluk 5 puan düşüyor.`);
  s.addChart(pres.charts.BAR, [{ name: "Test doğruluğu (%)", labels: ["XGBoost", "LightGBM", "Rastgele orman", "1D-CNN"], values: [68.1, 67.9, 66.6, 58.9] }],
    { x: 0.6, y: 1.5, w: 6.6, h: 4.9, barDir: "col", chartColors: [PINK, DARKGRAY, DARKGRAY, DARKGRAY], invertedColors: [PINK],
      showTitle: true, title: "9 sınıf, test belgelerinde doğruluk (%)", titleColor: WHITE, titleFontSize: 14, titleFontFace: FONT, showLegend: false,
      catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, catAxisLabelFontFace: FONT, valAxisLabelFontFace: FONT,
      valAxisMaxVal: 100, valAxisMinVal: 0, valAxisMajorUnit: 20, valGridLine: { color: "4A4747", size: 1 }, catGridLine: { style: "none" }, catAxisLineColor: DARKGRAY, valAxisLineShow: false,
      showValue: true, dataLabelPosition: "outEnd", dataLabelColor: WHITE, dataLabelFontSize: 13, dataLabelFontFace: FONT, dataLabelFormatCode: "0.0", barGapWidthPct: 60 });
  const pts = [["%74,9", "uzun metinlerde doğruluk (XGBoost)"], ["0,92–1,00", "F1: düz metin, yer değiştirme, Playfair"], ["−5,1 puan", "IoC grubu çıkarılınca (ablasyon)"]];
  pts.forEach(([b, l], i) => {
    const y = 1.55 + i * 1.62;
    card(s, 7.55, y, 5.15, 1.42);
    T(s, b, { x: 7.8, y: y + 0.12, w: 4.7, h: 0.75, fontSize: 32, bold: true, color: i === 0 ? PINK : WHITE });
    T(s, l, { x: 7.8, y: y + 0.88, w: 4.7, h: 0.4, fontSize: 14, color: MUTED });
  });
}

// ======================================================================== 4. SONUÇLAR
sec("Sonuçlar");
{
  const s = slide("Uydurma düzeltmeler nasıl yakalanıyor", `Şimdi en kritik soruya geliyoruz: **Yapay zekâ uydurursa ne olur?**

Bunu varsayımla değil, **gerçek halüsinasyonlarla** ölçtük. Kalibrasyon belgelerinde altı şifre türünde, kasıtlı olarak bozulmuş başlangıç çözümleri verdik ve modellerin gerçek düzeltme önerilerini topladık. Model başına 216 istem.

Grafikte her nokta bir öneri:
- Soldaki kırmızı noktalar **uydurmalar**: Tutarlılıkları hiçbir zaman **0,61'in** üstüne çıkmıyor.
- Sağdaki yeşil noktalar **yardım eden gerçek düzeltmeler**: Hepsi **0,70 ve üstünde**.

Arada net bir boşluk var; eşiği bu yüzden 0,70 koyduk. Ortadaki turuncu noktalar doğru metne çok yakın küçük bozulmalar; onları da ikinci koşul olan dil puanı yakalıyor.

Bu eşiği belirlerken test verisine hiç dokunmadık.`);
  card(s, 0.6, 1.5, 7.3, 4.95, WHITE);
  s.addImage({ path: FIG("sekil3_tutarlilik.png"), x: 0.8, y: 1.6, w: 6.9, h: 4.75, sizing: { type: "contain", w: 6.9, h: 4.75 } });
  stat(s, 8.2, 1.5, 4.5, "≤ 0,61", "uydurmaların tutarlılığı", "18 gerçek halüsinasyon", WHITE);
  stat(s, 8.2, 3.62, 4.5, "≥ 0,70", "yardım eden düzeltmeler", "70 gerçek düzeltme");
  T(s, "Eşik ayrı kalibrasyon belgelerinde seçildi; test verisi kullanılmadı.", { x: 8.2, y: 5.75, w: 4.5, h: 0.7, fontSize: 13, color: MUTED });
}
{
  const s = slide("Ana sonuç: 0 uydurma, 0 bozulma, 13 kurtarılan metin", `Bizce en önemli sonuç bu slaytta.

Kalibrasyonda belirlediğimiz kuralı hiç görmediği **test belgelerinde** sınadık:
- Kabul edilen **uydurma sayısı: sıfır.**
- Bozulan **doğru metin sayısı: sıfır.**
- Kısmen doğru **13 çözüm, %90 doğruluk sınırının üstüne çıkarıldı**, yani kurtarıldı.
- Toplamda **235 harf** düzeltildi.

Bu neden önemli? Yapay zekâyı bir sisteme eklemenin en büyük riski, doğru olanı da bozması. Doğrulama adımımız sayesinde bu hiç yaşanmadı: **Yapay zekâ ya yardım etti ya da hiç dokunmadı.**

Kabul edilen önerilerin %70'i gerçekten iyileştiren öneriler; iyileştiren önerilerin de %84'ünü yakaladık.`);
  stat(s, 0.6, 1.6, 2.85, "0", "uydurma kabul edildi", "test belgeleri");
  stat(s, 3.68, 1.6, 2.85, "0", "doğru metin bozuldu", "test belgeleri");
  stat(s, 6.76, 1.6, 2.85, "13", "metin kurtarıldı", "%90 doğruluğun üstüne", WHITE);
  stat(s, 9.84, 1.6, 2.86, "235", "harf düzeltildi", "kaybedilen: 18,8", WHITE);
  card(s, 0.6, 3.95, 12.1, 1.2, "4A1E33");
  T(s, [{ text: "Yapay zekâ ya yardım etti ya da hiç dokunmadı.", options: { bold: true, color: WHITE, breakLine: true } },
    { text: "Kesinlik 0,70 · duyarlılık 0,84 · kural kalibrasyonda seçildi, test belgelerinde doğrulandı.", options: { color: LIGHT, fontSize: 14 } }],
  { x: 0.9, y: 4.0, w: 11.5, h: 1.1, fontSize: 20, valign: "middle" });
  T(s, "Modeller: Gemini 3.8 Flash, Gemini Flash-Lite, Qwen2.5-3B, Gemma 2-2B · model başına 108 test istemi", { x: 0.6, y: 5.45, w: 12.1, h: 0.4, fontSize: 13, color: MUTED });
}
{
  const s = slide("Neden iki koşul? Kural karşılaştırması", `Kuralın neden iki koşuldan oluştuğunu bu tablo gösteriyor. Hepsi test belgelerinde.

- Eşiği düşük tutarsak (0,30) daha çok metin kurtarıyoruz, ama **üç uydurma** içeri giriyor ve **üç doğru metin** bozuluyor.
- Eşiği 0,70'e çıkarınca uydurmalar tamamen eleniyor; ama doğru metne çok yakın küçük bozulmalar hâlâ geçebiliyor.
- İkinci koşul olan dil puanı kazancını ekleyince bozulan doğru metin de **sıfıra** iniyor, kurtarılan 13 metin korunuyor ve kesinlik en yükseğe çıkıyor.

Yani iki koşul birbirini tamamlıyor: Tutarlılık uydurmaları, dil puanı küçük bozulmaları yakalıyor.`);
  const rows = [["Kural", "Kabul", "Kesinlik", "Kabul edilen uydurma", "Bozulan doğru metin", "Kurtarılan metin"],
    ["T ≥ 0,30", "37", "0,65", "3", "3", "16"], ["T ≥ 0,70", "34", "0,62", "0", "3", "13"], ["T ≥ 0,70 ve ΔS > 0,04", "30", "0,70", "0", "0", "13"]];
  s.addTable(rows.map((r, i) => r.map((c, j) => ({ text: c, options: { bold: i === 0 || i === 3 || j === 0,
    color: i === 3 ? WHITE : (i === 0 ? MUTED : LIGHT), fill: { color: i === 3 ? PINK : (i === 0 ? BG : CARD) }, align: j === 0 ? "left" : "center" } }))),
  { x: 0.6, y: 1.7, w: 12.1, colW: [3.1, 1.3, 1.5, 2.1, 2.1, 2.0], fontFace: FONT, fontSize: 16, rowH: 0.7, border: { type: "solid", pt: 1, color: BG }, valign: "middle", margin: [0, 0.15, 0, 0.15] });
  card(s, 0.6, 4.85, 5.9, 1.35);
  T(s, [{ text: "Tutarlılık T", options: { bold: true, color: PINK, breakLine: true } }, { text: "uydurmaları eler", options: { color: WHITE } }], { x: 0.9, y: 4.95, w: 5.4, h: 1.15, fontSize: 20, valign: "middle" });
  card(s, 6.8, 4.85, 5.9, 1.35);
  T(s, [{ text: "Dil puanı kazancı ΔS", options: { bold: true, color: PINK, breakLine: true } }, { text: "küçük bozulmaları eler", options: { color: WHITE } }], { x: 7.1, y: 4.95, w: 5.4, h: 1.15, fontSize: 20, valign: "middle" });
}
{
  const s = slide("En zor durumda bile güvenli", `Son olarak sistemi en zor koşulda sınadık: Güçlü çözücünün yalnızca %25–60 başarabildiği **zor sınır** hücreleri. Kısa yerine koyma, 30 harflik Vigenère ve 300 harflik Playfair. Şifre türü de bilinmiyor.

- Yapay zekâ tek başına: Flash-Lite **80'de 0**, 3.8 Flash **40'ta 0.**
- Çözücü + doğrulanmış yapay zekâ döngüsü: Çözücünün çözdüğü şifrelerin **hiçbirini kaybetmedi.** Eşleştirilmiş McNemar testinde kaybedilen örnek sayısı **sıfır.**

Bu, sistemin en önemli güvenlik özelliğini gösteriyor: Yapay zekâ en zorlandığı yerde bile doğrulayıcı sayesinde zarar veremiyor. Doğrulamasız bir sistemde bu metinlerin yerine yapay zekânın uydurduğu akıcı metinler geçecekti.

Bu hücrelerde yapay zekânın katkısını artırmak, sonraki çalışmamızın konusu; özellikle bilinen kelime ipucuyla birleştirmek. Bir sonraki slaytta onun ne kadar etkili olduğunu göreceksiniz.`);
  s.addChart(pres.charts.BAR, [{ name: "Çözülen şifre", labels: ["Yapay zekâ tek başına", "Çözücü", "Çözücü + doğrulanmış yapay zekâ"], values: [0, 33, 33] }],
    { x: 0.6, y: 1.5, w: 6.9, h: 4.9, barDir: "col", chartColors: [DARKGRAY, GRAY, PINK], invertedColors: [PINK],
      showTitle: true, title: "Zor sınır hücreleri: 80 şifrede çözülen (Flash-Lite)", titleColor: WHITE, titleFontSize: 14, titleFontFace: FONT, showLegend: false,
      catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontSize: 12, valAxisLabelFontSize: 12, catAxisLabelFontFace: FONT, valAxisLabelFontFace: FONT,
      valAxisMaxVal: 40, valAxisMinVal: 0, valAxisMajorUnit: 10, valGridLine: { color: "4A4747", size: 1 }, catGridLine: { style: "none" }, catAxisLineColor: DARKGRAY, valAxisLineShow: false,
      showValue: true, dataLabelPosition: "outEnd", dataLabelColor: WHITE, dataLabelFontSize: 14, dataLabelFontFace: FONT, barGapWidthPct: 60 });
  stat(s, 7.85, 1.5, 4.85, "0", "kaybedilen çözüm", "McNemar b₁₀ = 0 · iki modelde de");
  stat(s, 7.85, 3.62, 4.85, "0 / 120", "yapay zekâ tek başına", "Flash-Lite 0/80 · 3.8 Flash 0/40", WHITE);
  T(s, "Doğrulayıcı olmasaydı bu şifrelerin yerine uydurma metinler geçecekti.", { x: 7.85, y: 5.75, w: 4.85, h: 0.7, fontSize: 13, color: MUTED });
}
{
  const s = slide("Bilinen kelime, gürültü ve görülmemiş metin", `Sistemi gerçek hayata yakın senaryolarda da sınadık. Her hücrede 20 test metni.

- **Bilinen kelime (crib):** Metinde geçen 7 harflik bir kelimeyi biliyorsak, konumunu bilmesek bile 30 harflik Vigenère'de başarı **%65'ten %95'e**, kısa yerine koymada **%45'ten %60'a** çıkıyor. Yapay zekânın bir sonraki rolü tam olarak bu: olası kelimeleri önermek; yanlış öneriler yine anahtarla elenecek.
- **Gürültü:** Şifreli metne %3 bozuk harf eklendiğinde yerine koyma **%95** başarıda kalıyor.
- **Alan dışı metin:** Sütunlu yer değiştirme, eğitimde hiç görülmeyen eski edebî ve teknik metinlerde **%88**; Sezar, afin, Vigenère ve autokey **%100.**

Ayrıca 26 ve 29 harfli Türkçe alfabeyi karşılaştırdık; 26 harfli katlanmış alfabe kısa metinlerde daha başarılı, çünkü anahtar uzayı daha küçük.`);
  const cards = [["Bilinen kelime (crib)", "%65 → %95", "Vigenère, 30 harf · 7 harflik kelime, konumu bilinmiyor"],
    ["Gürültülü şifre", "%95", "Yerine koyma, 200 harf · %3 bozuk harf"],
    ["Görülmemiş metin türü", "%88", "Sütunlu yer değiştirme · eski edebî ve teknik metin"]];
  cards.forEach(([h, b, d], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.6, 3.85, 3.6, i === 0 ? "4A1E33" : CARD);
    T(s, h, { x: x + 0.25, y: 1.8, w: 3.4, h: 0.45, fontSize: 17, bold: true, color: WHITE });
    T(s, b, { x: x + 0.25, y: 2.45, w: 3.4, h: 1.1, fontSize: 40, bold: true, color: PINK });
    T(s, d, { x: x + 0.25, y: 3.75, w: 3.4, h: 1.2, fontSize: 14, color: MUTED });
  });
  T(s, "Sezar, afin, Vigenère ve autokey alan dışı metinlerde de %100 · Kısa yerine koymada crib ile %45 → %60", { x: 0.6, y: 5.5, w: 12.1, h: 0.45, fontSize: 15, color: LIGHT });
}
{
  const s = slide("Canlı gösterim: Açıklanabilir analiz paneli", `İzninizle bunu canlı olarak gösterelim.

(Önceden terminalde "python run.py" çalışmış ve tarayıcıda http://localhost:5000 açık olsun.)

1. "Analiz paneli" sekmesine geçin.
2. Örnek türü olarak "Yerine koyma", uzunluk olarak 150 seçin ve **"Test belgesinden örnek"** düğmesine basın. Bu metin sistemin eğitiminde hiç görmediği bir belgeden geliyor.
3. **"Analiz et"** düğmesine basın.

Anlatın:
- Birinci bölümde dört modelin tür olasılıkları görülüyor.
- İkinci bölümde çözücünün ilk çıktısı; koyu zeminli harfler çözücünün emin olmadığı harfler.
- Üçüncü bölümde her yapay zekâ turu: önerilen düzeltme, ondan türetilen anahtar, tutarlılık T, eşik çizgisi ve kabul veya ret gerekçesi.

"Gördüğünüz gibi kararı yapay zekâ değil anahtar veriyor; ret durumunda da gerekçesi yazıyor."

Yedek plan: İnternet ya da Gemini cevap vermezse LLM menüsünden demo modunu seçin ya da sakin kalıp "Canlı bağlantıda gecikme var, provada aldığımız sonucu göstereyim" deyin ve önceden aldığınız ekran görüntüsüne geçin.`);
  const steps = [["1", "Tür olasılıkları", "Dört sınıflandırıcının dokuz türe verdiği olasılıklar"],
    ["2", "Çözücünün ilk çıktısı", "Harf başına güven: emin olunmayan harfler vurgulanır"],
    ["3", "Yapay zekâ turları", "Öneri, türetilen anahtar, tutarlılık T, eşik ve kabul/ret gerekçesi"]];
  steps.forEach(([n, h, d], i) => {
    const y = 1.6 + i * 1.45;
    s.addShape(pres.shapes.OVAL, { x: 0.6, y: y + 0.15, w: 0.8, h: 0.8, fill: { color: PINK }, line: { color: PINK } });
    T(s, n, { x: 0.6, y: y + 0.15, w: 0.8, h: 0.8, fontSize: 26, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, h, { x: 1.7, y: y + 0.1, w: 5.2, h: 0.45, fontSize: 20, bold: true, color: WHITE });
    T(s, d, { x: 1.7, y: y + 0.55, w: 5.2, h: 0.6, fontSize: 14, color: MUTED });
  });
  card(s, 7.3, 1.6, 5.4, 4.2);
  T(s, "Gösterim adımları", { x: 7.6, y: 1.8, w: 4.8, h: 0.45, fontSize: 18, bold: true, color: PINK });
  const demo = ["python run.py → localhost:5000", "“Analiz paneli” sekmesi", "Yerine koyma · 150 harf", "“Test belgesinden örnek”", "“Analiz et”"];
  T(s, demo.map((t, i) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < demo.length - 1 } })),
  { x: 7.6, y: 2.35, w: 4.8, h: 3.2, fontSize: 16, color: LIGHT, paraSpaceAfter: 8, valign: "top" });
  T(s, "Örnekler sistemin eğitiminde hiç kullanılmamış belgelerden gelir.", { x: 0.6, y: 6.05, w: 12.1, h: 0.4, fontSize: 14, color: GRAY });
}

// ======================================================================== 5. KAPANIŞ
sec("Kapanış");
{
  const s = slide("Katkılarımız ve sonraki adımlar", `Toparlayalım. Çalışmamızın dört katkısı var:
1. Yapay zekânın her önerisini **anahtar tutarlılığıyla doğrulayan** bir düzeltme döngüsü; dokuz şifre türünün tamamı için.
2. Kabul kuralının **gerçek halüsinasyonlarla** kalibre edilmesi ve ayrı test belgelerinde doğrulanması: sıfır uydurma, sıfır bozulma, 13 kurtarılan metin.
3. Belge düzeyinde ayrılmış **804 bin harflik Türkçe derlem** ve çözücüyü yaklaşık 10 kat güçlendiren Kneser-Ney + sözlük + biçimbilim puanlaması.
4. Bütün sonuçların tek komutla yeniden üretilebildiği, testli bir kod tabanı ve açıklanabilir web paneli.

Sonraki adımlar: Deneyleri daha büyük örneklemlerle ve daha güçlü modellerle tekrarlamak; yapay zekânın olası kelime önerilerini crib saldırısıyla birleştirmek; zaman sınırlı çözücülerle döngünün hız-başarı dengesini ölçmek; ve tarihî Türkçe şifreli belgeler üzerinde denemek.

Bu sonuçlardan bir de makale hazırladık.`);
  const k = [["Doğrulanmış düzeltme döngüsü", "9 şifre türünün tamamında anahtar tutarlılığı"], ["Gerçek halüsinasyonla kalibrasyon", "0 uydurma · 0 bozulma · 13 kurtarılan metin"],
    ["Türkçe derlem ve güçlü çözücü", "804 bin harf · yerine koymada %8 → %86"], ["Yeniden üretilebilir sistem", "tek komut · otomatik testler · açıklanabilir panel"]];
  k.forEach(([h, d], i) => {
    const x = 0.6 + (i % 2) * 6.1, y = 1.55 + Math.floor(i / 2) * 1.5;
    card(s, x, y, 5.9, 1.3);
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.35, w: 0.6, h: 0.6, fill: { color: PINK }, line: { color: PINK } });
    T(s, String(i + 1), { x: x + 0.25, y: y + 0.35, w: 0.6, h: 0.6, fontSize: 18, bold: true, color: WHITE, align: "center", valign: "middle" });
    T(s, h, { x: x + 1.1, y: y + 0.2, w: 4.6, h: 0.45, fontSize: 17, bold: true, color: WHITE });
    T(s, d, { x: x + 1.1, y: y + 0.68, w: 4.6, h: 0.4, fontSize: 14, color: MUTED });
  });
  T(s, "Sonraki adımlar", { x: 0.6, y: 4.75, w: 6, h: 0.4, fontSize: 16, bold: true, color: PINK });
  ["Daha büyük örneklem, daha güçlü modeller", "Yapay zekâ kelime önerir → crib saldırısı", "Tarihî Türkçe şifreli belgeler"].forEach((t, i) =>
    chip(s, 0.6 + i * 4.1, 5.25, 3.85, t, false));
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
  const s = slide("", `Özetle: Yapay zekâ tek başına Türkçe şifreleri çözemiyor ve uyduruyor. Ama **her önerisi anahtarla doğrulandığında**, test belgelerinde **hiçbir uydurmayı kabul etmeden ve hiçbir doğru metni bozmadan 13 metni kurtarıyor.** Altındaki çözücü de yerine koymada başarıyı %8'den %86'ya taşıyor.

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
  ["Ön çalışmada %52'den %70'e demiştiniz; şimdi neden o sayıyı göstermiyorsunuz?", "Hocam, ön çalışmada derlem 15 KB'lık tek bir dosyaydı ve test pencereleri eğitim metniyle örtüşüyordu. Bu yüzden o sayıyı doğrudan karşılaştırılabilir saymıyoruz. Bu sürümde veriyi belge düzeyinde ayırdık, sızıntı sıfır; bütün sonuçlar hiç görülmemiş test belgelerinde. Makalede de bunu açıkça yazdık."],
  ["Örneklem küçük değil mi?", "Çözücü deneylerinde hücre başına 50, yapay zekâ deneylerinde 20 örnek kullandık; güven aralıklarını raporladık. Kabul kuralının güvenlik sonucu ise model başına 108 test istemine dayanıyor. Daha büyük örneklem sonraki adımlarımız arasında."],
  ["Neden Gemini? Neden Claude ya da ChatGPT değil?", "Yöntem modele bağlı değil; doğrulama adımı her modelde aynı çalışıyor. Kodda Claude, OpenAI uyumlu ve yerel model sağlayıcıları da var. Gemini'yi maliyet ve erişim nedeniyle seçtik; bütün deneylerin API maliyeti yaklaşık 3,6 dolar. Bilgisayarımızda çalışan iki yerel modeli de, Qwen2.5 ve Gemma 2, kalibrasyonda kullandık."],
  ["%70 eşiğini neye göre seçtiniz?", "Ayrı bir kalibrasyon kümesinde, gerçek yapay zekâ çıktılarıyla. Uydurmalar en fazla 0,61'e çıkıyor, yardım eden düzeltmelerin hepsi 0,70 ve üstünde. Eşiği bu boşluğa koyduk ve test verisini bu ayarda hiç kullanmadık."],
  ["Tür tanıma doğruluğu %68; bu düşük değil mi?", "Dokuz sınıf var ve bunların bazıları, Sezar, afin ve yerine koyma, harf sıklığını aynı şekilde koruduğu için istatistiksel olarak ayırt edilemiyor. Sistem bu yüzden tek tahmine güvenmiyor: en olası üç türü ve bütün tek alfabeli türleri birlikte deniyor, kararı Türkçe dil puanı veriyor. Uzun metinlerde doğruluk %75'e çıkıyor; düz metin, yer değiştirme ve Playfair neredeyse hatasız."],
  ["Çözücü ne demek?", "Şifreyi anahtarı bilmeden çözen otomatik program; literatürde 'solver' deniyor. Bizimki Türkçe metinlerden öğrenilmiş bir dil modeliyle olası anahtarları deniyor ve Türkçeye en çok benzeyen sonucu seçiyor."],
  ["Neden Türkçe önemli?", "Türkçe eklemeli bir dil; harf istatistikleri İngilizceden çok farklı. İngilizce için geliştirilmiş araçlar Türkçede doğrudan çalışmıyor. Bu yüzden kendi Türkçe dil modelimizi, sözlüğümüzü ve biçimbilim puanımızı oluşturduk; 26 ve 29 harfli alfabeleri de karşılaştırdık."],
  ["Gerçek hayatta ne işe yarar?", "Tarihî belgelerdeki şifreli yazışmaların çözülmesinde, siber güvenlik eğitiminde ve yarışmalarında kullanılabilir. Daha genel olarak, yapay zekânın çıktısını dış bir matematiksel ölçütle doğrulama fikri, yapay zekâya güvenmenin zor olduğu başka alanlara da uygulanabilir: kod üretiminde testler, çeviride hizalama gibi."],
];
const parts = ["# Sunum konuşma metni (v2)", "",
  "Toplam süre: yaklaşık 14–16 dakika, canlı gösterim dahil. Önerilen bölüşüm her bölümün başında yazıyor; istediğiniz gibi değiştirebilirsiniz.", "",
  "Terim: Sunumda \"çözücü\" diyoruz; İngilizce literatürdeki karşılığı \"solver\".", "",
  "Genel tavır: Sakin, emin ve hocaya hitap ederek konuşun. \"Ölçtük\", \"gösterdik\", \"doğruladık\" gibi fiiller kullanın.", "",
  "Bütün sayılar `reports/v2_sonuclar.md` ve makaledeki tablolarla aynıdır.", "", "---", ""];
const speakers = { "Giriş ve problem": "1. konuşmacı, ~3 dk", "Fikir ve sistem": "2. konuşmacı, ~3 dk", "Altyapı ve çözücü": "3. konuşmacı, ~3 dk",
  "Sonuçlar": "4. konuşmacı, ~5 dk", "Kapanış": "4. konuşmacı, ~1 dk" };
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
