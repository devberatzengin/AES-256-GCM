# ya abi benim anlamadığım bu projenin neresi özgün onu söyle sen bana

### Dürüst cevap: tek tek parçalar özgün değil. Özgünlük birleşim + Türkçeye uyarlama.

Özgün olmayan (standart, her yerde var):

Sezar/Vigenère/affine/Playfair/yer değiştirme kırma
Kasiski, Friedman, IoC, ki-kare
Benzetilmiş tavlama ile yerine koyma kırma (Jakobsen 1995)
AES-256-GCM, PBKDF2, bcrypt, Base64/JWT çözme
Rastgele orman, trigram dil modeli

Bunların hepsi literatürde ve hazır araçlarda (CrypTool, dcode.fr, hashcat) mevcut.

Asıl özgün kısım:

Şifre türünü ML ile tanıma + Türkçe istatistik. Çoğu araç "şifreyi sen seç" der. Burada 8 özellikli rastgele orman türü kendi buluyor, üstelik özellikler Türkçeye göre (A/İ en sık, ~%42 ünlü oranı). Bu birleşim hazır araçlarda yok.
Türkçe dil modeliyle yönlendirilen kırma. Asıl ölçülebilir katkı: Vigenère 50 harfte salt frekans analizi %0 → dil modeliyle %90. Çoğu araç İngilizce n-gram kullanır; kısa Türkçe metinde patlar.
Güven kalibrasyonu + reddetme. Lojistik regresyonla skoru olasılığa çevirip eşik (0,037) altını "çözülemedi" diye reddetme. Kesinlik %69,6 → %100. Normal kırıcılar her zaman bir cevap basar, yanlış bile olsa; "bilmiyorum" diyen kısım özgün.
Üç katmanın tek boru hattında birleşmesi: biçim tanıma → klasik+ML → modern (AES sözlük). Girdiye bakıp hangi katman olduğuna kendi karar veriyor.

Araştırma değeri olan tek cümle: "Kısa Türkçe metinde şifre türü 8 istatistikle %99 tanınır; Türkçe dil modeli Vigenère kırmayı %0'dan %90'a çıkarır." — bu ölçüm literatürde (Türkçe için) yok.

Yani: algoritmalar ödünç, Türkçeye uyarlama + tür tanıma + reddetme mekanizması + ölçümler sizin.