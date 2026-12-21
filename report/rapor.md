<!--
Rapor kaynağı (Faz 15: TÜBİTAK 2209-A Sonuç Raporu biçimi; Faz 13–14 metni yeniden düzenlendi).
Kurallar: her sayı {{num:<id>}} biçiminde report/numbers.yaml'dan gelir; çıplak rakam yazılmaz
(yıllar, bölüm numaraları, "Tablo n", "Şekil n" ve allowlist hariç). Denetim:
python -m report.check_numbers ; derleme: python -m report.build_report
Atıflar: metinde {{cite:anahtar}} / {{citet:anahtar}}, KAYNAKLAR'da her girdi ayrı paragrafta
{{ref:anahtar}} (anahtarlar report/references.md); atıf yapılan her eser listede, listedeki her
eser metinde olmalı; liste alfabetik.
Biçim: kapak satırları "{.kapak}" / "{.kapakbaslik}", "\vspace" kapak boşluğu, "\sectionbreak"
kapak bölümünün sonu (kapakta alt bilgi ve sayfa numarası yoktur). Bölüm planı: report/outline.md.
Paragraf kimlikleri [P…] report/claims.md ile eşleşir; Faz 15'te yeni bölüm numaralarına göre
yeniden adlandırıldı (eşleme report/outline.md başında).
-->

Doğal Dil İşleme Dersi Dönem Projesi {.kapak}

SONUÇ RAPORU {.kapakbaslik}

\vspace

**PROJE BAŞLIĞI** {.kapak}

Doğal Dille Kod Arama: BM25, Hazır Vektör Modelleri ve Hibrit Erişimin CodeSearchNet Python Verisinde Karşılaştırılması {.kapakbaslik}

\vspace

**PROJE YÜRÜTÜCÜLERİNİN ADI** {.kapak}

Yağmur Demirkaya (222923003) {.kapak}

Toprak Tahir Omaç (222923026) {.kapak}

\vspace

**DANIŞMANININ ADI** {.kapak}

Dr. Öğr. Üyesi Özkan ASLAN {.kapak}

\vspace

Afyon Kocatepe Üniversitesi {.kapak}

Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü {.kapak}

**Tarih:** 22.12.2026 {.kapak}

\sectionbreak

| GENEL BİLGİLER | |
|---|---|
| **Projenin konusu** | Python fonksiyonlarının doğal dil sorgularıyla aranması: CodeSearchNet Python verisinde sözcüksel erişim yöntemi BM25'in hazır (eğitilmemiş) gömme modelleriyle karşılaştırılması. |
| **Proje yürütücüleri** | Yağmur Demirkaya (222923003), Toprak Tahir Omaç (222923026) |
| **Danışmanı** | Dr. Öğr. Üyesi Özkan ASLAN (Doğal Dil İşleme dersi) |
| **Proje başlangıç ve bitiş tarihleri** | 06.10.2026 (konu bildirimi) – 22.12.2026 (teslim) |

# ÖZET

<!-- [P0.1] Faz 13d: en son yazıldı; kelime sınırı report.check_numbers (e) ile denetlenir. -->
Bu çalışmada doğal dille kod arama görevi ele alınmıştır: kısa bir İngilizce sorgu için bir aday havuzundaki Python fonksiyonları ilgiye göre sıralanmış ve ilk {{num:param.top_k}} sonuç döndürülmüştür. Veri olarak CodeSearchNet'in Python alt kümesi kullanılmış; her fonksiyonun docstring'inin ilk paragrafı sorgu, docstring'i silinmiş kodu belge olarak alınmış ve filtrelemeden sonra doğrulama (valid) bölümünde {{num:data.valid.final}}, test bölümünde {{num:data.test.final}} fonksiyon kalmıştır. Sözcüksel temel yöntem olarak tanımlayıcıları bölen koda duyarlı sözcüklemeyle BM25, yoğun erişim için ince ayar yapılmamış iki hazır gömme modeli (genel amaçlı MiniLM ve koda özel UniXcoder) kullanılmış; BM25 ile MiniLM ayrıca karşılıklı sıra füzyonuyla (RRF) birleştirilmiştir. Bütün ayarlar valid bölümünde önceden sabitlenmiş kurallarla seçilmiş, test bölümü her deney için bir kez değerlendirilmiştir. Test bölümünde MRR@10 değeri BM25 için {{num:test.full.bm25_c.mrr10}}, MiniLM için {{num:test.full.minilm.mrr10}}, UniXcoder için {{num:test.full.unixcoder.mrr10}}, hibrit için {{num:test.full.hybrid.mrr10}} olmuştur. MiniLM − BM25 farkı {{num:cmp.test.minilm_vs_bm25c.dmrr10}} ({{num:stat.confidence}} güven aralığı {{num:cmp.test.minilm_vs_bm25c.ci}}), hibrit − MiniLM farkı {{num:cmp.test.hybrid_vs_minilm.dmrr10}} ({{num:cmp.test.hybrid_vs_minilm.ci}}) olmuş; UniXcoder − MiniLM farkı ({{num:cmp.test.unixcoder_vs_minilm.dmrr10}}, {{num:cmp.test.unixcoder_vs_minilm.ci}}) anlamlı, ancak pratikte çok küçük kalmıştır. CodeSearchNet'in insan etiketli {{num:real.n_evaluated}} gerçek sorgusunda ise sıralama değişmiş ve UniXcoder MiniLM'in gerisinde kalmıştır (nDCG@10 farkı {{num:cmp.real.unixcoder_vs_minilm.ndcg10}}, {{num:cmp.real.unixcoder_vs_minilm.ndcg10_ci}}); docstring sorgularıyla yapılan değerlendirme model farklarını gizleyebilmektedir. Yapay zekâ taslağı ve insan son düzeltmesiyle hazırlanmış {{num:tr.n_queries}} kod karışık Türkçe sorguda MiniLM'in MRR@10 değeri İngilizce sorgulara göre {{num:cmp.tr.minilm.tr_vs_en.mrr10_drop}} düşmüştür; Türkçe sorguları yerel bir makine çevirisi modeliyle İngilizceye çevirip aramak, bu açığın {{num:tts.gap_closed.minilm.mrr10_pct}}'sini kapatmıştır. Türkçe sorgular İngilizce docstring'lerden üretildiği için bu oran iyimser bir üst sınırdır. {{num:ea.subset_n}} başarısızlık örneğinin hata analizinde BM25'in tek başına başarısız olduğu örneklerde sözcük uyuşmazlığı, iki yöntemin birlikte başarısız olduğu örneklerde ise doğru fonksiyonla aynı işi yapan başka bir fonksiyonun döndürülmesi en sık neden olmuştur. İki yoğun modelin eğitim verisinde CodeSearchNet bulunduğundan bu modellerin skorları şişkin olabilir ve genel amaçlı ile koda özel model arasındaki fark yalnız alan eğitimine bağlanamaz.

**Anahtar Kelimeler:** doğal dille kod arama; BM25; yoğun erişim; karşılıklı sıra füzyonu; CodeSearchNet

# 1. GİRİŞ

<!-- Faz 15: eski 1.1 (sorun, literatür, katkı) ve 1.2 (amaç, hedefler); hedeflerin gerçekleşme durumu Bölüm 2.1'e taşındı. -->

<!-- [P1.1] -->
**Problem ve kapsam.** Geliştiriciler, adını bilmedikleri bir işlevi bir kod tabanında ya da açık kaynak depolarda ararken aradıkları şeyi çoğu zaman doğal dille ifade eder. Doğal dille kod arama (natural-language code search), böyle bir sorguya karşılık gelen kodu ilgiye göre sıralanmış bir liste olarak döndürmeyi amaçlar. Görevin temel güçlüğü doğal dil ile kod arasındaki sözcük uyuşmazlığıdır (vocabulary mismatch): sorgu ayrı İngilizce sözcüklerden, eş anlamlılardan ve açıklamalardan oluşurken kod aynı kavramları kısaltılmış ya da birleştirilmiş tanımlayıcılarla (identifier; ör. snake_case ve camelCase adlar) ve programlama dilinin anahtar sözcükleriyle ifade eder. Yalnız ortak sözcükleri sayan bir yöntem, aynı işi farklı sözcüklerle anlatan sorgu ve kod çiftlerini bu nedenle kaçırabilir. Bu çalışmada görev, kısa bir İngilizce sorgu için bir aday havuzundaki (candidate pool) Python fonksiyonlarının sıralanması ve ilk {{num:param.top_k}} sonucun döndürülmesi olarak tanımlanmıştır (Bölüm 2.2). Kapsam Python dili, fonksiyon düzeyindeki arama ve önceden eğitilmiş modellerin eğitilmeden kullanılmasıyla sınırlıdır; Türkçe sorgular ek deney olarak ele alınmıştır.

