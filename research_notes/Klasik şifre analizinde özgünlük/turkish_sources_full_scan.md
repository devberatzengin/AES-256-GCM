# Turkish academic sources on classical cryptanalysis, cipher identification and automatic decryption of Turkish text (full scan, Dec 2026)

Scope: Turkish venues (DergiPark, YÖK Ulusal Tez Merkezi via its public mirror tezara.org, Turkish conferences such as ELECO and ADVIS, IATS and ISMSIT) and Turkish authors who published abroad. Primary PDFs were downloaded and text-extracted where possible. Where only an abstract was available, this is stated.

## Q1. Does any Turkish work already do cipher-TYPE identification on (Turkish) ciphertext?

### Takeaway
Only two Turkish works attempt to identify the cipher type, and both are weak precedents. (1) Türk & Şamlı (2020, Uludağ Univ. J. Eng.) trained a tiny MLP to label plain/shift/substitution/affine/Vigenère. It worked on digit-domain data (0–9), not Turkish letters, and its input included the plaintext as well as the ciphertext. (2) Arda, Buluş & Yerlikaya (Trakya, ca. 2004–2005) gave a manual decision rule: compare the ciphertext's letter distribution and IC with Turkish values to separate transposition, monoalphabetic substitution and polyalphabetic substitution. No Turkish work does ciphertext-only, multi-family (incl. Playfair and columnar) ML identification on Turkish-letter text. None evaluates by text length, and none has calibration or abstention.

