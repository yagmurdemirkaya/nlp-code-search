# Kaynakça (Faz 13a aday listesi, Faz 13b'de doğrulandı)

Biçim: şablondaki kaynak biçimi — `Soyad, A., Soyad, B. Yıl. "Başlık", Yayın, cilt(sayı), sayfa. DOI: …`.

**Makine tarafından okunur biçim.** Her girdi bir başlık satırı ve bir künye satırıdır:

```
### <anahtar> | <metin içi etiket> | <durum>
<künye, tek satır>
```

- `rapor.md`'de atıf `{{cite:anahtar}}` → "(Etiket)", birden çok atıf `{{cite:a;b}}` → "(Etiket A; Etiket B)", anlatı içinde `{{citet:anahtar}}` → "Soyad vd. (Yıl)". KAYNAKLAR bölümünde her girdi ayrı paragrafta `{{ref:anahtar}}` olarak yazılır ve künye satırıyla değiştirilir.
- `python -m report.check_numbers` denetler: metinde atıf yapılan her anahtar bu dosyada var; KAYNAKLAR'daki girdiler ile metinde atıf yapılanlar birebir aynı; KAYNAKLAR künyeye göre alfabetik; atıf yapılan her girdinin durumu `verified`.
- Durum: `verified` = ekip tarafından 13 Aralık 2026'da (digrazia2023, gu2018, karpukhin2020, textbook: 18 Aralık 2026) ACL Anthology, yayıncı sayfaları, DOI kayıtları ve arXiv ile karşılaştırıldı (OPUS-MT: aynı gün ACL Anthology). `TO VERIFY` = henüz doğrulanmadı; atıf yapılırsa denetim başarısız olur. `PENDING` = bilgi bekleniyor.
- `- ` ile başlayan satırlar nottur (raporda kullanılmaz).

## A. Makaleler ve kitaplar

### cohen1960 | Cohen, 1960 | verified
Cohen, J. 1960. "A coefficient of agreement for nominal scales", Educational and Psychological Measurement, 20(1), 37–46. DOI: 10.1177/001316446002000104.
- Raporda: 2.6, 2.8 (kappa).

### cormack2009 | Cormack vd., 2009 | verified
Cormack, G. V., Clarke, C. L. A., Büttcher, S. 2009. "Reciprocal rank fusion outperforms Condorcet and individual rank learning methods", Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval, 758–759. DOI: 10.1145/1571941.1572114.
- Raporda: 2.3 (RRF).

### digrazia2023 | Di Grazia ve Pradel, 2023 | verified
Di Grazia, L., Pradel, M. 2023. "Code search: A survey of techniques for finding code", ACM Computing Surveys, 55(11), 220:1–220:31. DOI: 10.1145/3565971.
- Raporda: 1.1 (alan derlemesi; sözcük uyuşmazlığı temel güçlük). Ekip tarafından 18 Aralık 2026'da ACL Anthology, DBLP ve Crossref ile doğrulandı. Soyadı "Di Grazia".

### textbook | Aslan, 2026 | verified
Aslan, Ö. 2026. Doğal Dil İşleme: Temeller, Modeller ve Yöntemler (sürüm 1.1.1, 29 Eylül 2026). Ders materyali (yayımlanmamış), Afyon Kocatepe Üniversitesi, Bilgisayar Mühendisliği Bölümü.
- Ders materyali (öğretim üyesinin yapay zekâ desteğiyle hazırladığı, yayımlanmamış ders kitabı; yayımlanmış bir kitap değildir). Ekip tarafından 18 Aralık 2026'da doğrulandı. Başlık ve sürüm PDF kapağından (Faz 14-2: sürüm künyeye eklendi).
- Raporda "ders materyali" olarak anılır; teknik bir ifadede birincil kaynak varsa onunla birlikte atıf yapılır (Faz 14). Atıf yerleri: 1.1, 2.1, 2.3, 2.4 (iki kez), 2.6 (iki kez).

### efron1993 | Efron ve Tibshirani, 1993 | verified
Efron, B., Tibshirani, R. J. 1993. An Introduction to the Bootstrap. Chapman & Hall, New York. DOI: 10.1201/9780429246593.
- Raporda: 2.4 (bootstrap güven aralığı).

### feng2020 | Feng vd., 2020 | verified
Feng, Z., Guo, D., Tang, D., Duan, N., Feng, X., Gong, M., Shou, L., Qin, B., Liu, T., Jiang, D., Zhou, M. 2020. "CodeBERT: A pre-trained model for programming and natural languages", Findings of the Association for Computational Linguistics: EMNLP 2020, 1536–1547. DOI: 10.18653/v1/2020.findings-emnlp.139.
- Raporda: 1.1 (ilgili çalışmalar).