<!-- [P1.2] -->
**Literatür ve boşluk.** Kod arama tekniklerini derleyen bir çalışma, doğal dil sorgusu ile kod arasındaki sözcük uyuşmazlığını alanın temel güçlüklerinden biri olarak ele almaktadır {{cite:digrazia2023}}. Sözcüksel erişimde (lexical retrieval) standart temel yöntem, olasılıksal ilgililik çerçevesinden türetilen BM25'tir {{cite:robertson2009}}. BM25'in ters belge sıklığı ve terim sıklığı bileşenleri uygulamadan uygulamaya farklı biçimlerde yazılmakta ve bu türler arasındaki farklar ölçülebilir sonuç farklarına yol açabilmektedir {{cite:kamphuis2020}}; bu nedenle bir karşılaştırmada kullanılan tür ve parametrelerin açıkça belirtilmesi gerekir. Doğal dille kod arama için yaygın olarak kullanılan kıyaslama veri kümesi (benchmark) CodeSearchNet'tir {{cite:husain2019}}. Bu veri kümesi açık kaynak depolardan alınmış fonksiyonları docstring'leriyle (Python'da fonksiyonun başına yazılan belgeleme metni) eşleştirmekte ve ayrıca insan etiketli gerçek sorgular içermektedir. Yoğun vektör tabanlı erişimde (dense retrieval) sorgu ve belge aynı vektör uzayında birer gömmeye (embedding) dönüştürülür ve benzerliğe göre sıralanır. Açık alan soru yanıtlamada (open-domain question answering), soru ve pasaj çiftleriyle eğitilen yoğun erişimin BM25'ten daha iyi sonuç verdiği gösterilmiştir {{cite:karpukhin2020}}. Genel amaçlı cümle gömmeleri (sentence embeddings), siyam (Siamese) ağ yapısıyla ince ayarlanmış dönüştürücü modellerle elde edilmekte {{cite:reimers2019}}, damıtma (distillation) ile küçültülmüş modeller {{cite:wang2020}} bu gömmeleri düşük hesaplama maliyetiyle sunmaktadır. Sinirsel (neural) kod aramanın erken örneklerinden biri, doğal dil açıklamalarını ve kodu ortak bir vektör uzayına gömmüştür {{cite:gu2018}}. Kod ve doğal dil üzerinde ön eğitilmiş (pre-trained) modeller arasında CodeBERT {{cite:feng2020}} ve kodu, yorumları ve soyut sözdizimi ağacını birlikte kullanan çok kipli (cross-modal) bir ön eğitimle kod arama dahil çeşitli görevlerde sonuç bildiren UniXcoder {{cite:guo2022}} yer almaktadır. Farklı yöntemlerin sıralamalarını birleştirmek için yalnız sıraları kullanan karşılıklı sıra füzyonu (Reciprocal Rank Fusion, RRF) önerilmiştir {{cite:cormack2009}}. Bu çalışma yeni bir yöntem önermek yerine uygulamada sorulan bir soruya yönelmiştir: eğitim gerektirmeyen hazır yöntemler aynı veri ve aynı protokol altında karşılaştırıldığında aralarında ne kadar fark vardır ve bu fark ne kadar güvenilirdir? Ele alınan boşluk; aynı havuz, aynı eşit skor kuralı ve yalnız doğrulama bölümünde yapılan seçimlerle kurulan denetimli bir karşılaştırma, hazır modellerin eğitim verisinde değerlendirme verisinin bulunabileceğinin (sızıntı, data leakage) açıkça hesaba katılması ve sonuçların docstring dışındaki sorgularla (gerçek kullanıcı sorguları ve Türkçe sorgular) sınanmasıdır. Kullanılan yöntemler ders materyalinin sözcükleme, gömme ve bilgi erişimi bölümlerine dayanmaktadır {{cite:textbook}}.

<!-- [P1.3] -->
**Özgün katkı.** Çalışma yeni bir algoritma ya da model önermemektedir. Katkıları şunlardır:

- (1) BM25, iki hazır yoğun model ve bunların RRF ile birleştirilmesi aynı havuz, aynı eşit skor kuralı ve aynı ölçütlerle karşılaştırılmıştır. Bütün seçimler doğrulama bölümünde önceden sabitlenmiş kurallarla yapılmış, test bölümü her deney için bir kez kullanılmış ve farklar sorgu düzeyinde eşleştirilmiş istatistiksel yöntemlerle verilmiştir (Bölüm 2.5 ve Bölüm 2.6).
- (2) Docstring sorgularında pratikte eşdeğer çıkan genel amaçlı ve koda özel modelin gerçek kullanıcı sorgularında ayrıştığı gösterilmiştir. Bu, docstring sorgularıyla yapılan değerlendirmenin model farklarını gizleyebileceğine ilişkin bir kanıttır (Bölüm 2.11, AR5).
- (3) Kod karışık (code-mixed) Türkçe sorgularda yöntemlerin başarısındaki düşüş ölçülmüş ve tamamen yerel çalışan bir çeviri-sonra-arama (translate-then-search) düzeninin bu düşüşün ne kadarını geri kazandırdığı, önceden commit edilmiş bir protokolle ve iyimser bir üst sınır olarak raporlanmıştır (AR6).
- (4) Veri indirmeden rapordaki sayılara kadar yeniden üretilebilir bir hat kurulmuştur: her deney sorgu başına sıraları içeren bir sonuç dosyası yazmış, rapordaki her sayı bu dosyalardan otomatik olarak yeniden türetilen bir sayı kaydından alınmış ve makine ile denetlenmiştir (Bölüm 2.8).

<!-- [P1.4] -->
**Amaç ve hedefler.** Projenin amacı, doğal dille kod aramada sözcüksel erişim yöntemi BM25'i hazır, önceden eğitilmiş yoğun gömmelerle ve bunların füzyonuyla, hiçbir model eğitilmeden ve tek bir değerlendirme protokolü altında karşılaştırmak; bu karşılaştırmanın docstring dışındaki sorgulara (gerçek kullanıcı sorguları ve Türkçe sorgular) ne ölçüde taşındığını sınamak ve bütün sonuçları yeniden üretilebilir biçimde sunmaktır. Hedefler ölçülebilir biçimde aşağıda verilmiş, gerçekleşme durumları Bölüm 2.1'de özetlenmiştir.

<!-- [P1.4.1] -->
**Hedef 1:** CodeSearchNet Python valid ve test bölümlerinden, her filtre adımında çıkarılan ve kalan kayıt sayısı kaydedilmiş, kod hiç çalıştırılmadan hazırlanmış ve SHA-256 özetleriyle sabitlenmiş bir sorgu ve fonksiyon havuzu oluşturmak.

<!-- [P1.4.2] -->
**Hedef 2:** BM25'i üç sözcükleme türüyle ve iki hazır yoğun modeli uygulamak; BM25'in k1 ve b parametrelerini, yoğun modellerin azami girdi uzunluğunu ve RRF sabitini yalnız valid bölümünde, önceden sabitlenmiş "en yüksek valid MRR@10" kuralıyla seçmek.

<!-- [P1.4.3] -->
**Hedef 3:** Dondurulmuş yapılandırmaları test bölümünde tam havuzda ve iç içe {{num:data.pool.1k}} ve {{num:data.pool.5k}} fonksiyonluk havuzlarda bir kez değerlendirmek; tam havuzda önceden tanımlanan her yöntem karşılaştırması için {{num:stat.confidence}} eşleştirilmiş bootstrap güven aralığı ve kesin McNemar testi vermek.

<!-- [P1.4.4] -->
**Hedef 4:** Ana karşılaştırmanın ötesine geçen üç ek deney yapmak: BM25 ile MiniLM'in RRF ile birleştirilmesi, CodeSearchNet'in insan etiketli gerçek sorgularıyla nDCG@10 değerlendirmesi ve {{num:tr.n_queries}} kod karışık Türkçe sorguyla Türkçe arama ve çeviri-sonra-arama.

<!-- [P1.4.5] -->
**Hedef 5:** Başarısız test sorgularından tohumlu bir örneklem çekmek, örnekleri sabit bir karar sırasına sahip kategorilere ayırmak ve etiket uyumunu raporlamak.

<!-- [P1.4.6] -->
**Hedef 6:** Kodu, otomatik testleri, sonuç dosyalarını ve sayı kaydını içeren bir depo; Faz 2'den Faz 6'ya kadar olan deneyleri tek komutla yeniden üreten bir betik ve yerel çalışan bir arama demosu hazırlamak.

<!-- [P1.5] Faz 13d: AR listesi 2.1'den taşındı; ifadeler Faz 13c'deki gibidir. -->
**Araştırma soruları.** Hipotez yerine aşağıdaki araştırma soruları (AR) tanımlanmıştır:

- **AR1.** Sözcüksel erişim (lexical retrieval) yöntemi BM25, hazır gömmelere (embedding) dayanan yoğun vektör tabanlı erişimle (dense retrieval; genel amaçlı MiniLM ve koda özel UniXcoder) karşılaştırıldığında test bölümünde nasıl bir başarım gösterir?
- **AR2.** Koda duyarlı sözcükleme (tokenization) BM25'i ne ölçüde iyileştirir?
- **AR3.** Havuz büyüklüğü, sorgu ve kod uzunluğu ile girdinin kesilmesi (truncation) sonuçları nasıl etkiler?
- **AR4.** BM25 ve MiniLM sıralamalarının karşılıklı sıra füzyonu (Reciprocal Rank Fusion, RRF) ile birleştirilmesi kazanç sağlar mı?
- **AR5.** Docstring sorgularıyla elde edilen sıralama gerçek kullanıcı sorgularında korunur mu?
- **AR6.** Türkçe sorgularda yöntemlerin başarımı ne kadar düşer ve yerel makine çevirisi (machine translation) bu açığın ne kadarını kapatır?
- **AR7.** Yöntemler hangi tür sorgularda başarısız olur?


# 2. YAPILAN ÇALIŞMALAR

<!-- Faz 15: eski bölüm 2 (Yöntem), 3 (Proje Yönetimi) ve 5'in bir bölümü; bkz. report/outline.md başındaki eşleme. -->

Bu bölümde önce planlanan ve gerçekleşen çalışma karşılaştırılmış, ardından görev, veri, yöntemler, deney düzeni ve ek deneyler anlatılmıştır. Başarısız denemeler ve değişiklikler Bölüm 2.9'da, gerçekleşen iş-zaman çizelgesi Bölüm 2.10'da, bulgular araştırma sorularına göre Bölüm 2.11'de verilmiş ve Bölüm 3.1'de tartışılmıştır.

## 2.1 Planlanan ve Gerçekleşen Çalışma

<!-- [P2.1.1] Faz 15 -->
Projenin planı, 06.10.2026 tarihinde ders sorumlusuna e-postayla gönderilen konu bildirimidir; bildirimde tarih verilmemiştir. Bildirime göre yalnız Python fonksiyonları ele alınacak, girdi bir doğal dil sorgusu ve çıktı sıralı bir fonksiyon listesi olacak, BM25 ile hazır bir vektör gösterim modeli sıfırdan model eğitilmeden karşılaştırılacak, CodeSearchNet Python verisinden bir alt küme kullanılacak, docstring sorgu olarak kullanılıp koddan çıkarılacak, iki yöntem aynı test sorgularında karşılaştırılacak, başarısız sorgular üzerinden hata analizi yapılacak ve ölçüt olarak MRR@10 ile Recall@10 kullanılacaktı. Beklenen çıktılar çalışan bir arama sistemi, karşılaştırmalı sonuçlar ve bir rapordu. Tablo 1 bu maddelerin gerçekleşme durumunu, Bölüm 2.10 gerçekleşen tarihleri vermektedir.

| Planlanan (06.10.2026 konu bildirimi) | Gerçekleşen | Durum |
|---|---|---|
| Yalnız Python fonksiyonları | CodeSearchNet'in Python alt kümesinde fonksiyon düzeyinde arama (Bölüm 2.2) | Yapıldı |
| Girdi doğal dil sorgusu, çıktı sıralı fonksiyon listesi | İngilizce sorgu için ilgiye göre sıralanmış ilk {{num:param.top_k}} fonksiyon (Bölüm 2.2) | Yapıldı |
| BM25 ile hazır bir vektör gösterim modelinin karşılaştırılması; sıfırdan model eğitimi yok | BM25 iki hazır modelle (MiniLM, UniXcoder) karşılaştırıldı; hiçbir model eğitilmedi ya da ince ayar ile uyarlanmadı (Bölüm 2.4) | Yapıldı |
| CodeSearchNet Python verisinden bir alt küme | Hesaplama yükü yönetilebilir olduğu için valid ve test bölümlerinin tamamı kullanıldı ({{num:data.valid.final}} ve {{num:data.test.final}} fonksiyon); {{num:data.pool.1k}} ve {{num:data.pool.5k}} fonksiyonluk alt havuzlar ek deney olarak değerlendirildi (Bölüm 2.3, AR3) | Değişiklikle yapıldı |
| Docstring'in sorgu olarak kullanılması ve koddan çıkarılması | Docstring'in ilk paragrafı sorgu olarak alındı, docstring AST ile koddan silindi; ayrıca sızıntı denetimi yapıldı (Bölüm 2.3) | Yapıldı |
| İki yöntemin aynı test sorgularında karşılaştırılması | Bütün yöntemler aynı test sorgularında değerlendirildi; farklar eşleştirilmiş bootstrap güven aralığı ve kesin McNemar testiyle verildi (Bölüm 2.5) | Yapıldı |
| Başarısız sorgular üzerinden hata analizi | {{num:ea.subset_n}} başarısızlık örneği; yapay zekâ ön etiketli, insan doğrulamalı (Bölüm 2.7, Bölüm 2.9) | Değişiklikle yapıldı |
| Ölçüt MRR@10 ve Recall@10 | MRR@10 birincil ölçüt; ayrıca Recall@1, Recall@5 ve nDCG@10 (Bölüm 2.5) | Yapıldı |
| Beklenen çıktı: çalışan arama sistemi, karşılaştırmalı sonuçlar, rapor | Yerel arama demosu, herkese açık depo ve bu rapor (Bölüm 4) | Yapıldı |
| Planda yok | Hibrit erişim (RRF), gerçek kullanıcı sorguları, Türkçe sorgular, çeviri-sonra-arama, demo arayüzü (Bölüm 2.7, Bölüm 4) | Ek çalışma |

Tablo 1. Planlanan ve gerçekleşen çalışma: 06.10.2026 tarihli konu bildirimindeki plan maddeleri ve gerçekleşme durumları. "Değişiklikle yapıldı": madde yapılmış, ancak kapsamı ya da yöntemi değişmiştir (gerekçeler Bölüm 2.9'da); "Ek çalışma": planda olmayan iş.

<!-- [P2.1.2] Faz 15: hedeflerin gerçekleşme durumu (eski 1.2'den taşındı) -->
**Hedeflerin gerçekleşme durumu.** Bölüm 1'de tanımlanan hedeflerin durumu aşağıda özetlenmiştir.

- **Hedef 1** gerçekleşmiştir: filtrelerden sonra valid bölümünde {{num:data.valid.final}}, test bölümünde {{num:data.test.final}} fonksiyon kalmıştır (Tablo 2; önişleme ayrıntıları Ek'te Tablo 18). İşlenmiş test verisinin SHA-256 özeti iki makinede aynıdır (Bölüm 2.8).
- **Hedef 2** gerçekleşmiştir: seçimler Tablo 4'te, tam k1 × b ızgarası Ek'te Tablo 16'da verilmiştir. BM25 uygulaması BM25S kütüphanesiyle çapraz denetlenmiştir (Bölüm 2.4). Optimumun ızgaranın kenarında çıktığı iki durumda ızgara ekip kararıyla birer kez genişletilmiştir (Bölüm 2.6).
- **Hedef 3** gerçekleşmiştir: sonuçlar Tablo 7, Tablo 8 ve Şekil 3'te, havuz büyüklüğü deneyinin bütün değerleri Ek'te Tablo 17'de verilmiştir. Test sonuçları hiçbir ayarın değiştirilmesinde kullanılmamıştır (Bölüm 2.5).
- **Hedef 4** gerçekleşmiştir: ek deneyler Bölüm 2.7'de, sonuçları Bölüm 2.11'de (Tablo 7, Tablo 10, Tablo 11 ve Tablo 12) verilmiştir. Gerçek sorgularda etiket eşleşmesi, train bölümünün yalnız etiketli fonksiyonları bulmak için okunmasıyla {{num:real.match_rate}} düzeyine çıkarılabilmiştir; Türkçe sorgular yapay zekâ taslağı ve insan son düzeltmesiyle hazırlanmıştır (Bölüm 2.9).
- **Hedef 5** değişiklikle gerçekleşmiştir: zaman kısıtı nedeniyle örneklem, herhangi bir etiketlemeden önce {{num:ea.export_n}} örnekten {{num:ea.subset_n}} örneğe indirilmiş ve etiketleme iki bağımsız etiketçi yerine yapay zekâ ön etiketli, insan doğrulamalı olarak yapılmıştır (Tablo 13; kategori tanımları Ek'te Tablo 19; gerekçeler Bölüm 2.9). Ekip tarafından onaylanan yorum Bölüm 2.11'dedir.
- **Hedef 6** gerçekleşmiştir: depoda {{num:repro.tests_collected}} otomatik test bulunmaktadır; hızlı yeniden üretim koşusunda önceki koşulara göre sırası farklı olan sorgu sayısı her yöntemde {{num:repro.quick.ref1.minilm.ranks_differ}} olmuştur (Bölüm 2.8). Demo Şekil 2, Şekil 5, Şekil 6 ve Şekil 7'de gösterilmiştir. Depo herkese açıktır (Bölüm 4).

## 2.2 Problem Tanımı ve Kapsam

<!-- [P2.2.1] -->
Çalışmada doğal dille kod arama (natural-language code search) görevi ele alınmıştır. Girdi kısa bir İngilizce doğal dil sorgusu, çıktı ise bir aday havuzundaki (candidate pool) Python fonksiyonlarının ilgiye göre sıralanmış ilk {{num:param.top_k}} sonucudur. Sorgu, bir fonksiyonun docstring'inden (Python'da fonksiyonun başına yazılan belgeleme metni) türetilmiş ve o sorgunun tek doğru cevabı docstring'in ait olduğu fonksiyon kabul edilmiştir (tek doğru cevap varsayımı, single-correct-answer assumption). Filtrelenmiş bir veri bölümündeki her fonksiyon hem aday hem sorgu olarak kullanılmıştır; aday havuzu doğrulama bölümünde {{num:data.valid.final}}, test bölümünde {{num:data.test.final}} fonksiyondan oluşmaktadır. Doğru fonksiyon ilk {{num:param.top_k}} sonuç arasında yer almadığında o sorgunun karşılıklı sırası (reciprocal rank) sıfır sayılmış ve sorgu ortalamada tutulmuştur.

<!-- [P2.2.2] -->
Kapsam yalnız Python dilini, fonksiyon düzeyindeki aramayı ve İngilizce sorguları içermektedir; Türkçe sorgular ek deney olarak değerlendirilmiştir. Hiçbir model eğitilmemiş ya da ince ayar (fine-tuning) ile uyarlanmamış, önceden eğitilmiş modeller ders materyalinin §11.6 bölümünde anlatıldığı gibi dondurulmuş öznitelik çıkarıcılar (frozen feature extractors) olarak kullanılmıştır {{cite:textbook}}. Hipotez yerine Bölüm 1'in sonunda verilen araştırma soruları (AR1–AR7) yanıtlanmıştır.

## 2.3 Veri ve Önişleme

<!-- [P2.3.1] -->
Veri olarak CodeSearchNet {{cite:husain2019}} veri kümesinin Python alt kümesi kullanılmıştır. Hugging Face Hub'daki veri deposundan sabit bir revizyonda ({{num:data.revision}}) yalnız doğrulama ve test dosyaları parquet biçiminde indirilmiş, her dosyanın SHA-256 özeti kaydedilmiş ve her yüklemede doğrulanmıştır. Eğitim (train) bölümü bu deneylerde kullanılmamıştır; tek ve kayıtlı istisna, gerçek sorgu deneyinde insan etiketli fonksiyonların aranmasıdır (Bölüm 2.7). Ham veri doğrulama bölümünde {{num:data.valid.raw}} fonksiyon ({{num:data.valid.n_repos}} depo), test bölümünde {{num:data.test.raw}} fonksiyondur ({{num:data.test.n_repos}} depo). Doğrulama bölümü (validation split; bundan sonra valid) bütün ayar ve seçimler için, test bölümü yalnız son değerlendirmeler için kullanılmıştır.

<!-- [P2.3.2] -->
Sorgu, docstring'in ilk paragrafından çıkarılmış; parametre, dönüş değeri ve hata bölümleri ile doctest satırları kesilmiştir. Kaynak verinin docstring alanında kalan dizgi öneki ve tırnaklar (valid {{num:data.valid.docstring_prefix_share}}, test {{num:data.test.docstring_prefix_share}}) temizlenmiştir. Dizine eklenen belge, docstring'i soyut sözdizimi ağacı (abstract syntax tree, AST) ile silinmiş fonksiyon kodudur; fonksiyonun adı ve imzası korunmuştur. Kod yalnız ayrıştırılmış, hiçbir aşamada çalıştırılmamıştır. Ayrıştırılamayan fonksiyonlarda (valid {{num:data.valid.parse_fail_share}}, test {{num:data.test.parse_fail_share}}; çoğunlukla eski Python sözdizimi) belgelenmiş bir düzenli ifade (regular expression) yedeği kullanılmıştır; filtrelerden sonra bu yedekle işlenen fonksiyon sayısı valid bölümünde {{num:data.valid.regex_fallback_after_filters}}, test bölümünde {{num:data.test.regex_fallback_after_filters}} olmuştur.

<!-- [P2.3.3] -->
Tablo 2'de gösterilen filtreler sırasıyla uygulanmıştır: docstring'i silindikten sonra boş ya da kullanılamaz kalan kayıtlar, {{num:data.min_query_words}} sözcükten kısa sorgular, Latin dışı yazı sistemine ait harflerin payı {{num:data.lang_threshold}} eşiğini aşan sorgular, boşlukları normalleştirildiğinde birebir aynı olan kodlar ve birden fazla fonksiyonda aynı olan sorgular. Son filtre, cevabı belirsiz olan sorguların tamamını çıkarmaktadır. Filtrelerden sonra kalan pay valid bölümünde {{num:data.valid.final_share}}, test bölümünde {{num:data.test.final_share}} olmuştur. Dil filtresi Latin alfabesiyle yazılmış İngilizce dışı sorguları ayıklamamaktadır.

| Adım | Valid: çıkarılan | Valid: kalan | Test: çıkarılan | Test: kalan |
|---|---|---|---|---|
| Ham veri | – | {{num:data.valid.raw}} | – | {{num:data.test.raw}} |
| Boş veya kullanılamaz sorgu ya da docstring | {{num:data.valid.filter.empty_or_unusable.removed}} | {{num:data.valid.filter.empty_or_unusable.remaining}} | {{num:data.test.filter.empty_or_unusable.removed}} | {{num:data.test.filter.empty_or_unusable.remaining}} |
| Sorgu {{num:data.min_query_words}} sözcükten kısa | {{num:data.valid.filter.query_under_3_words.removed}} | {{num:data.valid.filter.query_under_3_words.remaining}} | {{num:data.test.filter.query_under_3_words.removed}} | {{num:data.test.filter.query_under_3_words.remaining}} |
| Latin dışı yazı (pay > {{num:data.lang_threshold}}) | {{num:data.valid.filter.non_latin_query.removed}} | {{num:data.valid.filter.non_latin_query.remaining}} | {{num:data.test.filter.non_latin_query.removed}} | {{num:data.test.filter.non_latin_query.remaining}} |
| Birebir aynı kod | {{num:data.valid.filter.duplicate_code.removed}} | {{num:data.valid.filter.duplicate_code.remaining}} | {{num:data.test.filter.duplicate_code.removed}} | {{num:data.test.filter.duplicate_code.remaining}} |
| Birden çok fonksiyonda aynı sorgu | {{num:data.valid.filter.shared_query.removed}} | {{num:data.valid.filter.shared_query.remaining}} | {{num:data.test.filter.shared_query.removed}} | {{num:data.test.filter.shared_query.remaining}} |

Tablo 2. CodeSearchNet Python valid ve test bölümlerinde filtreleme adımları: her adımda çıkarılan ve kalan fonksiyon sayısı. Kaynak: {{num:file.20261105_235821_prepare_data_json}}.

<!-- [P2.3.4] -->
Sızıntı (data leakage) denetiminde sorgu sözcüklerinin kodda bulunma oranı ölçülmüştür. Bu oran docstring silinmeden önce {{num:data.test.overlap_before}} (tam örtüşme) iken silindikten sonra valid bölümünde {{num:data.valid.overlap_after}}, test bölümünde {{num:data.test.overlap_after}} olmuştur; kalan örtüşme fonksiyon ve argüman adlarından ve yorumlardan gelmektedir. Sorgunun silme sonrasında kendi kodunda birebir geçtiği fonksiyonlarda (valid {{num:data.valid.query_in_code_after}}, test {{num:data.test.query_in_code_after}}) özet cümle yazarca bir yorumda ya da iletide tekrarlanmıştır; bunlar önişleme kaynaklı sızıntı olmadığından tutulmuştur. Ayrıca {{num:data.leakage_sample_n}} rastgele (sorgu, kod) çifti elle incelenmiştir ({{num:file.docs_leakage_check_md}}).

<!-- [P2.3.5] -->
Havuz büyüklüğü deneyi için test bölümünden iç içe havuzlar ({{num:data.pool.1k}} ⊂ {{num:data.pool.5k}} ⊂ tam havuz) tek bir rastgele permütasyonla (tohum {{num:stat.seed}}) oluşturulmuştur. Bir havuzun sorguları yalnız o havuzdaki fonksiyonlardan alınmıştır.

## 2.4 Erişim Yöntemleri

<!-- [P2.4.1] -->
**BM25.** Sözcüksel erişim için BM25 {{cite:robertson2009}} numpy ve scipy.sparse ile ters dizin (inverted index) üzerinde yeniden uygulanmıştır. Ters belge sıklığı (inverse document frequency, IDF) için ders materyalinin bilgi erişimi bölümünde (Bölüm 16) başvuru biçimi olarak verilen Robertson biçimi kullanılmış {{cite:robertson2009;textbook}}, negatif IDF değerleri kırpılmamış ve her farklı sorgu terimi bir kez sayılmıştır. BM25 türleri arasındaki farklar sonuçları etkileyebildiğinden {{cite:kamphuis2020}} uygulama BM25S kütüphanesiyle {{cite:lu2024}} çapraz denetlenmiş ve aynı sıralamaları verdiği görülmüştür. Üç sözcükleme türü karşılaştırılmıştır: (a) küçük harfe çevrilmiş harf, rakam ve alt çizgi dizileri, yani tanımlayıcılar (identifier) bütün kalır; (b) (a)'ya ek olarak snake_case ve camelCase tanımlayıcılar parçalarına ayrılır; (c) (b)'ye ek olarak Python anahtar sözcükleri ve İngilizce durak sözcükleri (stopword; Lucene listesi) atılır. Sorgu ve kod aynı sözcükleyiciden geçirilmiş, sözlükte bulunmayan sorgu terimleri atılmıştır. Temel yöntem ders materyalindeki başvuru değerleriyle BM25 (a) (k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}}), seçilen yapılandırma BM25 (c) (k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}}) olmuştur (Bölüm 2.6).

<!-- [P2.4.2] -->
**Yoğun erişim.** Yoğun erişimde sorgu ve belge aynı kodlayıcıyla birer gömmeye dönüştürülmüş, gömmeler L2 normuyla normalleştirilmiş ve kosinüs benzerliği iç çarpım olarak hesaplanmıştır. Arama, yaklaşık yöntemler yerine numpy ile tam ve kaba kuvvet (exhaustive) olarak yapılmıştır. Genel amaçlı model olarak MiniLM mimarisine {{cite:wang2020}} dayanan ve sentence-transformers ile {{cite:reimers2019}} ince ayarlanmış all-MiniLM-L6-v2 kullanılmış, model sentence-transformers kütüphanesiyle yüklenmiştir. Koda özel model UniXcoder {{cite:guo2022}} transformers kütüphanesiyle {{cite:wolf2020}} çalıştırılmıştır. Modelin resmî kod arama kullanımındaki gibi yalnız kodlayıcı kipi (encoder-only mode) ve ortalama havuzlama (mean pooling) kullanılmış, girdi biçimi resmî CodeBERT deposundaki örnekten (commit {{num:model.codebert.commit}}) yeniden yazılmış ve model kartındaki örnek benzerlik değerleri birebir yeniden üretilmiştir. Azami girdi uzunluğu belge ve sorgu için {{num:param.max_len}} token'dır (Bölüm 2.6); daha uzun girdiler kesilmiştir. Kullanılan modeller Tablo 3'te özetlenmiştir.

<!-- [P2.4.3] -->
**Sızıntı riski.** Her iki yoğun modelin eğitim verisinde CodeSearchNet yer almaktadır. all-MiniLM-L6-v2'nin model kartı, ince ayar verileri arasında CodeSearchNet (docstring, kod) çiftlerini saymaktadır. UniXcoder'ın ön eğitim (pre-training) verisi ise C4 ve CodeSearchNet'tir {{cite:guo2022}}; bu bilgi makalenin Ek B bölümünde yer almaktadır. İki kaynak da hangi veri bölümlerinin kullanıldığını belirtmediğinden, iki modelin de bu çalışmanın değerlendirme fonksiyonlarını eğitim sırasında görmüş olabileceği varsayılmıştır ({{num:file.docs_model_notes_md}}). BM25 ise hiçbir veriyle eğitilmemektedir; IDF ve ortalama belge uzunluğu yalnız değerlendirilen havuzdan hesaplanır, dolayısıyla bu tür bir maruziyet taşımaz. Bu nedenle yoğun modellerin mutlak skorları şişkin olabilir, BM25 ile aralarındaki farkın bir bölümü bu maruziyetten kaynaklanıyor olabilir ve genel amaçlı ile koda özel model arasındaki fark yalnız alan eğitimine bağlanamaz.

| Model | Kullanım | Revizyon | Azami girdi (token) | Havuzlama | Lisans | Eğitim verisinde CodeSearchNet |
|---|---|---|---|---|---|---|
| all-MiniLM-L6-v2 | genel amaçlı İngilizce gömme | {{num:model.minilm.revision}} | {{num:param.max_len}} | ortalama + L2 | Apache-2.0 | var (ince ayar verisi; bölümler belirtilmemiş) |
| unixcoder-base | koda özel gömme | {{num:model.unixcoder.revision}} (safetensors dönüşümü) | {{num:param.max_len}} | yalnız kodlayıcı kipi, ortalama + L2 | Apache-2.0 | var (ön eğitim verisi; bölümler belirtilmemiş) |
| paraphrase-multilingual-MiniLM-L12-v2 | çok dilli gömme (yalnız Türkçe sorgu deneyi) | {{num:model.multilingual.revision}} | {{num:param.max_len.multilingual}} | ortalama + L2 | Apache-2.0 | model kartında bilgi yok |
| opus-mt-tr-en | Türkçe→İngilizce makine çevirisi (yalnız çeviri-sonra-arama) | {{num:tts.model_revision}} (safetensors dönüşümü) | – | – | Apache-2.0 | bilinen yok |

Tablo 3. Kullanılan önceden eğitilmiş modeller. Revizyonlar Hugging Face Hub commit kimliklerinin ilk sekiz karakteridir; hiçbir model eğitilmemiş ya da ince ayar ile uyarlanmamıştır. Kaynak: {{num:file.docs_model_notes_md}}, {{num:file.docs_sources_md}}.

<!-- [P2.4.4] -->
**Hibrit erişim.** Hibrit erişimde (hybrid retrieval) BM25 (c) ve MiniLM sıralamaları RRF ile {{cite:cormack2009}} birleştirilmiştir: bir belgenin füzyon skoru, yer aldığı her listede, sırasının c sabitiyle toplamının tersi alınarak bulunan değerlerin toplamıdır. Her liste ilk {{num:param.rrf.depth}} sırada kesilmiş, listede yer almayan bir belge o listeden katkı almamıştır; c = {{num:param.rrf.c}} valid üzerinde seçilmiştir. Hibritte MiniLM'in kullanılması, "en iyi yoğun model en yüksek valid MRR@10 değerine sahip olandır" kuralının sonucudur (Bölüm 2.6).

<!-- [P2.4.5] -->
**Eşit skorlar.** Bütün deneylerde kötümser eşitlik kuralı (pessimistic tie rule) uygulanmıştır: doğru fonksiyonla aynı ya da daha yüksek skor alan diğer bütün adaylar doğru fonksiyonun önüne yerleştirilmiştir. Böylece eşit skorlar hiçbir yönteme sıra avantajı sağlamamıştır.