### Cited Findings
- **Türk, S. & Şamlı, R. (2020).** "Yapay Sinir Ağları ile Klasik Kriptografi Algoritmalarının Şifreli Veriler Üzerinden Sınıflandırılması" (Classification of classical cryptography algorithms through encrypted data using ANNs). *Uludağ Üniversitesi Mühendislik Fakültesi Dergisi* 25(2), 651–?, DOI 10.17482/uumfd.695128. It is part of Türk's 2017 İstanbul Univ. MSc thesis and was supported by TÜBİTAK 118E682. — [DergiPark article page](https://dergipark.org.tr/tr/pub/uumfd/article/695128); [PDF](https://dergipark.org.tr/en/download/article-file/984367)
  - Classes: 1 = plaintext, 2 = shift, 3 = substitution, 4 = affine, 5 = Vigenère. Data are integers 0–9, and "any symbol, letter, space, newline, punctuation is ignored". Affine keys are a ∈ {1,3,7,9}. — [PDF](https://dergipark.org.tr/en/download/article-file/984367)
  - Input: two features, "the numeric equivalents of the characters in the ciphertext and the plaintext". So this is not ciphertext-only. — [PDF](https://dergipark.org.tr/en/download/article-file/984367)
  - Model: a 4-3-1 MLP (Levenberg–Marquardt, sigmoid, Nguyen–Widrow). — [PDF](https://dergipark.org.tr/en/download/article-file/984367)
  - Results, 868 test items per class: plaintext 100%, shift 100%, substitution 62.90%, affine 66.59%, Vigenère 76.73%. MAPE was 2.726%. Data-file size had no notable effect. — [PDF](https://dergipark.org.tr/en/download/article-file/984367)
  - The authors note that most of the literature uses the English alphabet, and they propose "local languages" as future work. — [PDF](https://dergipark.org.tr/en/download/article-file/984367)
- **Türk, S. (2017).** "Yapay sinir ağları kullanılarak şifreleme yöntemlerinin performans analizlerinin gerçekleştirilmesi". MSc thesis, İstanbul Üniversitesi. Covered shift, substitution, affine, Hill and Vigenère with ANN. For the shift cipher it predicted the key from plaintext+ciphertext; for the other ciphers it predicted plaintext under a fixed key (summary taken from the 2020 paper's literature review). — [tezara record (YÖK mirror) via search](https://tezara.org/search?q=Vigenere); [description in Türk & Şamlı 2020](https://dergipark.org.tr/en/download/article-file/984367)
- **Türk, S., Şamlı, R., Orman, Z. (2019).** "A Sample Substitution Cipher Data Processing Using Neural Networks". ICTACSE 2019, pp. 18–22. Character prediction for Turkish characters under classical ciphers. Cited only, full text not seen. — [cited in Türk & Şamlı 2020](https://dergipark.org.tr/en/download/article-file/984367)
- **Arda, D., Buluş, E., Yerlikaya, T.** "Simetrik Kriptosistemlerden Çok Alfabeli Yerine Koyma Metodunun Türkiye Türkçesinin Yapısal Özelliklerini Kullanarak Kriptanalitik İncelenmesi". EMO-hosted conference paper (Trakya Univ.). The PDF does not state the venue or year. It cites a 2003 reference and, as [4], the authors' own earlier Vigenère paper. — [PDF (eski.emo.org.tr)](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
  - Section 4.1 is titled "identification of the identity and class of the cryptosystem". Rule: if the ciphertext letter distribution equals the Turkish distribution, the cipher is transposition. If the distribution differs but the IC ≈ 0.059 (Turkish), it is simple substitution. If the IC is close to random (1/29 = 0.0344), it is "other (Vigenère…)". The worked example has IC = 0.041125, so it is labelled polyalphabetic and the key length m = 4 is derived. — [PDF](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
  - Evaluation: one worked example, with no accuracy statistics. — [PDF](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
- A search of DergiPark for ML-based recognition of encryption algorithms found only encrypted-network-traffic classification (Gazi J. Eng. Sci.). That is not cipher-type identification. — [DergiPark gmbd/1495494](https://dergipark.org.tr/en/pub/gmbd/article/1495494)
- A search of the tezara (YÖK mirror) thesis index for "şifre türü" returned 131 hits. The visible results covered block-cipher, AEAD, MILP and side-channel work. None identifies a cipher type from ciphertext. — [tezara search "şifre türü"](https://tezara.org/search?q=şifre+türü)
- A GitHub student project, "AI-Cryptanalyst" (Streamlit), claims to detect the most likely cipher. It is not peer-reviewed. — [GitHub silanpehlivan/AI-Cryptanalyst](https://github.com/silanpehlivan/AI-Cryptanalyst)

### Inferences
- Türk & Şamlı (2020) is the only Turkish peer-reviewed "ML cipher classification" paper. It is methodologically very different from our project: it uses digit data, needs the plaintext as input, has 5 classes, includes no Playfair or transposition, and uses no length stratification, calibration or abstention. Cite it as the Turkish precedent, while noting that it is not ciphertext-only and is not on Turkish letters.
- The Arda et al. IC rule is the classical manual version of the features our Random Forest uses (IC, frequency match to Turkish). It is useful as a Turkish baseline and a motivating citation.
- The proposed novelty does not overlap with any Turkish work: per-family null distributions of spurious best-decrypt scores, conformal p-value accept/abstain, and an empirical Turkish effective-unicity table.

### Gaps
- The exact venue and year of the Arda/Buluş/Yerlikaya identification paper could not be confirmed from the PDF. An earlier search snippet attributed one of the two Trakya papers to ELECO 2004, but this was not verified.
- The ICTACSE 2019 paper (Türk, Şamlı, Orman) full text was not found.

## Q2. Turkish automatic / ML / metaheuristic cryptanalysis of classical ciphers (incl. Turkish theses)

### Takeaway
Turkish automatic cryptanalysis work exists for Vigenère (metaheuristics, Erciyes), Playfair (SA/hill-climbing, Ege), columnar transposition (evolution strategy, Sakarya), simple substitution (Jacobsen algorithm plus vowel identification, Ege), and homophonic substitution on Turkish (Galatasaray). There is also brute-force plaintext recognition with Turkish trigram thresholds (Ege, 2006). Two of these come closest to our "spurious decrypt score" idea:
- **Erfidan (2006, Ege).** Sets n-gram score thresholds so that no true plaintext is rejected and reports false-positive rates for Turkish. This is a direct precursor to a null-distribution test, but it uses a fixed threshold, not conformal p-values, and covers only transposition and substitution.
- **Sabonchi & Akay (2020).** Measures key recovery on Turkish Vigenère by text length.

None of the Turkish works combines identification, breaking and calibrated abstention.

### Cited Findings
- **Erfidan, Hayriye (2006).** "Anahtar uzayı taraması için, açık metin tanıma ve kelimelerine ayrıştırma üzerine bir çalışma" (A study on recognition of the plaintext and its decomposition into words for key space search). MSc, Ege Üniversitesi; advisor M. E. Dalkılıç; thesis no. 197359. — [tezara 197359](https://tezara.org/theses/197359)
  - Builds a plaintext-recognition method for brute-force key search that separates the correct decryption from wrong-key outputs. Uses Turkish and English n-gram lists, and trigrams work best. The threshold is set so that no correct plaintext is rejected. — [tezara 197359](https://tezara.org/theses/197359)
  - Results: on 200-character transposition texts, trigram testing gives about 0.53% false positives for Turkish and 0.47% for English. For substitution ciphers, false positives are very high, so the method is unsuitable there. — [tezara 197359](https://tezara.org/theses/197359)
- **Gürleroğlu, Evren (2002).** "Yerine koymalı şifreleme için etkileşimli bir kripto-analiz yazılımı" (Design and implementation of an interactive substitution cipher cryptanalysis tool). MSc, Ege Üniversitesi; advisor M. E. Dalkılıç; thesis no. 120295. — [tezara 120295](https://tezara.org/theses/120295)
  - Implements four vowel-identification methods: consonant line, Sukhotin, their combination, and a recent Turkish method. Implements Jacobsen's automatic substitution-solving algorithm, tested on Turkish and English texts. For short texts it adds pattern matching, trigram frequencies and a transition-set filter. The user corrects the partial solution interactively. — [tezara 120295](https://tezara.org/theses/120295)
- **Yazgan, Erhan Murat (2009).** "Playfair kripto sisteminin kriptanalizi üzerine bir çalışma" (An investigation on Playfair cryptosystem cryptanalysis). MSc, Ege Üniversitesi; advisor M. E. Dalkılıç; thesis no. 256889. — [tezara 256889](https://tezara.org/theses/256889)
  - Develops fully automatic SA and hill-climbing attacks. "SmArt" keeps the key-matrix positions after the first k in sorted order and tries increasing k. It reports solving about 30-letter ciphertexts, compared with about 80 letters for existing methods. The hill-climbing variant uses tetragram statistics. The abstract does not say whether the plaintext was Turkish. — [tezara 256889](https://tezara.org/theses/256889)
- **Serengil, Şefik İlkin (2011).** "Attacking Turkish texts encrypted by homophonic cipher" / "Homofonik şifrelenmiş Türkçe metinler üzerine ataklar". MSc, Galatasaray Üniversitesi, Computer Engineering; advisor Yrd. Doç. Dr. Murat Akın; thesis no. 287353; written in English. This is the homophonic-cipher thesis mentioned earlier. — [tezara 287353](https://tezara.org/theses/287353); [YÖK Tez Merkezi record](https://tez.yok.gov.tr/UlusalTezMerkezi/tezDetay.jsp?id=U9ntlRh4dABvBT3k0MR86w&no=oZ58-gMKuo6rZtb_urYvXQ)
  - Reviews classical ciphers and weaknesses specific to Turkish. Develops a new attack model for homophonic ciphers on Turkish, tested on a large data source. The abstract gives no numbers. An ITÜ course resource page lists its English abstract with the keywords Turkish n-gram frequencies, homophonic substitution, and cryptanalysis of Turkish ciphertexts. — [tezara 287353](https://tezara.org/theses/287353); [ITÜ Ninova BLG-520E resources](https://ninova.itu.edu.tr/tr/dersler/fen-bilimleri-enstitusu/2216/blg-520e/ekkaynaklar?g3452486=)
- **Sabonchi, A. Kh. S. & Akay, B. (2020).** "Cryptanalysis of Polyalphabetic Cipher Using Differential Evolution Algorithm". *Tehnički vjesnik* 27(4): 1101–1107, DOI 10.17559/TV-20190314095054 (Erciyes Univ.). — [Hrčak record](https://hrcak.srce.hr/en/242309); [PDF](https://hrcak.srce.hr/file/351980)
  - Compares DE, GA and PSO on Vigenère with English and Turkish texts. Fitness combines unigram and bigram deviations with weights λ1 = 0.23 and λ2 = 0.77. Turkish expected frequencies come from Dalkılıç & Dalkılıç (ADVIS 2002). — [PDF](https://hrcak.srce.hr/file/351980)
  - Design: keys of 5, 10, 15, 20 and 25 characters; texts of 250, 500, 750 and 1000 characters; 30 runs each. The metric is the number of key characters recovered correctly. — [PDF](https://hrcak.srce.hr/file/351980)
  - Key-recovery accuracy is "typically higher in Turkish than in English texts, even if the ciphertext is short (≤250 character)". The authors attribute this to Turkish average word length (6.1) and to short words making up more than 60% of usage. DE recovers all 25 key characters when the text is longer than 250 characters. — [PDF](https://hrcak.srce.hr/file/351980)
- **Sabonchi & Akay, other works.**
  - "A Binomial Crossover Based Artificial Bee Colony Algorithm for Cryptanalysis of Polyalphabetic Cipher", *Tehnički vjesnik* 2020, tested on English and Turkish Vigenère. — [Erciyes AVESİS](https://avesis.erciyes.edu.tr/yayin/2c141e0e-b5ad-4070-baaa-cb78d5bad4c6/a-binomial-crossover-based-artificial-bee-colony-algorithm-for-cryptanalysis-of-polyalphabetic-cipher); [DOAJ](https://doaj.org/article/124c87ea45454ea9a977065abd315918)
  - Two 2017 symposium papers on ABC against substitution ciphers: IATS'17 (Elazığ), pp. 3874–3879, and ISMSIT 2017 (Tokat), pp. 334–338. — [refs 27–28 in the 2020 PDF](https://hrcak.srce.hr/file/351980)
  - A survey of metaheuristics for substitution and transposition ciphers (Computer Systems Science & Engineering 39(1), 2021). — [Erciyes AVESİS](https://avesis.erciyes.edu.tr/yayin/11cd9f7e-a6c6-4700-828a-3037e0a66ce9/a-survey-on-the-metaheuristics-for-cryptanalysis-of-substitution-and-transposition-ciphers)
- **Sabonchi, Arkan Kh Shakr (2020).** "Yapay zeka algoritmaları ile kriptoanaliz" (Cryptoanalysis using AI algorithms). PhD, Erciyes Üniversitesi; advisor Prof. Dr. Bahriye Akay. Covers GA, DE, PSO and ABC with binomial crossover against Vigenère, using English and Turkish plaintexts. — [tezara 618426](https://tezara.org/theses/618426)
- **Abdirahman, Abdihalim Adam (2018).** "Kriptoanaliz problemlerinin çözümünde evrim stratejisi uygulaması". MSc, Sakarya Üniversitesi. Uses an evolution strategy with a bigram+trigram fitness to break columnar transposition (key length 13). The abstract has no numbers, and the plaintext language is not stated. — [tezara 488435](https://tezara.org/theses/488435)
- **Katalıoğlu, Mert (2026).** "Yapay zekâ destekli kriptanaliz: klasik şifreler ve indirgenmiş turlu DES üzerinde deneysel bir inceleme". MSc, Necmettin Erbakan Üniversitesi; advisor Özlem Erdaş Çiçek. — [tezara 1025364](https://tezara.org/theses/1025364)
  - Journal version: Katalıoğlu & Erdaş Çiçek (2026), "Yapay Zekâ Destekli Kriptanaliz: Klasik Şifreler ve Mini-DES Üzerine Deneysel Bir İnceleme", *IJANSER* 10(8): 114–120. — [as-proceeding article](https://as-proceeding.com/index.php/ijanser/article/view/3239)
  - Methods and results: XOR (MLP, about 99%) and shift/affine (BiLSTM with dictionary-constrained beam search, more than 80% raw character accuracy). The dataset is **330,000+ English words, not Turkish**. Mini-DES above 88% bit accuracy. — [as-proceeding article](https://as-proceeding.com/index.php/ijanser/article/view/3239)
- **Arda, D., Buluş, E., Yerlikaya, T.** "Türkiye Türkçesinin Bazı Dil Karakteristik Ölçütlerini Kullanarak Vigenere Şifresi ile Şifreleme ve Kriptanaliz". EMO-hosted conference paper (venue not in the PDF). Manual Kasiski and IC analysis on a 29×29 Turkish Vigenère tableau, using Turkish uni/di/tri/tetra-gram, first/last-letter and word-length statistics. The single example is solved, and the paper concludes that "cryptanalysis depends on the language used". — [PDF (eski.emo.org.tr)](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **Arda, Derya (2003).** "Simetrik kriptosistemlerden yerine koyma metotları ile şifreleme ve kriptanaliz". MSc, Trakya Üniversitesi; advisor Ercan Buluş. Mono- and polyalphabetic substitution over the Turkish alphabet, plus a chapter on Turkish cryptanalytic criteria. — [tezara 136487](https://tezara.org/theses/136487)
- **Buluş, Halil Nusret (2006).** "Examining basic cryptographic algorithms and their cryptanalysis". MSc, Trakya Üniversitesi; covers Caesar, Vigenère, Vernam, Hill and Playfair per search snippets. — [tezara search "kriptanaliz"](https://tezara.org/search?q=kriptanaliz)
- **Dalkılıç, M. E. & Güngör, C. (2000).** "An Interactive Cryptanalysis Algorithm for the Vigenère Cipher". ADVIS 2000, LNCS (Springer), DOI 10.1007/3-540-40888-6_33. It is interactive, computes Turkish IC values for various numbers of alphabets, and handles very short texts where classical methods fail (per abstract snippets). — [ResearchGate](https://www.researchgate.net/publication/221581427_An_Interactive_Cryptanalysis_Algorithm_for_the_Vigenere_Cipher); [dblp](https://dblp.org/rec/conf/advis/DalkilicG00)
- **Ertuğ, Eray (2005).** "Koşan-anahtarlı şifreleme yöntemleri üzerine bir çalışma" (running-key/OTP derivatives). MSc, Ege. Focuses on implementation and randomness tests, not automatic breaking. — [tezara 169420](https://tezara.org/theses/169420)
- **Other DergiPark papers found** propose new "Turkish-alphabet" ciphers resistant to letter-frequency analysis. They do not break ciphers.
  - Coşkun & Ülker (2013), *Bilişim Teknolojileri Dergisi* 6(2). — [DergiPark gazibtd/88002](https://dergipark.org.tr/tr/pub/gazibtd/article/88002)
  - Topaloğlu, Calp & Türk (2016), *Bilişim Teknolojileri Dergisi* 9(3): 291, DOI 10.17671/btd.36875. — [DergiPark gazibtd/258898](https://dergipark.org.tr/en/pub/gazibtd/article/258898)
  - A KSÜ Müh. Bil. Dergisi 2024 paper. — [PDF](https://dergipark.org.tr/tr/download/article-file/3896469)
  - A historical Caesar analysis in *Iğdır Üniv. Sosyal Bilimler Dergisi*. — [DergiPark igdirsosbilder/1662852](https://dergipark.org.tr/tr/pub/igdirsosbilder/article/1662852)

### Inferences
- **Nearest prior art for "accept/abstain on spurious-score nulls" is Erfidan (2006).** It already frames the problem as rejecting wrong-key decrypts with a Turkish trigram threshold and reports Turkish false-positive rates at 200 characters. Our contribution differs in four ways:
  - per-family null distributions of the breaker's *best* spurious score (a max over a search, not a single random key);
  - length-conditioned conformal p-values with a guaranteed error rate;
  - coverage of six families, including substitution, where Erfidan's threshold failed;
  - an integrated identification step.
  This thesis should be cited and contrasted explicitly.
- Sabonchi & Akay found that Turkish Vigenère is easier than English at ≤250 characters. That is consistent with Turkish's high redundancy and supports building a Turkish-specific effective-unicity table.
- The Ege school (Dalkılıç advisees) covered substitution (2002), plaintext recognition (2006) and Playfair (2009). This is the closest Turkish research lineage to our project, and none of it uses ML identification or calibrated confidence.

### Gaps
- Full texts of the Serengil (2011), Erfidan (2006), Yazgan (2009) and Gürleroğlu (2002) theses were not retrieved, because tez.yok.gov.tr refused the TLS handshake from the fetch tool. Exact success rates and text lengths are therefore known only from the abstracts.
- Whether Yazgan's Playfair experiments used Turkish plaintext (Turkish needs a 30-cell or reduced alphabet) is unknown.
- The IATS'17 and ISMSIT'17 ABC substitution papers were not retrieved, so it is unknown whether they used Turkish.

## Q3. Turkish entropy / redundancy / IC figures usable for a Turkish unicity distance

### Takeaway
The primary Turkish figure is **H ≈ 1.47 bits/symbol** (Shannon/Cover-style human-prediction tests, alphabet of 29 letters plus space). That gives a redundancy of **3.43 bits/symbol (~70%)**, from M. E. Dalkılıç & G. Dalkılıç (ISCIS 2000) as reported in their 2002 journal paper and in G. Dalkılıç's 2001 Ege MSc thesis.
- A "1.34 bpc" figure attributed to Dalkılıç appeared in a search-engine summary. It contradicts the primary text and should **not** be used.
- n-gram entropies of the weighted Turkish corpus (12.5M+ characters): H1 4.37, H2 3.95, H3 3.61, H4 3.30, H5 2.98 bits/symbol.
- Turkish IC (monogram) ≈ 0.0624 (weighted). Other values cited: 0.059 to 0.0637.
- No Turkish work computes unicity distances for classical ciphers. No Turkish translation of "unicity distance" was found in the academic literature.

### Cited Findings
- **Dalkılıç, M. E. & Dalkılıç, G. (2002).** "Basılı Türkçe'nin Önemli Bazı İstatistiksel Özellikleri". *İstatistik Araştırma Dergisi* 1(1): 113–130. — [DergiPark jsstr/1376791](https://dergipark.org.tr/tr/pub/jsstr/article/1376791); [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
  - Quote (Section 5): Turkish entropy was "found as 1,47 bit/simge (Dalkılıç M.E. ve Dalkılıç G, 2000)", so "Türkçe'nin fazlalığı 3,43 bit/simge", meaning about 70% compressibility. — [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
  - Table 9, weighted n-gram entropies (bits/symbol): monogram 4.37, digram 3.95, trigram 3.61, tetragram 3.30, pentagram 2.98. — [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
  - Table 10, n-gram redundancies (bits/symbol): 0.54, 0.96, 1.30, 1.61 and 1.92. — [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
  - Table 11, IC: Koltuksuz 0.0604, Hürriyet 0.0637, YTÜ 0.0632, Hacettepe 0.0634, ODTÜ 0.0618; weighted 0.0624. — [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
  - Corpora: Hürriyet (1,473,738 characters), YTÜ (4,263,847), Koltuksuz (6,095,457), Hacettepe (547,004) and ODTÜ (160,014), for a total above 12.5M. The alphabet is 29 letters plus space. Average word length is 6.128. Vowels make up 42.89% of letters. — [PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
- **Dalkılıç, Gökhan (2001).** "Günümüz yazılı Türkçesinin istatistiksel özellikleri ve bir metin sıkıştırma uygulaması". MSc, Ege Üniversitesi, thesis no. 114054. Entropy of about 1.47 bits/character and redundancy above 70%, from Shannon/Cover human tests. — [tezara 114054](https://tezara.org/theses/114054)
- **Dalkılıç, M. E. & Dalkılıç, G. (2000).** "On the Entropy, Redundancy and Compression of Contemporary Printed Turkish". Proc. XV ISCIS, pp. 60–67 (as cited in the 2002 paper). — [ResearchGate record](https://www.researchgate.net/publication/281230200_On_the_Entropy_Redundancy_and_Compression_of_Contemporary_Printed_Turkish); [citation in 2002 PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
- **Dalkılıç, M. E. & Dalkılıç, G. (2002).** "On the Cryptographic Patterns and Frequencies in Turkish Language". ADVIS 2002, LNCS 2457, pp. 144–153, DOI 10.1007/3-540-36077-8_14. Covers letter frequencies, contact patterns, frequent di/trigrams and words, and a new vowel-identification method. Applies these to monoalphabetic substitution cryptanalysis. — [ACM DL](https://dl.acm.org/doi/10.5555/646048.676934); [ResearchGate](https://www.researchgate.net/publication/221581391_On_the_Cryptographic_Patterns_and_Frequencies_in_Turkish_Language)
- **Conflict:** a search-engine summary claimed that Dalkılıç & Dalkılıç found an upper bound of 1.34 bpc. The primary Dalkılıç 2002 text and the 2001 thesis both give **1.47**. — [primary PDF](https://dergipark.org.tr/tr/download/article-file/3478302)
- **Turkish IC values used in Trakya papers:** 0.0597 (source language), 0.059 for Turkish text, 0.0344 for random text (1/29). A separate value of 0.063 for Turkish vs 0.077 for English is also cited. — [Arda et al. PDF](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **Koltuksuz, A. H. (1995/1996).** "Simetrik Kriptosistemler için Türkiye Türkçesinin Kriptanalitik Ölçütleri ve Ulusal Kriptolojik Standart Geliştirimi". 1. Sistem Mühendisliği ve Savunma Uygulamaları Sempozyumu, Ankara 1995, with a related Ege PhD (1996). This is the origin of the Koltuksuz corpus. Cited only. — [Arda et al. reference list](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **Yolaçan, Şenay (2005).** "Farklı dillerin entropi ve informasyon teorisi açısından istatistiksel özellikleri". MSc, Anadolu Üniversitesi. Not opened. — [tezara search "Türkçe entropi"](https://tezara.org/search?q=Türkçe+entropi); [acikbilim record](https://acikbilim.yok.gov.tr/handle/20.500.12812/590391)
- **Güventürk, Jale (1998).** "Modelling of Turkey Turkish words by discrete Markov processes". MSc, İYTE. — [İYTE PDF](https://gcris.iyte.edu.tr/bitstream/11147/3872/1/T000055.PDF)

### Inferences
These are computed by us from the cited figures (Shannon U = H(K)/D) and are not published values. Assumptions: D = log2(30) − 1.47 ≈ 3.44 bits/char (29 letters plus space); a letters-only basis changes this slightly (log2 29 − 1.47 ≈ 3.39).

| Cipher (Turkish 29-letter alphabet) | Key entropy H(K) | Theoretical unicity distance U = H(K)/D |
|---|---|---|
| Caesar | log2 29 ≈ 4.86 bits | ≈ 1.4 characters |
| Affine (29 is prime, so 28 × 29 = 812 keys) | ≈ 9.67 bits | ≈ 2.8 characters |
| Simple substitution | log2 29! ≈ 102.8 bits | ≈ 29.9 characters |
| Vigenère, period p | p × 4.86 bits | ≈ 1.41·p characters (p = 5: ≈ 7; p = 10: ≈ 14) |
| Columnar transposition, key length k | log2 k! | k = 5: ≈ 2; k = 8: ≈ 4.5; k = 10: ≈ 6.3; k = 13: ≈ 9.5 characters |
| Playfair, 30-cell Turkish grid (upper bound, ignores grid symmetries) | log2 30! ≈ 107.7 bits | ≈ 31 characters |
| Playfair, 25-letter grid | — | ≈ 24 characters |

- These theoretical numbers are far below the lengths at which practical breakers succeed (e.g., Yazgan's ~30-letter Playfair, Erfidan's 200-character threshold). The gap is the motivation for an *empirical, per-family "effective unicity length"* table. No Turkish source provides such a table.
- Use 1.47 bits/char (not 1.34), with the Dalkılıç 2002 journal and the 2001 thesis as citations.

### Gaps
- Modern Turkish LM-based entropy estimates (e.g., char-level perplexity from neural LMs) were not found in Turkish venues in this pass.
- Çiçek & Yılmaz's "An information theoretic analysis on the timely evolution of Turkish" (Ankara Univ. AVESİS record) could not be fetched (connection reset). Its values are unverified. — [AVESİS record](https://avesis.ankara.edu.tr/yayin/37e77524-14f2-4dbb-9597-312013719c79/an-information-theoretic-analysis-on-the-timely-evolution-of-turkish-turkcenin-zaman-icerisindeki-gelisimi-uzerine-bilgi-kuramsal-bir-inceleme)
- A TÜBİTAK Turkish J. Elec. Eng. paper (elk-21-3-14-1110-11) surfaced in an entropy search but was unreachable (DNS failure). — [link](https://aj.tubitak.gov.tr/elektrik/issues/elk-13-21-3/elk-21-3-14-1110-11.pdf)

## Q4. Search log (venue + query → outcome)

### Takeaway
The DergiPark native search and YÖK Tez Merkezi could not be queried directly by the fetch tool:
- DergiPark search renders its results with JavaScript; the fetched page said "11 results" for "kriptanaliz" but listed none.
- tez.yok.gov.tr failed with a TLS protocol-version error. A curl workaround that disables certificate checks was blocked by the permission system and was not pursued further.

Coverage therefore came from three routes:
- site-restricted web searches of dergipark.org.tr;
- **tezara.org**, a public mirror of YÖK thesis metadata and abstracts, queried directly;
- direct download and text extraction of the key PDFs.

### Cited Findings
- **DergiPark native search "kriptanaliz"**: page reported 11 article results, but the list did not render to the fetcher. — [DergiPark search](https://dergipark.org.tr/tr/search?q=kriptanaliz&section=articles)
- **Web search "dergipark Vigenère şifre Türkçe kriptanaliz"**: found the Arda et al. EMO papers, Coşkun & Ülker 2013 (gazibtd) and a Iğdır Caesar paper. — [gazibtd/88002](https://dergipark.org.tr/en/pub/gazibtd/issue/6628/88002)
- **Web search "Dalkılıç Türkçe entropi harf başına bit"**: found the Dalkılıç 2002 journal paper (primary source, 1.47 b/char, after PDF extraction). — [jsstr/1376791](https://dergipark.org.tr/tr/pub/jsstr/article/1376791)
- **Web search "Türkçe homofonik şifre kriptanaliz tez"**: found the Serengil thesis (YÖK record) and the ITÜ Ninova listing. — [YÖK record](https://tez.yok.gov.tr/UlusalTezMerkezi/tezDetay.jsp?id=U9ntlRh4dABvBT3k0MR86w&no=oZ58-gMKuo6rZtb_urYvXQ)
- **Web search "şifreli metin sınıflandırma makine öğrenmesi klasik şifre türü tespiti"**: only non-Turkish works came back (Leierzopf/Kopal et al. HistoCrypt, Abd & Al-Janabi, SJSU). **No Turkish item.** — [HistoCrypt](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164)
- **Web search "genetik algoritma yerine koyma şifresi Türkçe metin çözme"**: **nothing academic**. Results were blogs and GitHub projects (Turkish 29-letter tools). — [GitHub example](https://github.com/Mustafacelikk13/Kriptoloji-Sifreleme-ve-Desifreleme)
- **Web search "Turkish ciphertext cryptanalysis hill climbing / simulated annealing / GA"**: **no Turkish-specific result**.
- **Web search "Sinyal İşleme ve İletişim Uygulamaları Kurultayı klasik şifre kriptanaliz Türkçe"**: no SIU paper found. Surfaced Türk & Şamlı 2020 instead. — [DergiPark uumfd/695128](https://dergipark.org.tr/tr/pub/uumfd/article/695128)
- **Web search "ieeexplore Turkish classical cipher … SIU OR UBMK OR ASYU"**: **no IEEE/SIU/UBMK/ASYU paper found**. Surfaced Sabonchi & Akay 2020 and Dalkılıç & Güngör 2000. — [Hrčak](https://hrcak.srce.hr/en/242309)
- **Web search "Turkish ciphertext deep learning LSTM transformer classical cipher Turkish text IEEE"**: **no Turkish item**.
- **Web search "Turkish unicity distance / teklik mesafesi / tekillik uzaklığı"**: **nothing Turkish**.
- **Web search "tez.yok.gov.tr kriptanaliz klasik şifreler Türkçe yüksek lisans tezi otomatik şifre çözme"**: Gürleroğlu 2002, Buluş 2006, Türk 2017, Katalıoğlu 2026.
- **Site-restricted dergipark searches:**
  - "Sezar şifreleme kırma frekans analizi Türkçe metin": only Turkish-alphabet cipher *designs* resistant to frequency analysis (2013, 2016, 2024) and a historical Caesar article. **No automatic breaking paper.**
  - "klasik şifreleme kriptanaliz genetik algoritma tavlama benzetimi": **nothing relevant** (only GA/SA for routing and scheduling).
  - "Türkçe harf frekansı n-gram istatistik şifre": Turkish letter-frequency papers in linguistics and education, plus a keyboard-layout paper. No cryptanalysis.
  - "makine öğrenmesi şifreleme algoritması tanıma şifreli metin": only encrypted-traffic classification. **No cipher-type identification.**
- **tezara.org (YÖK mirror) queries:**
  - "kriptanaliz": Katalıoğlu 2026, Şen 2006, Yazgan 2009 (Playfair), Buluş 2006, Arda 2003, Çelik 2010. — [tezara "kriptanaliz"](https://tezara.org/search?q=kriptanaliz)
  - "homofonik": only Serengil 2011 was relevant out of 264 noisy hits. — [tezara "homofonik"](https://tezara.org/search?q=homofonik)
  - "Vigenere": 12 hits; relevant ones are Arda 2003, Ertuğ 2005, Obaid 2016, Türk 2017 and Sabonchi 2020 (PhD). — [tezara "Vigenere"](https://tezara.org/search?q=Vigenere)
  - "yerine koyma şifre": only Arda 2003 was relevant. — [tezara](https://tezara.org/search?q=yerine+koyma+şifre)
  - "şifre türü": **no cipher-type-identification thesis** on the first page of 131. — [tezara](https://tezara.org/search?q=şifre+türü)
  - "Türkçe entropi": Yolaçan 2005, G. Dalkılıç 2001, Güventürk 1998. — [tezara](https://tezara.org/search?q=Türkçe+entropi)
  - "Playfair": only Yazgan 2009 (plus Obaid 2016 and Yeşilbaş 2016 general theses). — [tezara](https://tezara.org/search?q=Playfair)
  - "Gürleroğlu": Gürleroğlu 2002 Ege thesis. — [tezara](https://tezara.org/search?q=Gürleroğlu)
- **Not searched separately:** ISCTurkey proceedings, academia.edu and Google Scholar (Google Scholar is not fetchable). ISCTurkey was covered only through generic queries, which returned nothing.

### Inferences
- Taken together, the Turkish literature (1995–2026) contains:
  - (a) Turkish language statistics (Koltuksuz; Dalkılıç & Dalkılıç);
  - (b) manual or interactive Vigenère and substitution cryptanalysis using Turkish statistics (Trakya; Ege);
  - (c) automatic single-family breakers: Playfair SA/HC, columnar ES, Vigenère GA/DE/PSO/ABC, homophonic on Turkish;
  - (d) one threshold-based plaintext-recognition study (Erfidan 2006);
  - (e) one shallow ANN classifier that is not ciphertext-only (Türk & Şamlı 2020).
- **No Turkish work combines** ciphertext-only multi-family identification of Turkish text with keyless breaking by a Turkish LM, null distributions of best spurious scores, conformal abstention, or an empirical effective-unicity table. The novelty claim is defensible against Turkish prior art, provided Erfidan 2006 and Türk & Şamlı 2020 are cited and contrasted.

### Gaps
- SIU, UBMK, ASYU, ELECO and ISCTurkey proceedings could not be browsed directly; absence there is inferred from web and IEEE-oriented searches only.
- Later tezara result pages (beyond the first 20) were not paged through for the "şifre türü" (131 hits) and "homofonik" (264 hits) queries.
- tez.yok.gov.tr full-text PDFs were inaccessible to the fetch tool because of its TLS configuration.
