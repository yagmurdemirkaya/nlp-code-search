# Kaynakça

> **Yerini aldı (Faz 13b, 13 Aralık 2026):** Bu dosyanın yerini `report/references.md` (doğrulanmış künyeler, şablon biçimi) aldı. Faz 11 kaydı olarak tutulur; rapor için yeni dosya esas alınır.

Biçim: **APA 7** (Türkçe metin içi atıf: tek yazar "(Robertson, 2009)", iki yazar "(Robertson & Zaragoza, 2009)", üç ve daha çok yazar "(Husain ve ark., 2019)"). Liste yazar soyadına göre alfabetiktir; veri kümeleri, modeller, yazılım ve yeniden kullanılan kod ayrı alt başlıklardadır. Kaynaklar `docs/sources.md` ve `docs/model_notes.md` dosyalarından alındı. Sabitlenmiş revizyonlar ve erişim tarihleri proje günlüğündeki indirme tarihleridir.

> **Doğrulanacak:** `docs/sources.md` makaleler için DOI ve sayfa numarası vermiyor. Aşağıdaki DOI, sayfa ve cilt bilgileri bu paket hazırlanırken eklendi ve henüz yayıncı sayfalarıyla karşılaştırılmadı. Ekip, rapora koymadan önce her birini yayıncı sayfasından kontrol etmeli.

## Makaleler ve kitaplar

1. Cormack, G. V., Clarke, C. L. A., & Büttcher, S. (2009). Reciprocal rank fusion outperforms Condorcet and individual rank learning methods. In *Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval* (pp. 758–759). ACM. https://doi.org/10.1145/1571941.1572114
2. *Doğal dil işleme: Temeller, modeller ve yöntemler* [Ders kitabı]. (2026). [Yazar ve yayınevi bilgisi ekip tarafından eklenecek.] — Kullanılan bölümler: Bölüm 3 (sözcükleme; Cohen's kappa §3.9), Bölüm 4 (veri ayrımları; eşleştirilmiş karşılaştırma, McNemar, eşleştirilmiş bootstrap §4.7–4.8), Bölüm 5 (TF-IDF), Bölüm 8 (gömmeler), §11.6 (dondurulmuş öznitelik çıkarımı), Bölüm 16 (ters dizin, BM25, yoğun erişim, RRF, erişim ölçütleri).
3. Guo, D., Lu, S., Duan, N., Wang, Y., Zhou, M., & Yin, J. (2022). UniXcoder: Unified cross-modal pre-training for code representation. In *Proceedings of the 60th Annual Meeting of the Association for Computational Linguistics (Volume 1: Long Papers)* (pp. 7212–7225). Association for Computational Linguistics. https://doi.org/10.18653/v1/2022.acl-long.499 (arXiv:2203.03850). — Ön eğitim verisi için: Ek B "Pre-training Setting" (C4 + CodeSearchNet).
4. Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., & Brockschmidt, M. (2019). *CodeSearchNet challenge: Evaluating the state of semantic code search* (arXiv:1909.09436). arXiv. https://doi.org/10.48550/arXiv.1909.09436
5. Kamphuis, C., de Vries, A. P., Boytsov, L., & Lin, J. (2020). Which BM25 do you mean? A large-scale reproducibility study of scoring variants. In J. M. Jose ve ark. (Eds.), *Advances in Information Retrieval: 42nd European Conference on IR Research, ECIR 2020* (Lecture Notes in Computer Science, Vol. 12036, pp. 28–34). Springer. https://doi.org/10.1007/978-3-030-45442-5_4
6. Lù, X. H. (2024). *BM25S: Orders of magnitude faster lexical search via eager sparse scoring* (arXiv:2407.03618). arXiv. https://doi.org/10.48550/arXiv.2407.03618
7. Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence embeddings using Siamese BERT-networks. In *Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing and the 9th International Joint Conference on Natural Language Processing (EMNLP-IJCNLP)* (pp. 3982–3992). Association for Computational Linguistics. https://doi.org/10.18653/v1/D19-1410
8. Reimers, N., & Gurevych, I. (2020). Making monolingual sentence embeddings multilingual using knowledge distillation. In *Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)* (pp. 4512–4525). Association for Computational Linguistics. https://doi.org/10.18653/v1/2020.emnlp-main.365 (arXiv:2004.09813). — **Kontrol gerekli:** çok dilli modelin (paraphrase-multilingual-MiniLM-L12-v2) model kartı yalnız Reimers & Gurevych (2019)'u gösteriyor. Bu modelin bu damıtma yöntemiyle üretildiği bilgisi sentence-transformers belgelerinden geliyor. `docs/model_notes.md` bu atıfı kullanmadan önce belgelerle karşılaştırılmasını istiyor; ekip kontrol edip ya bu notu kaldırmalı ya da atfı yalnız 2019 makalesiyle sınırlamalı.
9. Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389. https://doi.org/10.1561/1500000019