## 2.5 Deney Düzeni, Ölçütler ve İstatistiksel Karşılaştırma

<!-- [P2.5.1] -->
Birincil ölçüt ilk {{num:param.top_k}} sonuçta ortalama karşılıklı sıradır (Mean Reciprocal Rank, MRR@10): her sorgu için doğru fonksiyonun sırasının tersi alınır, doğru fonksiyon ilk {{num:param.top_k}} sonuçta değilse değer sıfırdır. İkincil ölçütler geri getirme oranı (Recall@1, Recall@5, Recall@10; doğru fonksiyonun ilk k sonuçta bulunduğu sorguların payı) ve normalleştirilmiş indirimli birikimli kazançtır (normalized Discounted Cumulative Gain, nDCG@10) {{cite:jarvelin2002}}. Tek doğru cevaplı ana deneyde nDCG@10, MRR@10 ile büyük ölçüde aynı bilgiyi taşıdığı için yalnız Tablo 7'de verilmiştir; derecelendirilmiş ilgililik notlarının bulunduğu gerçek sorgu deneyinde ise birincil ölçüttür {{cite:jarvelin2002}}; ölçütler ders materyalinin Bölüm 16'sında da tanımlanmaktadır {{cite:textbook}}.

<!-- [P2.5.2] -->
Yöntem karşılaştırmaları sorgular üzerinden eşleştirilmiştir. A − B farkı için {{num:stat.confidence}} güven aralığı (confidence interval; GA), yüzdelik eşleştirilmiş bootstrap (paired bootstrap) yöntemiyle {{cite:efron1993}} hesaplanmıştır ({{num:stat.n_resamples}} yeniden örnekleme, tohum {{num:stat.seed}}); eşleştirilmiş bootstrap ve anlamlılık testlerinin bilgi erişiminde kullanımı için bkz. {{citet:smucker2007}}. Recall@10 isabetleri (hit) için uyumsuz çiftler (discordant pairs) üzerinde kesin McNemar testi (exact McNemar test) {{cite:mcnemar1947}} uygulanmıştır; eşleştirilmiş karşılaştırma ders materyalinin §4.7 ve §4.8 bölümlerinde de ele alınmaktadır {{cite:textbook}}. Bir fark yalnız GA sıfırı içermediğinde anlamlı sayılmış, çoklu karşılaştırma düzeltmesi yapılmamıştır. Tam test havuzunda sorgu sayısı yüksek olduğundan çok küçük farklar da anlamlı çıkabilmektedir; bu nedenle istatistiksel anlamlılık ile farkın pratik büyüklüğü ayrı ayrı değerlendirilmiştir.

<!-- [P2.5.3] -->
Bütün ayar ve model seçimleri valid bölümünde ({{num:valid.n_queries}} sorgu) yapılmıştır. Her seçimin kuralı ("en yüksek valid MRR@10") ilgili deneyden önce projenin karar günlüğüne yazılmış, yani önceden sabitlenmiş bir seçim kuralı (pre-fixed selection rule) olarak uygulanmıştır. Test bölümü yalnız son değerlendirme olarak tanımlanan fazlarda ve her deney için bir kez değerlendirilmiş; deney betikleri açık bir son test bayrağı olmadan test bölümünü işlememiştir. Test sonuçları hiçbir ayarın değiştirilmesinde kullanılmamıştır. Sonraki fazlarda (Faz 9 ve Faz 12) dondurulmuş yapılandırmalar test bölümünde yalnız yeniden üretilebilirliği doğrulamak amacıyla yeniden hesaplanmış; yeniden hesaplanan sıralar saklanan sıralarla aynı çıkmış (Faz 9: her yöntemde {{num:ea.rank_agreement_n}}/{{num:ea.export_n}} sorgu; Faz 12: her koşulda {{num:tts.identical_ranks.minilm_en}}/{{num:tr.n_queries}} sorgu) ve hiçbir ayar değiştirilmemiştir. Faz 8b'nin değerlendirme kuralları herhangi bir ölçümden önce, Faz 8a örneklemesiyle aynı commit'te kaydedildi ({{num:git.commit.2136a3c}}); Faz 12'nin protokolü ayrıca tek başına commit edildi ({{num:git.commit.445ccdd}}).

<!-- [P2.5.4] -->
Deneyler bir MacBook Air (Apple Silicon, MPS) üzerinde, ana test koşusu (Faz 6) ise ikinci bir makinede (Windows, CPU) yürütülmüştür (uyum için bkz. Bölüm 2.8).

## 2.6 Doğrulama Bölümünde Ayar Seçimi

<!-- [P2.6.1] -->
Valid bölümündeki seçimler Tablo 4'te özetlenmiştir. Ders materyalindeki başvuru parametreleriyle sözcükleme türleri karşılaştırıldığında MRR@10 değeri (a) türünde {{num:valid.bm25.tok_a.mrr10}}, (b) türünde {{num:valid.bm25.tok_b.mrr10}}, (c) türünde {{num:valid.bm25.tok_c.mrr10}} olmuştur. Tanımlayıcıların bölünmesi ((b) − (a)) ΔMRR@10 = {{num:cmp.valid.tok_b_vs_a.dmrr10}} (GA {{num:cmp.valid.tok_b_vs_a.ci}}, McNemar p {{num:cmp.valid.tok_b_vs_a.p}}), anahtar ve durak sözcüklerin atılması ((c) − (b)) ΔMRR@10 = {{num:cmp.valid.tok_c_vs_b.dmrr10}} (GA {{num:cmp.valid.tok_c_vs_b.ci}}, p = {{num:cmp.valid.tok_c_vs_b.p}}) kazanç sağlamıştır. Bölme işlemi sözlüğü (vocabulary) {{num:valid.bm25.tok_a.vocab}} terimden {{num:valid.bm25.tok_b.vocab}} terime indirmiştir; hiçbir terimi sözlükte bulunmayan sorgu sayısı (a) türünde {{num:valid.bm25.tok_a.no_term_queries}}, (b) türünde {{num:valid.bm25.tok_b.no_term_queries}} olmuştur.

<!-- [P2.6.2] -->
BM25 (c) için k1 ∈ {{{num:param.grid.k1.0.9}}; {{num:param.grid.k1.1.2}}; {{num:param.grid.k1.1.5}}; {{num:param.grid.k1.2.0}}} ve b ∈ {{{num:param.grid.b.0.5}}; {{num:param.grid.b.0.75}}; {{num:param.grid.b.0.9}}} ızgarası denenmiştir. En iyi değer ızgaranın kenarında (b = {{num:param.grid.b.0.9}}) çıktığı için ızgara, ekip kararıyla b = {{num:param.grid.b.1.0}} ile bir kez genişletilmiş ve k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} seçilmiştir (MRR@10 = {{num:valid.bm25.selected.mrr10}}). b = {{num:param.grid.b.0.9}} ile farkı küçüktür: ΔMRR@10 = {{num:cmp.valid.b10_vs_b09.dmrr10}} (GA {{num:cmp.valid.b10_vs_b09.ci}}), Recall@10 isabetlerinde ise anlamlı değildir (McNemar p = {{num:cmp.valid.b10_vs_b09.p}}). b parametresinin tanım aralığının üst sınırına ulaşıldığından ızgara daha fazla genişletilememiştir. IDF türü önceden Robertson olarak sabitlenmiş, yalnız k1 ve b ayarlanmıştır. k1 = {{num:param.grid.k1.1.5}}, b = {{num:param.grid.b.0.9}} noktasında lucene ({{num:cmp.valid.lucene_vs_robertson.dmrr10}}, GA {{num:cmp.valid.lucene_vs_robertson.ci}}) ve atire ({{num:cmp.valid.atire_vs_robertson.dmrr10}}, GA {{num:cmp.valid.atire_vs_robertson.ci}}) türlerinin farkları anlamlı, ancak pratikte ihmal edilebilir büyüklüktedir.

<!-- [P2.6.3] -->
Yoğun modellerde azami girdi uzunluğu önce {{num:param.max_len.256}} ve {{num:param.max_len.512}} token için denenmiş, iki modelde de {{num:param.max_len.512}} token daha kötü sonuç vermiştir (MiniLM: ΔMRR@10 = {{num:cmp.valid.minilm_512_vs_256.dmrr10}}, GA {{num:cmp.valid.minilm_512_vs_256.ci}}; UniXcoder: {{num:cmp.valid.unixcoder_512_vs_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_512_vs_256.ci}}). Izgara ekip kararıyla {{num:param.max_len.128}} token ile genişletilmiş ve iki model için de {{num:param.max_len.128}} seçilmiştir. MiniLM'de kazanç açıktır ({{num:cmp.valid.minilm_128_vs_256.dmrr10}}, GA {{num:cmp.valid.minilm_128_vs_256.ci}}); UniXcoder'da ise küçüktür ({{num:cmp.valid.unixcoder_128_vs_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_128_vs_256.ci}}; Recall@10 için McNemar p = {{num:cmp.valid.unixcoder_128_vs_256.p}}). Daha kısa uzunluk denenmemiştir: MiniLM'in ince ayarı model kartına göre {{num:param.max_len.128}} token sınırıyla yapılmıştır, UniXcoder'daki kazanç küçülmüştür ve ızgaranın valid üzerinde tekrar tekrar genişletilmesi aşırı uyum (overfitting) riski taşır. Bu ayarda valid belgelerinin yaklaşık yarısı kesilmektedir (MiniLM {{num:valid.minilm.docs_over_128_share}}, UniXcoder {{num:valid.unixcoder.docs_over_128_share}}). {{num:param.max_len.128}} token'da iki model valid üzerinde istatistiksel olarak berabere kalmıştır (UniXcoder − MiniLM: ΔMRR@10 = {{num:cmp.valid.unixcoder_vs_minilm_128.dmrr10}}, GA {{num:cmp.valid.unixcoder_vs_minilm_128.ci}}, p = {{num:cmp.valid.unixcoder_vs_minilm_128.p}}). {{num:param.max_len.256}} token'da sıralama ters yöndeydi ({{num:cmp.valid.unixcoder_vs_minilm_256.dmrr10}}, GA {{num:cmp.valid.unixcoder_vs_minilm_256.ci}}). Hibrit için MiniLM'in seçilmesi bu beraberlik içinde yalnız önceden sabitlenmiş kurala dayanmaktadır.

<!-- [P2.6.4] -->
RRF sabiti c ∈ {{{num:param.rrf.grid.2}}; {{num:param.rrf.grid.10}}; {{num:param.rrf.grid.60}}} arasından seçilmiştir. c = {{num:param.rrf.grid.2}} ({{num:valid.hybrid.c2.mrr10}}) ile c = {{num:param.rrf.grid.10}} ({{num:valid.hybrid.c10.mrr10}}) pratikte berabere kalmış, kurala göre c = {{num:param.rrf.c}} seçilmiştir. Bu seçimlerden sonra dört yöntem ve hibrit için yapılandırma dondurulmuş ve test bölümü bu dondurulmuş yapılandırmayla (frozen configuration) değerlendirilmiştir.

| Yapılandırma | Seçildi | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 (a), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} (ders materyali) | temel yöntem | {{num:valid.bm25.tok_a.mrr10}} | {{num:valid.bm25.tok_a.r1}} | {{num:valid.bm25.tok_a.r5}} | {{num:valid.bm25.tok_a.r10}} |
| BM25 (b), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | | {{num:valid.bm25.tok_b.mrr10}} | {{num:valid.bm25.tok_b.r1}} | {{num:valid.bm25.tok_b.r5}} | {{num:valid.bm25.tok_b.r10}} |
| BM25 (c), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | | {{num:valid.bm25.tok_c.mrr10}} | {{num:valid.bm25.tok_c.r1}} | {{num:valid.bm25.tok_c.r5}} | {{num:valid.bm25.tok_c.r10}} |
| BM25 (c), k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} | evet | {{num:valid.bm25.selected.mrr10}} | {{num:valid.bm25.selected.r1}} | {{num:valid.bm25.selected.r5}} | {{num:valid.bm25.selected.r10}} |
| MiniLM, {{num:param.max_len.128}} token | evet | {{num:valid.minilm.len128.mrr10}} | {{num:valid.minilm.len128.r1}} | {{num:valid.minilm.len128.r5}} | {{num:valid.minilm.len128.r10}} |
| MiniLM, {{num:param.max_len.256}} token | | {{num:valid.minilm.len256.mrr10}} | {{num:valid.minilm.len256.r1}} | {{num:valid.minilm.len256.r5}} | {{num:valid.minilm.len256.r10}} |
| MiniLM, {{num:param.max_len.512}} token | | {{num:valid.minilm.len512.mrr10}} | {{num:valid.minilm.len512.r1}} | {{num:valid.minilm.len512.r5}} | {{num:valid.minilm.len512.r10}} |
| UniXcoder, {{num:param.max_len.128}} token | evet | {{num:valid.unixcoder.len128.mrr10}} | {{num:valid.unixcoder.len128.r1}} | {{num:valid.unixcoder.len128.r5}} | {{num:valid.unixcoder.len128.r10}} |
| UniXcoder, {{num:param.max_len.256}} token | | {{num:valid.unixcoder.len256.mrr10}} | {{num:valid.unixcoder.len256.r1}} | {{num:valid.unixcoder.len256.r5}} | {{num:valid.unixcoder.len256.r10}} |
| UniXcoder, {{num:param.max_len.512}} token | | {{num:valid.unixcoder.len512.mrr10}} | {{num:valid.unixcoder.len512.r1}} | {{num:valid.unixcoder.len512.r5}} | {{num:valid.unixcoder.len512.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.2}} | evet | {{num:valid.hybrid.c2.mrr10}} | {{num:valid.hybrid.c2.r1}} | {{num:valid.hybrid.c2.r5}} | {{num:valid.hybrid.c2.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.10}} | | {{num:valid.hybrid.c10.mrr10}} | {{num:valid.hybrid.c10.r1}} | {{num:valid.hybrid.c10.r5}} | {{num:valid.hybrid.c10.r10}} |
| Hibrit (BM25 (c) + MiniLM), c = {{num:param.rrf.grid.60}} | | {{num:valid.hybrid.c60.mrr10}} | {{num:valid.hybrid.c60.r1}} | {{num:valid.hybrid.c60.r5}} | {{num:valid.hybrid.c60.r10}} |

Tablo 4. Valid bölümünde ayar seçimi, tam havuz ({{num:valid.n_queries}} sorgu). Seçim kuralı (en yüksek valid MRR@10) her deneyden önce sabitlenmiştir. Tam k1 × b ızgarası {{num:file.20261106_001239_bm25_valid_phase4_summary_json}} ve {{num:file.20261106_001725_bm25_valid_b_extension_summary_json}} dosyalarındadır. Kaynak: {{num:file.20261106_001239_bm25_valid_phase4_summary_json}}, {{num:file.20261106_124240_dense_valid_len_extension_summary_json}}, {{num:file.20261106_003235_dense_valid_phase5_summary_json}}, {{num:file.20261128_223152_hybrid_valid_summary_json}}.

## 2.7 Ek Deneyler

<!-- [P2.7.1] -->
**Gerçek sorgular (Faz 7).** CodeSearchNet'in {{num:real.n_queries}} gerçek kullanıcı sorgusu ve bunlara verilmiş insan ilgililik notları (relevance grades) {{cite:husain2019}} sabit bir commit'ten ({{num:real.commit}}) alınmıştır. Etiketli fonksiyonlar URL ile eşleştirildiğinde train bölümü olmadan eşleşme oranı yalnız {{num:real.match_rate_without_train}} olmuştur. Bu nedenle ekip kararıyla train dosyası yalnız etiketli fonksiyonları bulmak için okunmuş (hiçbir şey eğitilmemiş ya da ayarlanmamıştır) ve eşleşme oranı {{num:real.match_rate}} olmuştur. Havuz, test havuzuna eşleşen {{num:real.pool_extra}} etiketli fonksiyonun eklenmesiyle {{num:real.pool}} fonksiyona çıkmıştır. Bir (sorgu, fonksiyon) çiftinin notu etiketçilerin notlarının ortalaması olarak alınmıştır. nDCG@10 üstel kazançla (exponential gain) hesaplanmış, etiketlenmemiş (unjudged) fonksiyonlar ilgisiz sayılmıştır; bu varsayım ders materyalinin §16.9.1 bölümünde ele alınmaktadır {{cite:textbook}}. Recall@10 için ortalama notu en az {{num:real.recall_min_grade}} olan fonksiyonlar ilgili kabul edilmiştir. İlgili hiçbir eşleşmiş fonksiyonu olmayan {{num:real.excluded_no_g1}} sorgu çıkarılmış; {{num:real.n_evaluated}} sorgu (Recall@10 için {{num:real.n_recall}}) değerlendirilmiştir. Bu kurallar herhangi bir ölçümden önce sabitlenmiştir.

<!-- [P2.7.2] -->
**Türkçe sorgular (Faz 8).** Test havuzundan tohum {{num:stat.seed}} ile {{num:tr.n_queries}} sorgu örneklenmiştir. Kod biçimli öğeler içeren ({{num:tr.sample.excluded_code}}) ve {{num:tr.sample.max_words}} sözcükten uzun ({{num:tr.sample.excluded_long}}) sorgular örneklemeden önce dışlanmış, {{num:tr.sample.eligible}} uygun sorgu kalmıştır. Türkçe sorgular yapay zekâ taslağı ve insan son düzeltmesiyle (AI-drafted, human post-edited) hazırlanmıştır: taslakları Claude Code üretmiş, satırların yarısını bir ekip üyesi, diğer yarısını öteki ekip üyesi okuyup düzeltmiştir ({{num:tr.postedit.identical}} sorgu taslakla aynı kalmış, {{num:tr.postedit.changed}} sorgu değiştirilmiştir). Sorgular kod karışıktır (code-mixed): Türkçe cümlelerde İngilizce teknik terimler ve tanımlayıcılar (ör. dict, key, URL) korunmuştur. Her sorgu, tam test havuzunda İngilizce ve Türkçe biçimiyle dondurulmuş yöntemlerle ve ayrıca çok dilli (multilingual) bir MiniLM modeliyle {{cite:reimers2020}} (Tablo 3; ayar yapılmadan) aranmıştır. Türkçe − İngilizce farkları için bootstrap GA hesaplanmıştır.

<!-- [P2.7.3] -->
**Çeviri-sonra-arama (translate-then-search; Faz 12).** Aynı {{num:tr.n_queries}} Türkçe sorgu, opus-mt-tr-en modeliyle {{cite:tiedemann2020}} yerel olarak İngilizceye çevrilmiş ve dondurulmuş İngilizce yöntemlerle aranmıştır. Çeviride açgözlü kod çözme (greedy decoding; ışın sayısı {{num:tts.num_beams}}) ve en çok {{num:tts.max_new_tokens}} yeni token kullanılmıştır. Üç koşul karşılaştırılmıştır: özgün İngilizce (EN), Türkçe (TR) ve Türkçeden çevrilmiş İngilizce (TR→EN). Kapanan açık (gap closed), (TR→EN − TR)/(EN − TR) oranı olarak tanımlanmıştır. Karşılaştırmalarda bootstrap GA ve kesin McNemar testi kullanılmıştır. Protokol, herhangi bir çeviri ya da ölçümden önce tek başına commit edilmiştir ({{num:git.commit.445ccdd}}). Test bölümü bu deney için bir kez değerlendirilmiştir.

