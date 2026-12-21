# Rapor Planı — TÜBİTAK 2209-A biçimi (Faz 13a)

**Başlık (Faz 13d, ekip kararı):** Doğal Dille Kod Arama: BM25, Hazır Vektör Modelleri ve Hibrit Erişimin CodeSearchNet Python Verisinde Karşılaştırılması

> Faz 13d notu: AR1–AR7 1.1'in sonuna taşındı; bölüm 3–6 tablo numaraları Tablo 11–20, demo Şekil 4 (aşağıdaki Tablo 12–19 ve Şekil 8 önerileri yerine). Metin: `report/rapor.md`.

> **Faz 15 (Sonuç Raporu biçimi).** Rapor TÜBİTAK 2209-A Sonuç Raporu yapısına göre yeniden düzenlendi; aşağıdaki plan başlıklarının yanındaki "Faz 15:" notu yeni yeri verir. Plan metninin kendisi Faz 13a'daki gibidir (tarihsel kayıt); güncel numaralar `report/rapor.md` ve aşağıdaki eşlemedir. `python -m report.check_numbers` (g) bütün bölüm, tablo ve şekil göndermelerini denetler.

> **Faz 15-2.** Git sayı tablosu (eski Tablo 15: commit ve PR sayıları, `git.head.*` anlık görüntüsü) ve yapay zekâ beyanındaki commit sayıları kaldırıldı; Ek tabloları bir numara geri kaydı (16 → 15, 17 → 16, 18 → 17, 19 → 18, 20 → 19, 21 → 20). Tablo 6 sütunları: Faz | İş | 6 Ekim planında | Tarih | PR (`git.phase.N.dates`). KAYNAKLAR derlemede 1–21 numaralanır. Bölüm 6 yeni sayfada başlar (Pages tablo satırlarında "sonrakiyle tut" uygulamıyor).

### Faz 15 içindekiler

Kapak; GENEL BİLGİLER; ÖZET; 1. GİRİŞ; 2. YAPILAN ÇALIŞMALAR (2.1 Planlanan ve Gerçekleşen Çalışma, 2.2 Problem Tanımı ve Kapsam, 2.3 Veri ve Önişleme, 2.4 Erişim Yöntemleri, 2.5 Deney Düzeni, Ölçütler ve İstatistiksel Karşılaştırma, 2.6 Doğrulama Bölümünde Ayar Seçimi, 2.7 Ek Deneyler, 2.8 Tekrarlanabilirlik, Güvenlik ve Etik, 2.9 Başarısız Denemeler ve Değişiklikler, 2.10 Gerçekleşen İş-Zaman Çizelgesi, 2.11 Bulgular); 3. SONUÇ (3.1 Tartışma ve Sınırlılıklar, 3.2 Sonuç ve Öneriler); 4. ÇIKTILAR; 5. PROJE İLE İLGİLİ HARCAMA KALEMLERİ; 6. EKİP KATKILARI VE ÜRETKEN YAPAY ZEKÂ KULLANIMI (6.1 Ekip Katkıları, 6.2 Üretken Yapay Zekâ Kullanım Beyanı); imza tablosu; EKLER; KAYNAKLAR.

### Faz 15 yeniden numaralandırma (Faz 13d numarası → Faz 15 numarası)

