# LM-based automatic cryptanalysis of classical ciphers: short texts, spurious decipherments, model selection, unicity distance, confidence/abstention

Scope note: 16 tool calls total. Several primary PDFs (ACL Anthology C14-1218 and D08-1085, the HistoCrypt 2019 Playfair PDF) timed out or were image-only scans, so some details come from abstracts, catalogue records and the authors' own published statements. Items marked "[from prior knowledge, not re-verified this session]" are standard bibliographic facts that I did not fetch here. The report writer should treat them as likely correct but should check them before using them as quotes.

## (1) LM/n-gram solvers and their reported minimum lengths

### Takeaway
The main LM-driven solvers include Jakobsen, Olson, Ravi & Knight, Hauer et al., Kambhatla et al., Aldarrab & May, Lasry/Kopal/Wacker (CrypTool 2), and Cowan for Playfair. They report success down to very short lengths, but only with high-order n-grams. Lasry says explicitly that lower-order n-grams fail on short texts because SA-found spurious keys outscore the true key. That matches the user's own finding.

### Cited Findings
- George Lasry, *A Methodology for the Cryptanalysis of Classical Ciphers with Search Metaheuristics*. PhD dissertation, Univ. Kassel, 2017; Kassel University Press, 2018, ISBN 978-3-7376-0458-1, 227 pp. Supervisor: Arno Wacker; referee: Bernhard Esslinger. It presents a framework mainly built on hill climbing and simulated annealing. Case studies include Hagelin M-209, Playfair, double transposition, and SIGABA. — [KOBRA Kassel record](https://kobra.uni-kassel.de/handle/123456789/15274?show=full); [dblp](https://dblp.uni-trier.de/rec/phd/dnb/Lasry18.html); [Lasry ITeG talk 2015](https://uni-kassel.de/forschung/files/ITeG/Veranstaltungen/2015/2015_10_02_ITeG_Research_Talk_by_George_Lasry.pdf)
- Lasry, Kopal, Wacker, "Ciphertext-only cryptanalysis of short Hagelin M-209 ciphertexts", Cryptologia (2018). It uses nested HC/SA and recovers the full key from ciphertext-only messages as short as about 500 letters. — [BL catalogue entry](https://eld.bl.uk/catalog/100069542263_0x000001)
- **Playfair, 40 letters (2018 challenge).** Nils Kopal broke it "with CrypTool 2 and George Lasry's Playfair analysis algorithm (based on simulated annealing)". Lasry describes his attack as "simulated annealing, using hexagrams (6-grams) for the scoring function". He states that "Lower n-grams (e.g. trigrams, and even 4-grams and 5-grams) are not effective with short ciphertexts" because "garbage decryptions get scores higher than for the correct one, from 'spurious' keys obtained by simulated annealing". Lasry also wrote "even with hexagrams, there are still too many high-score spurious decryptions". Kopal: "The plaintext popped up during the analysis but disappeared since others had a higher score". The final solution needed a crib ("meetyou"). An earlier 50-letter random-matrix Playfair solved by Lasry was called the "world record". — [Klaus Schmeh, Klausis Krypto Kolumne, 8 Dec 2018](https://scienceblogs.de/klausis-krypto-kolumne/2018/12/08/playfair-cipher-is-it-breakable-if-the-message-has-only-40-letters/?all=1); related posts: [50 letters (Apr 2018)](https://scienceblogs.de/klausis-krypto-kolumne/2018/04/07/playfair-cipher-is-it-unbreakable-if-the-message-has-only-50-letters/?all=1), [30 letters (Apr 2019)](https://scienceblogs.de/klausis-krypto-kolumne/2019/04/15/playfair-cipher-is-it-breakable-if-the-message-has-only-30-letters/?all=1)
- Sources disagree on the Playfair minimum length. A search snippet says Lasry suggested that under 70–80 characters may be "very difficult", while a Lasry paper says 80-letter ciphertexts can be solved. The 40/50-letter solutions above needed hexagrams and/or cribs. — [Schmeh blog](https://scienceblogs.de/klausis-krypto-kolumne/2018/12/08/playfair-cipher-is-it-breakable-if-the-message-has-only-40-letters/?all=1); HistoCrypt 2019 PDF (image-only, could not extract): [ep.liu.se/ecp/158/010](https://ep.liu.se/ecp/158/010/ecp19158010.pdf)
- M. J. Cowan, "Breaking Short Playfair Ciphers with the Simulated Annealing Algorithm", Cryptologia 32(1), 2008, DOI 10.1080/01611190701743658. This is the SA baseline that later Playfair solvers built on. — [Crossref](https://api.crossref.org/works/10.1080%2F01611190701743658)
- Hauer, Hayward, Kondrak, "Solving Substitution Ciphers with Combined Language Models", COLING 2014, pp. 2314–2325. Combines character n-gram and word LMs. (The PDF timed out, so its length/accuracy table was not extracted.) — [ACL Anthology C14-1218](https://aclanthology.org/C14-1218/)
- Ravi & Knight, "Attacking Decipherment Problems Optimally with Low-Order N-gram Models", EMNLP 2008, pp. 812–819. Uses integer programming so that no key is skipped (exact search under a low-order LM). Includes "an empirical investigation of Shannon's (1949) theory of uncertainty in decipherment". — [ACL Anthology D08-1085](https://aclanthology.org/D08-1085/)
- Kambhatla, Mansouri Bigvand, Sarkar, "Decipherment of Substitution Ciphers with Neural Language Models", EMNLP 2018, pp. 869–874. Beam search that scores the full candidate plaintext with a neural LM, plus a new rest-cost estimate. Reports much lower error with smaller beams on hard ciphers (e.g., Beale). — [ACL Anthology D18-1102](https://aclanthology.org/D18-1102/)
- Aldarrab & May, "Can Sequence-to-Sequence Models Crack Substitution Ciphers?", ACL-IJCNLP 2021. Multilingual (14 languages), works without explicit language ID, and is robust to length, no-space and noise conditions. Cracked the Borg cipher from its first 256 characters. — [ACL 2021.acl-long.561](https://aclanthology.org/2021.acl-long.561/); [arXiv 2012.15229](https://arxiv.org/abs/2012.15229)
- Olson, "Robust Dictionary Attack of Short Simple Substitution Ciphers", Cryptologia 2007. Targets short cryptograms and reports partial as well as full solutions, which it says creates a bias towards more-complete solutions. — [PDF](https://april.eecs.umich.edu/media/media/media/pdfs/olson2007crypt.pdf)
- Nuhn & Knight, "Cipher Type Detection", EMNLP 2014, pp. 1769–1773, DOI 10.3115/v1/D14-1185. A classifier that predicts the cipher type from ciphertext features. They note that existing tools rely on "a more or less educated guess" about the cipher type. — [ACL Anthology D14-1185](https://aclanthology.org/D14-1185/)
- Lasry/Kopal-style hill climbing is taught as standard (CrypTool 2 overview). — [CT20years "Modern Cryptanalysis of Historical Ciphers"](https://www.cryptool.org/media/post-contents/20-years-cryptool/CT20years_Modern_Cryptanalysis_of_Historical_Ciphers.pdf)
- Short Vigenère: "Breaking Short Vigenere Ciphers", Cryptologia 2008. It says Kasiski and Friedman both fail on short texts or texts without repetitions, and it narrows the key space with logic, reverse digram frequency, and language properties. — [WorldCat record](https://search.worldcat.org/oclc/6895571168)
- Vigenère key-length estimation: IC-based estimates become unreliable as key length grows. Recent work includes twist algorithms (Barr & Simoson, Cryptologia 2015; Park et al. 2020) and NN estimators. — [arXiv 2312.09956](https://arxiv.org/abs/2312.09956); [arXiv 2309.15240](https://arxiv.org/pdf/2309.15240). An HMM approach claims to need less ciphertext than a GAN and to estimate key length better than the Friedman test. — [HistoCrypt 2018, ep.liu.se/ecp/149/011](https://ep.liu.se/ecp/149/011/ecp18149011.pdf)
- [from prior knowledge, not re-verified this session] T. Jakobsen, "A fast method for cryptanalysis of substitution ciphers", Cryptologia 19(3):265–274, 1995 (digram-matrix hill climbing).

### Inferences
- The user saw overfitting with a trigram LM (+0.28 nats/bits per char for wrong decrypts at 50 letters). This is the same phenomenon Lasry reports qualitatively for Playfair with 3–5-grams. The literature's standard fixes are higher-order n-grams (hexagrams, 8-grams), cribs, or longer texts. Complexity penalties and calibrated rejection are not standard fixes.
- Published "minimum length" claims are usually best-case challenge solutions found with human-in-the-loop checking (cribs, eyeballing). They are not automatic rates with a false-acceptance criterion.

### Gaps
- Exact accuracy-vs-length tables for Hauer 2014, Ravi & Knight 2008, and Kambhatla 2018 were not extracted (PDF timeouts). Check them directly.
- No Lasry statement on Vigenère minimum length with LM attacks was found in this session.

## (2) Unicity distance theory and empirical spurious-key studies

### Takeaway
Shannon's U = H(K)/D. Hellman (1977) bounds the expected spurious keys at about 2^(H(K) − nD). Deavours (1977) computed unicity points per cipher type. A 2024 arXiv paper finds that empirical uniqueness for substitution comes about 10 letters earlier than Shannon's ~28. I found no Turkish unicity-distance computation.

### Cited Findings
- [from prior knowledge, not re-verified this session] C. E. Shannon, "Communication Theory of Secrecy Systems", Bell System Technical Journal 28(4):656–715, 1949, DOI 10.1002/j.1538-7305.1949.tb00928.x. Defines unicity distance and the "equivocation" of the key.
- U ≈ H(K)/D. For English, with about 1.5 bits/letter entropy against a 4.7-bit max, D ≈ 3.2 bits/letter. — [Wikipedia: Unicity distance](https://en.wikipedia.org/wiki/Unicity_distance)
- M. E. Hellman, "An Extension of the Shannon Theory Approach to Cryptography", IEEE Trans. Inf. Theory IT-23(3):289–294, 1977. Defines the number of spurious key decipherments and bounds its expectation. Beauchemin & Brassard (1988) restate and generalise it to non-uniform plaintext and key distributions. — [Hellman PDF (Stanford)](https://www-ee.stanford.edu/~hellman/publications/25.pdf); [dblp](https://dblp.org/rec/journals/tit/Hellman77.html). The exact exponent constant (whether it is 2^(H(K)−nD) or 2^(H(K)−nD−1)) was not confirmed from the original.
- C. A. Deavours, "Unicity Points in Cryptanalysis", Cryptologia 1(1):46–68, 1977, DOI 10.1080/0161-117791832797. This is the standard per-cipher unicity table. — [dblp Cryptologia vol. 1](https://dblp.org/db/journals/cryptologia/cryptologia1.html); [Wikipedia](https://en.wikipedia.org/wiki/Unicity_distance)
- Playfair unicity distance is quoted as about 27 letters by a commenter on Schmeh's blog. Another commenter there: "In general you may need 4 times more characters (100 or more)". These are commenter statements, not primary sources. — [Schmeh blog 2018](https://scienceblogs.de/klausis-krypto-kolumne/2018/12/08/playfair-cipher-is-it-breakable-if-the-message-has-only-40-letters/?all=1)
- Fangyuan Lin, "Revisiting Unicity Distance: A Channel Transmission Perspective and Its Limits", arXiv:2410.14816 (2024, revised later). Models substitution as a noisy channel. Empirically, more than 99% of passages from six novels were uniquely identifiable at 18 letters, against the classical estimate of about 28. N-gram LMs predicted recovery probability better than the formula. Cites Hellman's warning that the classical estimate can mislead. — [arXiv 2410.14816](https://arxiv.org/abs/2410.14816)
- Ravi & Knight (EMNLP 2008) explicitly ran an "empirical investigation of Shannon's (1949) theory of uncertainty in decipherment" using exact (ILP) decoding with n-gram LMs. — [ACL D08-1085](https://aclanthology.org/D08-1085/)
- Turkish: Dalkılıç & Dalkılıç, "On the Entropy, Redundancy and Compression of Contemporary Printed Turkish" (c. 2000). I saw only the title, cited in a Turkish crypto paper. A 2002 ADVIS paper studies Turkish letter, digram and trigram statistics for cryptanalysis, and a Turkish Vigenère cryptanalysis paper finds that language-specific measurements are critical. — [EMO paper listing references](https://www.emo.org.tr/ekler/1da609c519d77b2_ek.pdf); [Springer ADVIS 2002 chapter](https://springerlink.bibliotecabuap.elogim.com/chapter/10.1007/3-540-36077-8_14); [IYTE thesis T000055](https://gcris.iyte.edu.tr/bitstream/11147/3872/1/T000055.PDF); [Turkish Markov word model thesis](https://acikbilim.yok.gov.tr/handle/20.500.12812/643129)

### Inferences
- Unicity distance is a property of the cipher and the language, while the user's overfitting gap is a property of the LM and the search. A trigram LM measures redundancy at an effective D well below the language's true redundancy, so the "effective unicity distance" for an LM-driven solver is larger than Shannon's figure. This is consistent with Lasry's hexagram-vs-trigram observation and Lin's finding that LM-based predictions differ from the formula.
- Using Hellman's bound, the log-number of spurious keys ≈ H(K) − nD. A penalty that scales with H(K), i.e. the number of key parameters, and falls with n is theoretically motivated. The user's C/√n form differs from the linear-in-n form implied by Hellman and Shannon. BIC-style penalties are (k/2)·log n in total, or (k/2)·log n / n per character.

### Gaps
- No published unicity-distance value for Turkish (or other agglutinative languages) was found. The Dalkılıç entropy figures could not be retrieved.
- Deavours' table values (Vigenère, Playfair, columnar) were not extracted from the paper itself.

## (3) MDL/BIC/AIC or parameter-count penalties for choosing among cipher hypotheses or key lengths

### Takeaway
I found no peer-reviewed paper that frames cipher-family selection, or Vigenère period selection, as penalised model selection (MDL/BIC/AIC/Bayes factors) tied to unicity distance. Cipher-type identification in the literature is done with feature classifiers (Nuhn & Knight 2014), or by hand. Key length is chosen with Kasiski/IC/twist/NN statistics, not information criteria.

### Cited Findings
- Nuhn & Knight 2014 frame cipher-type detection as supervised classification from ciphertext statistics, not as a comparison of decipherment likelihoods across hypotheses. — [ACL D14-1185](https://aclanthology.org/D14-1185/)
- Vigenère key-length methods in the recent literature (IC/Friedman, Kasiski, twist, NN, HMM) do not use information criteria. — [arXiv 2312.09956](https://arxiv.org/abs/2312.09956); [arXiv 2309.15240](https://arxiv.org/pdf/2309.15240); [HistoCrypt 2018 HMM](https://ep.liu.se/ecp/149/011/ecp18149011.pdf)
- A search for "minimum description length"/"Bayesian information criterion" together with Vigenère key length returned nothing relevant. — (negative search result, see the Vigenère links above)
- Non-academic prior art: a GitHub project ("personals-solver", short OCR-damaged Victorian newspaper ciphers) is described in a search snippet as selecting the cipher family by subtracting a penalty proportional to the number of key parameters from the LM score. It reportedly notes that 40–200-letter texts often are not identifiable, and that all of its control-passing items were false positives. Unverified: I did not open the repo, and its authorship and date are unknown. Treat it as weak and possibly recent prior art. — [github.com/Frostbyrne/personals-solver](https://github.com/Frostbyrne/personals-solver)
- Another GitHub toolkit (ciphersleuth) fingerprints the cipher statistically and then breaks it with an n-gram LM. When it fails, it reports the top candidate rather than claiming success. Unverified. — [github.com/notPlancha/ciphersleuth](https://github.com/notPlancha/ciphersleuth)

### Inferences
- The user's idea is a parameter-count penalty on the LM score when comparing breakers (Caesar 1 param, affine 2, Vigenère k, substitution/Playfair 25), justified by unicity distance and spurious-key theory. On the evidence here it appears novel in the academic literature, but at least one open-source tool (above) seems to use a similar heuristic. The claim of novelty should be stated carefully: "not found in the peer-reviewed literature surveyed".
- The theoretically tidiest framing is the expected max-score inflation of an optimised fit. For k free parameters fitted to n symbols, that inflation is roughly ∝ k·log(stuff)/n per character (BIC/MDL), or ∝ H(K)/n by Hellman. The empirical C/√n could be compared against these forms.

### Gaps
- Bayes-factor or marginal-likelihood comparison across cipher families was not found. Bayesian decipherment work (e.g., Ravi & Knight's Bayesian/Gibbs papers; Snyder et al. 2010 lost languages; Berg-Kirkpatrick & Klein) was not checked in this session for model-selection discussion.
- Knight et al. 2006 "Unsupervised analysis for decipherment problems" (COLING/ACL 2006) was not fetched. It may discuss overfitting or EM local optima, but I could not confirm whether it discusses model selection.

## (4) Confidence calibration / abstention / probability that a decipherment is correct

### Takeaway
I found no peer-reviewed cryptanalysis work that calibrates the probability that a decipherment is correct, abstains, or uses optimiser-produced wrong decrypts as hard negatives. In practice correctness is judged by humans (readability, cribs), and the literature openly reports spurious high-scoring outputs.

### Cited Findings
- Practitioners judge correctness manually. In the 40-letter Playfair case, the correct plaintext was outscored by spurious keys, and recognition plus a crib were needed. — [Schmeh blog 2018](https://scienceblogs.de/klausis-krypto-kolumne/2018/12/08/playfair-cipher-is-it-breakable-if-the-message-has-only-40-letters/?all=1)
- Olson 2007 ranks partial and full solutions to handle ambiguity in short substitution ciphers. This is ranking, not calibration. — [PDF](https://april.eecs.umich.edu/media/media/media/pdfs/olson2007crypt.pdf)
- Lin 2024 gives an empirical probability of unique recoverability as a function of length, a population-level (not per-instance) "don't answer" region. — [arXiv 2410.14816](https://arxiv.org/abs/2410.14816)
- Non-academic: an educational cipher tool (cipher-detective-ai) lists "confidence calibration" (isotonic mapping to measured accuracy) as roadmap work. It describes its current confidence as heuristic, and it reports success rates over 20 trials per length (40–300 letters). Unverified. — [github.com/systemslibrarian/cipher-detective-ai](https://github.com/systemslibrarian/cipher-detective-ai)
- Possibly relevant, but only titles were seen and not checked: "Attention-Augmented LSTMs for Automatic Homophonic Ciphertext Decipherment" (arXiv 2606.05078, 2026) — [arXiv](https://arxiv.org/pdf/2606.05078); the Zodiac 340 solution paper (arXiv 2403.17350), where the solvers had to argue that the solution was not spurious — [arXiv](https://arxiv.org/pdf/2403.17350); "Solving Historical Dictionary Codes with a Neural Language Model" (arXiv 2010.04746) — [arXiv](https://arxiv.org/pdf/2010.04746)

### Inferences
- The combination of (a) a logistic acceptance model, (b) hard negatives produced by running the optimisers on wrong hypotheses or random/other texts, and (c) reporting the false-acceptance rate (191/630 → 20/630) looks like a genuine methodological contribution relative to the surveyed literature. It parallels selective prediction and calibration in ML, but I found no direct cryptanalysis precedent.
- The Zodiac 340 solution and Lasry's work used statistical arguments that a solution is not spurious (e.g., comparing against scores of random/garbage decryptions). These are the closest academic analogues and are worth checking.

### Gaps
- Selective prediction or calibration papers in NLP decipherment (ACL Anthology) were not searched specifically.
- I did not check whether the Zodiac 340 paper (Oranchak, Blake, Van Eycke) quantifies a false-solution probability.

## (5) Minimal ciphertext length per cipher type with modern solvers

### Takeaway
Reported best cases: simple substitution needs about 18–28 letters for theoretical uniqueness, with practical automatic solving usually requiring more. Playfair has been solved at 40–50 letters with hexagram SA (with human or crib help), with 70–100+ letters more typical. Hagelin M-209 needs about 500 letters. Short Vigenère is a recognised hard case for Kasiski/IC. These figures are English-based. No Turkish-specific minima were found.

### Cited Findings
- Substitution: unicity ≈ 28 letters (classical), with empirical uniqueness at 18 letters for >99% of passages. — [arXiv 2410.14816](https://arxiv.org/abs/2410.14816)
- Playfair: 50 letters (Lasry, the "world record"), then 40 letters (Kopal using Lasry's hexagram SA plus a crib). Unicity about 27 per a blog commenter, with "4 times more" (100+) often needed in practice. — [Schmeh blog 2018](https://scienceblogs.de/klausis-krypto-kolumne/2018/12/08/playfair-cipher-is-it-breakable-if-the-message-has-only-40-letters/?all=1)
- Hagelin M-209 ciphertext-only: about 500 letters. — [Lasry, Kopal, Wacker, Cryptologia](https://eld.bl.uk/catalog/100069542263_0x000001)
- Borg cipher (substitution, historical): 256 characters were enough for the seq2seq model. — [Aldarrab & May 2021](https://aclanthology.org/2021.acl-long.561/)
- Short Vigenère: standard Kasiski/Friedman fail on short texts or texts without repetitions. — [Cryptologia 2008 "Breaking Short Vigenere Ciphers"](https://search.worldcat.org/oclc/6895571168)

### Inferences
- With a trigram LM, and given Turkish's larger alphabet (29 letters, including ç ğ ı ö ş ü) plus agglutinative morphology, the effective minimum lengths for substitution and Playfair are likely well above these English best cases. This is consistent with the user's 50-letter overfitting result. It is an inference only; no Turkish measurement was found.

### Gaps
- No modern systematic per-cipher minimum-length benchmark with automatic (no-human) success criteria was found.
- Columnar transposition minimum lengths with LM scoring were not found in this session.