<!-- [P2.7.4] -->
**Hata analizi (Faz 9).** Test sorguları, doğru fonksiyonu ilk {{num:param.top_k}} sonuçta bulup bulamamalarına göre BM25 (c) ve MiniLM için üç gruba ayrılmıştır: BM25 başarısız ve MiniLM başarılı ({{num:ea.eligible.bm25_fail_minilm_ok}} sorgu), MiniLM başarısız ve BM25 başarılı ({{num:ea.eligible.minilm_fail_bm25_ok}}), ikisi de başarısız ({{num:ea.eligible.both_fail}}). Her gruptan tohum {{num:stat.seed}} ile toplam {{num:ea.export_n}} örnek çekilmiş, zaman kısıtı nedeniyle ve herhangi bir etiketlemeden önce bu sayı {{num:ea.subset_n}} örneğe (grup başına {{num:ea.subset_per_group}}) indirilmiştir. Örnekler, sabit bir karar sırasına sahip {{num:ea.n_categories}} kategoriden birine atanmıştır ({{num:file.docs_error_labeling_guide_md}}). Etiketleme yapay zekâ ön etiketli ve insan doğrulamalıdır (AI pre-labeled, human-verified): bütün örnekleri Claude ön etiketlemiş, her ekip üyesi {{num:ea.agree.yagmur.n}} örneği doğrulamıştır. Doğrulayıcılar yapay zekâ etiketini karar vermeden önce gördüğünden ölçülen uyum çapalama yanlılığı (anchoring bias) içerir. Ön etiketler ile son etiketler arasındaki uyum, uyum oranı (agreement rate) ve Cohen kappa katsayısıyla (Cohen's kappa) {{cite:cohen1960}} raporlanmıştır; katsayı ders materyalinin §3.9 bölümünde de anlatılmaktadır {{cite:textbook}}.

## 2.8 Tekrarlanabilirlik, Güvenlik ve Etik

<!-- [P2.8.1] -->
Veri ve modellerin her indirmesi sabit bir revizyona bağlanmış (Tablo 3), dosyaların SHA-256 özetleri bir manifestoda tutulmuş ve her yüklemede doğrulanmıştır. Uzak kod çalıştırılmamış (trust_remote_code kullanılmamış, veri kümesi yükleme betikleri çalıştırılmamış), proje kodunda pickle kullanılmamış ve sonuçlar JSON, CSV ve parquet biçiminde saklanmıştır. Model ağırlıkları yalnız safetensors biçiminde yüklenmiştir. UniXcoder ve opus-mt-tr-en modellerinin ana dalında yalnız pickle tabanlı ağırlıklar bulunduğundan Hub'ın safetensors dönüşüm revizyonları kullanılmıştır. UniXcoder dönüşümü model kartındaki örnek benzerliklerin birebir yeniden üretilmesiyle, opus-mt-tr-en dönüşümü ise bütün tensörlerin özgün ağırlıklarla bayt düzeyinde aynı olduğunun pickle açılmadan denetlenmesiyle doğrulanmıştır.

<!-- [P2.8.2] -->
İşlenmiş test verisinin SHA-256 özeti iki makinede aynıdır ({{num:repro.processed_test_sha}}). Windows'ta (CPU) yapılan ana test koşusunun sıraları MacBook'ta (MPS) yeniden hesaplandığında BM25 (c) için {{num:repro.test_bm25c_identical_ranks}} sorgunun tamamında, MiniLM için {{num:repro.test_minilm_identical_ranks}}/{{num:repro.test_minilm_n}} sorguda aynı sıra elde edilmiştir; kalan farkların kayan nokta hesabındaki donanım farkından (MPS ve CPU) kaynaklandığı düşünülmektedir. Hızlı tekrar koşusu ({{num:repro.quick.n_queries}} sorgu) iki önceki koşuyla karşılaştırıldığında her yöntemde sırası farklı olan sorgu sayısı {{num:repro.quick.ref1.minilm.ranks_differ}} olmuştur; bu koşuda gömmeler doğrulanmış önbellekten okunduğu için tekrar, kodlamayı değil arama ve değerlendirme hattını kapsamaktadır. Depoda {{num:repro.tests_collected}} otomatik test bulunmakta, bağımlılık denetimi (pip-audit) "{{num:repro.pip_audit}}" sonucunu vermektedir. Her deney parametreleri, revizyonları ve sorgu başına sıraları içeren bir sonuç dosyası yazmış; rapordaki her sayı bu dosyalardan otomatik olarak yeniden türetilen bir sayı kaydından (report/numbers.yaml) alınmıştır.

<!-- [P2.8.3] -->
Raporda ve demoda gösterilen bütün örnekler, e-posta adreslerini ve anahtar benzeri dizgileri maskeleyen bir işlevden geçirilmiş; her kod örneğinde kaynak deposu atıf olarak verilmiştir. Lisanslar aşağıda ayrıca verilmiştir. Kayıtlı istisnalar, train dosyasının yalnız etiketli fonksiyonları bulmak için okunması ve Faz 8'deki docstring alıntılarının kaynak URL'leriyle depoya eklenmesidir; tam üçüncü taraf kodu içeren hata analizi dosyaları depoya konmamıştır. Üretken yapay zekâ kullanımı Bölüm 6.2'de beyan edilmiştir.

<!-- [P2.8.4] -->
**Lisanslar.** CodeSearchNet'in Hugging Face Hub kartındaki lisans alanı "other" olarak belirtilmiştir: her örnek kendi kaynak deposunun lisansını taşır. Bu nedenle veri depoya konmamış ve yeniden dağıtılmamıştır; betikler veriyi sabit revizyondan indirmektedir. Gerçek sorgular ve ilgililik notları MIT lisanslı github/CodeSearchNet deposundan alınmıştır. Kullanılan dört model Apache-2.0 lisanslıdır (Tablo 3). UniXcoder'ın resmî kullanımındaki girdi biçimi ve ortalama havuzlama MIT lisanslı CodeBERT deposundan yeniden yazılmış (kopyalanmamış), Apache Lucene'in İngilizce durak sözcük listesi (Apache-2.0) kopyalanmıştır. Proje kodu MIT lisansıyla yayımlanmaktadır. Ayrıntılar {{num:file.docs_sources_md}} dosyasındadır.

<!-- [P2.8.5] Faz 15: eski 3.3'ten (Tablo 21 Ek'e taşındı) -->
**Donanım ve yazılım.** Bütün deneyler ekip üyelerinin kendi bilgisayarlarında yürütülmüştür: Faz 6 test koşusu dışındaki deneyler ve demo bir MacBook Air (Apple Silicon, MPS) üzerinde, Faz 6 test koşusu ve makineler arası denetim bir Windows bilgisayarda (yalnız CPU) yapılmıştır; yedek olarak planlanan Google Colab kullanılmamıştır. Yazılım Python {{num:repro.python_minor}} ile PyTorch, transformers, sentence-transformers, numpy ve scipy kütüphanelerine dayanmaktadır; bağımlılık ağacının tamamı requirements-lock.txt dosyasında sabitlenmiştir. Kütüphane sürümleri ve kullanılan olanakların tamamı Ek'te Tablo 21'de, ölçülen çalışma süreleri Tablo 20'de verilmiştir.


## 2.9 Başarısız Denemeler ve Değişiklikler

<!-- [P2.9.1] Faz 15: eski 3.2 (Risk Yönetimi) yeniden düzenlendi -->
Bu bölümde proje sırasında denenip bırakılan ya da değiştirilen yaklaşımlar ve gerçekleşen riskler, verilen yanıtlarla birlikte listelenmiştir (Tablo 5). Her satır denenen ya da planlanan yaklaşımı, ne olduğunu, yerine ne yapıldığını ve kanıtını göstermektedir. Hiçbir ayar test sonuçlarına bakılarak değiştirilmemiştir (Bölüm 2.5); kararların tamamı gerekçeleriyle birlikte depodaki karar günlüğüne ve proje günlüğüne yazılmıştır.

| Denenen ya da planlanan (faz) | Ne oldu | Yerine yapılan | Kanıt |
|---|---|---|---|
| Koda özel aday model olarak jina-embeddings (Faz 0, yeniden başlangıç) | Model yüklenirken uzak kod çalıştırılmasını (trust_remote_code) gerektiriyordu; bu, projenin güvenlik kurallarına aykırıydı. | Model bırakıldı; koda özel model olarak UniXcoder düz transformers kütüphanesiyle kullanıldı. Hiçbir aşamada uzak kod ve veri yükleme betiği çalıştırılmadı. | Karar günlüğü; {{num:file.docs_model_notes_md}} |
| Bütün fonksiyonlarda docstring'in AST ile silinmesi (Faz 2, Faz 3) | Fonksiyonların bir bölümü (valid {{num:data.valid.parse_fail_share}}, test {{num:data.test.parse_fail_share}}; çoğunlukla eski Python sözdizimi) AST ile ayrıştırılamadı. | Belgelenmiş bir düzenli ifade yedeği kullanıldı ve kullanımı sayıldı (filtrelerden sonra valid {{num:data.valid.regex_fallback_after_filters}}, test {{num:data.test.regex_fallback_after_filters}}). | {{num:file.docs_data_prep_md}}; Tablo 18 |
| BM25 için b ∈ {{{num:param.grid.b.0.5}}; {{num:param.grid.b.0.75}}; {{num:param.grid.b.0.9}}} ızgarası (Faz 4) | En iyi değer ızgaranın kenarında (b = {{num:param.grid.b.0.9}}) çıktı. | Izgara ekip kararıyla b = {{num:param.grid.b.1.0}} ile bir kez genişletildi; b'nin tanım aralığının üst sınırına ulaşıldığından durduruldu. | Bölüm 2.6; Tablo 16 |
| Yoğun modellerde {{num:param.max_len.512}} ve {{num:param.max_len.256}} token azami girdi uzunluğu (Faz 5) | {{num:param.max_len.512}} token iki modelde de daha kötü sonuç verdi (MiniLM ΔMRR@10 = {{num:cmp.valid.minilm_512_vs_256.dmrr10}}, UniXcoder {{num:cmp.valid.unixcoder_512_vs_256.dmrr10}}); en iyi değer ızgaranın kısa kenarında kaldı. | Izgara ekip kararıyla bir kez {{num:param.max_len.128}} token ile genişletildi ve {{num:param.max_len.128}} seçildi; valid bölümüne aşırı uyum riski nedeniyle daha kısa uzunluk denenmedi. | Bölüm 2.6; Tablo 4 |
| UniXcoder ve opus-mt-tr-en modellerinin ana daldaki ağırlıklarla yüklenmesi (Faz 5, Faz 12) | İki modelin ana dalında yalnız pickle tabanlı ağırlık dosyaları vardı. | Hub'ın safetensors dönüşüm revizyonları ({{num:model.unixcoder.revision}}, {{num:tts.model_revision}}) kullanıldı; dönüşümler model kartı örneğinin yeniden üretilmesiyle ve pickle açılmadan bayt düzeyinde karşılaştırmayla doğrulandı; ekip onayı alındı. | {{num:file.docs_model_notes_md}}; Bölüm 2.8 |
| Değerlendirme verisini görmemiş hazır yoğun modeller (Faz 5) | Her iki yoğun modelin eğitim verisinde CodeSearchNet bulunduğu belirlendi. | Önlenemedi; raporda açıkça belirtildi ve yorumlar buna göre sınırlandı. BM25 bu riskten etkilenmez. | Bölüm 2.4, Bölüm 3.1 |
| Ana test koşusunun ikinci bir makinede yapılması (Faz 6) | Havuz dosyası Windows'ta farklı satır sonlarıyla (CRLF) yazıldı; MPS ve CPU kayan nokta hesapları farklıdır. | İşlenmiş parquet dosyaları bayt düzeyinde, havuz dosyası içerik olarak aynı bulundu; MiniLM sıraları {{num:repro.test_minilm_identical_ranks}}/{{num:repro.test_minilm_n}} sorguda aynı çıktı. | {{num:file.README_md}}; Bölüm 2.8 |
| Gerçek sorgu etiketlerinin yalnız valid ve test bölümleriyle eşleştirilmesi (Faz 7) | Eşleşme oranı {{num:real.match_rate_without_train}} kaldı. | Faz durduruldu; ekip kararıyla train bölümü yalnız etiketli fonksiyonları bulmak için okundu (hiçbir şey eğitilmedi) ve eşleşme {{num:real.match_rate}} oldu. Sızıntı uyarısı rapora eklendi. | {{num:file.docs_real_queries_md}}; Bölüm 2.7 |
| {{num:tr.n_queries}} Türkçe sorgunun elle çevrilmesi (Faz 8) | Elle çeviri süreye sığmadı. | Herhangi bir ölçümden önce ekip kararıyla yapay zekâ taslağı ve insan son düzeltmesi yöntemine geçildi; {{num:tr.postedit.identical}}/{{num:tr.n_queries}} sorgunun taslakla aynı kalması sınırlılık olarak raporlandı. | Karar günlüğü; Bölüm 3.1 |
| Türkçe sorgu dosyasının bir commit ile güncellenmesi (Faz 8) | Bir commit ({{num:git.commit.ff423a4}}) çeviri içermiyordu ve kaynak sorgulardan birini yanlışlıkla değiştirmişti. | Değişiklik geri alındı; son düzeltme için diğer sütunları değişmeden tutan, doğrulamalı bir akış eklendi. | Karar günlüğü |
| İki bağımsız etiketçiyle kör hata etiketleme (Faz 9) | Süreye sığmadı. | Herhangi bir etiketlemeden önce yapay zekâ ön etiketli, insan doğrulamalı tasarıma geçildi; uyumun çapalama yanlılığı içerdiği belirtildi. | {{num:file.docs_error_analysis_md}}; Bölüm 2.7 |
| {{num:ea.export_n}} örneklik hata analizi örneklemi (Faz 9) | Bu sayıda örneğin etiketlenmesi süreye sığmadı. | Etiketlemeden önce tohumlu çekiliş sırasında her gruptan ilk {{num:ea.subset_per_group}} örnek alınarak {{num:ea.subset_n}} örneğe indirildi; sonuçlar eğilim olarak raporlandı. | {{num:file.docs_error_analysis_md}}; Bölüm 2.7 |
| Hata analizi dosyalarının depoya konması (Faz 9, Faz 10) | Bu dosyalar tam üçüncü taraf kodu içeriyordu; depo herkese açıktır. | Dosyalar depoya konmadı, yalnız SHA-256 özetleri kaydedildi; gösterilen örnekler kişisel veri maskelemesinden geçirildi ve kaynak deposuyla verildi. | Bölüm 2.8 |
| Sabitlenmiş bağımlılıklar (Faz 10) | Bağımlılık denetimi, dolaylı bağımlılık filelock için güvenlik uyarıları buldu. | Ekip onayıyla paket yükseltildi; sonuçlar değişmedi; denetim sonucu "{{num:repro.pip_audit}}". | {{num:file.docs_audit_md}} |
| Faz 12 için test bölümünün kullanılması (Faz 12) | Faz başlatılırken bu faz için yazılı bir son test yetkisi yoktu. | Deney betikleri açık bir son test bayrağı olmadan test bölümünü işlemedi. Faz 12 protokolü önce commit edildi ({{num:git.commit.445ccdd}}), ardından ekipten yetki istendi ve tek koşuya izin verildi. | Karar günlüğü; {{num:file.docs_translate_then_search_md}} |

Tablo 5. Başarısız denemeler ve değişiklikler: denenen ya da planlanan yaklaşım, sonucu, yerine yapılan ve kanıt. Karar günlüğü: CLAUDE.md §10; ayrıntılar proje günlüğündedir ({{num:file.PROJE_GUNLUGU_md}}).

## 2.10 Gerçekleşen İş-Zaman Çizelgesi

<!-- [P2.10.1] -->
Git geçmişine göre proje {{num:git.first_commit_date}} tarihinde başlamış ve güvenlik kurallarıyla {{num:git.restart_date}} tarihinde yeniden başlatılmıştır. Her faz ayrı bir dalda yürütülmüş ve bir çekme isteğiyle (pull request, PR) ana dala birleştirilmiştir; tek istisna, doğrudan ana dala yapılan kurulum commit'leridir (Faz 0). Tablo 6 gerçekleşen iş-zaman çizelgesidir ve tarihleri yalnız git geçmişinden türetilmiştir. Konu bildirimi tarih içermediğinden planlanan tarih verilmemiştir. "6 Ekim planında" sütunu, fazın konu bildirimindeki plana göre durumunu Bölüm 2.1 ile aynı biçimde gösterir: var (planda yer alan iş), değişiklikle (planda var, kapsamı ya da yöntemi değişti) ya da ek çalışma (planda yok).

| Faz | İş | 6 Ekim planında | İlk commit | Son commit | PR | Birleştirme | Commit (Yağmur / Toprak) |
|---|---|---|---|---|---|---|---|
| Faz 0 | Kurulum, güvenlik kuralları | var | {{num:git.phase.0.first_date}} | {{num:git.phase.0.last_date}} | {{num:git.phase.0.prs}} | – | {{num:git.phase.0.commits.yagmur}} / {{num:git.phase.0.commits.toprak}} |
| Faz 1 | Değerlendirme modülü | var | {{num:git.phase.1.first_date}} | {{num:git.phase.1.last_date}} | {{num:git.phase.1.prs}} | {{num:git.pr.1.merged_date}} | {{num:git.phase.1.commits.yagmur}} / {{num:git.phase.1.commits.toprak}} |
| Faz 2 | Veri indirme ve inceleme | var | {{num:git.phase.2.first_date}} | {{num:git.phase.2.last_date}} | {{num:git.phase.2.prs}} | {{num:git.pr.2.merged_date}} | {{num:git.phase.2.commits.yagmur}} / {{num:git.phase.2.commits.toprak}} |
| Faz 3 | Veri hazırlama, sızıntı denetimi | değişiklikle | {{num:git.phase.3.first_date}} | {{num:git.phase.3.last_date}} | {{num:git.phase.3.prs}} | {{num:git.pr.3.merged_date}} | {{num:git.phase.3.commits.yagmur}} / {{num:git.phase.3.commits.toprak}} |
| Faz 4 | BM25 ve sözcükleme (valid) | var | {{num:git.phase.4.first_date}} | {{num:git.phase.4.last_date}} | {{num:git.phase.4.prs}} | {{num:git.pr.4.merged_date}} | {{num:git.phase.4.commits.yagmur}} / {{num:git.phase.4.commits.toprak}} |
| Faz 5 | Yoğun erişim (valid) | var | {{num:git.phase.5.first_date}} | {{num:git.phase.5.last_date}} | {{num:git.phase.5.prs}} | {{num:git.pr.5.merged_date}} | {{num:git.phase.5.commits.yagmur}} / {{num:git.phase.5.commits.toprak}} |
| Faz 6 | Test değerlendirmesi, havuz büyüklüğü | var | {{num:git.phase.6.first_date}} | {{num:git.phase.6.last_date}} | {{num:git.phase.6.prs}} | {{num:git.pr.6.merged_date}} | {{num:git.phase.6.commits.yagmur}} / {{num:git.phase.6.commits.toprak}} |
| Faz 7 | Hibrit, gerçek sorgular | ek çalışma | {{num:git.phase.7.first_date}} | {{num:git.phase.7.last_date}} | {{num:git.phase.7.prs}} | {{num:git.pr.7.merged_date}} | {{num:git.phase.7.commits.yagmur}} / {{num:git.phase.7.commits.toprak}} |
| Faz 8 | Türkçe sorgular | ek çalışma | {{num:git.phase.8.first_date}} | {{num:git.phase.8.last_date}} | {{num:git.phase.8.prs}} | {{num:git.pr.8.merged_date}}; {{num:git.pr.9.merged_date}} | {{num:git.phase.8.commits.yagmur}} / {{num:git.phase.8.commits.toprak}} |
| Faz 9 | Hata analizi | değişiklikle | {{num:git.phase.9.first_date}} | {{num:git.phase.9.last_date}} | {{num:git.phase.9.prs}} | {{num:git.pr.10.merged_date}} – {{num:git.pr.13.merged_date}} | {{num:git.phase.9.commits.yagmur}} / {{num:git.phase.9.commits.toprak}} |
| Faz 10 | README, demo, güvenlik denetimi | var | {{num:git.phase.10.first_date}} | {{num:git.phase.10.last_date}} | {{num:git.phase.10.prs}} | {{num:git.pr.14.merged_date}} | {{num:git.phase.10.commits.yagmur}} / {{num:git.phase.10.commits.toprak}} |
| Faz 11 | Rapor paketi | var | {{num:git.phase.11.first_date}} | {{num:git.phase.11.last_date}} | {{num:git.phase.11.prs}} | {{num:git.pr.15.merged_date}} | {{num:git.phase.11.commits.yagmur}} / {{num:git.phase.11.commits.toprak}} |
| Faz 12 | Çeviri-sonra-arama | ek çalışma | {{num:git.phase.12.first_date}} | {{num:git.phase.12.last_date}} | {{num:git.phase.12.prs}} | {{num:git.pr.16.merged_date}} | {{num:git.phase.12.commits.yagmur}} / {{num:git.phase.12.commits.toprak}} |
| Faz 13 | Rapor (birleştirilmiş bölümler) | var | {{num:git.phase.13.first_date}} | {{num:git.phase.13.last_date}} | {{num:git.phase.13.prs}} | {{num:git.pr.17.merged_date}}; {{num:git.pr.18.merged_date}}; {{num:git.pr.19.merged_date}}; {{num:git.pr.20.merged_date}} | {{num:git.phase.13.commits.yagmur}} / {{num:git.phase.13.commits.toprak}} |
| Faz 14 | Son hazırlık (künye, yer tutucu denetimi, derleme) | var | {{num:git.phase.14.first_date}} | {{num:git.phase.14.last_date}} | {{num:git.phase.14.prs}} | {{num:git.pr.21.merged_date}} | {{num:git.phase.14.commits.yagmur}} / {{num:git.phase.14.commits.toprak}} |

Tablo 6. Gerçekleşen iş-zaman çizelgesi (git geçmişinden; tarihler commit yazarının yerel saatine göre). "6 Ekim planında": fazın 06.10.2026 tarihli konu bildirimindeki durumu (Bölüm 2.1). Commit sayılarına birleştirme commit'leri dahil değildir; sayılar ana dalın {{num:git.head.date}} tarihli {{num:git.head.hash}} commit'i itibarıyladır. Faz 13 ve Faz 14 satırları yalnız ana dala birleştirilmiş rapor PR'larını kapsar. Kaynak: git geçmişi (ana dal).