| Tür | Eşleme |
|---|---|
| Bölüm | 1.1 → 1; 1.2 → 1 (hedeflerin durumu 2.1); 2.1 → 2.2; 2.2 → 2.3; 2.3 → 2.4; 2.4 → 2.5; 2.5 → 2.6; 2.6 → 2.7; 2.7 → 2.8; 2.8 → 2.11; 2.9 → 3.1; 3.1 → 2.10; 3.2 → 2.9; 3.3 → 2.8 (Donanım ve yazılım) + Ek Tablo 21; 4 + 5 → 4 ve 6.2; 6 → EKLER; yeni: 2.1, 3.2, 5, 6.1 |
| Tablo | 1 → 2; 2 → 3; 3 → 4; 4 → 7; 5 → 8; 6 → 9; 7 → 10; 8 → 11; 9 → 12; 10 → 13; 11 → 6; 12 → 15; 13 → 5 (genişletildi); 14 → 21; 15 kaldırıldı (maddeler 4. Çıktılar'a); 16–20 aynı; yeni: Tablo 1 (plan), Tablo 14 (iş bölümü) |
| Şekil | 1 → 1; 2 → 3; 3 → 4; Şekil 4 yer tutucusu kaldırıldı; yeni demo şekilleri: 2, 5, 6, 7 |
| Paragraf | P1.1.1 → P1.1; P1.1.2 → P1.2; P1.1.3 → P1.3; P1.1.4 silindi; P1.1.5 → P1.5; P1.2.0 → P1.4; P1.2.k → P1.4.k (tanım) ve P2.1.2 (durum); P2.1.x → P2.2.x; P2.2.x → P2.3.x; P2.3.x → P2.4.x; P2.4.x → P2.5.x; P2.5.x → P2.6.x; P2.6.x → P2.7.x; P2.7.x → P2.8.x; P2.8.x → P2.11.x; P2.9.x → P3.1.x; P3.1.1 → P2.10.1; P3.1.2 → Tablo 15; P3.2.1 → P2.9.1; P3.3.1 → P2.8.5; P4.1 + P5.1 → P4.1; P5.2 → P2.8.4; P5.3 → P6.2.1; P6.1 → PEK.1; yeni: P2.1.1, P2.1.2, P2.11.d1–d3, P3.2.1, P3.2.2, P4.2, P5.1, P6.1.1 |

Bu dosya yalnız plandır; metin henüz yazılmadı. Her başlığın altında o bölüme girecek maddeler, kullanılacak sayıların `report/numbers.yaml` kimlikleri (`id`), tablolar (Tablo n) ve şekiller (Şekil n) yer alır. `*` bir kimlik ailesini gösterir (ör. `test.full.*.mrr10` = beş yöntemin MRR@10 değeri).

## Yazım kuralları (karar verildi)

- Geçmiş zaman (tamamlanmış proje), resmî akademik Türkçe, birinci tekil şahıs yok ("…yapılmıştır", "…gözlenmiştir").
- Her sayı `{{num:id}}` ile yazılır; çıplak rakam yazılmaz. Denetim: `python -m report.check_numbers`.
- Sayı biçimi: ondalık virgül (0,5277), binlik nokta (19.647), yüzde işareti önde (%53,3), eksi işareti U+2212.
- Hassasiyet (ekip kararı, Faz 13b): MRR@10, Recall@k, nDCG@10, farklar ve güven aralıkları her yerde 3 ondalık; p değerleri bilimsel gösterimde 2 anlamlı basamak (ör. 3,9e−1). Kapanan açık, Jaccard, paylar ve süreler kendi kurallarıyla. İstisnalar (Faz 13b-2): 3 ondalıkta 0'a yuvarlanacak güven aralığı sınırı 4 ondalıkla gösterilir (kural `ci3z`, ör. `cmp.test.unixcoder_vs_minilm.ci`); valid ayar tablosu (sözcükleme, k1/b, girdi uzunluğu, RRF c; `valid.*`) 4 ondalıkla.
- Şablonun resmî başlıkları değiştirilmez. 2209-A'da sonuç başlığı olmadığı için bölüm 2'nin içine **2.8 Bulgular** ve **2.9 Tartışma ve Sınırlılıklar** eklendi. 2.1–2.7 bölüm 2'nin alt başlıklarıdır (şablonun "2.x Alt bölüm başlığı" yer tutucusu).
- Hipotez yerine **araştırma soruları** (AR) kullanılır; ana deneyler önceden kaydedilmedi (aşağıdaki not).
- Tablo açıklaması tablonun altında (şablondaki gibi), şekil açıklaması şeklin altında; ikisi de Small Note stili.
- Kod örneği gösterilirse kaynak deposunun adı yazılır ve metin `mask_pii()`'den geçer (CLAUDE.md §5 kural 11). Gösterilecek sorgu örnekleri yalnız depoda kayıtlı olanlardır (`docs/error_analysis.md` §5, `docs/translate_then_search.md` örnekleri).

### Ön kayıt notu (raporda açıkça yazılacak)

- Tek başına, ayrı bir protokol belgesi olarak commit edilen tek ön kayıt Faz 12'ninkidir: `docs/translate_then_search.md` §1–§8, hiçbir çeviri ya da ölçüm yapılmadan commit edildi ({{num:git.commit.445ccdd}}, {{num:git.commit.445ccdd.date}}).
- Ana deneyler (Faz 4–7) önceden kaydedilmedi. Ancak her ayar seçiminin kuralı ("en yüksek valid MRR@10") deneyden önce Kararlar günlüğüne yazıldı ve test bölümü seçimde hiç kullanılmadı; rapor bunu "ön kayıt" olarak değil, "önceden sabitlenmiş seçim kuralı" olarak anlatır.
- **Karar (ekip, Faz 13b-2):** raporda şu cümle kullanılır: "Faz 8b'nin değerlendirme kuralları herhangi bir ölçümden önce, Faz 8a örneklemesiyle aynı commit'te kaydedildi ({{num:git.commit.2136a3c}}); Faz 12'nin protokolü ayrıca tek başına commit edildi ({{num:git.commit.445ccdd}})." (Denetim: `2136a3c` Faz 8b kurallarını Faz 8a yeniden örneklemesiyle birlikte içerir; ölçüm içermez.) Rapordaki yeri: 2.4 (`report/rapor.md`).

---

## Başlık ve ÖZET (25–450 kelime)

- Başlık (yukarıdaki çalışma başlığı; ekip son hâlini verir).
- Özet (yaklaşık 200–250 sözcük): problem ve girdi/çıktı; veri (CodeSearchNet Python, filtrelenmiş test havuzu `data.test.final`); yöntemler (BM25, MiniLM, UniXcoder, RRF hibrit; eğitim / ince ayar yok); ana sonuç (`test.full.*.mrr10`, en az BM25 (c), MiniLM, UniXcoder, hibrit); en önemli karşılaştırma (`cmp.test.minilm_vs_bm25c.dmrr10`, `.ci`); ek bulgular tek cümle (gerçek sorgular `real.hybrid.ndcg10`; Türkçe sorgularda düşüş ve çeviri ile kapanan açık `tts.gap_closed.minilm.mrr10`); temel sınırlılık (modellerin eğitim verisinde CodeSearchNet: olası sızıntı).
- **Anahtar Kelimeler:** kod arama; bilgi erişimi; BM25; yoğun vektör gösterimleri; CodeSearchNet (öneri).
- Tablo / şekil: yok.

## 1.1 KONUNUN ÖNEMİ VE ARAŞTIRMA ÖNERİSİNİN BİLİMSEL NİTELİĞİ — Faz 15: 1. GİRİŞ

- **Problem.** Geliştiriciler adını bilmedikleri bir işlevi kod tabanında doğal dille arar; sorgu sözcükleri ile kod tanımlayıcıları arasındaki sözcük uyuşmazlığı ("remove" ↔ `delete`) sözcük temelli aramayı zorlar.
- **Görev tanımı.** Girdi: kısa İngilizce doğal dil sorgusu. Çıktı: aday havuzundaki Python fonksiyonlarından ilgiye göre sıralanmış ilk 10. Sorgu = docstring'in ilk paragrafı, doğru cevap = o docstring'in fonksiyonu (tek doğru cevap).
- **İlgili çalışmalar.** CodeSearchNet görevi ve verisi (Husain ve ark. 2019); olasılıksal ilgililik çerçevesi ve BM25 (Robertson ve Zaragoza 2009), BM25 türleri (Kamphuis ve ark. 2020); cümle gömmeleri (Reimers ve Gurevych 2019); kod modelleri (CodeBERT, Feng ve ark. 2020; UniXcoder, Guo ve ark. 2022); sıralama birleştirme (Cormack ve ark. 2009). Kaynaklar: `report/references.md`.
- **Bilimsel nitelik.** Hazır (dondurulmuş) gömmelerin şeffaf bir sözcük temelli temel yönteme karşı, aynı veri ve aynı istatistiksel düzenle, eğitim yapılmadan karşılaştırılması; seçimlerin yalnız doğrulama bölümünde yapılması; test bölümüne tek bakış; eşleştirilmiş anlamlılık testleri.
- **Ders materyaliyle bağ.** Bölüm 16 (ters dizin, BM25, yoğun erişim, RRF, erişim ölçütleri), Bölüm 8 (gömmeler), §11.6 (dondurulmuş öznitelik çıkarımı), Bölüm 5 (TF-IDF), Bölüm 3 (sözcükleme), Bölüm 4 (veri ayrımı, eşleştirilmiş karşılaştırma). Künye: Aslan (2026), yayımlanmamış ders materyali (Faz 14); teknik bir ifadede doğrulanmış birincil kaynak varsa onunla birlikte atıf yapılır.
- Sayılar: gerekmez (isteğe bağlı: `data.test.final`).
- Tablo / şekil: yok.

## 1.2 AMAÇ VE HEDEFLER — Faz 15: 1. GİRİŞ (amaç ve hedefler); durum 2.1

- **Amaç.** Sözcük temelli erişim (BM25, temel yöntem) ile hazır, önceden eğitilmiş yoğun gömmelerin kod aramasında karşılaştırılması; hiçbir model eğitilmedi ya da ince ayarlanmadı.
- **Araştırma soruları** (hipotez değil):
  - AR1 — Ana soru: BM25 ile hazır yoğun gömmeler (genel amaçlı MiniLM, koda özel UniXcoder) test bölümünde nasıl karşılaştırılır?
  - AR2 — Koda duyarlı sözcükleme (tanımlayıcı bölme, anahtar sözcük / durak sözcük atma) BM25'i ne kadar iyileştirir?
  - AR3 — Havuz büyüklüğü, sorgu / kod uzunluğu ve 128 token kesilmesi sonuçları nasıl etkiler?
  - AR4 — BM25 ve MiniLM listelerinin RRF ile birleştirilmesi kazanç sağlar mı?
  - AR5 — Sonuçlar gerçek kullanıcı sorgularına (CodeSearchNet'in 99 insan etiketli sorgusu) taşınır mı?
  - AR6 — Türkçe (kod karışık) sorgularda yöntemler ne kadar düşer ve yerel makine çevirisi bu açığın ne kadarını kapatır? (Faz 12, önceden kaydedilmiş protokol.)
  - AR7 — Yöntemler hangi tür sorgularda başarısız olur? (hata analizi)
- **Hedefler** (şablondaki "Hedef n:" biçiminde): Hedef 1 tekrar üretilebilir veri hazırlama; Hedef 2 BM25 ve yoğun erişim uygulaması ve valid üzerinde ayar seçimi; Hedef 3 test bölümünde tek değerlendirme ve istatistiksel karşılaştırma; Hedef 4 ek deneyler (hibrit, gerçek sorgular, Türkçe sorgular, çeviri-sonra-arama); Hedef 5 hata analizi; Hedef 6 açık depo, demo ve tekrar üretim.
- Sayılar: yok. Tablo / şekil: yok.

## 2. YÖNTEM — Faz 15: 2. YAPILAN ÇALIŞMALAR

(Şablonun "2. YÖNTEM" başlığının altında kısa bir giriş paragrafı: bölümün düzeni.)

### 2.1 Problem Tanımı, Kapsam ve Araştırma Soruları — Faz 15: 2.2

- Girdi / çıktı / tek doğru cevap varsayımı; kapsam: yalnız Python, fonksiyon düzeyi, İngilizce sorgular (ek: Türkçe).
- Her fonksiyon hem aday hem sorgu; değerlendirme havuzu = filtrelenmiş bölümün tamamı (`data.valid.final`, `data.test.final`).
- Sınırlar: model eğitimi yok; havuz dışı arama yok; ilk 10 dışında kalan doğru cevabın karşılıklı sırası 0.
- Sayılar: `data.valid.final`, `data.test.final`. Tablo / şekil: yok.

### 2.2 Veri ve Önişleme — Faz 15: 2.3

- **Veri.** CodeSearchNet Python alt kümesi, Hugging Face Hub, sabit revizyon `data.revision`; yalnız valid ve test parquet dosyaları, SHA-256 doğrulaması; train bölümü kullanılmadı (tek kayıtlı istisna: 2.6). Ham boyutlar `data.valid.raw`, `data.test.raw`; depo sayısı `data.*.n_repos`.
- **Sorgu çıkarımı.** Docstring'in ilk paragrafı; parametre / dönüş / hata bölümleri ve doctest kesildi; upstream önek kalıntısı (`data.*.docstring_prefix`, `data.*.docstring_prefix_share`) temizlendi.
- **Belge.** Docstring'i `ast` ile silinmiş kod (yalnız ayrıştırma, kod çalıştırılmadı); ayrıştırılamayan kodda düzenli ifade yedeği (`data.*.parse_fail`, `data.*.parse_fail_share`; filtre sonrası `data.*.regex_fallback_after_filters`).
- **Filtreler** (sırasıyla, çıkarılan / kalan): boş veya kullanılamaz, `data.min_query_words` sözcükten kısa sorgu, Latin dışı yazı (eşik `data.lang_threshold`), birebir kopya kod, birden çok fonksiyonda aynı sorgu. Kimlikler: `data.{valid,test}.filter.*.removed|remaining`, `data.*.final`, `data.*.final_share`.
- **Sızıntı denetimi.** Sorgu sözcüklerinin kodda bulunma oranı silmeden önce `data.*.overlap_before`, sonra `data.valid.overlap_after` / `data.test.overlap_after`; elle incelenen rastgele çift sayısı `data.leakage_sample_n`; sorgusu kendi kodunda yorum / mesaj olarak tekrar eden ve tutulan fonksiyonlar `data.*.query_in_code_after`.
- **Havuzlar.** İç içe `data.pool.1k` ⊂ `data.pool.5k` ⊂ tam havuz; tek `default_rng(stat.seed)` permütasyonu.
- **Tablo 1** — Veri filtreleri (valid / test, her adımda çıkarılan ve kalan). Kaynak: `docs/report_pack/tables/tablo_01_veri_filtreleri.*`; sayılar `data.*.filter.*`.
- Ders materyali: Bölüm 3, Bölüm 4.

### 2.3 Erişim Yöntemleri — Faz 15: 2.4

- **BM25.** Kendi numpy / scipy uygulaması; `bm25s` ile çapraz kontrol (yalnız sıralama denkliği; raporlanan sonuçlarda kullanılmadı). Robertson IDF = ln((N − n + 0,5)/(n + 0,5)) [formüldeki rakamlar için allowlist kararı gerekir, bkz. "Açık noktalar"]; her farklı sorgu terimi bir kez sayılır. Sözcükleme türleri (a), (b), (c) tanımları. Temel yöntem: (a), `param.bm25_a.k1`, `param.bm25_a.b`; seçilen: (c), `param.bm25_c.k1`, `param.bm25_c.b`.
- **Yoğun erişim.** all-MiniLM-L6-v2 (sentence-transformers; `model.minilm.revision`) ve UniXcoder (düz transformers, yalnız kodlayıcı kipi, ortalama havuzlama; resmî kullanım CodeBERT deposu `model.codebert.commit`; `model.unixcoder.revision`, safetensors dönüşümü, main `model.unixcoder.main_parent`). L2 normalizasyonu, kosinüs = iç çarpım, numpy ile tam kaba kuvvet arama; en çok girdi uzunluğu `param.max_len` (belge ve sorgu).
- **Hibrit.** BM25 (c) ve MiniLM listelerinin RRF ile birleştirilmesi; sabit `param.rrf.c`, liste derinliği `param.rrf.depth`; listede olmayan belge 0 katkı.
- **Eşit skor kuralı.** Kötümser: doğru öğenin sırası = 1 + skoru ≥ olan diğer aday sayısı.
- **Tablo 2** — Kullanılan modeller: ad, revizyon, parametre / boyut, en çok girdi uzunluğu, havuzlama, lisans, eğitim verisinde CodeSearchNet var mı (yeni tablo; kaynak `docs/model_notes.md`, `docs/sources.md`; sayılar `model.*.revision`, `param.max_len`).
- Ders materyali: Bölüm 3, Bölüm 5, Bölüm 8, §11.6, Bölüm 16 (§16.4.1).

### 2.4 Deney Düzeni, Ölçütler ve İstatistiksel Karşılaştırma — Faz 15: 2.5

- Ölçütler: MRR@10 (birincil), Recall@1/5/10; gerçek sorgularda nDCG@10 (kazanç 2^g − 1) ve Recall@10.
- İstatistik: sorgular üzerinden eşleştirilmiş bootstrap %95 güven aralığı (`stat.n_resamples` yeniden örnekleme, tohum `stat.seed`, düzey `stat.confidence`) ve Recall@10 isabetleri için kesin McNemar testi (Efron ve Tibshirani 1993; Smucker ve ark. 2007; McNemar 1947).
- Bölüm kullanımı: tüm ayar ve seçimler valid bölümünde (`valid.n_queries`); test bölümü yalnız "FINAL TEST RUN" fazlarında açıldı; test sonucu hiçbir ayarı değiştirmedi.
- Çalıştırma ortamı: MacBook Air (Apple Silicon, MPS; Python `repro.mac.python`) ve Faz 6 için ikinci makine (Windows, CPU; Python `repro.windows.python`, torch `repro.windows.torch`).
- Tablo / şekil: yok (süreler Ek'te, Tablo 16).
- Ders materyali: §4.7–4.8; Bölüm 16 (erişim ölçütleri).

### 2.5 Doğrulama Bölümünde Ayar Seçimi — Faz 15: 2.6

- Seçim kuralı (her deneyden önce sabitlendi): en yüksek valid MRR@10.
- Sözcükleme ablasyonu: `valid.bm25.tok_{a,b,c}.*`; eşleştirilmiş farklar `cmp.valid.tok_b_vs_a.*`, `cmp.valid.tok_c_vs_b.*`; sözlük boyutları `valid.bm25.tok_*.vocab`; negatif IDF'li terimler `valid.bm25.tok_*.negative_idf_terms`.
- k1 / b ızgarası ve b = 1,0 uzatması: `valid.bm25.grid.*`, seçilen `valid.bm25.selected.*`, önceki seçim `valid.bm25.k1_1.5_b_0.9.*`, fark `cmp.valid.b10_vs_b09.*`; IDF türleri (yalnız ek bilgi) `valid.bm25.idf_*`, `cmp.valid.{lucene,atire}_vs_robertson.*`; ızgara değerleri `param.grid.*`.
- Yoğun modellerde girdi uzunluğu: `valid.{minilm,unixcoder}.len{128,256,512}.*`; farklar `cmp.valid.*_128_vs_256.*`, `cmp.valid.*_512_vs_256.*`; 128'de iki model istatistiksel olarak berabere (`cmp.valid.unixcoder_vs_minilm_128.*`), 256'da sıra tersti (`cmp.valid.unixcoder_vs_minilm_256.*`); kesilen belge payı `valid.*.docs_over_128_share`; 64 neden denenmedi (Kararlar günlüğü, 6 Kasım 2026).
- RRF sabiti: `valid.hybrid.c{2,10,60}.*`, seçilen `param.rrf.c`; valid farkları `cmp.valid.hybrid_vs_*`.
- Dondurulmuş yapılandırma (Faz 6'dan önce): dört yöntem + hibrit.
- **Tablo 3** — Valid seçim tablosu (kaynak `docs/report_pack/tables/tablo_02_valid_secim.*`). Tam k1 × b ızgarası Ek'te (**Tablo 15**).

### 2.6 Ek Deneyler — Faz 15: 2.7

- **Gerçek sorgular (Faz 7).** github/CodeSearchNet'in 99 sorgusu ve insan etiketleri (commit `real.commit`, MIT); URL eşleşmesi train olmadan `real.matched_without_train` / `real.annotations` (`real.match_rate_without_train`) kaldı; train bölümü yalnız etiketli fonksiyonları bulmak için kullanıldı (kayıtlı istisna) → `real.annotations_matched` (`real.match_rate`); havuz `real.pool` (= test havuzu + `real.pool_extra`); değerlendirilen sorgu `real.n_evaluated` (Recall@10 için `real.n_recall`); not birleştirme = ortalama; etiketsiz = 0. Kaynak: `docs/real_queries.md`.
- **Türkçe sorgular (Faz 8).** `tr.n_queries` test sorgusu; kod biçimli (`tr.sample.excluded_code`) ve uzun (`tr.sample.excluded_long`) sorgular dışlandı, uygun `tr.sample.eligible`; **yapay zekâ taslağı + insan son düzeltmesi** (taslakla aynı kalan `tr.postedit.identical`, değişen `tr.postedit.changed`; satır 1–50 Yağmur Demirkaya, 51–100 Toprak Tahir Omaç); sorgular kod karışık. Çok dilli MiniLM (`model.multilingual.revision`) eklendi.
- **Çeviri-sonra-arama (Faz 12).** Aynı sorgular opus-mt-tr-en (`tts.model_revision`) ile yerelde çevrildi (açgözlü kod çözme, `tts.num_beams` ışın, en çok `tts.max_new_tokens` yeni token); dondurulmuş İngilizce yöntemlerle arandı; protokol önceden kaydedildi (`tts.prereg_commit`). Kapanan açık = (TR→EN − TR)/(EN − TR).
- **Hata analizi (Faz 9).** BM25 (c) ve MiniLM başarı / başarısızlık grupları (uygun sorgu sayıları `ea.eligible.*`); `ea.export_n` örnek dışa aktarıldı, zaman nedeniyle `ea.subset_n`'a (grup başına `ea.subset_per_group`) indirildi; `ea.n_categories` kategori, sabit karar sırası; etiketler **yapay zekâ ön etiketli, insan doğrulamalı** (Yağmur `ea.agree.yagmur.n`, Toprak `ea.agree.toprak.n` örnek).
- Tablo / şekil: yok (bulgular 2.8'de).
- Ders materyali: §3.9 (Cohen's kappa), Bölüm 16 (nDCG, §16.9.1 etiketlenmemiş belgeler), Bölüm 8 (çok dilli gömmeler).

### 2.7 Tekrarlanabilirlik, Güvenlik ve Etik — Faz 15: 2.8

- Sabit revizyonlar (veri `data.revision`, modeller `model.*.revision`), SHA-256 manifesti, uzak kod yok (`trust_remote_code` kullanılmadı), pickle yok, safetensors; yalnız pickle ağırlığı olan modellerde Hub'ın safetensors dönüşümü ve doğrulaması (UniXcoder: model kartındaki benzerlikler `model.unixcoder.card_sim_1` / `model.unixcoder.card_sim_2` yeniden üretildi; opus-mt: bayt düzeyinde eşitlik).
- Makineler arası tekrar üretim: işlenmiş veri özetleri aynı (`repro.processed_test_sha` = `repro.windows.processed_test_sha`); test sıralarının Mac–Windows uyumu `repro.test_minilm_identical_ranks` / `repro.test_minilm_n`, BM25 `repro.test_bm25c_identical_ranks` (valid uyumu yalnız günlükte olduğundan raporda kullanılmaz; Windows süreleri ve sürümleri de alıntılanmaz). Hızlı koşu tekrarı: `repro.quick.ref{1,2}.*.ranks_differ` / `repro.quick.n_queries` (gömmeler önbellekten okunur; yeniden kodlama değil, arama ve değerlendirme hattının tekrarı).
- Testler: `repro.tests_collected` test (`pytest`); bağımlılık denetimi: `repro.pip_audit`.
- Kişisel veri ve lisans: e-posta / anahtar maskeleme (`mask_pii`), veri depoya konmadı; kayıtlı istisnalar (train araması; Faz 8'deki docstring alıntıları kaynak URL'siyle; tam kod içeren hata analizi dosyaları depoya konmadı).
- Tek komutla yeniden üretim: `python -m src.run_all` (Faz 2–6) ve `--quick`.
- Tablo / şekil: yok.

### 2.8 Bulgular — Faz 15: 2.11

- **AR1 — Ana sonuçlar.** `test.full.{bm25_a,bm25_c,minilm,unixcoder,hybrid}.{mrr10,r1,r5,r10}`; eşleştirilmiş karşılaştırmalar `cmp.test.minilm_vs_bm25c.*`, `cmp.test.unixcoder_vs_bm25c.*`, `cmp.test.unixcoder_vs_minilm.*` (yakın; testte UniXcoder lehine küçük fark; valid'de berabere), `cmp.test.hybrid_vs_*`; nDCG@10 `test.full.*.ndcg10` (Faz 13b'de saklanan sıralardan türetildi; tek doğru cevapta nDCG@10 MRR@10'a çok yakın bilgi taşır, yalnız tabloda).
  - **Tablo 4** — Test, tam havuz: beş yöntem (kaynak pack Tablo 3).
  - **Tablo 5** — Eşleştirilmiş karşılaştırmalar (pack Tablo 4).
  - **Şekil 1** — Test ölçütleri (`docs/report_pack/figures/sekil_01_test_yontemler.png`).
- **AR2 — Sözcükleme.** Test: `test.full.bm25_a.mrr10` → `test.full.bm25_c.mrr10`; valid ablasyonu 2.5'e gönderme.
- **AR3 — Havuz, uzunluk, kesilme.** `test.{1k,5k,full}.*.mrr10` (sıra her havuzda aynı); dilimler `test.bucket.{query_words,code_lines}.*`; kesilme `test.trunc.{minilm,unixcoder}.{kept,cut}.*` (UniXcoder'da düşüş, BM25 (c) kontrolünde yok).
  - **Tablo 6** — Havuz büyüklüğü (pack Tablo 5). **Şekil 2** — havuz büyüklüğü (pack Şekil 2).
  - **Şekil 3** — Uzunluk dilimleri (pack Şekil 3; sayısal tablo Ek'e alınabilir: pack Tablo 6).
  - **Tablo 7** — Kesilme (pack Tablo 7); isteğe bağlı **Şekil 4** (pack Şekil 4).
- **AR4 — Hibrit.** `test.full.hybrid.*`, `cmp.test.hybrid_vs_bm25c.*`, `cmp.test.hybrid_vs_minilm.*`; kazanç Recall@5/10'da, Recall@1'de yok (`test.full.hybrid.r1` ve `test.full.minilm.r1`).
- **AR5 — Gerçek sorgular.** `real.*.ndcg10`, `real.*.r10`, `real.*.ndcg10_judged`, `real.*.judged_in_top10`; `cmp.real.*`; UniXcoder'ın MiniLM'in gerisinde kalması (`cmp.real.unixcoder_vs_minilm.ndcg10`, `_ci`) bir hipotezle açıklanır, test edilmiş açıklama değildir; gerçek sorgu uzunluğu `real.qlen_median` / docstring `real.docstring_qlen_median`; ilgili fonksiyonların `real.relevant_train` / `real.relevant_total`'ı train'den (sızıntı uyarısı).
  - **Tablo 8** — Gerçek sorgular: kurulum ve sonuçlar (pack Tablo 8 + Tablo 9 birleşik). İsteğe bağlı **Şekil 5**.
- **AR6 — Türkçe sorgular ve çeviri-sonra-arama.** EN / TR / TR→EN: `tts.{bm25_c,minilm,unixcoder,hybrid}.{en,tr,tr2en}.*`, çok dilli MiniLM TR `tts.multilingual_minilm.tr.*` (ve Faz 8'de EN: `tr.multilingual_minilm.en.*`); TR − EN `cmp.tr.*.tr_vs_en.*`, `cmp.tr.multilingual_tr_vs_minilm_en.*`; TR→EN − TR `cmp.tts.*.tr2en_vs_tr.*`; TR→EN − EN `cmp.tts.*.tr2en_vs_en.*`; en iyi TR→EN (`tts.best_method`) − çok dilli TR `cmp.tts.best_tr2en_vs_multilingual_tr.*`; kapanan açık `tts.gap_closed.*`. BM25'in Türkçe isabetleri İngilizce terimlerden (`tr.bm25.tr_hits10_shared` / `tr.bm25.tr_hits10`; terimsiz TR sorgusu `tr.bm25.zero_term_queries`). Çeviri tanıları: korunan İngilizce terimler `tts.terms.*`, Jaccard `tts.jaccard.{tr2en,tr}.*` (TR→EN iyimser bir üst sınırdır: geri çeviri etkisi). n = 100 → eğilim.
  - **Tablo 9** — EN / TR / TR→EN ölçütleri (pack Tablo 11 + Tablo 17 birleşik; MRR@10 3 ondalık).
  - **Tablo 10** — Karşılaştırmalar ve kapanan açık (pack Tablo 12 + Tablo 18 seçkisi).
  - **Şekil 6** — pack Şekil 6 yalnız EN / TR gösterir; TR→EN'li yeni bir şekil gerekiyorsa üretilmeli (karar: ekip; deney yeniden koşulmaz, sayılar mevcut özet dosyasından).
- **AR7 — Hata analizi.** Dağılım `ea.dist.{group}.{1..7}` (ve `.share`); baskın kategoriler (BM25 başarısız: sözcük uyuşmazlığı `ea.dist.bm25_fail_minilm_ok.2`; ikisi de başarısız: eşdeğer fonksiyon `ea.dist.both_fail.3`); uyum `ea.agree.count` / `ea.agree.n` (`ea.agree.rate`), kişi ve grup bazında `ea.agree.*`, kappa `ea.kappa` (çapalama yanlılığı); değiştirilen etiket `ea.changed`; somut örnekler `docs/error_analysis.md` §5 (depo adıyla, kod gösterilmeden).
  - **Tablo 11** — Hata kategorileri (pack Tablo 13). **Şekil 7** — hata kategorileri (pack Şekil 7). Uyum ve karışıklık matrisi Ek'te (**Tablo 17**, **Tablo 18**).

### 2.9 Tartışma ve Sınırlılıklar — Faz 15: 3.1

- AR'lere kısa cevaplar (sayısız özet + 2.8'e gönderme).
- **Sızıntı (zorunlu).** all-MiniLM-L6-v2'nin eğitim verisinde CodeSearchNet var; UniXcoder CodeSearchNet verisiyle ön eğitildi (Guo ve ark. 2022, Ek B; bölümler belirtilmemiş → "değerlendirme verisini görmüş olabilir"). Mutlak yoğun skorlar şişkin olabilir; genel – koda özel model farkı yalnız alan eğitimiyle açıklanamaz.
- Docstring sorgusu ≠ gerçek kullanıcı sorgusu (`real.qlen_median` / `real.docstring_qlen_median`); tek doğru cevap varsayımı (eşdeğer fonksiyon kategorisi); 128 token kesilmesi; dil filtresi Latin alfabeli İngilizce dışı sorguları tutar; düzenli ifade yedeği.
- Gerçek sorgularda etiket kapsamı (`real.match_rate`), etiketsiz = 0 varsayımı, train kökenli ilgili fonksiyonlar; etiketçiler arası tutarsızlık (`real.judg.pairs_multi` / `real.judg.pairs` çift birden çok kez etiketlendi, `real.judg.pairs_disagree`'ünde notlar farklı).
- Türkçe sorgular yapay zekâ taslağından düzeltildi (`tr.postedit.identical` / `tr.n_queries` taslakla aynı); kod karışık; TR→EN iyimser üst sınır; küçük örneklemler (n = `tr.n_queries`, `ea.subset_n`, `real.n_evaluated`) → eğilim.
- Hata etiketleri yapay zekâ ön etiketli; uyum bağımsız iki insan arasındaki uyumun üst sınırı gibi okunmalı.
- Çoklu karşılaştırma düzeltmesi yapılmadı.
- Gelecek çalışmalar 4'te.
- Ders materyali: Bölüm 4 (dış geçerlilik, sızıntı).

## 3. PROJE YÖNETİMİ — Faz 15: 2.9, 2.10, 6.1

### 3.1 Çalışma Takvimi — Faz 15: 2.10

- Takvim yalnız git geçmişinden türetildi (`git.phase.*`, `git.pr.*`); proje günlüğü tarihleri kullanılmadı. İlk commit `git.first_commit_date`; güvenlik kurallarıyla yeniden başlangıç `git.restart_date`; toplam birleştirilmiş PR `git.n_prs_merged`; son teslim 22 Aralık 2026.
- **Tablo 12** — Faz, PR'lar, ilk / son commit tarihi, birleştirme tarihi (aşağıdaki "Git'ten takvim" tablosunun Türkçe hâli; her hücre bir registry kimliği).
- **Planlanan ve gerçekleşen.** "Planlanan" sütunu yalnız depoda yazılı plan olan yerlerde: CLAUDE.md'nin ilk faz listesi (commit `git.commit.c612f47`, `git.commit.c612f47.date`; Faz 0–9, tarihsiz) ve yeniden başlangıç listesi (commit `git.commit.f3d0599`, `git.commit.f3d0599.date`; Faz 0–11, tarihsiz). İki listede de tarih yok → tarih sütunu "yazılı plan yok". Faz 12 hiçbir planda yok (CLAUDE.md'ye 13 Aralık 2026'da `git.commit.8e21368` ile eklendi). 26 Ekim 2026 tarihli proje planı depoda olmadığı için kullanılmaz (bkz. depo tutarlılığı listesi).
- **Katkılar.** **Tablo 13** — git'ten olgusal katkı tablosu (commit sayıları `git.phase.*.commits.{yagmur,toprak}`, `git.commits.*`; PR yazarı / birleştiren `git.pr.*.authors`, `git.pr.*.merger`) ve günlükteki commit dışı işler (Faz 6 koşusu ve makineler arası kontrol Windows'ta; Türkçe son düzeltme 1–50 / 51–100; hata etiketi doğrulaması 30 / 30). Anlatı: **[EKİP DOLDURACAK]**. Anlatının tutarlı olması gereken yerler aşağıda listelendi.

### 3.2 Risk Yönetimi — Faz 15: 2.9 (Başarısız Denemeler ve Değişiklikler)

Yalnız gerçekleşen riskler ve nasıl ele alındıkları (kaynak: `PROJE_GUNLUGU.md`, `docs/report_pack/planned_vs_actual.md` §3–4). **Tablo 14** — Risk, ne oldu, etkisi, alınan önlem:

- Uzak kod / güvenlik: jina-embeddings `trust_remote_code` istediği için çıkarıldı; UniXcoder ve opus-mt'nin ana dalında yalnız pickle ağırlık → Hub safetensors dönüşümü + doğrulama.
- Ortam: makinede Python 3.11 yoktu; güvenlik kurallarıyla sıfırdan yeniden başlangıç (`git.restart_date`).
- Doğrulama bölümüne aşırı uyum: optimum ızgara kenarında (b = 0,9; uzunluk 128) → tek uzatma + durdurma kuralı (64 denenmedi).
- Düşük etiket eşleşmesi (`real.match_rate_without_train`) → faz durduruldu, ekip kararıyla train yalnız arama için.
- Zaman baskısı → hata analizi örneklemi `ea.export_n` → `ea.subset_n`, etiketleme tasarımı B; çeviri yöntemi "yalnız elle" → "yapay zekâ taslağı + insan son düzeltmesi" (ölçümden önce).
- Veri işleme hatası: commit `git.commit.ff423a4` (çeviri içermeyen commit, bir kaynak hücre değişmişti) → geri alındı, Markdown tabanlı düzeltme akışı.
- Test bölümüne erişim kuralı: Faz 12 isteminde "FINAL TEST RUN" yoktu → koşmadan önce soruldu, tek koşuya izin verildi.
- Bağımlılık açığı: filelock uyarıları → ekip onayıyla yükseltildi; `repro.pip_audit`.
- Donanım farkı (MPS / CPU) → sıra uyumu ölçüldü (`repro.test_minilm_identical_ranks`).
- Önlenemeyen risk: modellerin eğitim verisinde CodeSearchNet (yalnız raporlandı).

### 3.3 Araştırma Olanakları — Faz 15: 2.8 (Donanım ve yazılım) ve Ek Tablo 21

- Donanım: ekip üyelerinin kendi bilgisayarları (MacBook Air, Apple Silicon, MPS; Windows dizüstü, CPU). Google Colab yedekti, kullanılmadı.
- Yazılım: Python `repro.python_minor`, açık kaynak kütüphaneler (`repro.version.*`), GitHub (özel depo, teslimde açılacak).
- Veri ve modeller herkese açık; harcama yapılmadı.
- Süre bilgisi Ek'te (**Tablo 16**; valid, MacBook: `valid.bm25.timing.*`, `valid.*.single_query_ms`).

## 4. ARAŞTIRMA ÖNERİSİNİN YAYGIN ETKİSİ — Faz 15: 4. ÇIKTILAR

- Çıktılar: açık GitHub deposu (kod, `repro.tests_collected` test, belgeler, sonuç dosyaları, proje günlüğü), Streamlit demo (yalnız valid havuzu, localhost, Türkçe sorgu için çeviri seçeneği), tek komutla yeniden üretim, bu rapor ve sayı kaydı (`report/numbers.yaml`).
- Eğitimsel değer: ders materyalindeki yöntemlerin gerçek bir görevde uçtan uca uygulanması; şeffaf BM25 uygulaması ve ders materyalindeki örneklerin testlerle yeniden üretimi.
- Olası kullanım: Türkçe konuşan geliştiriciler için kod arama (çeviri-sonra-arama bulgusu); hazır gömmelerin sözcük temelli aramaya göre ne kadar kazanç verdiğine dair ölçülmüş bir referans.
- Gelecek çalışmalar: CodeSearchNet'i görmemiş modellerle karşılaştırma; parçalama / uzun bağlam; çoklu doğru cevaplı ve gerçek sorgulu değerlendirme; insan tarafından sıfırdan yazılmış Türkçe sorgular; çok dilli kod modelleri; ince ayar (bu projenin kapsamı dışında).
- Tablo / şekil: yok (demo ekran görüntüsü "Görseller"de).

## 5. BELİRTMEK İSTEDİĞİNİZ DİĞER KONULAR — Faz 15: 2.8 (lisanslar), 4 (depo), 6.2 (yapay zekâ beyanı)

- **Lisanslar.** Veri: CodeSearchNet (Hub kartı "other"; her örnek kendi deposunun lisansını taşır; veri depoya konmadı, yeniden dağıtılmadı); 99 sorgu ve etiketler MIT; modeller Apache-2.0; yeniden kullanılan kod: CodeBERT deposu (MIT, yeniden yazıldı), Lucene durak sözcük listesi (Apache-2.0); proje kodu MIT (`LICENSE`). Kaynak: `docs/sources.md`.
- **Depo bağlantısı:** [DEPO BAĞLANTISI — teslimde eklenecek].
- **Üretken yapay zekâ kullanım beyanı** (CLAUDE.md §8 ve `docs/report_pack/ai_disclosure_tr.md` ile aynı anlamda): kod, ekip kararları altında Claude Code (Anthropic) ile yazıldı (ana daldaki `git.n_commits` commit'in `git.n_commits_claude_coauthor`'ı Claude ortak yazar satırı taşıyor); belge taslakları Claude Code ile hazırlandı; Türkçe sorgu taslakları ve hata analizi ön etiketleri yapay zekâ tarafından üretildi, insanlar tarafından doğrulandı / düzeltildi (`tr.postedit.*`, `ea.agree.*`); bu rapor yapay zekâ yardımıyla taslak olarak hazırlandı ve ekip tarafından doğrulandı. Tasarım kararları, onaylar, doğrulama ve son okuma ekibe aittir.

### Görseller — Faz 15: Şekil 2, 5, 6, 7 (demo)

- **Şekil 8** — Demo ekran görüntüsü ("read a json file into a dict" sorgusu; görüntüde kod varsa kaynak depo adı görünmeli). Ekip alacak.
- Karar (ekip): ana şekiller (Şekil 1–7) 2.8'de metnin yanında mı kalsın, yoksa şablondaki gibi bu başlık altında mı toplansın? Plan: 2.8'de; burada yalnız demo görseli.

## 6. EKLER — Faz 15: EKLER

- **Tablo 15** — BM25 k1 × b ızgarası (valid; `valid.bm25.grid.*`).
- **Tablo 16** — Süreler (valid, MacBook; pack Tablo 16).
- **Tablo 17** — Hata etiketlerinde uyum (pack Tablo 14). **Tablo 18** — Karışıklık matrisi (pack Tablo 15).
- **Tablo 19** — Yazılım sürümleri ve lisanslar (`repro.version.*`, `docs/sources.md`).
- İsteğe bağlı: uzunluk dilimleri sayısal tablosu (pack Tablo 6); Faz 12 iyileşen / bozulan örnekler (`docs/translate_then_search.md`).
- Sayı kaydı: rapordaki her sayının kaynağı `report/numbers.yaml`'da (depo yolu ve alanı).

## KAYNAKLAR

- Yalnız metinde atıf yapılan eserler (`{{cite:anahtar}}` / `{{citet:anahtar}}`); KAYNAKLAR'da her biri `{{ref:anahtar}}` ile, alfabetik; şablon biçiminde, asılı girinti. Denetim (d): atıf yapılan her eser listede, listedeki her eser metinde; doğrulanmamış (`TO VERIFY` / `PENDING`) atıf uyarı verir. Ders materyali: Aslan (2026), `verified` (Faz 14). Denetim (f): iki açık ekip yer tutucusu listelenir, başka yer tutucu başarısızlıktır.

---

## Git'ten takvim (Tablo 12 taslağı; tarihler yazarın yerel saati, +03:00)

| Faz | PR | İlk commit | Son commit | Birleştirme | Commit (Yağmur / Toprak) |
|---|---|---|---|---|---|
| 0 Kurulum | — (ana dala doğrudan, tek istisna) | {{num:git.phase.0.first_date}} | {{num:git.phase.0.last_date}} | — | {{num:git.phase.0.commits.yagmur}} / {{num:git.phase.0.commits.toprak}} |
| 1 Değerlendirme modülü | {{num:git.phase.1.prs}} | {{num:git.phase.1.first_date}} | {{num:git.phase.1.last_date}} | {{num:git.pr.1.merged_date}} | {{num:git.phase.1.commits.yagmur}} / {{num:git.phase.1.commits.toprak}} |
| 2 Veri indirme | {{num:git.phase.2.prs}} | {{num:git.phase.2.first_date}} | {{num:git.phase.2.last_date}} | {{num:git.pr.2.merged_date}} | {{num:git.phase.2.commits.yagmur}} / {{num:git.phase.2.commits.toprak}} |
| 3 Veri hazırlama | {{num:git.phase.3.prs}} | {{num:git.phase.3.first_date}} | {{num:git.phase.3.last_date}} | {{num:git.pr.3.merged_date}} | {{num:git.phase.3.commits.yagmur}} / {{num:git.phase.3.commits.toprak}} |
| 4 BM25 (valid) | {{num:git.phase.4.prs}} | {{num:git.phase.4.first_date}} | {{num:git.phase.4.last_date}} | {{num:git.pr.4.merged_date}} | {{num:git.phase.4.commits.yagmur}} / {{num:git.phase.4.commits.toprak}} |
| 5 Yoğun erişim (valid) | {{num:git.phase.5.prs}} | {{num:git.phase.5.first_date}} | {{num:git.phase.5.last_date}} | {{num:git.pr.5.merged_date}} | {{num:git.phase.5.commits.yagmur}} / {{num:git.phase.5.commits.toprak}} |
| 6 Test koşusu | {{num:git.phase.6.prs}} | {{num:git.phase.6.first_date}} | {{num:git.phase.6.last_date}} | {{num:git.pr.6.merged_date}} | {{num:git.phase.6.commits.yagmur}} / {{num:git.phase.6.commits.toprak}} |
| 7 Hibrit + gerçek sorgular | {{num:git.phase.7.prs}} | {{num:git.phase.7.first_date}} | {{num:git.phase.7.last_date}} | {{num:git.pr.7.merged_date}} | {{num:git.phase.7.commits.yagmur}} / {{num:git.phase.7.commits.toprak}} |
| 8 Türkçe sorgular | {{num:git.phase.8.prs}} | {{num:git.phase.8.first_date}} | {{num:git.phase.8.last_date}} | {{num:git.pr.8.merged_date}}; {{num:git.pr.9.merged_date}} | {{num:git.phase.8.commits.yagmur}} / {{num:git.phase.8.commits.toprak}} |
| 9 Hata analizi | {{num:git.phase.9.prs}} | {{num:git.phase.9.first_date}} | {{num:git.phase.9.last_date}} | {{num:git.pr.10.merged_date}} – {{num:git.pr.13.merged_date}} | {{num:git.phase.9.commits.yagmur}} / {{num:git.phase.9.commits.toprak}} |
| 10 README, demo, denetim | {{num:git.phase.10.prs}} | {{num:git.phase.10.first_date}} | {{num:git.phase.10.last_date}} | {{num:git.pr.14.merged_date}} | {{num:git.phase.10.commits.yagmur}} / {{num:git.phase.10.commits.toprak}} |
| 11 Rapor paketi | {{num:git.phase.11.prs}} | {{num:git.phase.11.first_date}} | {{num:git.phase.11.last_date}} | {{num:git.pr.15.merged_date}} | {{num:git.phase.11.commits.yagmur}} / {{num:git.phase.11.commits.toprak}} |
| 12 Çeviri-sonra-arama | {{num:git.phase.12.prs}} | {{num:git.phase.12.first_date}} | {{num:git.phase.12.last_date}} | {{num:git.pr.16.merged_date}} | {{num:git.phase.12.commits.yagmur}} / {{num:git.phase.12.commits.toprak}} |
| 13 Rapor | (bu PR) | — | — | — | — |

Değerler (13 Aralık 2026 itibarıyla `numbers.yaml`): Faz 0 30.10–05.11 (5/0); 1–3 05.11 (2/0 her biri); 4 06.11 (2/0); 5 06.11 (3/0); 6 17.11, birleştirme 19.11 (0/1); 7 28.11 (1/0); 8 28.11–09.12 (8/1); 9 09.12–10.12 (9/1); 10, 11 10.12 (3/0, 1/0); 12 13.12 (5/0). Toplam: Yağmur {{num:git.commits.yagmur}}, Toprak {{num:git.commits.toprak}} commit (birleştirme commit'leri hariç).

## Katkı tablosu (Tablo 13 taslağı)

| Kaynak | Yağmur Demirkaya | Toprak Tahir Omaç |
|---|---|---|
| Ana daldaki commit (birleştirme hariç) | {{num:git.commits.yagmur}} | {{num:git.commits.toprak}}: Faz 6 test koşusu ({{num:git.commit.94c73a7}}), Türkçe son düzeltme 51–100 ({{num:git.commit.c430001}}), hata etiketi doğrulaması ({{num:git.commit.bb99861}}) |
| Açılan PR | #1–#5, #7–#16 (Faz 8 ve 9b PR'ları Toprak'ın commit'lerini de içerir) | #6 |
| Birleştirilen PR | 16/16 (#6 dahil; diğer 15'i kendi PR'ı) | 0 |
| PR incelemesi | her fazın çıktıları ekip tarafından GitHub dışında incelendi; GitHub'ın inceleme özelliği kullanılmadı (16 PR'da inceleme / yorum kaydı yok) | aynı |
| Günlükteki commit dışı işler | Türkçe son düzeltme 1–50 (okundu, değişiklik yok); 30 hata etiketinin doğrulanması; test koşusu yetkileri (Faz 12), model kontrolü onayı, etiket alt kümesi onayı | Faz 6 koşusu ve makineler arası kontrol (Windows, CPU); 6 Türkçe satırın düzeltilmesi; 30 hata etiketinin doğrulanması |
| Anlatı | [EKİP DOLDURACAK] | [EKİP DOLDURACAK] |

Anlatının bu tabloyla tutarlı olması gereken yerler:

1. `README.md` "Team and contributions" (ör. "PR merges" Yağmur'da; Toprak'ın üç commit'i).
2. `docs/report_pack/planned_vs_actual.md` satır 23 (Faz 13b'de düzeltildi: inceleme GitHub dışında).
3. `docs/report_pack/report_outline_tr.md` Ek A (Faz 13b'de düzeltildi).
4. `docs/report_pack/ai_disclosure_tr.md` madde 3–4 (son düzeltme ve doğrulama kişileri).
5. CLAUDE.md Kararlar günlüğü (9 Aralık 2026: iki son düzeltici; 10 Aralık 2026: doğrulayıcılar) ve §9 ("PR'ları diğer üye inceler ve birleştirir; yoksa yazar birleştirir ve günlüğe yazar").
6. `PROJE_GUNLUGU.md` her girişin "Author" satırı (Faz 6: Toprak; diğerleri Yağmur, çoğu "Claude Code ile").
7. `docs/turkish_queries.md`, `docs/turkish_postedit_assignment.csv` (satır aralığı → son düzeltici; esas kayıt) ve `results/turkish_queries.csv` `translator` sütunu (100 satırda da "Yağmur"; SHA-256 ile sabitlendiği için değiştirilmedi).
8. `docs/error_analysis.md` (doğrulayıcı dağılımı) ve `results/error_verify_{yagmur,toprak}.csv`.
9. Raporun 5. bölümündeki yapay zekâ beyanı (`git.n_commits_claude_coauthor` / `git.n_commits`).

## Açık noktalar (ekip)

1. Formüllerdeki rakamlar (ör. "0,5", "2^g − 1", "k1 + 1") için: allowlist'e mi eklensin, yoksa formüller sabit olarak `numbers.yaml`'a mı (kaynak: `src/bm25_search.py` / `src/evaluate.py` regex) alınsın? Öneri: kaynak koddan regex ile kaydetmek.
2. TR→EN'li yeni Şekil 6 üretilsin mi?
3. Şekillerin yeri (2.8 mi, "Görseller" mi).
4. "ilk 10" ifadesindeki 10 (görev tanımındaki kesme noktası) için allowlist kuralı ya da registry kimliği.