### gu2018 | Gu vd., 2018 | verified
Gu, X., Zhang, H., Kim, S. 2018. "Deep code search", Proceedings of the 40th International Conference on Software Engineering (ICSE 2018), 933–944. DOI: 10.1145/3180155.3180167.
- Raporda: 1.1 (erken sinirsel kod arama, ortak gömme uzayı). Doğrulama: 18 Aralık 2026 (DBLP, Crossref).

### guo2022 | Guo vd., 2022 | verified
Guo, D., Lu, S., Duan, N., Wang, Y., Zhou, M., Yin, J. 2022. "UniXcoder: Unified cross-modal pre-training for code representation", Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers), 7212–7225. DOI: 10.18653/v1/2022.acl-long.499.
- Raporda: 2.3, 2.9 (Ek B: ön eğitim verisi C4 + CodeSearchNet).

### husain2019 | Husain vd., 2019 | verified
Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., Brockschmidt, M. 2019. "CodeSearchNet Challenge: Evaluating the state of semantic code search", arXiv:1909.09436. DOI: 10.48550/arXiv.1909.09436.
- Raporda: 1.1, 2.2, 2.6.

### jarvelin2002 | Järvelin ve Kekäläinen, 2002 | verified
Järvelin, K., Kekäläinen, J. 2002. "Cumulated gain-based evaluation of IR techniques", ACM Transactions on Information Systems, 20(4), 422–446. DOI: 10.1145/582415.582418.
- Raporda: 2.4 (nDCG@10).

### kamphuis2020 | Kamphuis vd., 2020 | verified
Kamphuis, C., de Vries, A. P., Boytsov, L., Lin, J. 2020. "Which BM25 do you mean? A large-scale reproducibility study of scoring variants", Advances in Information Retrieval (ECIR 2020), LNCS 12036, 28–34. DOI: 10.1007/978-3-030-45442-5_4.
- Raporda: 2.3, 2.5 (IDF türleri).

### karpukhin2020 | Karpukhin vd., 2020 | verified
Karpukhin, V., Oğuz, B., Min, S., Lewis, P., Wu, L., Edunov, S., Chen, D., Yih, W.-t. 2020. "Dense passage retrieval for open-domain question answering", Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), 6769–6781. DOI: 10.18653/v1/2020.emnlp-main.550.
- Raporda: 1.1 (açık alan soru yanıtlamada eğitilmiş yoğun erişim BM25'i geçti). Doğrulama: 18 Aralık 2026 (ACL Anthology, Crossref).

### lu2024 | Lù, 2024 | verified
Lù, X. H. 2024. "BM25S: Orders of magnitude faster lexical search via eager sparse scoring", arXiv:2407.03618. DOI: 10.48550/arXiv.2407.03618.
- Raporda: 2.3 (bm25s ile çapraz kontrol).

### mcnemar1947 | McNemar, 1947 | verified
McNemar, Q. 1947. "Note on the sampling error of the difference between correlated proportions or percentages", Psychometrika, 12(2), 153–157. DOI: 10.1007/BF02295996.
- Raporda: 2.4.

### reimers2019 | Reimers ve Gurevych, 2019 | verified
Reimers, N., Gurevych, I. 2019. "Sentence-BERT: Sentence embeddings using Siamese BERT-networks", Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP), 3982–3992. DOI: 10.18653/v1/D19-1410.
- Raporda: 2.3.

### reimers2020 | Reimers ve Gurevych, 2020 | verified
Reimers, N., Gurevych, I. 2020. "Making monolingual sentence embeddings multilingual using knowledge distillation", Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), 4512–4525. DOI: 10.18653/v1/2020.emnlp-main.365.
- Raporda: 2.6 (çok dilli MiniLM).

### robertson2009 | Robertson ve Zaragoza, 2009 | verified
Robertson, S., Zaragoza, H. 2009. "The probabilistic relevance framework: BM25 and beyond", Foundations and Trends in Information Retrieval, 3(4), 333–389. DOI: 10.1561/1500000019.
- Raporda: 1.1, 2.3.

### smucker2007 | Smucker vd., 2007 | verified
Smucker, M. D., Allan, J., Carterette, B. 2007. "A comparison of statistical significance tests for information retrieval evaluation", Proceedings of the 16th ACM Conference on Information and Knowledge Management (CIKM), 623–632. DOI: 10.1145/1321440.1321528.
- Raporda: 2.4.

### tiedemann2020 | Tiedemann ve Thottingal, 2020 | verified
Tiedemann, J., Thottingal, S. 2020. "OPUS-MT – Building open translation services for the World", Proceedings of the 22nd Annual Conference of the European Association for Machine Translation, 479–480. https://aclanthology.org/2020.eamt-1.61 (DOI yok).
- Raporda: 2.6 (çeviri-sonra-arama).