## 2.11 Bulgular

**AR1 — BM25 ile hazır yoğun gömmelerin karşılaştırılması**

<!-- [P2.11.1] -->
Test bölümünün tam havuzundaki sonuçlar Tablo 7 ve Şekil 1'de, eşleştirilmiş karşılaştırmalar Tablo 8'de verilmiştir. MRR@10 değeri BM25 (c) için {{num:test.full.bm25_c.mrr10}}, MiniLM için {{num:test.full.minilm.mrr10}}, UniXcoder için {{num:test.full.unixcoder.mrr10}} olmuştur. İki yoğun model de BM25 (c)'nin anlamlı biçimde üzerindedir: MiniLM − BM25 (c) ΔMRR@10 = {{num:cmp.test.minilm_vs_bm25c.dmrr10}} (GA {{num:cmp.test.minilm_vs_bm25c.ci}}, McNemar p = {{num:cmp.test.minilm_vs_bm25c.p}}), UniXcoder − BM25 (c) ΔMRR@10 = {{num:cmp.test.unixcoder_vs_bm25c.dmrr10}} (GA {{num:cmp.test.unixcoder_vs_bm25c.ci}}, p = {{num:cmp.test.unixcoder_vs_bm25c.p}}). Üstünlük tek yönlü değildir: MiniLM'in doğru fonksiyonu ilk {{num:param.top_k}} sonuçta bulup BM25 (c)'nin bulamadığı {{num:cmp.test.minilm_vs_bm25c.mcnemar_b}} sorguya karşılık, tersinin geçerli olduğu {{num:cmp.test.minilm_vs_bm25c.mcnemar_c}} sorgu vardır.

<!-- [P2.11.2] -->
UniXcoder − MiniLM farkı ΔMRR@10 = {{num:cmp.test.unixcoder_vs_minilm.dmrr10}} (GA {{num:cmp.test.unixcoder_vs_minilm.ci}}, p = {{num:cmp.test.unixcoder_vs_minilm.p}}) olarak ölçülmüştür. Bu fark istatistiksel olarak anlamlı, ancak pratikte çok küçüktür; GA'nın alt sınırı sıfıra çok yakındır. Aynı iki model valid bölümünde berabere kalmıştır (Bölüm 2.6). Bu nedenle iki yoğun modelin sırası bölümden bölüme kararlı değildir ve modeller bu karşılaştırmada pratikte eşdeğer kabul edilmiştir. nDCG@10 değerleri aynı sıralamayı vermektedir (Tablo 7). Hazır gömmeler, ayarlanmış BM25'e karşı tutarlı bir üstünlük göstermiştir; ancak bu üstünlüğün bir bölümü yoğun modellerin CodeSearchNet'e maruz kalmış olmasından kaynaklanıyor olabilir (Bölüm 2.4).

| Yöntem | MRR@10 | Recall@1 | Recall@5 | Recall@10 | nDCG@10 |
|---|---|---|---|---|---|
| BM25 (a), k1 = {{num:param.bm25_a.k1}}, b = {{num:param.bm25_a.b}} | {{num:test.full.bm25_a.mrr10}} | {{num:test.full.bm25_a.r1}} | {{num:test.full.bm25_a.r5}} | {{num:test.full.bm25_a.r10}} | {{num:test.full.bm25_a.ndcg10}} |
| BM25 (c), k1 = {{num:param.bm25_c.k1}}, b = {{num:param.bm25_c.b}} | {{num:test.full.bm25_c.mrr10}} | {{num:test.full.bm25_c.r1}} | {{num:test.full.bm25_c.r5}} | {{num:test.full.bm25_c.r10}} | {{num:test.full.bm25_c.ndcg10}} |
| MiniLM ({{num:param.max_len}} token) | {{num:test.full.minilm.mrr10}} | {{num:test.full.minilm.r1}} | {{num:test.full.minilm.r5}} | {{num:test.full.minilm.r10}} | {{num:test.full.minilm.ndcg10}} |
| UniXcoder ({{num:param.max_len}} token) | {{num:test.full.unixcoder.mrr10}} | {{num:test.full.unixcoder.r1}} | {{num:test.full.unixcoder.r5}} | {{num:test.full.unixcoder.r10}} | {{num:test.full.unixcoder.ndcg10}} |
| Hibrit (RRF, c = {{num:param.rrf.c}}) | {{num:test.full.hybrid.mrr10}} | {{num:test.full.hybrid.r1}} | {{num:test.full.hybrid.r5}} | {{num:test.full.hybrid.r10}} | {{num:test.full.hybrid.ndcg10}} |

Tablo 7. Test bölümü, tam havuz ({{num:test.n_queries}} sorgu ve aday): dondurulmuş yapılandırmaların sonuçları. Doğru fonksiyon ilk {{num:param.top_k}} sonuçta değilse karşılıklı sıra sıfırdır; eşit skorlarda kötümser kural uygulanmıştır. nDCG@10 saklanan sorgu başına sıralardan türetilmiştir. Kaynak: {{num:file.final_table_csv}}, {{num:file.20261128_223226_hybrid_test_full_rrf_c-2_json}}.

![Şekil 1. Test bölümü, tam havuz: yöntemlere göre MRR@10, Recall@1, Recall@5 ve Recall@10 (Tablo 7'deki değerler).](docs/report_pack/figures/sekil_01_test_yontemler.png)

| Karşılaştırma (A − B) | ΔMRR@10 | {{num:stat.confidence}} GA | A isabet, B kaçırdı | A kaçırdı, B isabet | McNemar p |
|---|---|---|---|---|---|
| MiniLM − BM25 (c) | {{num:cmp.test.minilm_vs_bm25c.dmrr10}} | {{num:cmp.test.minilm_vs_bm25c.ci}} | {{num:cmp.test.minilm_vs_bm25c.mcnemar_b}} | {{num:cmp.test.minilm_vs_bm25c.mcnemar_c}} | {{num:cmp.test.minilm_vs_bm25c.p}} |
| UniXcoder − BM25 (c) | {{num:cmp.test.unixcoder_vs_bm25c.dmrr10}} | {{num:cmp.test.unixcoder_vs_bm25c.ci}} | {{num:cmp.test.unixcoder_vs_bm25c.mcnemar_b}} | {{num:cmp.test.unixcoder_vs_bm25c.mcnemar_c}} | {{num:cmp.test.unixcoder_vs_bm25c.p}} |
| UniXcoder − MiniLM | {{num:cmp.test.unixcoder_vs_minilm.dmrr10}} | {{num:cmp.test.unixcoder_vs_minilm.ci}} | {{num:cmp.test.unixcoder_vs_minilm.mcnemar_b}} | {{num:cmp.test.unixcoder_vs_minilm.mcnemar_c}} | {{num:cmp.test.unixcoder_vs_minilm.p}} |
| Hibrit − BM25 (c) | {{num:cmp.test.hybrid_vs_bm25c.dmrr10}} | {{num:cmp.test.hybrid_vs_bm25c.ci}} | {{num:cmp.test.hybrid_vs_bm25c.mcnemar_b}} | {{num:cmp.test.hybrid_vs_bm25c.mcnemar_c}} | {{num:cmp.test.hybrid_vs_bm25c.p}} |
| Hibrit − MiniLM | {{num:cmp.test.hybrid_vs_minilm.dmrr10}} | {{num:cmp.test.hybrid_vs_minilm.ci}} | {{num:cmp.test.hybrid_vs_minilm.mcnemar_b}} | {{num:cmp.test.hybrid_vs_minilm.mcnemar_c}} | {{num:cmp.test.hybrid_vs_minilm.p}} |

Tablo 8. Test bölümü, tam havuz: eşleştirilmiş karşılaştırmalar (A − B). GA: yüzdelik eşleştirilmiş bootstrap ({{num:stat.n_resamples}} yeniden örnekleme, tohum {{num:stat.seed}}); McNemar: Recall@10 isabetlerinin uyumsuz çiftleri üzerinde kesin test. Kaynak: {{num:file.20261117_160327_final_test_summary_json}}, {{num:file.20261128_223226_hybrid_test_summary_json}}.

<!-- [P2.11.d1] Faz 15: demo örneği (valid havuzu; değerlendirme sonucu değildir) -->
Şekil 2, yerel arama demosunun valid havuzunda "remove duplicates from a list" sorgusu için verdiği sonuçları göstermektedir. Üç yöntem de ilk sıraya `find_duplicates` fonksiyonunu koymuştur; bu fonksiyon yinelenen öğeleri bulmakta, ancak listeden çıkarmamaktadır, yani sorguya benzeyen ama başka bir iş yapan bir fonksiyondur. MiniLM'in ikinci sonucu olan `unique`, adı sorgudaki sözcüklerin hiçbirini içermediği hâlde istenen işi yapmaktadır; BM25 (c)'nin ikinci sonucu olan `fill_dups_arr` ise sorgunun istediği işle ilgisizdir. Örnek tek bir sorguya dayanır ve bir değerlendirme sonucu değildir.

![Şekil 2. Yerel arama demosu, İngilizce sorgu "remove duplicates from a list": BM25 (c), MiniLM ve hibrit için ilk sonuçlar. Demo valid havuzunda arama yapar; şekil açıklayıcı bir örnektir, değerlendirme sonucu değildir. Kod kişisel veri maskelemesinden geçirilmiş biçimde ve kaynak deposuyla birlikte gösterilmektedir.](report/figures/sekil_demo_1.png)


**AR2 — Koda duyarlı sözcükleme**

<!-- [P2.11.3] -->
Testte BM25'in MRR@10 değeri, temel yapılandırma olan BM25 (a) ile {{num:test.full.bm25_a.mrr10}} iken koda duyarlı sözcükleme ve ayarlanmış parametrelerle BM25 (c) ile {{num:test.full.bm25_c.mrr10}} olmuştur (Tablo 7). Bu iki yapılandırma testte eşleştirilmiş olarak karşılaştırılmamıştır; adımların katkısı valid ablasyonunda ölçülmüştür (Bölüm 2.6, Tablo 4). Kazancın en büyük bölümü tanımlayıcıların bölünmesinden ((b) − (a): ΔMRR@10 = {{num:cmp.valid.tok_b_vs_a.dmrr10}}), daha küçük bir bölümü anahtar ve durak sözcüklerin atılmasından ((c) − (b): {{num:cmp.valid.tok_c_vs_b.dmrr10}}) gelmiştir. Docstring'deki sözcükler genellikle ayrı İngilizce sözcüklerdir, kod ise aynı sözcükleri tanımlayıcılarda birleştirir. Bölme işlemi bu sözcükleri eşleşebilir kılmaktadır. En kısa kod diliminde BM25 (a) ile BM25 (c) arasındaki farkın en büyük olması ({{num:test.bucket.code_lines.0.bm25_a.mrr10}} ve {{num:test.bucket.code_lines.0.bm25_c.mrr10}}; Şekil 4) bu yorumla tutarlıdır. Bunun olası bir açıklaması, kısa fonksiyonların büyük ölçüde ad ve imzadan, yani tanımlayıcılardan oluşması ve bölmenin en çok bu durumda yararlı olmasıdır; bu bir yorumdur ve ayrıca test edilmemiştir.

**AR3 — Havuz büyüklüğü, uzunluk ve kesilme**

<!-- [P2.11.4] -->
Şekil 3'te görüldüğü gibi havuz büyüdükçe bütün yöntemlerin MRR@10 değeri düşmüştür. Havuz {{num:data.pool.1k}}, {{num:data.pool.5k}} ve {{num:test.n_queries}} fonksiyonken BM25 (c) için değerler {{num:test.1k.bm25_c.mrr10}}, {{num:test.5k.bm25_c.mrr10}} ve {{num:test.full.bm25_c.mrr10}}, MiniLM için {{num:test.1k.minilm.mrr10}}, {{num:test.5k.minilm.mrr10}} ve {{num:test.full.minilm.mrr10}}, UniXcoder için {{num:test.1k.unixcoder.mrr10}}, {{num:test.5k.unixcoder.mrr10}} ve {{num:test.full.unixcoder.mrr10}} olmuştur. Yöntemlerin sırası her havuzda aynıdır. Küçük havuzlar için eşleştirilmiş test yapılmamış, karşılaştırmalar yalnız tam havuzda test edilmiştir. Mutlak değerler havuz büyüklüğüne bağlı olduğundan farklı havuz büyüklüklerinde elde edilen sonuçlar birbirleriyle ya da başka çalışmalarla doğrudan karşılaştırılamaz.

![Şekil 3. Test bölümü: iç içe havuzlarda havuz büyüklüğüne göre MRR@10 (yatay eksen logaritmik).](docs/report_pack/figures/sekil_02_havuz_buyuklugu.png)

<!-- [P2.11.5] -->
Sorgu ve kod uzunluğuna göre dilimler Şekil 4'te verilmiştir; bu analiz betimseldir ve GA içermemektedir. Sorgu uzadıkça BM25 (c) ({{num:test.bucket.query_words.0.bm25_c.mrr10}} → {{num:test.bucket.query_words.3.bm25_c.mrr10}}) ve UniXcoder ({{num:test.bucket.query_words.0.unixcoder.mrr10}} → {{num:test.bucket.query_words.3.unixcoder.mrr10}}) belirgin biçimde iyileşmiş, MiniLM'deki değişim ({{num:test.bucket.query_words.0.minilm.mrr10}} → {{num:test.bucket.query_words.3.minilm.mrr10}}) daha küçük kalmıştır. Kod uzadıkça UniXcoder en kısa dilimden ({{num:test.bucket.code_lines.0.range}} satır, {{num:test.bucket.code_lines.0.unixcoder.mrr10}}) en uzun dilime ({{num:test.bucket.code_lines.3.range}} satır, {{num:test.bucket.code_lines.3.unixcoder.mrr10}}) belirgin biçimde gerilemiş, MiniLM'in değeri ({{num:test.bucket.code_lines.0.minilm.mrr10}} → {{num:test.bucket.code_lines.3.minilm.mrr10}}) daha az değişmiştir.

![Şekil 4. Test bölümü, tam havuz: sorgu uzunluğu (sözcük) ve kod uzunluğu (boş olmayan satır) çeyrek dilimlerine göre MRR@10. Betimsel analizdir; GA hesaplanmamıştır.](docs/report_pack/figures/sekil_03_uzunluk_dilimleri.png)

<!-- [P2.11.6] -->
Kesilmenin etkisi Tablo 9'da verilmiştir. {{num:param.max_len}} token sınırını aşan test belgelerinin payı MiniLM sözcükleyicisinde {{num:test.trunc.minilm.cut.share}}, UniXcoder sözcükleyicisinde {{num:test.trunc.unixcoder.cut.share}} olmuştur. UniXcoder'ın MRR@10 değeri kesilmeyen belgelerde {{num:test.trunc.unixcoder.kept.dense.mrr10}}, kesilen belgelerde {{num:test.trunc.unixcoder.cut.dense.mrr10}} olmuştur; MiniLM'de fark daha küçüktür ({{num:test.trunc.minilm.kept.dense.mrr10}} ve {{num:test.trunc.minilm.cut.dense.mrr10}}). Hiç kesilmeyen BM25 (c) aynı iki grupta hemen hemen aynı başarıyı göstermiştir ({{num:test.trunc.unixcoder.kept.bm25c.mrr10}} ve {{num:test.trunc.unixcoder.cut.bm25c.mrr10}}). Dolayısıyla kesilen grubun sorguları genel olarak daha zor görünmemektedir. Ancak kesilen belgeler aynı zamanda daha uzun fonksiyonlardır; uzunluk ile kesilmenin etkisi bu düzende ayrıştırılamaz ve bulgu nedensel bir sonuç olarak okunmamalıdır.

| Model (sözcükleyici) | Belge kesildi mi | Sorgu sayısı | Havuzdaki pay | Yoğun model MRR@10 | Yoğun model Recall@10 | BM25 (c) MRR@10 | BM25 (c) Recall@10 |
|---|---|---|---|---|---|---|---|
| MiniLM | hayır | {{num:test.trunc.minilm.kept.n}} | {{num:test.trunc.minilm.kept.share}} | {{num:test.trunc.minilm.kept.dense.mrr10}} | {{num:test.trunc.minilm.kept.dense.r10}} | {{num:test.trunc.minilm.kept.bm25c.mrr10}} | {{num:test.trunc.minilm.kept.bm25c.r10}} |
| MiniLM | evet | {{num:test.trunc.minilm.cut.n}} | {{num:test.trunc.minilm.cut.share}} | {{num:test.trunc.minilm.cut.dense.mrr10}} | {{num:test.trunc.minilm.cut.dense.r10}} | {{num:test.trunc.minilm.cut.bm25c.mrr10}} | {{num:test.trunc.minilm.cut.bm25c.r10}} |
| UniXcoder | hayır | {{num:test.trunc.unixcoder.kept.n}} | {{num:test.trunc.unixcoder.kept.share}} | {{num:test.trunc.unixcoder.kept.dense.mrr10}} | {{num:test.trunc.unixcoder.kept.dense.r10}} | {{num:test.trunc.unixcoder.kept.bm25c.mrr10}} | {{num:test.trunc.unixcoder.kept.bm25c.r10}} |
| UniXcoder | evet | {{num:test.trunc.unixcoder.cut.n}} | {{num:test.trunc.unixcoder.cut.share}} | {{num:test.trunc.unixcoder.cut.dense.mrr10}} | {{num:test.trunc.unixcoder.cut.dense.r10}} | {{num:test.trunc.unixcoder.cut.bm25c.mrr10}} | {{num:test.trunc.unixcoder.cut.bm25c.r10}} |

Tablo 9. Test bölümü, tam havuz: {{num:param.max_len}} token sınırında kesilen ve kesilmeyen belgelerde başarı (kesilme: özel token'lar dahil belge uzunluğu sınırı aşıyor). BM25 (c) hiç kesilmez ve aynı gruplarda karşılaştırma için verilmiştir. Betimsel analizdir. Kaynak: {{num:file.20261117_160327_final_test_summary_json}} (kesilme tablosu).

**AR4 — Hibrit erişim**

<!-- [P2.11.7] -->
Hibrit, test bölümünde en yüksek MRR@10 değerine ulaşmıştır ({{num:test.full.hybrid.mrr10}}; Tablo 7). Hibrit − BM25 (c) farkı ΔMRR@10 = {{num:cmp.test.hybrid_vs_bm25c.dmrr10}} (GA {{num:cmp.test.hybrid_vs_bm25c.ci}}, p {{num:cmp.test.hybrid_vs_bm25c.p}}), hibrit − MiniLM farkı ΔMRR@10 = {{num:cmp.test.hybrid_vs_minilm.dmrr10}} (GA {{num:cmp.test.hybrid_vs_minilm.ci}}, p = {{num:cmp.test.hybrid_vs_minilm.p}}) olmuştur (Tablo 8). Kazanç Recall@5 ({{num:test.full.hybrid.r5}} ve MiniLM'de {{num:test.full.minilm.r5}}) ile Recall@10 ({{num:test.full.hybrid.r10}} ve {{num:test.full.minilm.r10}}) değerlerinde görülmekte, Recall@1 değerinde görülmemektedir ({{num:test.full.hybrid.r1}} ve {{num:test.full.minilm.r1}}; bu fark test edilmemiştir). Hibrit ile UniXcoder karşılaştırması önceden tanımlanmadığı için yapılmamıştır. BM25 (c) ve MiniLM'in kısmen farklı sorgularda başarısız olması (Tablo 8'deki uyumsuz çiftler) füzyonun kazanç sağlayabildiğine işaret etmektedir.

<!-- [P2.11.d2] Faz 15: demo örneği -->
Şekil 5'teki "read a json file into a dict" sorgusunda MiniLM'in ilk sonucu olan `to_json`, JSON okumak yerine JSON yazmaktadır. BM25 (c)'nin ilk sonucu olan `_JSONConfigParser.read` JSON biçimindeki ayar dosyalarını okumaktadır. Hibritin ilk sonucu olan `Firebase_sync.__read` ise bir JSON dosyasını okuyup içeriğini döndürmektedir; bu fonksiyon BM25 (c) listesinde ikinci, MiniLM listesinde beşinci sıradadır. Bu örnekte füzyon, iki listede de üst sıralarda yer alan bir sonucu öne çıkarmıştır; örnek bir değerlendirme sonucu değildir.

![Şekil 5. Yerel arama demosu, İngilizce sorgu "read a json file into a dict": hibritin ilk sonucu, girdi listelerindeki sıralarıyla (BM25 ve MiniLM) birlikte gösterilmektedir. Demo valid havuzunda arama yapar; şekil açıklayıcı bir örnektir, değerlendirme sonucu değildir.](report/figures/sekil_demo_2.png)


**AR5 — Gerçek kullanıcı sorguları**

<!-- [P2.11.8] -->
Gerçek sorgulardaki sonuçlar Tablo 10'da verilmiştir. nDCG@10 değeri BM25 (c) için {{num:real.bm25_c.ndcg10}}, MiniLM için {{num:real.minilm.ndcg10}}, UniXcoder için {{num:real.unixcoder.ndcg10}}, hibrit için {{num:real.hybrid.ndcg10}} olmuştur. MiniLM (ΔnDCG@10 = {{num:cmp.real.minilm_vs_bm25c.ndcg10}}, GA {{num:cmp.real.minilm_vs_bm25c.ndcg10_ci}}) ve hibrit ({{num:cmp.real.hybrid_vs_bm25c.ndcg10}}, GA {{num:cmp.real.hybrid_vs_bm25c.ndcg10_ci}}) BM25 (c)'nin üzerindedir. UniXcoder ile BM25 (c) arasında fark saptanmamıştır ({{num:cmp.real.unixcoder_vs_bm25c.ndcg10}}, GA {{num:cmp.real.unixcoder_vs_bm25c.ndcg10_ci}}). UniXcoder, docstring sorgularının aksine MiniLM'in açıkça gerisinde kalmıştır ({{num:cmp.real.unixcoder_vs_minilm.ndcg10}}, GA {{num:cmp.real.unixcoder_vs_minilm.ndcg10_ci}}). Hibrit − MiniLM farkı nDCG@10'da anlamlı değildir ({{num:cmp.real.hybrid_vs_minilm.ndcg10}}, GA {{num:cmp.real.hybrid_vs_minilm.ndcg10_ci}}); Recall@10'da GA sıfırı yalnız sınırda dışarıda bırakmaktadır ({{num:cmp.real.hybrid_vs_minilm.r10}}, GA {{num:cmp.real.hybrid_vs_minilm.r10_ci}}), dolayısıyla bu fark zayıf bir bulgu olarak kabul edilmiştir.

<!-- [P2.11.9] -->
Yalnız etiketli sonuçlarla hesaplanan nDCG@10 aynı yöntem sırasını vermektedir. Ancak ilk {{num:param.top_k}} sonuçtaki ortalama etiketli sonuç sayısı yöntemden yönteme değişmektedir (UniXcoder {{num:real.unixcoder.judged_in_top10}}, hibrit {{num:real.hybrid.judged_in_top10}}); bu nedenle etiketlenmemiş sonuçların ilgisiz sayılması yöntemleri eşit etkilememektedir. Gerçek sorgular docstring sorgularından kısadır (ortanca {{num:real.qlen_median}} ve {{num:real.docstring_qlen_median}} sözcük). UniXcoder'ın gerilemesi için iki açıklama olasıdır: MiniLM'in kısa soru ve arama çiftleriyle ince ayar görmüş olması ve UniXcoder'ın test bölümünde uzun sorgulardan daha çok yararlanmış olması (Şekil 4). Bu açıklamalar test edilmemiştir. Sonuçlar {{num:real.n_evaluated}} sorguya dayandığından eğilim olarak okunmalıdır. İlgili fonksiyonlardan {{num:real.relevant_train}}/{{num:real.relevant_total}} tanesi train bölümündendir; bu nedenle sızıntı bu deneyde de dışlanamaz (Bölüm 3.1).

| Yöntem | nDCG@10 | Recall@10 | nDCG@10 (yalnız etiketli) | İlk {{num:param.top_k}} sonuçta etiketli sonuç (ort.) |
|---|---|---|---|---|
| BM25 (c) | {{num:real.bm25_c.ndcg10}} | {{num:real.bm25_c.r10}} | {{num:real.bm25_c.ndcg10_judged}} | {{num:real.bm25_c.judged_in_top10}} |
| MiniLM | {{num:real.minilm.ndcg10}} | {{num:real.minilm.r10}} | {{num:real.minilm.ndcg10_judged}} | {{num:real.minilm.judged_in_top10}} |
| UniXcoder | {{num:real.unixcoder.ndcg10}} | {{num:real.unixcoder.r10}} | {{num:real.unixcoder.ndcg10_judged}} | {{num:real.unixcoder.judged_in_top10}} |
| Hibrit (RRF) | {{num:real.hybrid.ndcg10}} | {{num:real.hybrid.r10}} | {{num:real.hybrid.ndcg10_judged}} | {{num:real.hybrid.judged_in_top10}} |

Tablo 10. CodeSearchNet gerçek sorguları: {{num:real.n_evaluated}} sorgu (Recall@10 için {{num:real.n_recall}}), havuz {{num:real.pool}} fonksiyon. nDCG@10'da etiketlenmemiş fonksiyonlar ilgisiz sayılmıştır; Recall@10'da ilgili = ortalama not en az {{num:real.recall_min_grade}}. Kaynak: {{num:file.20261128_223614_real_queries_test_json}}.

**AR6 — Türkçe sorgular ve çeviri-sonra-arama**

<!-- [P2.11.10] -->
{{num:tr.n_queries}} sorguluk örneklemdeki sonuçlar Tablo 11'de, karşılaştırmalar Tablo 12'de verilmiştir. Sorgular Türkçe yazıldığında bütün yöntemlerin başarısı düşmüştür. TR − EN ΔMRR@10 değeri BM25 (c) için {{num:cmp.tr.bm25c.tr_vs_en.mrr10}} (GA {{num:cmp.tr.bm25c.tr_vs_en.mrr10_ci}}), MiniLM için {{num:cmp.tr.minilm.tr_vs_en.mrr10}} (GA {{num:cmp.tr.minilm.tr_vs_en.mrr10_ci}}), UniXcoder için {{num:cmp.tr.unixcoder.tr_vs_en.mrr10}} (GA {{num:cmp.tr.unixcoder.tr_vs_en.mrr10_ci}}), çok dilli MiniLM için {{num:cmp.tr.multilingual.tr_vs_en.mrr10}} (GA {{num:cmp.tr.multilingual.tr_vs_en.mrr10_ci}}) olmuştur. Çok dilli model en küçük düşüşü göstermiştir, ancak İngilizce sorgularda bile yalnız {{num:tr.multilingual_minilm.en.mrr10}} değerine ulaşmıştır. Türkçe sorgulardaki değeri, İngilizce MiniLM'in değerinin belirgin biçimde altındadır ({{num:cmp.tr.multilingual_tr_vs_minilm_en.mrr10}}, GA {{num:cmp.tr.multilingual_tr_vs_minilm_en.mrr10_ci}}). BM25 (c)'nin Türkçe sorgulardaki başarısı büyük ölçüde kod karışık sorgularda korunan İngilizce terimlere dayanmaktadır: Türkçe sorguyla doğru fonksiyonun ilk {{num:param.top_k}} sonuca girdiği sorgulardan {{num:tr.bm25.tr_hits10_shared}}/{{num:tr.bm25.tr_hits10}} tanesinde Türkçe sorgu, İngilizce sorguyla en az bir terim paylaşmaktadır. {{num:tr.bm25.zero_term_queries}} Türkçe sorguda ise sözlükte hiçbir terim bulunmamaktadır.

<!-- [P2.11.11] -->
Çeviri-sonra-arama bütün yöntemlerde Türkçe aramaya göre anlamlı kazanç sağlamıştır (p değerleri Recall@10 isabetleri üzerindeki McNemar testine aittir). TR→EN − TR ΔMRR@10 değeri BM25 (c) için {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.bm25c.tr2en_vs_tr.p}}), MiniLM için {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.minilm.tr2en_vs_tr.p}}), UniXcoder için {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.unixcoder.tr2en_vs_tr.p}}), hibrit için {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10}} (GA {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10_ci}}, p = {{num:cmp.tts.hybrid.tr2en_vs_tr.p}}) olmuştur. En iyi TR→EN yöntemi olan MiniLM, Türkçe sorgularda çok dilli modelin üzerindedir ({{num:cmp.tts.best_tr2en_vs_multilingual_tr.mrr10}}, GA {{num:cmp.tts.best_tr2en_vs_multilingual_tr.mrr10_ci}}, p = {{num:cmp.tts.best_tr2en_vs_multilingual_tr.p}}). MRR@10'da açığın kapanan oranı BM25 (c) için {{num:tts.gap_closed.bm25_c.mrr10}}, MiniLM için {{num:tts.gap_closed.minilm.mrr10}}, UniXcoder için {{num:tts.gap_closed.unixcoder.mrr10}}, hibrit için {{num:tts.gap_closed.hybrid.mrr10}} olmuştur.