## Veri kümeleri

10. Husain, H., Wu, H.-H., Gazit, T., Allamanis, M., & Brockschmidt, M. (2019). *CodeSearchNet* (Python bölümü; valid ve test dosyaları; Faz 7'de train dosyası yalnız arama için) [Veri kümesi]. Hugging Face Hub, `code-search-net/code_search_net`, revizyon `bd0cf261e357a3eb5c8fba490d23ec1a1cd59555`. Erişim: 5 Kasım 2026 (train: 28 Kasım 2026). https://huggingface.co/datasets/code-search-net/code_search_net — Lisans alanı "other": her örnek kendi GitHub deposunun lisansını taşır; veri depoya konmadı ve yeniden dağıtılmadı.
11. GitHub. (2019). *CodeSearchNet: 99 doğal dil sorgusu ve ilgililik etiketleri* (`resources/queries.csv`, `resources/annotationStore.csv`) [Veri kümesi]. github/CodeSearchNet (arşivlenmiş), commit `106e827405c968597da938f6b373d30183918869`. MIT lisansı. Erişim: 28 Kasım 2026. https://github.com/github/CodeSearchNet — Not ortalaması yöntemi aynı commit'teki `src/relevanceeval.py` dosyasını izler (okundu, çalıştırılmadı, kopyalanmadı).

## Önceden eğitilmiş modeller

12. Microsoft. (2022). *unixcoder-base* [Önceden eğitilmiş model]. Hugging Face Hub, `microsoft/unixcoder-base`, revizyon `558aa506226b13a7e83f66cb38c53e61b9603eac` (`refs/pr/8`, main `5604afdc`'nin SFconvertbot safetensors dönüşümü). Apache-2.0. Erişim: 6 Kasım 2026. https://huggingface.co/microsoft/unixcoder-base — Makale: Guo ve ark. (2022).
13. sentence-transformers. (2021). *all-MiniLM-L6-v2* [Önceden eğitilmiş model]. Hugging Face Hub, `sentence-transformers/all-MiniLM-L6-v2`, revizyon `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Apache-2.0. Erişim: 6 Kasım 2026. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 — Model kartına göre eğitim verisinde CodeSearchNet (1.151.414 çift) var.
14. sentence-transformers. (2021). *paraphrase-multilingual-MiniLM-L12-v2* [Önceden eğitilmiş model]. Hugging Face Hub, `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, revizyon `e8f8c211226b894fcb81acc59f3b34ba3efd5f42`. Apache-2.0. Erişim: 6 Kasım 2026 (ağırlıklar: 9 Aralık 2026). https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

Not (model yılları): Hub sayfalarında yayın yılı yazmıyor. Yukarıdaki yıllar modellerin ilk yayımlandığı yıl olarak ekipçe doğrulanmalı. Kesin sürüm bilgisi revizyon kimliğindedir.

## Yazılım ve yeniden kullanılan kod

15. Apache Software Foundation. (t.y.). *Apache Lucene: `EnglishAnalyzer.ENGLISH_STOP_WORDS_SET`* (33 İngilizce durak sözcük) [Yazılım]. Apache-2.0. https://lucene.apache.org/ — Liste `src/tokenize_code.py` dosyasına kopyalandı (sözcükleme c); `bm25s.stopwords.STOPWORDS_EN` 0.3.16 ile aynı olduğu kontrol edildi.
16. Lù, X. H. (2024). *bm25s* (Sürüm 0.3.16) [Yazılım]. MIT. https://github.com/xhluca/bm25s — Yalnız BM25 çapraz kontrolü için (Faz 4); raporlanan sonuçlarda kullanılmadı.
17. Microsoft. (2022). *CodeBERT deposu: UniXcoder `unixcoder.py` ve `downstream-tasks/code-search/model.py`* [Kaynak kod]. Commit `c0de43d3aaf38e89290f1efb771f8de845e7a489`. MIT. https://github.com/microsoft/CodeBERT — Yalnız kodlayıcı girdi biçimi ve ortalama havuzlama `src/dense_search.py` içinde yeniden yazıldı (kopyalanmadı).
18. Python Software Foundation. (2023). *Python 3.11 standart kütüphanesi: `keyword.kwlist`, `ast`* [Yazılım]. PSF-2.0. https://docs.python.org/3.11/
19. Reimers, N., & Gurevych, I. (2019). *sentence-transformers* (Sürüm 6.2.0) [Yazılım]. Apache-2.0. https://github.com/UKPLab/sentence-transformers
20. Diğer Python paketleri (sürümler `requirements-lock.txt`'te, lisanslar `docs/sources.md`'de): numpy 2.4.6 (BSD-3-Clause), scipy 1.17.1 (BSD-3-Clause), pandas 3.1.1 (BSD-3-Clause), pyarrow 26.0.1 (Apache-2.0), huggingface_hub 2.4.0 (Apache-2.0), torch 2.15.0 (BSD tarzı, bileşenlerle), transformers 5.22.1 (Apache-2.0), safetensors 0.8.0 (Apache-2.0), matplotlib 3.11.2 (Matplotlib lisansı), tqdm 4.70.1 (MPL-2.0 ve MIT), streamlit 1.66.1 (Apache-2.0); geliştirme: pytest 9.2.0, ruff 0.17.4 (MIT), pip-audit 2.10.1 (Apache-2.0). Raporda tek tek kaynakça girdisi yerine bir yazılım tablosu olarak verilebilir.

## Faz 12 eklemeleri (yukarıdaki bölümlere yerleştirilecek)

21. Tiedemann, J., & Thottingal, S. (2020). OPUS-MT – Building open translation services for the World. In Proceedings of the 22nd Annual Conference of the European Association for Machine Translation (pp. 479–480). Lisboa, Portugal: European Association for Machine Translation. https://aclanthology.org/2020.eamt-1.61 — DOI yok. ACL Anthology'ye göre insan tarafından doğrulandı (13 Aralık 2026).
22. Helsinki-NLP. (2020). *opus-mt-tr-en* [Önceden eğitilmiş model]. Hugging Face Hub, `Helsinki-NLP/opus-mt-tr-en`, revizyon `a01ed04b0bd6624fb4f699e3a8d8880a7004e00f` (`refs/pr/3`, main `19c65427`'nin SFconvertbot safetensors dönüşümü). Apache-2.0. Erişim: 13 Aralık 2026. https://huggingface.co/Helsinki-NLP/opus-mt-tr-en — Eğitim verisi: OPUS paralel derlemleri (model kartı).
23. Google. (2024). *sentencepiece* (Sürüm 0.2.3) [Yazılım]. Apache-2.0. https://github.com/google/sentencepiece — opus-mt-tr-en'in `MarianTokenizer`'ı için (Faz 12).

## Eklenmesi önerilen (sources.md'de yok; ekip karar verecek)

- Wang, W., Wei, F., Dong, L., Bao, H., Yang, N., & Zhou, M. (2020). MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers. In *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)* (pp. 5776–5788). — all-MiniLM-L6-v2'nin temel modeli (`nreimers/MiniLM-L6-H384-uncased`) bu çalışmaya dayanır. Raporda MiniLM mimarisinden söz edilecekse eklenmeli.

## Kod örnekleri için atıf kuralı

Raporda gösterilen her kod ya da sorgu örneği kaynak deposunun adıyla verilir (örneğin `h2oai/h2o-3`). Örnek, o deponun lisansını korur. E-postalar ve anahtar benzeri dizgeler `mask_pii()` ile maskelenir (CLAUDE.md §5 kural 11).