### wang2020 | Wang vd., 2020 | verified
Wang, W., Wei, F., Dong, L., Bao, H., Yang, N., Zhou, M. 2020. "MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers", Advances in Neural Information Processing Systems 33 (NeurIPS 2020), 5776–5788.
- Raporda: 2.3 (MiniLM mimarisi anılırsa).

### wolf2020 | Wolf vd., 2020 | verified
Wolf, T., Debut, L., Sanh, V., Chaumond, J., Delangue, C., Moi, A., Cistac, P., Rault, T., Louf, R., Funtowicz, M., Davison, J., Shleifer, S., von Platen, P., Ma, C., Jernite, Y., Plu, J., Xu, C., Le Scao, T., Gugger, S., Drame, M., Lhoest, Q., Rush, A. 2020. "Transformers: State-of-the-art natural language processing", Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: System Demonstrations, 38–45. DOI: 10.18653/v1/2020.emnlp-demos.6.
- İsteğe bağlı (2.3 / 2.7, yazılım). Yazar listesi ACL Anthology BibTeX'inden (wolf-etal-2020-transformers) tamamlandı.

## B. Veri kümeleri (doğrulanmadı)

### csn_hf | Husain vd., 2019 | TO VERIFY
Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., Brockschmidt, M. 2019. "CodeSearchNet" (Python; valid ve test dosyaları) [Veri kümesi], Hugging Face Hub code-search-net/code_search_net, revizyon {{num:data.revision_full}}. Erişim: 5 Kasım 2026.
- Lisans alanı "other" (her örnek kendi deposunun lisansını taşır). Metinde makale (husain2019) ile birlikte anılabilir; ayrı girdi gerekip gerekmediği ekip kararı.

### csn_queries | GitHub, 2019 | TO VERIFY
GitHub. 2019. "CodeSearchNet: 99 doğal dil sorgusu ve ilgililik etiketleri" (resources/queries.csv, resources/annotationStore.csv) [Veri kümesi], github/CodeSearchNet, commit {{num:real.commit_full}}, MIT. Erişim: 28 Kasım 2026.

## C. Önceden eğitilmiş modeller (doğrulanmadı; yıl bilinmiyor)

### m_minilm | sentence-transformers, t.y. | TO VERIFY
sentence-transformers. t.y. "all-MiniLM-L6-v2" [Model], Hugging Face Hub, revizyon {{num:model.minilm.revision_full}}, Apache-2.0.
- Model kartına göre eğitim verisinde CodeSearchNet var.

### m_unixcoder | Microsoft, t.y. | TO VERIFY
Microsoft. t.y. "unixcoder-base" [Model], Hugging Face Hub, revizyon {{num:model.unixcoder.revision_full}} (refs/pr/8, safetensors dönüşümü), Apache-2.0.

### m_multilingual | sentence-transformers, t.y. | TO VERIFY
sentence-transformers. t.y. "paraphrase-multilingual-MiniLM-L12-v2" [Model], Hugging Face Hub, revizyon {{num:model.multilingual.revision_full}}, Apache-2.0.

### m_opusmt | Helsinki-NLP, t.y. | TO VERIFY
Helsinki-NLP. t.y. "opus-mt-tr-en" [Model], Hugging Face Hub, revizyon {{num:tts.model_revision_full}} (refs/pr/3, safetensors dönüşümü), Apache-2.0.

## D. Yazılım ve yeniden kullanılan kod (doğrulanmadı)

### sw_codebert | Microsoft, t.y. | TO VERIFY
Microsoft. t.y. "CodeBERT deposu: UniXcoder unixcoder.py ve downstream-tasks/code-search/model.py" [Kaynak kod], commit {{num:model.codebert.commit}}, MIT.
- Yalnız girdi biçimi ve ortalama havuzlama yeniden yazıldı (kopyalanmadı).

### sw_lucene | Apache Software Foundation, t.y. | TO VERIFY
Apache Software Foundation. t.y. "Apache Lucene EnglishAnalyzer.ENGLISH_STOP_WORDS_SET" [Yazılım], Apache-2.0.
- Durak sözcük listesi src/tokenize_code.py'ye kopyalandı.

- Diğer paketlerin sürümleri (`requirements-lock.txt`) ve lisansları (`docs/sources.md`) kaynakça yerine Ek'teki yazılım tablosunda verilir.

## E. Açık noktalar (ekip)

1. Ders materyalinin künyesi: Faz 14'te eklendi (Aslan, 2026; `verified`).
2. B–D bölümlerindeki girdiler atıf yapılacaksa önce doğrulanmalı (yıl, sürüm, erişim tarihi).
3. CodeXGLUE projede kullanılmadığı için listeden çıkarıldı (Faz 13b).