<!-- [P2.11.12] -->
Çeviri İngilizce düzeye ulaşmamıştır. Dört yöntemin hepsinde TR→EN − EN ΔMRR@10 değerinin GA'sı sıfırın altındadır (Tablo 12). Recall@10'da ise durum yönteme göre değişmektedir: BM25 (c) ({{num:cmp.tts.bm25c.tr2en_vs_en.r10}}, GA {{num:cmp.tts.bm25c.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.bm25c.tr2en_vs_en.p}}) ve UniXcoder ({{num:cmp.tts.unixcoder.tr2en_vs_en.r10}}, GA {{num:cmp.tts.unixcoder.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.unixcoder.tr2en_vs_en.p}}) için açık anlamlıdır. MiniLM ({{num:cmp.tts.minilm.tr2en_vs_en.r10}}, GA {{num:cmp.tts.minilm.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.minilm.tr2en_vs_en.p}}) ve hibrit ({{num:cmp.tts.hybrid.tr2en_vs_en.r10}}, GA {{num:cmp.tts.hybrid.tr2en_vs_en.r10_ci}}, p = {{num:cmp.tts.hybrid.tr2en_vs_en.p}}) için ise GA'nın üst sınırı sıfıra dayanmakta ve McNemar testi anlamlı çıkmamaktadır. Bu iki yöntemde İngilizceye göre geride kalma yalnız MRR@10 için gösterilebilmiştir. TR→EN değerleri iyimser bir üst sınırdır: Türkçe sorgular İngilizce docstring'lerden çevrilerek üretildiği için geri çeviri (round-trip) özgün ifadeye yakın düşmektedir. İngilizce sorguyla ortalama Jaccard benzerliği çevirilerde {{num:tts.jaccard.tr2en.mean}}, Türkçe sorgularda {{num:tts.jaccard.tr.mean}} olmuş; {{num:tts.jaccard.tr2en.n_equal_1}} çeviri İngilizce sözcük kümesini birebir yeniden üretmiştir. Gerçek Türkçe kullanıcı sorgularında kazancın daha düşük olması beklenir. Öte yandan {{num:tts.terms.queries_lost_or_altered}} sorguda korunan İngilizce terimlerden en az biri çeviride kaybolmuş ya da bozulmuştur (ör. "authorization" → "autolysis"). Bu örneklemde hibrit MiniLM'in gerisindedir (EN: {{num:tts.hybrid.en.mrr10}} ve {{num:tts.minilm.en.mrr10}}; test edilmemiştir); BM25'in güçlü olduğu kod biçimli sorguların örneklemden dışlanmış olması olası bir nedendir. n = {{num:tr.n_queries}} olduğundan bütün bu bulgular eğilim olarak okunmalıdır.

| Yöntem | EN MRR@10 | TR MRR@10 | TR→EN MRR@10 | EN Recall@10 | TR Recall@10 | TR→EN Recall@10 |
|---|---|---|---|---|---|---|
| BM25 (c) | {{num:tts.bm25_c.en.mrr10}} | {{num:tts.bm25_c.tr.mrr10}} | {{num:tts.bm25_c.tr2en.mrr10}} | {{num:tts.bm25_c.en.r10}} | {{num:tts.bm25_c.tr.r10}} | {{num:tts.bm25_c.tr2en.r10}} |
| MiniLM | {{num:tts.minilm.en.mrr10}} | {{num:tts.minilm.tr.mrr10}} | {{num:tts.minilm.tr2en.mrr10}} | {{num:tts.minilm.en.r10}} | {{num:tts.minilm.tr.r10}} | {{num:tts.minilm.tr2en.r10}} |
| UniXcoder | {{num:tts.unixcoder.en.mrr10}} | {{num:tts.unixcoder.tr.mrr10}} | {{num:tts.unixcoder.tr2en.mrr10}} | {{num:tts.unixcoder.en.r10}} | {{num:tts.unixcoder.tr.r10}} | {{num:tts.unixcoder.tr2en.r10}} |
| Hibrit (RRF) | {{num:tts.hybrid.en.mrr10}} | {{num:tts.hybrid.tr.mrr10}} | {{num:tts.hybrid.tr2en.mrr10}} | {{num:tts.hybrid.en.r10}} | {{num:tts.hybrid.tr.r10}} | {{num:tts.hybrid.tr2en.r10}} |
| Çok dilli MiniLM | {{num:tr.multilingual_minilm.en.mrr10}} | {{num:tts.multilingual_minilm.tr.mrr10}} | – | {{num:tr.multilingual_minilm.en.r10}} | {{num:tts.multilingual_minilm.tr.r10}} | – |

Tablo 11. Türkçe sorgu örneklemi ({{num:tr.n_queries}} test sorgusu, tam test havuzu): özgün İngilizce (EN), kod karışık Türkçe (TR; yapay zekâ taslağı, insan son düzeltmesi) ve yerel makine çevirisiyle İngilizceye çevrilmiş Türkçe (TR→EN). TR→EN değerleri iyimser bir üst sınırdır (geri çeviri). Çok dilli MiniLM'in EN değerleri Faz 8'den alınmıştır. Kaynak: {{num:file.20261213_130130_translate_then_search_summary_json}}, {{num:file.20261209_214521_turkish_test_summary_json}}.

| Yöntem | TR − EN ΔMRR@10 [GA] | TR→EN − TR ΔMRR@10 [GA] (McNemar p) | TR→EN − EN ΔMRR@10 [GA] | TR→EN − EN ΔRecall@10 [GA] (McNemar p) | Kapanan açık (MRR@10) |
|---|---|---|---|---|---|
| BM25 (c) | {{num:cmp.tr.bm25c.tr_vs_en.mrr10}} {{num:cmp.tr.bm25c.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10}} {{num:cmp.tts.bm25c.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.bm25c.tr2en_vs_tr.p}}) | {{num:cmp.tts.bm25c.tr2en_vs_en.mrr10}} {{num:cmp.tts.bm25c.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.bm25c.tr2en_vs_en.r10}} {{num:cmp.tts.bm25c.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.bm25c.tr2en_vs_en.p}}) | {{num:tts.gap_closed.bm25_c.mrr10}} |
| MiniLM | {{num:cmp.tr.minilm.tr_vs_en.mrr10}} {{num:cmp.tr.minilm.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10}} {{num:cmp.tts.minilm.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.minilm.tr2en_vs_tr.p}}) | {{num:cmp.tts.minilm.tr2en_vs_en.mrr10}} {{num:cmp.tts.minilm.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.minilm.tr2en_vs_en.r10}} {{num:cmp.tts.minilm.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.minilm.tr2en_vs_en.p}}) | {{num:tts.gap_closed.minilm.mrr10}} |
| UniXcoder | {{num:cmp.tr.unixcoder.tr_vs_en.mrr10}} {{num:cmp.tr.unixcoder.tr_vs_en.mrr10_ci}} | {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10}} {{num:cmp.tts.unixcoder.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.unixcoder.tr2en_vs_tr.p}}) | {{num:cmp.tts.unixcoder.tr2en_vs_en.mrr10}} {{num:cmp.tts.unixcoder.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.unixcoder.tr2en_vs_en.r10}} {{num:cmp.tts.unixcoder.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.unixcoder.tr2en_vs_en.p}}) | {{num:tts.gap_closed.unixcoder.mrr10}} |
| Hibrit (RRF) | – | {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10}} {{num:cmp.tts.hybrid.tr2en_vs_tr.mrr10_ci}} ({{num:cmp.tts.hybrid.tr2en_vs_tr.p}}) | {{num:cmp.tts.hybrid.tr2en_vs_en.mrr10}} {{num:cmp.tts.hybrid.tr2en_vs_en.mrr10_ci}} | {{num:cmp.tts.hybrid.tr2en_vs_en.r10}} {{num:cmp.tts.hybrid.tr2en_vs_en.r10_ci}} ({{num:cmp.tts.hybrid.tr2en_vs_en.p}}) | {{num:tts.gap_closed.hybrid.mrr10}} |

Tablo 12. Türkçe sorgu örneklemi ({{num:tr.n_queries}} sorgu): eşleştirilmiş farklar ({{num:stat.confidence}} bootstrap GA; McNemar testi Recall@10 isabetleri üzerinde ve yalnız Faz 12 karşılaştırmalarında). Hibritin TR değeri Faz 12'de hesaplanmıştır; TR − EN karşılaştırması önceden tanımlanmadığı için yapılmamıştır. Kapanan açık = (TR→EN − TR)/(EN − TR). Kaynak: {{num:file.20261209_214521_turkish_test_summary_json}}, {{num:file.20261213_130130_translate_then_search_summary_json}}.

<!-- [P2.11.d3] Faz 15: demo örnekleri (Türkçe sorgu, yerel çeviri) -->
Demoda Türkçe sorgular Faz 12'deki yerel çeviri modeliyle İngilizceye çevrilip aranmakta ve aranan çeviri ekranda gösterilmektedir (Bölüm 4). "URL'den dosya indir ve diske kaydet" sorgusu "Download file from URL and save to disk" olarak çevrilmiş ve üç yöntem de ilk sıraya bir dosya indirme fonksiyonu koymuştur (Şekil 6). "authorization yanıtını akıllıca işle" sorgusunda ise kod terimi "authorization" çeviride bozulmuş ("Do wisely with the answer to autolysis") ve sonuçlar sorguyla ilgisiz kalmıştır (Şekil 7). Bu ikinci örnek, yukarıda test sorgularında ölçülen terim kaybının demoda da görülebildiğini göstermektedir. Her iki örnek de açıklayıcıdır ve değerlendirme sonucu değildir.

![Şekil 6. Yerel arama demosu, Türkçe sorgu "URL'den dosya indir ve diske kaydet" (aranan çeviri: "Download file from URL and save to disk"): üç yöntem de ilk sıraya bir dosya indirme fonksiyonu koymuştur. Demo valid havuzunda arama yapar; şekil açıklayıcı bir örnektir, değerlendirme sonucu değildir.](report/figures/sekil_demo_3.png)

![Şekil 7. Yerel arama demosu, hata örneği: Türkçe sorgu "authorization yanıtını akıllıca işle" "Do wisely with the answer to autolysis" olarak çevrilmiş, kod terimi bozulmuş ve sonuçlar ilgisiz kalmıştır. Demo valid havuzunda arama yapar; şekil açıklayıcı bir örnektir, değerlendirme sonucu değildir.](report/figures/sekil_demo_4.png)


**AR7 — Hata analizi**

<!-- [P2.11.13] -->
{{num:ea.subset_n}} başarısızlık örneğinin son kategorileri Tablo 13'te verilmiştir. BM25 (c)'nin başarısız, MiniLM'in başarılı olduğu grupta sözcük uyuşmazlığı baskındır ({{num:ea.dist.bm25_fail_minilm_ok.2}}/{{num:ea.subset_per_group}} örnek). MiniLM'in başarısız, BM25 (c)'nin başarılı olduğu grupta örnekler daha dağınıktır: belirsiz ya da kısa sorgu {{num:ea.dist.minilm_fail_bm25_ok.1}}, yanıltıcı fonksiyon adı {{num:ea.dist.minilm_fail_bm25_ok.6}}, diğer {{num:ea.dist.minilm_fail_bm25_ok.7}}, eşdeğer fonksiyon {{num:ea.dist.minilm_fail_bm25_ok.3}}, kesilen uzun fonksiyon {{num:ea.dist.minilm_fail_bm25_ok.5}} örnektir. İki yöntemin de başarısız olduğu grupta en sık kategori eşdeğer fonksiyonun döndürülmesidir ({{num:ea.dist.both_fail.3}}). Bu grubu belirsiz ya da kısa sorgu ({{num:ea.dist.both_fail.1}}) ve sözcük uyuşmazlığı ({{num:ea.dist.both_fail.2}}) izlemektedir. Üç grupta toplam {{num:ea.dist.all.3}}/{{num:ea.subset_n}} örnekte başarısız sayılan yöntem doğru fonksiyonla aynı işi yapan başka bir fonksiyonu daha üst sıraya koymuştur; bunlar tek doğru cevap varsayımından doğan değerlendirme hatalarıdır. Grup büyüklükleri testte farklı olduğundan "Tümü" sütunu bütün başarısızlıklar için bir oran tahmini değildir.

