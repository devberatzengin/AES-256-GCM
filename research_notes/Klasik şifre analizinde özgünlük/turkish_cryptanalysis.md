# Cryptanalysis of classical ciphers for Turkish and other agglutinative or low-resource languages: what exists and where the gaps are

Scope note: 17 tool calls in total. Entries marked **[verified]** were read in full or nearly in full. Entries marked **[metadata only]** were confirmed from an index or abstract page only. Entries marked **[unverified — from background knowledge]** were not opened in this session and must be checked before anyone cites them.

## 1. Turkish letter frequency, n-gram statistics, entropy and redundancy; implied unicity distance

### Takeaway
Turkish character statistics already exist. The main source is the Dalkılıç & Dalkılıç corpus work (2000–2002), built on Hürriyet newspaper text with the 29-letter alphabet. It reports IC ≈ 0.059–0.0597 for Turkish, against 1/29 ≈ 0.0344 for random text. I could not extract a reliable Turkish entropy-rate figure (bits/letter) in this session. No source I found states a published Turkish unicity distance for classical ciphers. This is a small but real gap.

### Cited findings
- **Dalkılıç, M. E. & Dalkılıç, G. (2002).** "Basılı Türkçe'nin Önemli Bazı İstatistiksel Özellikleri." *İstatistik Araştırma Dergisi* 1(1):113–130. **[metadata only]** The abstract lists monogram-to-pentagram letter frequencies, first/last-letter analysis, per-letter entropy and redundancy, index of coincidence, word-length distribution and vowel/consonant ratios. The corpus is the Hürriyet web archive, 1 Jan–26 Jun 1998. — [DergiPark](https://dergipark.org.tr/en/pub/jsstr/article/1376791)
  - Same paper, averaged over three corpora (Hürriyet, YTÜ, Koltuksuz): the share of possible n-gram types actually used in Turkish is 88.4% for bigrams, 33.0% for trigrams, 5.8% for 4-grams and 0.69% for 5-grams. — [DergiPark PDF](https://dergipark.org.tr/en/download/article-file/3478302) (as given in the search snippet; I could not render the PDF to check the number myself).
- **Earlier and related Dalkılıç work** (cited in the reference list of the 2002 paper): — [DergiPark](https://dergipark.org.tr/en/pub/jsstr/article/1376791)
  - Dalkılıç, G. & Dalkılıç, M. E. (2000). "On the Entropy, Redundancy and Compression of Contemporary Printed Turkish." *Proc. XV ISCIS*, pp. 60–67. This is the most likely source of a Turkish bits/letter and redundancy figure, but I found no online full text.
  - Dalkılıç, G. (2001). *Günümüz Türkçesi'nin İstatistiksel Özellikleri ve Bir Metin Sıkıştırma Uygulaması*. MSc thesis, Ege Üniv. Uluslararası Bilgisayar Enstitüsü.
  - Dalkılıç, M. E. & Dalkılıç, G. (2001). "Some Measurable Language Characteristics of Printed Turkish." *Proc. XVI ISCIS*, pp. 217–224. The Trakya papers below cite this as their source for Turkish IC and n-gram data. — [Arda et al., EMO PDF](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **Turkish letter frequencies over the 29-letter alphabet (%)** **[verified]**, as reproduced in Arda, Buluş & Yerlikaya from their earlier work. A 11.68, E 9.01, I 8.27, N 7.23, R 6.95, L 5.75, İ 5.20, D 4.87, K 4.71, M 3.74, U 3.43, Y 3.37, T 3.09, B 2.95, S 2.95, O 2.45, Ü 1.99, Ş 1.94, Z 1.50, G 1.34, Ç 1.26, H 1.14, Ğ 1.13, V 0.98, C 0.97, Ö 0.87, P 0.79, F 0.44, J 0.01. — [Arda, Buluş, Yerlikaya, EMO PDF](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
  - Folding these to ASCII merges I+İ to about 13.5%, which is larger than A. O+Ö becomes 3.3%, U+Ü 5.4%, S+Ş 4.9%, C+Ç 2.2% and G+Ğ 2.5%. This is my arithmetic on the table above.
- **Turkish IC values** **[verified]**:
  - IC(Turkish) = 0.0597 or 0.059; IC(random, 29 letters) = 1/29 = 0.0344; IC(English) ≈ 0.065.
  - From single-letter distributions including space: English 0.077, Turkish 0.063.
  - Expected IC for a Turkish Vigenère with period m = 4 is about 0.0407.
  - Turkish mean word length is 6.13 letters, against 4.42 for English.
  - Most frequent final letters: N 15.2%, E 12.4%, A 11.7%.
  - Source: [Arda, Buluş, Yerlikaya, EMO PDF](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- Another monogram table, from a Turkish Morse-code paper: a ≈ 11.46%, i ≈ 9.32%, e ≈ 9.07%. Its corpus differs from Dalkılıç's. — [TÜBİTAK Elektrik, elk-21-3-14](https://aj.tubitak.gov.tr/elektrik/issues/elk-13-21-3/elk-21-3-14-1110-11.pdf) (search snippet only)
- **Uslu, Yılmaz & İlk.** "Statistical digram and trigram analysis of Turkish in terms of coverage and entropy…". They found that 391 digrams and 3,396 trigrams cover 99% of Turkish, and they compare character, digram and trigram entropy for Turkish, English and Spanish. **[metadata only]** — [Ankara Üniv. AVESİS](https://avesis.ankara.edu.tr/yayin/ec748683-e879-4135-b99a-e2b2637892a1/statistical-digram-and-trigram-analysis-of-turkish-in-terms-of-coverage-and-entropy-for-possible-language-and-speech-based-applications)
- **Çiçek & Yılmaz (IEEE, 2011).** An information-theoretic analysis of Turkish over time. They report an overall decline in Turkish entropy and link it to language purification. **[metadata only]** — [AVESİS](https://avesis.ankara.edu.tr/yayin/37e77524-14f2-4dbb-9597-312013719c79/an-information-theoretic-analysis-on-the-timely-evolution-of-turkish-turkcenin-zaman-icerisindeki-gelisimi-uzerine-bilgi-kuramsal-bir-inceleme)
- Cross-language theses on letter entropy:
  - "Farklı dillerin entropi ve informasyon teorisi açısından istatistiksel özellikleri" (Anadolu Üniv., 2005). It compares Turkish, English, German, French, Russian and Spanish. — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/590391)
  - "Modelling of Turkey Turkish words by discrete Markov processes". It gives Markov entropies of order 0–4 over 21,395 words, but on consonant–vowel patterns, and it calls them "cryptanalytical measures". — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/643129)
  - Entropy comparison across Turkic dialects (Araştırmax). — [PDF](https://arastirmax.com/tr/system/files/dergiler/79199/makaleler/9/12/arastirmax-entropi-yaklasimiyla-turk-lehceleri-uzerinde-metinlerarasi-bir-karsilastirma.pdf) **[metadata only]**
- Unicity distance framework: U = H(K)/D with D = log2|A| − H_rate. A 2024 arXiv paper revisits this and uses about 1.5 bits/letter for English. — [arXiv 2410.14816](https://arxiv.org/pdf/2410.14816)
- Koltuksuz, A. (1995). "Simetrik Kriptosistemler için Türkiye Türkçesinin Kriptanalitik Ölçütleri ve Ulusal Kriptolojik Standart Geliştirimi." *1. Sistem Mühendisliği ve Savunma Uygulamaları Sempozyumu*, Ankara. This is probably the earliest Turkish "cryptanalytic metrics" work. It is known only through the reference lists of the Arda et al. papers. — [EMO PDF refs](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)

### Inferences
- **Illustrative unicity distance (my computation, not from a source).**
  - log2(29) = 4.858 bits and log2(26) = 4.700 bits.
  - Simple substitution key entropy: log2(29!) ≈ 102.8 bits and log2(26!) ≈ 88.4 bits.
  - If the Turkish entropy rate were about 1.5 bits/letter (the English figure, used only as a placeholder), then D29 ≈ 3.36, giving U ≈ 31 letters, and D26 ≈ 3.2, giving U ≈ 28 letters.
  - The 29-letter alphabet therefore adds key entropy (+14 bits) and also redundancy (+0.16 bits/letter of raw capacity). These partly cancel, so U changes only modestly.
  - A trigram-LM entropy (about 2.5–3 bits/char for small models) would give a much higher "practical" U. Measuring Turkish H with the project's own LM, folded vs. unfolded, is a cheap novel table.
- **Affine over Z_29.** 29 is prime, so φ(29) = 28 valid multipliers and 28 × 29 = 812 keys, against 12 × 26 = 312 for Z_26. Every nonzero a is invertible.
- **Vigenère/Caesar over Z_29.** Key space per position is 29.
- **Playfair.** 29 letters do not fit 5×5. Options are 6×5 = 30 with one filler or digit, or merging pairs such as I/İ. Any 29-letter Playfair is a design choice that needs justifying.
- **Folding helps an IC-based detector slightly.** The ASCII-folded IC will be higher than 0.059 because merging letters always raises IC. That gives a larger gap from random (1/26 = 0.0385), but it also destroys signal: ğ, ı, ş and similar letters carry vowel-harmony and morphology information.

### Gaps
- I could not find the actual Turkish per-letter entropy or redundancy numbers online. The Dalkılıç 2000 ISCIS paper and the 2002 DergiPark PDF need manual reading. I could not render the PDF in this session.
- I found no published Turkish unicity distance figure for classical ciphers.

## 2. Turkish-specific cryptanalysis of classical ciphers (Caesar, Vigenère, substitution, Playfair, affine; GA or SA; 29-letter variants)

### Takeaway
The Turkish literature here is thin and old. It is mostly the Trakya University group (Arda, Buluş, Yerlikaya; about 2003–2005) doing manual or semi-automatic Vigenère and monoalphabetic cryptanalysis with the 29-letter alphabet, plus some theses. I found no paper doing automatic, LM-scored (hill-climbing, simulated annealing or GA) breaking of Turkish substitution, Playfair or affine ciphers with a quantified success-vs-length evaluation.

### Cited findings
- **Arda, D., Buluş, E., Yerlikaya, T.** "Türkiye Türkçesinin Bazı Dil Karakteristik Ölçütlerini Kullanarak Vigenère Şifresi ile Şifreleme ve Kriptanaliz." **[verified]** The other paper's reference list identifies this as *ELECO'2004*, Bursa.
  - It uses a 29×29 Turkish Vigenère table.
  - Cryptanalysis uses Kasiski, IC and the expected-IC formula, then manual key recovery from Turkish features: frequent words ("bu", "ve", "de/da"), the tetragram "leri", the suffix after an apostrophe ("93'te"), and first/last-letter frequencies.
  - It is demonstrated on a single 341-letter ciphertext with the key "DOĞA".
  - It concludes that cryptanalysis "depends on the language used".
  - Limitations: one example, manual reasoning, no automation, no success-rate evaluation.
  - Source: [EMO PDF](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **Arda, D., Buluş, E., Yerlikaya, T.** "Simetrik Kriptosistemlerden Çok Alfabeli Yerine Koyma Metodunun Türkiye Türkçesinin Yapısal Özelliklerini Kullanarak Kriptanalitik İncelenmesi." **[verified]** The PDF does not state the venue or year. It cites ELECO 2004 as previous work, so it is probably 2005 or later. This is an EMO-hosted symposium paper.
  - It adds a cipher identification/classification step. If the letter distribution equals Turkish, the cipher is transposition. Otherwise it is substitution, and IC then separates monoalphabetic (IC ≈ 0.059) from polyalphabetic (IC near 0.0344).
  - It also uses IC to decide the plaintext language.
  - It gives the Turkish frequency table quoted in section 1.
  - The method is the same manual Vigenère break as the paper above.
  - Source: [EMO PDF](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
- **Arda, D. & Buluş, E. (2003).** "Türk Alfabesi ve Yapısal Özellikleri Kullanılarak Tek Alfabeli Yerine Koymada Şifreleme ve Kriptanaliz." *20. Türkiye Bilişim Kurultayı*, İstanbul. This covers monoalphabetic substitution over the Turkish alphabet. It is known from the reference list only; I did not find the full text. — [EMO PDF refs](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
- **Dalkılıç, M. & Güngör, C.** "An Interactive Cryptanalysis Algorithm for the Vigenère Cipher." Ege Univ., International Computer Institute. It supplies the Turkish expected-IC table by period. Known from reference lists only; I could not establish the year or venue. — [EMO PDF refs](https://eski.emo.org.tr/ekler/1da609c519d77b2_ek.pdf)
- **"Temel şifreleme algoritmaları ve kriptanalizlerinin incelenmesi."** Trakya Üniv. thesis on basic ciphers and their cryptanalysis, apparently adapted to Turkish. **[metadata only]** I could not confirm whether it covers Playfair or affine. — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/503695); [Trakya repository](https://acikerisim.trakya.edu.tr/items/304d7e12-c11f-42d3-9c0b-1c11c5dc0f47)
- **Abdirahman (2018), Sakarya Üniv. MSc thesis.** Evolution strategies for cryptanalysis problems, including a GA attack on transposition ciphers. As far as the snippet shows, it does not target Turkish-language substitution. **[metadata only]** — [CORE PDF](https://core.ac.uk/download/417571856.pdf)
- A DergiPark paper adapts the Atbash cipher to the Turkish alphabet; this was reported in a search summary only. A DergiPark affine-plus-substitution paper is about colour images, not Turkish text. — [DergiPark politeknik 902661](https://dergipark.org.tr/en/pub/politeknik/article/902661) **[metadata only; which result is which is uncertain]**
- Popular overview in Turkish (TÜBİTAK Bilim ve Teknik, "kripto"). — [PDF](https://bilimteknik.tubitak.gov.tr/system/files/makale/kripto.pdf) **[not opened]**

### Inferences
- What exists treats "Turkish alphabet plus Turkish statistics" as a manual-cryptanalysis aid. Nobody has:
  - (a) built an automatic solver with a Turkish n-gram LM;
  - (b) measured success rate against ciphertext length for Turkish;
  - (c) compared the 29-letter and folded 26-letter settings;
  - (d) handled Playfair or affine over Z_29.
- The project's direction is therefore novel relative to the Turkish literature, as long as it includes a systematic evaluation.

### Gaps
- My searches of DergiPark and YÖK did not cover IEEE SIU proceedings (IEEE Xplore was not searched directly). An SIU paper on Turkish substitution cipher breaking may exist; this is unconfirmed.
- I found no Turkish Playfair or affine cryptanalysis paper.

## 3. Cipher type identification and ML-based cryptanalysis for Turkish

### Takeaway
The only Turkish "cipher identification" I found is the rule-based IC/frequency decision tree in Arda et al. I found no ML-based (random forest, CNN or transformer) cipher-type classifier or neural decipherment work trained on Turkish.

### Cited findings
- Rule-based identification for Turkish **[verified]**:
  - Frequency distribution equal to Turkish → transposition.
  - Otherwise substitution; then IC ≈ 0.059 → monoalphabetic, and IC near 1/29 → polyalphabetic.
  - The same IC test is used to decide that the plaintext language is Turkish.
  - Source: [Arda, Buluş, Yerlikaya, EMO PDF](https://eski.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf)
- **Aldarrab, N. & May, J. (2021).** "Can Sequence-to-Sequence Models Crack Substitution Ciphers?" *ACL-IJCNLP 2021*, pp. 7226–7235.
  - A character Transformer (6+6 layers) is trained on random substitution keys.
  - It deciphers **without language ID**, across 14 languages.
  - It cracks the historical Borg cipher from its first 256 characters.
  - Sources: [ACL Anthology 2021.acl-long.561](https://aclanthology.org/2021.acl-long.561/); [arXiv 2012.15229](https://arxiv.org/abs/2012.15229)
  - The search summary did not show whether Turkish is among the 14 languages. Check the paper.

### Inferences
- A Turkish cipher-type classifier (features such as IC, chi-square against Turkish, periodic IC, doubled letters, even length and others, or a neural classifier) evaluated on 29-letter vs. folded text would be a new contribution.

### Gaps
- IEEE SIU and YÖK Tez were not exhaustively searched for "şifre türü tanıma" or "makine öğrenmesi kriptanaliz Türkçe".

## 4. Cryptanalysis for other agglutinative or morphologically rich languages, and multilingual decipherment

### Takeaway
The multilingual decipherment work comes from NLP (Hauer & Kondrak; Aldarrab & May; the Knight school) and treats languages as interchangeable LM plug-ins. For individual languages I found only sporadic work: an Arabic Vigenère GA using Quranic statistics, and the Hungarian/European historical ciphers in DECRYPT. I found nothing specific to Finnish, Korean, Kazakh or Azerbaijani in this pass.

### Cited findings
- **Hauer, B. & Kondrak, G. (2016).** "Decoding Anagrammed Texts Written in an Unknown Language and Script." *TACL* 4:75–86.
  - Three methods identify the source language of a monoalphabetic-substitution ciphertext; the best reaches 97% accuracy over **380 languages**.
  - Anagram-plus-substitution decoding reaches 93% average word accuracy on 50 ciphertexts in 5 languages.
  - Applied to the Voynich manuscript, it suggests Hebrew (speculative).
  - Sources: [ACL Anthology Q16-1006](https://aclanthology.org/Q16-1006/); [U. Alberta thesis, Hauer 2016](https://era.library.ualberta.ca/items/1ff57e8b-825a-40bb-b1b6-941c76f97a3f/download/4e7d9749-5583-4e07-b1e4-4a1d406eca18)
- **Arabic.**
  - A GA attack on Arabic Vigenère, with letter statistics from the Quran and the key length assumed known. *Iraqi Journal of Electrical and Electronic Engineering* 12(2):161–166, Dec 2016. — [IASJ PDF](https://iasj.rdd.edu.iq/journals/uploads/2024/12/20/6e0bfa4f1112f61d84d952431c94fbb2.pdf)
  - "Arabic text cryptanalysis using genetic algorithm" (e-Marefa). — [link](https://search.emarefa.net/en/detail/BIM-760907-arabic-text-cryptanalysis-using-genetic-algorithm) **[metadata only]**
- **Generic GA/metaheuristic substitution work** (language-agnostic or English):
  - Garg & Sherry (2005), GA vs. tabu search. — [RePEc](https://ideas.repec.org/a/sae/padigm/v9y2005i1p106-109.html)
  - Savić, Milić & Mazinjanin (2024), *JSIR* 83, doi:10.56042/jsir.v83i1.5324. — [PDF](https://or.niscpr.res.in/index.php/JSIR/article/download/5324/2389)
  - "Evolutionary computation in cryptanalysis of classical ciphers," *Tatra Mt. Math. Publ.* — [link](https://www.mat.savba.sk/ojs/index.php/TATRA/article/view/513)
- **DECRYPT/DECODE (Megyesi et al., Stockholm/Uppsala).**
  - Tools for transcription and cryptanalysis of historical ciphers.
  - The DECODE database holds thousands of ciphertexts and keys from the 14th century to 1965, mostly early modern European; material is released freely.
  - DECRYPT ran 2019–2024 with Swedish Research Council funding.
  - Sources: [Stockholm Univ. project page](https://www.su.se/english/research/research-catalogue/research-projects/d/decipherment-of-historical-manuscripts); [DECRYPT overview (UvA DARE)](https://dare.uva.nl/id/9db9c73b-4f87-4cec-bea4-8a14f5b7d3c5)
- HistoCrypt proceedings (Linköping ECP) are the main venue for historical cryptology. Examples include Slovak aristocratic encrypted documents. — [HistoCrypt 2020 proceedings](https://ep.liu.se/ecp/171/ecp2020_171.pdf); [Tatra Mt. 2022 paper on historical ciphers](https://www.sav.sk/journals/uploads/0210163306_10-2478-tmmp-2022-0019_Opt.pdf)

### Inferences
- In multilingual decipherment, morphology is never modelled explicitly. Language is just a character LM. A morphology-aware scorer (suffix inventory, vowel-harmony consistency) for an agglutinative language would be new across the board, not only for Turkish.

### Gaps
- **[unverified — from background knowledge]**:
  - Ravi & Knight, "Attacking decipherment problems optimally with low-order n-gram models" (EMNLP 2008)
  - Hauer, Hayward & Kondrak, "Solving substitution ciphers with combined language models" (COLING 2014)
  - Kambhatla, Mansouri Bigvand & Sarkar, "Decipherment of substitution ciphers with neural language models" (EMNLP 2018)
  - Nuhn, Schamper & Ney (ACL 2013), beam-search decipherment
  - These are standard baselines, but I did not verify them this session.
- I found no Hungarian-specific DECODE statistics, and no Finnish, Korean, Japanese, Kazakh, Azerbaijani, Persian or Hindi classical-cipher papers in this pass.

## 5. Ottoman and historical Turkish ciphers

### Takeaway
Ottoman diplomatic cryptography has a real historiography, almost entirely by **Sedat Bingöl** (Cryptologia 2022 ×2, a TTK book in 2025, a Humanitas article), plus archival work on encrypted 19th-century internal correspondence. Ottoman Ottoman-Turkish ciphertext corpora are not available as a machine-readable dataset, and I found no computational cryptanalysis of Ottoman ciphers.

### Cited findings
- **Bingöl, S. (2022).** "Methods for encryption in early 19th-century Ottoman diplomatic correspondence." *Cryptologia* 46(6):498–524. doi:10.1080/01611194.2021.1919943. It covers official Ottoman encryption from 1797 onward, based on archival encrypted documents, and the cipher and encoding methods of diplomats. — [Anadolu AVESİS](https://avesis.anadolu.edu.tr/yayin/fee2f333-c346-4943-8e10-fa1868799885/methods-for-encryption-in-early-19th-century-ottoman-diplomatic-correspondence)
- **Bingöl, S. (2022/2023).** "The changes in Ottoman diplomatic cryptography and its methods during the 19th century (1811–1877)." *Cryptologia* 47(6):541–569. doi:10.1080/01611194.2022.2092916. Restricted access. — [Anadolu repository](https://acikerisim.anadolu.edu.tr/entities/publication/d3749bed-c3a7-4134-b6b2-485deef0587a/full)
- **Bingöl, S. (2025).** *Osmanlı Resmî Yazışmalarında Şifreler ve Kodlar (Osmanlı Kriptografisi 1798–1877)*. Türk Tarih Kurumu. Known via a book review. — [DergiPark review](https://dergipark.org.tr/en/pub/alinterisosbil/article/1725654)
- Bingöl, "Serezli (Sirozî) Yusuf Paşa'nın Kriptografisi hakkında notlar" (*Humanitas*), and a DergiPark article on how the telegraph changed Ottoman encryption practice. **[search summary only; exact URLs among]** [DergiPark 2491394](https://dergipark.org.tr/en/download/article-file/2491394), [DergiPark 2658516](https://dergipark.org.tr/en/download/article-file/2658516), [DergiPark 2487286](https://dergipark.org.tr/tr/download/article-file/2487286)
- **Karabacak Yılmaz, M.** Encrypted documents in the 19th-century Ottoman archive, chosen for topics such as witchcraft and mahdism. It notes many encrypted letters in the Dahiliye Nezareti fonds. — [TTK PDF](https://ttk.gov.tr/wp-content/uploads/2024/06/69-MelikeKarabacakYilmaz.pdf)
- Devlet Arşivleri (2017), *Arşiv Belgelerine Göre Osmanlı'da İstihbarat*, gives context. The Ottoman Archive series HR.ŞFR (Hariciye Şifre) holds encrypted diplomatic telegrams. — [Devlet Arşivleri](https://www.devletarsivleri.gov.tr/cdn?fileId=174) (HR.ŞFR mention is from a search summary; verify)
- I found no HistoCrypt paper on Ottoman material. — [HistoCrypt proceedings](https://ep.liu.se/ecp/171/ecp2020_171.pdf)

### Inferences
- Ottoman ciphers were mostly numeric codes or nomenclators over Ottoman-Arabic script. Breaking them would need Ottoman Turkish LMs, which is far from a modern Latin-script trigram LM. As a novel contribution it is high-risk and data-poor (no public transcribed dataset). It works better as motivation or related work than as the core contribution.

### Gaps
- I did not confirm whether DECODE contains any Ottoman or Turkish-language records. Search de-crypt.org directly.
- I found no machine-readable Ottoman cipher corpus.

## 6. Effect of diacritic removal (ASCII folding) on n-gram LMs and cryptanalysis; Turkish deasciification

### Takeaway
Turkish deasciification is a mature task. Yüret's GPA decision lists and later seq2seq models show that folding is lossy but largely recoverable from context. I found **no study measuring how folding affects classical-cipher breaking**, for Turkish or for any other language. Testing 29-letter vs. 26-letter breaking at short lengths is an open, cheap and clearly novel experiment.

### Cited findings
- **Yuret, D. & de la Maza, M. (2006).** "The greedy prepend algorithm for decision list induction." *ISCIS 2006*, İstanbul. The Turkish deasciifier decision list was learned from about 1M words of news text with GPA, and it underlies the Emacs turkish-mode and the JS/C++/Python ports. — [Lingua::TR::ASCII docs](https://metacpan.org/module/Lingua::TR::ASCII); [meacer/deasciifier](https://github.com/meacer/deasciifier); [emres/turkish-deasciifier](https://awesome.ecosyste.ms/projects/github.com%2Femres%2Fturkish-deasciifier)
  - The README of the Python port says deasciification "doesn't work 100%" and is still an active research topic. — [same](https://awesome.ecosyste.ms/projects/github.com%2Femres%2Fturkish-deasciifier)
- "Diacritics correction in Turkish with context-aware sequence to sequence modeling" (TR Dizin). — [TR Dizin](https://search.trdizin.gov.tr/yayin/detay/1142617) **[metadata only]**
- "DeASCIIfication approach to handle diacritics in Turkish information retrieval" (Anadolu Üniv.). — [link](https://earsiv.anadolu.edu.tr/xmlui/handle/11421/19829) **[metadata only]**
- A METU thesis on Turkish diacritic restoration. — [METU open](https://open.metu.edu.tr/bitstream/handle/11511/101812/index.pdf) **[not opened]**

### Inferences (hypotheses to test, not established findings)
- **Arguments that folding helps at short lengths:**
  - Fewer symbols mean fewer parameters to estimate. This matters with a ~67-paragraph corpus, because sparse trigram counts over 29³ = 24,389 cells vs. 26³ = 17,576 cells.
  - Key space is smaller.
  - The IC gap from random is larger.
- **Arguments that keeping Turkish letters helps:**
  - ğ never starts a word, and ı/i and ö/o/ü/u follow vowel harmony. These give strong distinctive constraints that a hill-climber can exploit, and a substitution key that maps rare letters (ğ, j, f) is better pinned.
  - Folding I+İ creates one 13.5% super-letter, which blurs the most informative vowel distinction.
  - The prediction is a crossover: folding wins at very short lengths or with a tiny corpus, and the full alphabet wins once there is enough text or LM data. This is untested.
- Recommended framing for the project: "Effect of alphabet folding on automatic cryptanalysis of Turkish: 29 vs. 26 letters across cipher families (Caesar, affine over Z_29 vs. Z_26, Vigenère, substitution, Playfair 6×5 vs. 5×5)". Add a morphology-aware fitness (suffix-list or vowel-harmony bonus) and measure success rate against ciphertext length plus an empirical unicity estimate. Nothing I found covers this combination.

### Gaps
- I found no paper on diacritics or folding effects in classical cryptanalysis for any language. That absence may come from search coverage limits, but neither the Turkish nor the multilingual searches surfaced one.