<!-- [P2.11.14] -->
"Prepare Safe creation" sorgusu (gnosis/gnosis-py) belirsiz ya da kısa sorgu olarak etiketlenmiştir: sorgu üç sözcükten oluşmakta ve "Safe" bir ürün adıdır; MiniLM'in ilk sonucu başka bir depodan, adında "safe" geçen bir fonksiyondur. "Turn a command-line argument into a list." sorgusunda (tnkteja/myhelp) MiniLM'in ilk sonucu aynı depodan, adı sorgudaki "command-line" ile eşleşen bir fonksiyondur; doğru fonksiyonun adı ise sorgu sözcüklerinin hiçbirini içermemektedir (yanıltıcı fonksiyon adı). "Collect data relevant for rendering ACMG classification form." sorgusunda (Clinical-Genomics/scout) iki yöntem de aynı depodan aynı fonksiyonu ilk sıraya koymuş ve örnek eşdeğer fonksiyon olarak etiketlenmiştir. Sorgular kişisel veri maskelemesinden geçirilmiş, kod gösterilmemiştir.

<!-- [P2.11.15] -->
Claude'un ön etiketi ile son etiketin aynı olduğu örnek sayısı {{num:ea.agree.count}}/{{num:ea.agree.n}} ({{num:ea.agree.rate}}) olmuştur. Bu sayı doğrulayıcılara göre {{num:ea.agree.yagmur.count}}/{{num:ea.agree.yagmur.n}} ve {{num:ea.agree.toprak.count}}/{{num:ea.agree.toprak.n}}, gruplara göre {{num:ea.agree.bm25_fail_minilm_ok.count}}/{{num:ea.agree.bm25_fail_minilm_ok.n}}, {{num:ea.agree.minilm_fail_bm25_ok.count}}/{{num:ea.agree.minilm_fail_bm25_ok.n}} ve {{num:ea.agree.both_fail.count}}/{{num:ea.agree.both_fail.n}} olarak gerçekleşmiştir. Cohen kappa katsayısı κ = {{num:ea.kappa}} olarak hesaplanmıştır. Bu değer bağımsız iki etiketçi arasındaki uyum değildir; doğrulayıcılar ön etiketi önceden gördüğü için çapalama yanlılığıyla şişmiş bir üst sınır olarak okunmalıdır. Örneklem grup başına {{num:ea.subset_per_group}} örnek olduğundan dağılım bir eğilimi göstermektedir. Uyum en düşük iki yöntemin de başarısız olduğu grupta kalmıştır ({{num:ea.agree.both_fail.count}}/{{num:ea.agree.both_fail.n}}); değiştirilen {{num:ea.changed}} etiketin {{num:ea.changed.both_fail}} tanesi bu gruptadır. Bu nedenle bu gruptaki dağılım ({{num:ea.dist.both_fail.3}}/{{num:ea.dist.both_fail.1}}/{{num:ea.dist.both_fail.2}}; eşdeğer fonksiyon, belirsiz ya da kısa sorgu, sözcük uyuşmazlığı) en az kesin olanıdır ve bir ya da iki örneğin yeniden etiketlenmesiyle değişebilir.

| Kategori | BM25 başarısız, MiniLM başarılı | MiniLM başarısız, BM25 başarılı | İkisi de başarısız | Tümü |
|---|---|---|---|---|
| Belirsiz ya da kısa sorgu | {{num:ea.dist.bm25_fail_minilm_ok.1}} ({{num:ea.dist.bm25_fail_minilm_ok.1.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.1}} ({{num:ea.dist.minilm_fail_bm25_ok.1.share}}) | {{num:ea.dist.both_fail.1}} ({{num:ea.dist.both_fail.1.share}}) | {{num:ea.dist.all.1}} ({{num:ea.dist.all.1.share}}) |
| Sözcük uyuşmazlığı | {{num:ea.dist.bm25_fail_minilm_ok.2}} ({{num:ea.dist.bm25_fail_minilm_ok.2.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.2}} ({{num:ea.dist.minilm_fail_bm25_ok.2.share}}) | {{num:ea.dist.both_fail.2}} ({{num:ea.dist.both_fail.2.share}}) | {{num:ea.dist.all.2}} ({{num:ea.dist.all.2.share}}) |
| Eşdeğer fonksiyon döndürüldü | {{num:ea.dist.bm25_fail_minilm_ok.3}} ({{num:ea.dist.bm25_fail_minilm_ok.3.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.3}} ({{num:ea.dist.minilm_fail_bm25_ok.3.share}}) | {{num:ea.dist.both_fail.3}} ({{num:ea.dist.both_fail.3.share}}) | {{num:ea.dist.all.3}} ({{num:ea.dist.all.3.share}}) |
| Docstring kodu tarif etmiyor | {{num:ea.dist.bm25_fail_minilm_ok.4}} ({{num:ea.dist.bm25_fail_minilm_ok.4.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.4}} ({{num:ea.dist.minilm_fail_bm25_ok.4.share}}) | {{num:ea.dist.both_fail.4}} ({{num:ea.dist.both_fail.4.share}}) | {{num:ea.dist.all.4}} ({{num:ea.dist.all.4.share}}) |
| Kesilen uzun fonksiyon | {{num:ea.dist.bm25_fail_minilm_ok.5}} ({{num:ea.dist.bm25_fail_minilm_ok.5.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.5}} ({{num:ea.dist.minilm_fail_bm25_ok.5.share}}) | {{num:ea.dist.both_fail.5}} ({{num:ea.dist.both_fail.5.share}}) | {{num:ea.dist.all.5}} ({{num:ea.dist.all.5.share}}) |
| Yanıltıcı fonksiyon adı | {{num:ea.dist.bm25_fail_minilm_ok.6}} ({{num:ea.dist.bm25_fail_minilm_ok.6.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.6}} ({{num:ea.dist.minilm_fail_bm25_ok.6.share}}) | {{num:ea.dist.both_fail.6}} ({{num:ea.dist.both_fail.6.share}}) | {{num:ea.dist.all.6}} ({{num:ea.dist.all.6.share}}) |
| Diğer | {{num:ea.dist.bm25_fail_minilm_ok.7}} ({{num:ea.dist.bm25_fail_minilm_ok.7.share}}) | {{num:ea.dist.minilm_fail_bm25_ok.7}} ({{num:ea.dist.minilm_fail_bm25_ok.7.share}}) | {{num:ea.dist.both_fail.7}} ({{num:ea.dist.both_fail.7.share}}) | {{num:ea.dist.all.7}} ({{num:ea.dist.all.7.share}}) |

Tablo 13. Hata analizi: {{num:ea.subset_n}} başarısızlık örneğinin (grup başına {{num:ea.subset_per_group}}) son kategori dağılımı; etiketler yapay zekâ ön etiketli, insan doğrulamalıdır. Başarısızlık: doğru fonksiyon ilk {{num:param.top_k}} sonuçta değil. "Tümü" sütunu üç grubu eşit ağırlıklandırır ve bütün başarısızlıklar için oran tahmini değildir. Kaynak: {{num:file.20261210_141203_error_analysis_distribution_csv}}, {{num:file.error_labels_final_csv}}.

# 3. SONUÇ

## 3.1 Tartışma ve Sınırlılıklar


<!-- [P3.1.1] -->
**Bulguların birlikte değerlendirilmesi.** Docstring sorgularında, eğitim yapılmadan kullanılan hazır gömmeler ayarlanmış BM25'in anlamlı biçimde üzerinde kalmış (AR1), BM25'teki iyileşmenin büyük bölümü tanımlayıcıların bölünmesinden gelmiştir (AR2). İki yöntem ailesi kısmen farklı sorgularda başarısız olmuş ve füzyon hem docstring hem gerçek sorgularda en yüksek değerleri vermiştir (AR4, AR5); ancak gerçek sorgularda hibrit − MiniLM nDCG@10 farkı anlamlı değildir ({{num:cmp.real.hybrid_vs_minilm.ndcg10}}, GA {{num:cmp.real.hybrid_vs_minilm.ndcg10_ci}}). Genel amaçlı ve koda özel yoğun model docstring sorgularında pratikte eşdeğer kalmış, gerçek sorgularda ayrışmıştır (AR1, AR5). Türkçe sorgulardaki belirgin düşüşün önemli bir bölümü yerel makine çevirisiyle geri kazanılmış, ancak bu kazanç iyimser bir üst sınır olarak kalmıştır (AR6).

<!-- [P3.1.2] -->
**Sızıntı.** MiniLM'in ince ayar verisi ve UniXcoder'ın ön eğitim verisi CodeSearchNet içermektedir (MiniLM için model kartı; UniXcoder için {{cite:guo2022}}, Ek B); hangi bölümlerin kullanıldığı belirtilmemiştir. BM25 ise yalnız değerlendirilen havuzdan istatistik çıkarır ve böyle bir maruziyet taşımaz. Bu nedenle BM25 değerleri sızıntıdan etkilenmez; yoğun modellerin ölçülen üstünlüğü ise bu ölçüt düzeninde geçerli olmakla birlikte şişmiş olabilir ve büyüklüğü yalnız bu düzen için yorumlanabilir. Buna karşılık yoğun modellerin daha önce görülmemiş kodda aynı düzeyde çalışacağı ya da MiniLM ile UniXcoder arasındaki farkların koda özel eğitimden kaynaklandığı sonucuna varılamaz. Gerçek sorgu deneyinde ilgili fonksiyonlardan {{num:real.relevant_train}}/{{num:real.relevant_total}} tanesinin train bölümünden gelmesi, sızıntının orada da dışlanamayacağını göstermektedir. Temiz bir sınama, eğitim verisinde CodeSearchNet bulunmadığı belgelenmiş bir model gerektirir.

<!-- [P3.1.3] -->
**Docstring ve gerçek sorgu.** Docstring sorguları gerçek sorgulardan uzundur (ortanca {{num:real.docstring_qlen_median}} ve {{num:real.qlen_median}} sözcük) ve çoğu zaman kodun tanımlayıcılarını tekrar eder. İki yoğun modelin sırasının gerçek sorgularda değişmesi, yöntemlerin yalnız docstring sorgularına göre sıralanmaması gerektiğine işaret etmektedir. Gerçek sorgu deneyinin de sınırları vardır. Etiketlerin eşleşme oranı {{num:real.match_rate}} ile sınırlı kalmıştır. Etiketlenmemiş sonuçlar ilgisiz sayıldığından değerler bir tür alt sınırdır ve bu varsayım yöntemleri eşit etkilememektedir. Birden fazla kez etiketlenen çiftlerde etiketçilerin notları {{num:real.judg.pairs_disagree}}/{{num:real.judg.pairs_multi}} çiftte farklıdır.

<!-- [P3.1.4] -->
**Tek doğru cevap varsayımı.** Hata analizindeki {{num:ea.dist.all.3}}/{{num:ea.subset_n}} örnekte başarısızlık, doğru fonksiyonla aynı işi yapan başka bir fonksiyonun daha üstte sıralanmasından kaynaklanmıştır. Birebir aynı kodlar filtrelenmiş olsa da neredeyse aynı fonksiyonlar havuzda kalmaktadır. Ana deneydeki ölçütler kullanıcıyı memnun edecek bu sonuçları da hata saydığından başarıyı düşük göstermektedir; bu etkinin yöntemler arasında eşit olduğu varsayılamaz.

<!-- [P3.1.5] -->
**Kesilme.** {{num:param.max_len}} token sınırında test belgelerinin yaklaşık yarısı kesilmektedir (Tablo 9). Bu sınır valid üzerinde seçilmiş, ancak uzun kodu parçalara bölme ya da uzun bağlamlı modeller denenmemiştir. UniXcoder'ın uzun kodda gerilemesi kesilmeyle tutarlıdır, ancak bu etki kod uzunluğunun etkisinden ayrılamamaktadır.

<!-- [P3.1.6] -->
**Küçük örneklemler.** Türkçe sorgu ({{num:tr.n_queries}}), gerçek sorgu ({{num:real.n_evaluated}}) ve hata analizi ({{num:ea.subset_n}}) deneyleri küçük örneklemlere dayanmaktadır. GA'lar geniştir ve çoklu karşılaştırma düzeltmesi yapılmamıştır; bu deneylerin sonuçları kesin oranlar olarak değil, eğilimler olarak sunulmuştur. Uzunluk dilimleri ve kesilme analizi betimseldir.

<!-- [P3.1.7] -->
**Yapay zekâ destekli adımlar.** Türkçe sorgular yapay zekâ taslağından insan tarafından düzeltilmiştir ve taslakla aynı kalan sorgu sayısı {{num:tr.postedit.identical}}/{{num:tr.n_queries}} olmuştur. Bu sorgular gerçek Türkçe kullanıcı sorgularından çok, docstring'in bir çevirisine yakın olabilir; ayrıca kod karışık oldukları için Türkçe sonuçlar saf Türkçe metnin bir sınaması değildir. Hata etiketleri yapay zekâ tarafından önceden atanmış ve her örnek yalnız bir kişi tarafından doğrulanmıştır. Ölçülen uyum ve kappa ({{num:ea.kappa}}) çapalama yanlılığı nedeniyle şişmiştir ve bağımsız etiketçiler arasındaki uyum yerine geçmez.

<!-- [P3.1.8] -->
**Çalışmanın göstermedikleri.** Çalışma ince ayarın, yaklaşık en yakın komşu aramasının, daha büyük havuzların ve Python dışındaki dillerin etkisini ölçmemiştir. Veride Latin alfabeli İngilizce dışı sorgular ve düzenli ifade yedeğiyle işlenmiş fonksiyonlar kalmıştır. Uzunluk ve kesilme bulguları nedensel değildir; TR→EN sonuçları gerçek Türkçe kullanıcılar için, hata kategorilerinin payları da başarısızlıkların bütünü için temsilî değildir.

## 3.2 Sonuç ve Öneriler

<!-- [P3.2.1] Faz 15 -->
**Sonuçlar.** Docstring sorgularında, eğitim yapılmadan kullanılan hazır yoğun gömmeler ayarlanmış BM25'ten anlamlı biçimde daha başarılı olmuştur (test MRR@10: BM25 (c) {{num:test.full.bm25_c.mrr10}}, MiniLM {{num:test.full.minilm.mrr10}}, UniXcoder {{num:test.full.unixcoder.mrr10}}); genel amaçlı ve koda özel model ise pratikte eşdeğer kalmıştır (AR1). BM25'teki iyileşmenin büyük bölümü tanımlayıcıların bölünmesinden gelmiştir (valid ΔMRR@10 = {{num:cmp.valid.tok_b_vs_a.dmrr10}}; AR2). Havuz büyüdükçe bütün yöntemlerin başarısı düşmüş, yöntemlerin sırası ise değişmemiştir; uzun ve kesilen belgelerdeki gerileme kod uzunluğundan ayrıştırılamamıştır (AR3). BM25 ile MiniLM'in RRF ile birleştirilmesi test bölümünde en yüksek MRR@10 değerini vermiştir ({{num:test.full.hybrid.mrr10}}; MiniLM'e göre {{num:cmp.test.hybrid_vs_minilm.dmrr10}}); kazanç birinci sırada değil, Recall@5 ve Recall@10 değerlerinde görülmüştür (AR4). Gerçek kullanıcı sorgularında UniXcoder MiniLM'in gerisinde kalmıştır (ΔnDCG@10 = {{num:cmp.real.unixcoder_vs_minilm.ndcg10}}); yöntemler yalnız docstring sorgularına göre sıralanmamalıdır (AR5). Kod karışık Türkçe sorgularda bütün yöntemlerin başarısı düşmüş, yerel makine çevirisi MiniLM'de açığın {{num:tts.gap_closed.minilm.mrr10_pct}}'sini kapatmıştır; bu oran iyimser bir üst sınırdır (AR6). Hata analizinde BM25'in tek başına başarısız olduğu örneklerde sözcük uyuşmazlığı, iki yöntemin birlikte başarısız olduğu örneklerde doğru fonksiyonla aynı işi yapan başka bir fonksiyonun döndürülmesi en sık neden olmuştur (AR7). Yoğun modellerin eğitim verisinde CodeSearchNet bulunduğundan bu sonuçlar daha önce görülmemiş koda genellenmemelidir.

<!-- [P3.2.2] Faz 15 -->
**Öneriler.** Sınırlılıklar şu sonraki adımlara işaret etmektedir: (i) sızıntının etkisini ayırmak için eğitim verisinde CodeSearchNet bulunmadığı belgelenmiş bir modelle aynı karşılaştırmanın yinelenmesi; (ii) Türkçe sorgularda kod terimlerini ve tanımlayıcıları koruyan bir çeviri adımı; (iii) azami girdi uzunluğunu aşan uzun fonksiyonların parçalara bölünerek kodlanması; (iv) Türkçe arama yöntemlerinin docstring çevirileri yerine gerçek Türkçe kullanıcı sorgularıyla değerlendirilmesi.

# 4. ÇIKTILAR

<!-- [P4.1] Faz 15: eski 4 (Yaygın Etki) ve 5 (Depo) birleştirildi -->
Proje kapsamında bir yayın ya da sunum üretilmemiştir. Proje sonunda var olan çıktılar aşağıda verilmiştir; bunlar gerçek kullanıcılarla denenmemiş ve ekonomik ya da sosyal etkileri ölçülmemiştir.

- **Herkese açık depo.** Kod, otomatik testler ({{num:repro.tests_collected}} test), sorgu başına sıraları içeren sonuç dosyaları, proje günlüğü ve bu raporun kaynağı https://github.com/yagmurdemirkaya/nlp-code-search adresindeki depodadır. Depo herkese açıktır. CodeSearchNet verisi lisans nedeniyle depoda yer almaz; betikler veriyi sabit revizyondan indirir.
- **Yeniden üretilebilir hat ve sayı kaydı.** Faz 2'den Faz 6'ya kadar olan deneyleri tek komutla yeniden üreten bir betik ile rapordaki her sayıyı sonuç dosyalarından yeniden türeten sayı kaydı (report/numbers.yaml) ve denetim betiği. Sonuçların yeniden üretilmesi için gereken adımlar depodaki README dosyasında verilmiştir.
- **Yerel arama demosu.** Valid havuzunda BM25 (c), MiniLM ve hibrit için ilk {{num:param.top_k}} sonucu yan yana gösteren, Türkçe sorgular için yerel çeviri seçeneği sunan ve yalnız yerel bilgisayarda çalışan bir arayüz (Şekil 2, Şekil 5, Şekil 6 ve Şekil 7). Kod düz metin olarak, kişisel veri maskelemesinden geçirilmiş biçimde ve kaynak deposuyla birlikte gösterilir.
- **Bu rapor.** Hazır yöntemlerin tek bir protokolle karşılaştırılması; sızıntı, docstring ile gerçek sorgu farkı ve tek doğru cevap varsayımı gibi sınırlılıkların açıkça raporlanması. Sonuçlar yalnız CodeSearchNet Python verisi ve bu değerlendirme düzeni için geçerlidir.

<!-- [P4.2] -->
Proje, ders materyalindeki yöntemlerin (ters dizin, BM25, yoğun erişim, RRF, eşleştirilmiş istatistiksel karşılaştırma) gerçek bir veri kümesinde uçtan uca uygulanmasını ve önceden sabitlenmiş seçim kuralları ile test bölümü disiplinine dayanan bir deney kaydının tutulmasını sağlamıştır; bu ölçülmüş bir çıktı değildir.

# 5. PROJE İLE İLGİLİ HARCAMA KALEMLERİ

<!-- [P5.1] Faz 15 -->
Proje kapsamında herhangi bir harcama yapılmamıştır; kullanılan veri kümeleri, modeller ve yazılımların tamamı ücretsiz ve açık kaynaklıdır.

# 6. EKİP KATKILARI VE ÜRETKEN YAPAY ZEKÂ KULLANIMI

## 6.1 Ekip Katkıları

<!-- [P6.1.1] Faz 15: iş bölümü tablosu ekip tarafından verildi -->
Proje adımlarının ekip üyeleri arasındaki dağılımı Tablo 14'te, git geçmişindeki kayıtlar Tablo 15'te verilmiştir.

| Proje adımı | Yürüten |
|---|---|
| Konu seçimi, kapsam ve yöntem kararları | Ortak |
| Geliştirme ortamı, veri indirme, önişleme ve sızıntı denetimi | Yağmur Demirkaya |
| BM25, yoğun modeller ve valid üzerinde ayar seçimi | Yağmur Demirkaya |
| Ana test koşusu ve makineler arası tekrar denetimi | Toprak Tahir Omaç |
| Hibrit erişim ve gerçek sorgu deneyi | Yağmur Demirkaya |
| Türkçe sorguların son düzeltmesi | Yağmur Demirkaya (sorgu {{num:tr.postedit.yagmur.row_from}}–{{num:tr.postedit.yagmur.row_to}}), Toprak Tahir Omaç (sorgu {{num:tr.postedit.toprak.row_from}}–{{num:tr.postedit.toprak.row_to}}) |
| Çeviri-sonra-arama deneyi | Yağmur Demirkaya |
| Hata analizi örneklerinin doğrulanması | Yağmur Demirkaya ({{num:ea.agree.yagmur.n}} örnek), Toprak Tahir Omaç ({{num:ea.agree.toprak.n}} örnek) |
| Demo arayüzü, depo yönetimi ve rapor derlemesi | Yağmur Demirkaya |
| Faz çıktılarının değerlendirilmesi ve raporun okunması | Ortak |

Tablo 14. Proje adımlarına göre iş bölümü. Kaynak: ekip; Türkçe sorgular için {{num:file.docs_turkish_postedit_assignment_csv}}, hata analizi için {{num:file.docs_error_analysis_md}}.



| Kayıt | Yağmur Demirkaya | Toprak Tahir Omaç |
|---|---|---|
| Ana daldaki commit (birleştirme commit'leri hariç) | {{num:git.commits.yagmur}} | {{num:git.commits.toprak}}: Faz 6 test koşusu ({{num:git.commit.94c73a7}}), Türkçe sorguların ikinci yarısının son düzeltmesi ({{num:git.commit.c430001}}), hata etiketlerinin doğrulanması ({{num:git.commit.bb99861}}) |
| Birleştirilen PR | {{num:git.prs_merged_by.yagmur}} | {{num:git.prs_merged_by.toprak}} |
| PR incelemesi | fazların çıktıları ekip içinde GitHub dışında incelendi; GitHub'ın inceleme özelliği kullanılmadı | aynı |
| Commit dışı işler (karar günlüğü) | Türkçe sorguların ilk yarısının okunması (değişiklik yapılmadı); {{num:ea.agree.yagmur.n}} hata örneğinin doğrulanması; test koşusu, istisna ve model denetimi onayları | Faz 6 test koşusu ve makineler arası denetim (Windows, CPU); Türkçe sorguların ikinci yarısının son düzeltmesi ({{num:tr.postedit.changed}} sorgu değiştirildi); {{num:ea.agree.toprak.n}} hata örneğinin doğrulanması |

Tablo 15. Ekip üyelerinin katkısı: git geçmişinden sayılar (ana dalın {{num:git.head.date}} tarihli {{num:git.head.hash}} commit'i itibarıyla) ve karar günlüğündeki commit dışı işler. Kaynak: git geçmişi (ana dal), CLAUDE.md karar günlüğü, {{num:file.docs_turkish_queries_md}}, {{num:file.docs_error_analysis_md}}.

## 6.2 Üretken Yapay Zekâ Kullanım Beyanı

<!-- [P6.2.1] -->
Projede Claude Code (Anthropic) bir geliştirme aracı olarak kullanılmıştır. Kod, ekip kararları ve proje talimat dosyasında kayıtlı kurallar altında Claude Code ile yazılmıştır; ana daldaki {{num:git.n_commits}} commit'ten {{num:git.n_commits_claude_coauthor}} tanesi ({{num:git.head.date}} tarihli {{num:git.head.hash}} commit'i itibarıyla) Claude'u ortak yazar olarak belirtmektedir. Belge taslakları (docs/ klasörü, proje günlüğü ve hata analizi yorumunun taslağı) Claude Code ile hazırlanmıştır. Türkçe sorguların taslakları yapay zekâ tarafından üretilmiş ve ekip üyelerince okunup düzeltilmiştir ({{num:tr.postedit.identical}}/{{num:tr.n_queries}} sorgu taslakla aynı kalmıştır). Hata analizi örneklerinin ön etiketleri yapay zekâ tarafından atanmış ve ekip üyelerince doğrulanmıştır ({{num:ea.agree.count}}/{{num:ea.agree.n}} örnekte ön etiket korunmuştur). Bu rapor yapay zekâ yardımıyla taslak olarak hazırlanmış ve ekip tarafından doğrulanmıştır. Proje planlaması, Claude Code çıktılarının incelenmesi, rapor bölümlerinin denetimi ve kaynakların doğrulanması için Claude (sohbet arayüzü) kullanılmıştır; kaynak künyeleri yayıncı ve dizin kayıtlarından ayrıca doğrulanmıştır. Rapordaki bütün sayılar sonuç dosyalarından otomatik olarak yeniden türetilen sayı kaydından alınmış ve makine ile denetlenmiştir; hiçbir ölçüt elle yazılmamıştır. Deney tasarımına ilişkin seçenekler yapay zekâ ile tartışılmış; kararlar, seçim kuralları, istisnalar ve onaylar, Türkçe sorguların son düzeltmesi, hata etiketlerinin doğrulanması ve metinlerin son okuması ekip tarafından yapılmıştır.

| PROJE YÜRÜTÜCÜLERİ | DANIŞMANI |
|---|---|
| Yağmur Demirkaya, Toprak Tahir Omaç | Dr. Öğr. Üyesi Özkan ASLAN |

# EKLER


<!-- [PEK.1] -->
Ana metinde atıf yapılan ek tablolar aşağıda verilmiştir. Rapordaki her sayının kaynak dosyası ve alanı report/numbers.yaml dosyasında kayıtlıdır.

| k1 \ b | b = {{num:param.grid.b.0.5}} | b = {{num:param.grid.b.0.75}} | b = {{num:param.grid.b.0.9}} | b = {{num:param.grid.b.1.0}} |
|---|---|---|---|---|
| k1 = {{num:param.grid.k1.0.9}} | {{num:valid.bm25.grid.k1_0.9.b_0.5.mrr10}} | {{num:valid.bm25.grid.k1_0.9.b_0.75.mrr10}} | {{num:valid.bm25.grid.k1_0.9.b_0.9.mrr10}} | {{num:valid.bm25.grid.k1_0.9.b_1.0.mrr10}} |
| k1 = {{num:param.grid.k1.1.2}} | {{num:valid.bm25.grid.k1_1.2.b_0.5.mrr10}} | {{num:valid.bm25.grid.k1_1.2.b_0.75.mrr10}} | {{num:valid.bm25.grid.k1_1.2.b_0.9.mrr10}} | {{num:valid.bm25.grid.k1_1.2.b_1.0.mrr10}} |
| k1 = {{num:param.grid.k1.1.5}} | {{num:valid.bm25.grid.k1_1.5.b_0.5.mrr10}} | {{num:valid.bm25.grid.k1_1.5.b_0.75.mrr10}} | {{num:valid.bm25.grid.k1_1.5.b_0.9.mrr10}} | {{num:valid.bm25.grid.k1_1.5.b_1.0.mrr10}} (seçildi) |
| k1 = {{num:param.grid.k1.2.0}} | {{num:valid.bm25.grid.k1_2.0.b_0.5.mrr10}} | {{num:valid.bm25.grid.k1_2.0.b_0.75.mrr10}} | {{num:valid.bm25.grid.k1_2.0.b_0.9.mrr10}} | {{num:valid.bm25.grid.k1_2.0.b_1.0.mrr10}} |

Tablo 16. BM25 (c) için k1 × b ızgarası: valid bölümü, tam havuz ({{num:valid.n_queries}} sorgu), Robertson IDF, MRR@10. b = {{num:param.grid.b.1.0}} sütunu, en iyi değerin ızgaranın kenarında çıkması üzerine ekip kararıyla eklenmiştir. Kaynak: {{num:file.20261106_001239_bm25_valid_phase4_summary_json}}, {{num:file.20261106_001725_bm25_valid_b_extension_summary_json}}.

| Yöntem | Havuz | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|---|
| BM25 (a) | {{num:data.pool.1k}} | {{num:test.1k.bm25_a.mrr10}} | {{num:test.1k.bm25_a.r1}} | {{num:test.1k.bm25_a.r5}} | {{num:test.1k.bm25_a.r10}} |
| BM25 (a) | {{num:data.pool.5k}} | {{num:test.5k.bm25_a.mrr10}} | {{num:test.5k.bm25_a.r1}} | {{num:test.5k.bm25_a.r5}} | {{num:test.5k.bm25_a.r10}} |
| BM25 (a) | {{num:test.n_queries}} | {{num:test.full.bm25_a.mrr10}} | {{num:test.full.bm25_a.r1}} | {{num:test.full.bm25_a.r5}} | {{num:test.full.bm25_a.r10}} |
| BM25 (c) | {{num:data.pool.1k}} | {{num:test.1k.bm25_c.mrr10}} | {{num:test.1k.bm25_c.r1}} | {{num:test.1k.bm25_c.r5}} | {{num:test.1k.bm25_c.r10}} |
| BM25 (c) | {{num:data.pool.5k}} | {{num:test.5k.bm25_c.mrr10}} | {{num:test.5k.bm25_c.r1}} | {{num:test.5k.bm25_c.r5}} | {{num:test.5k.bm25_c.r10}} |
| BM25 (c) | {{num:test.n_queries}} | {{num:test.full.bm25_c.mrr10}} | {{num:test.full.bm25_c.r1}} | {{num:test.full.bm25_c.r5}} | {{num:test.full.bm25_c.r10}} |
| MiniLM | {{num:data.pool.1k}} | {{num:test.1k.minilm.mrr10}} | {{num:test.1k.minilm.r1}} | {{num:test.1k.minilm.r5}} | {{num:test.1k.minilm.r10}} |
| MiniLM | {{num:data.pool.5k}} | {{num:test.5k.minilm.mrr10}} | {{num:test.5k.minilm.r1}} | {{num:test.5k.minilm.r5}} | {{num:test.5k.minilm.r10}} |
| MiniLM | {{num:test.n_queries}} | {{num:test.full.minilm.mrr10}} | {{num:test.full.minilm.r1}} | {{num:test.full.minilm.r5}} | {{num:test.full.minilm.r10}} |
| UniXcoder | {{num:data.pool.1k}} | {{num:test.1k.unixcoder.mrr10}} | {{num:test.1k.unixcoder.r1}} | {{num:test.1k.unixcoder.r5}} | {{num:test.1k.unixcoder.r10}} |
| UniXcoder | {{num:data.pool.5k}} | {{num:test.5k.unixcoder.mrr10}} | {{num:test.5k.unixcoder.r1}} | {{num:test.5k.unixcoder.r5}} | {{num:test.5k.unixcoder.r10}} |
| UniXcoder | {{num:test.n_queries}} | {{num:test.full.unixcoder.mrr10}} | {{num:test.full.unixcoder.r1}} | {{num:test.full.unixcoder.r5}} | {{num:test.full.unixcoder.r10}} |

Tablo 17. Test bölümü, iç içe havuzlar (tohum {{num:stat.seed}}): havuz büyüklüğüne göre sonuçlar. Her havuzun sorguları yalnız o havuzdaki fonksiyonlardır; BM25 her havuzda yeniden dizinlenmiş, yoğun gömmeler tam havuz için bir kez hesaplanıp kullanılmıştır. Küçük havuzlarda GA hesaplanmamıştır. Kaynak: {{num:file.20261117_160327_final_test_summary_json}}.

| Ölçüt | Valid | Test |
|---|---|---|
| Ham veride docstring ilk paragrafının ortanca sözcük sayısı | {{num:data.valid.first_par_words_median}} | {{num:data.test.first_par_words_median}} |
| Docstring alanında dizgi öneki ya da tırnak kalıntısı bulunan kayıt | {{num:data.valid.docstring_prefix}} ({{num:data.valid.docstring_prefix_share}}) | {{num:data.test.docstring_prefix}} ({{num:data.test.docstring_prefix_share}}) |
| AST ile ayrıştırılamayan fonksiyon | {{num:data.valid.parse_fail}} ({{num:data.valid.parse_fail_share}}) | {{num:data.test.parse_fail}} ({{num:data.test.parse_fail_share}}) |
| Düzenli ifade yedeğiyle işlenen fonksiyon (filtrelerden önce / sonra) | {{num:data.valid.regex_fallback}} / {{num:data.valid.regex_fallback_after_filters}} | {{num:data.test.regex_fallback}} / {{num:data.test.regex_fallback_after_filters}} |
| Docstring'i fonksiyon docstring'i olarak bulunamayan (AST; kullanılamaz sayıldı) | {{num:data.valid.ast_none}} | {{num:data.test.ast_none}} |
| İlk dil kuralıyla (Latin dışı pay > {{num:data.lang_threshold_v1}}, URL'ler dahil) çıkarılan sorgu | {{num:data.valid.lang_removed_v1}} | {{num:data.test.lang_removed_v1}} |
| Son dil kuralının (URL'ler çıkarılmış, pay > {{num:data.lang_threshold}}) ek olarak çıkardığı sorgu | {{num:data.valid.lang_newly_removed}} | {{num:data.test.lang_newly_removed}} |
| Sorgu sözcüklerinin kodda bulunma oranı (docstring silinmeden önce / sonra) | {{num:data.valid.overlap_before}} / {{num:data.valid.overlap_after}} | {{num:data.test.overlap_before}} / {{num:data.test.overlap_after}} |
| Sorgunun silme sonrasında kendi kodunda birebir geçtiği fonksiyon (tutuldu) | {{num:data.valid.query_in_code_after}} | {{num:data.test.query_in_code_after}} |

Tablo 18. Önişleme ayrıntıları (filtre adımlarının sayıları Tablo 2'dedir). Kaynak: {{num:file.20261105_232739_data_stats_json}}, {{num:file.20261105_235821_prepare_data_json}}, {{num:file.docs_data_prep_md}}.

| Kategori | Tanım | Bu kategori sayılmaz, eğer |
|---|---|---|
| Docstring kodu tarif etmiyor | Sorgu fonksiyonun davranışını tarif etmiyor: başka bir şeyi anlatıyor (kopyalanmış ya da eskimiş docstring), sınıfı ya da modülü anlatıyor, yalnız bir yan ayrıntıyı, bir yapılacak iş ya da kullanımdan kaldırma notunu, bir göndermeyi ya da biçim kalıntısını içeriyor. | Tarif doğru, yalnız kısa ya da genelse (belirsiz ya da kısa sorgu) |
| Eşdeğer fonksiyon döndürüldü | Başarısız yöntemin doğru fonksiyondan daha üste koyduğu fonksiyonlardan en az biri aynı işi yapıyor (başka depoya kopyalanmış ya da az değiştirilmiş kod, aynı davranışın başka bir uygulaması). Tek doğru cevaplı değerlendirmede hata sayılır, ancak kullanıcı memnun olurdu. | Döndürülen fonksiyon yalnız konu ya da ad olarak benziyor, başka bir iş yapıyorsa |
| Belirsiz ya da kısa sorgu | Sorgu fonksiyonu doğru tarif ediyor, ancak onu ilk sonuçlardaki farklı fonksiyonlardan ayıramayacak kadar kısa, genel ya da sorguda bulunmayan bir bağlama bağlı. | Döndürülen fonksiyonlar aynı işi yapıyorsa ya da sorgu kod için yanlışsa |
| Kesilen uzun fonksiyon (yalnız yoğun modeller) | Belge {{num:param.max_len}} token sınırında kesilmiş ve sorguyla eşleşen terimler ya da mantık yalnız kesilen bölümde yer alıyor; görünen kısım fonksiyonun amacını göstermiyor. | Ad ve ilk satırlar sorguyla zaten eşleşiyorsa ya da başarısız yöntem yalnız BM25 ise |
| Yanıltıcı fonksiyon adı | Doğru fonksiyonun adı bilgi vermiyor ya da başka bir amaca işaret ediyor, veya yanlış bir fonksiyon esas olarak adı sorgu sözcükleriyle eşleştiği için üste çıkmış. | Ad sorgu sözcüklerinin yalnız eş anlamlısıysa ya da yanlış fonksiyon gerçekten aynı işi yapıyorsa |
| Sözcük uyuşmazlığı | Sorgu yeterince belirli ve doğru, ancak sözcükleri koddaki sözcüklerden (tanımlayıcılar, dizgiler, yorumlar) farklı: eş anlamlılar, kısaltmalar, başka sözlerle anlatım ya da düşük düzeyli kodun alan düzeyinde tarifi. | Ad yanıltıcıysa ya da sorgu fazla genelse |
| Diğer | Ana neden yukarıdakilerin hiçbirine uymuyor (ör. sözcükleme kalıntısı, eşleşecek bir şey içermeyen çok kısa kod, İngilizce olmayan sorgu); nedeni kısa bir notla yazılır. | – |

Tablo 19. Hata analizi kategorileri. Satırlar etiketlemede uygulanan karar sırasıyla verilmiştir: bir örneğe ilk uyan kategori atanır ve her örnek yalnız bir ana nedenle etiketlenir. Kaynak: {{num:file.docs_error_labeling_guide_md}} (özetlenerek çevrilmiştir).

| İş | Süre | Tek sorgu süresi |
|---|---|---|
| BM25 (c): dizin oluşturma (CPU) | {{num:valid.bm25.timing.index_c_s}} s | {{num:valid.bm25.timing.query_c_median_ms}} ms (ortanca) |
| MiniLM ({{num:param.max_len}} token): bütün belgelerin gömülmesi (MPS) | {{num:valid.minilm.embed_code_s}} s | {{num:valid.minilm.single_query_ms}} ms (ortalama) |
| UniXcoder ({{num:param.max_len}} token): bütün belgelerin gömülmesi (MPS) | {{num:valid.unixcoder.embed_code_s}} s | {{num:valid.unixcoder.single_query_ms}} ms (ortalama) |
| opus-mt-tr-en: {{num:tr.n_queries}} Türkçe sorgunun çevrilmesi (CPU, test bölümü deneyi) | {{num:tts.translate_s}} s | – |

Tablo 20. Ölçülen çalışma süreleri, MacBook Air (Apple Silicon). Dizin ve gömme süreleri valid bölümünün tam havuzu ({{num:valid.n_queries}} fonksiyon) içindir. Tek sorgu süresi BM25'te sözcükleme, skorlama ve ilk {{num:param.top_k}} sonucun seçimini, yoğun modellerde sorgunun kodlanmasını ve aramayı kapsar. Ana test koşusu başka bir makinede yapıldığından test süreleri karşılaştırılabilir değildir ve verilmemiştir. Kaynak: {{num:file.20261106_001239_bm25_valid_phase4_summary_json}}, {{num:file.20261106_124240_dense_valid_len_extension_summary_json}}, {{num:file.20261213_130130_translate_then_search_summary_json}}.


| Olanak | Ayrıntı | Kullanıldığı iş |
|---|---|---|
| Bilgisayar | MacBook Air (Apple Silicon), torch MPS | Faz 6 test koşusu dışındaki bütün deneyler, demo |
| Bilgisayar | Windows bilgisayar (yalnız CPU) | Faz 6 test koşusu ve makineler arası denetim |
| Bulut | Google Colab (yedek olarak planlandı) | Kullanılmadı |
| Yazılım | Python {{num:repro.python_minor}}; PyTorch {{num:repro.version.torch}}, transformers {{num:repro.version.transformers}}, sentence-transformers {{num:repro.version.sentence-transformers}}, numpy {{num:repro.version.numpy}}, scipy {{num:repro.version.scipy}}, BM25S {{num:repro.version.bm25s}} (yalnız çapraz denetim), sentencepiece {{num:repro.version.sentencepiece}}, Streamlit {{num:repro.version.streamlit}}; bağımlılık ağacının tamamı requirements-lock.txt dosyasında sabitlenmiştir | Bütün fazlar; lisanslar {{num:file.docs_sources_md}} |
| Veri | CodeSearchNet Python, Hugging Face Hub (revizyon {{num:data.revision}}); gerçek sorgular ve ilgililik notları, github/CodeSearchNet (commit {{num:real.commit}}) | Bölüm 2.3, Bölüm 2.7 |
| Modeller | all-MiniLM-L6-v2, unixcoder-base, paraphrase-multilingual-MiniLM-L12-v2, opus-mt-tr-en (sabit revizyonlar) | Tablo 3 |
| Depo ve iş akışı | GitHub; faz başına bir dal ve bir PR; depo herkese açıktır | Bütün fazlar |
| Geliştirme aracı | Claude Code (Anthropic) | Kod, belge ve rapor taslakları, Türkçe sorgu taslakları, hata ön etiketleri (Bölüm 6.2) |

Tablo 21. Araştırma olanakları: donanım, yazılım, veri, modeller ve araçlar (Bölüm 2.8). Veri ve modeller herkese açık kaynaklardan sabit revizyonlarla indirilmiştir.


# KAYNAKLAR

{{ref:textbook}}

{{ref:cohen1960}}

{{ref:cormack2009}}

{{ref:digrazia2023}}

{{ref:efron1993}}

{{ref:feng2020}}

{{ref:gu2018}}

{{ref:guo2022}}

{{ref:husain2019}}

{{ref:jarvelin2002}}

{{ref:kamphuis2020}}

{{ref:karpukhin2020}}

{{ref:lu2024}}

{{ref:mcnemar1947}}

{{ref:reimers2019}}

{{ref:reimers2020}}

{{ref:robertson2009}}

{{ref:smucker2007}}

{{ref:tiedemann2020}}

{{ref:wang2020}}

{{ref:wolf2020}}
