# Rapor Planı (TÜBİTAK 2209-A Sonuç Raporu formatı)

> **Yerini aldı (Faz 13b, 13 Aralık 2026):** Bu dosyanın yerini `report/outline.md` aldı. Faz 11 kaydı olarak tutulur; rapor için yeni dosya esas alınır.

**Rapor başlığı:** Doğal Dille Kod Arama: BM25 ve Hazır Vektör Modellerinin CodeSearchNet Python Verisinde Karşılaştırılması

Bu dosya yalnız madde işaretlerinden oluşur; rapor metni daha sonra ekip tarafından yazılacak. Her bölümde üç şey var: oraya ne yazılacağı, hangi sonuç dosyası / tablo / şekil / belgeden besleneceği ve ders kitabının ilgili bölümü. Tablo ve şekil numaraları bu paketteki numaralardır (`tables/`, `figures/`, dizin: `README.md`). Rapordaki her sayı bu tablolardan ya da `numbers_check.md`'de kaynağı gösterilen sonuç dosyalarından alınmalıdır (CLAUDE.md §3 kural 12).

Sayı biçimi: Türkçe metinde ondalık virgül (0,5277), binlik nokta (19.647), yüzde işareti önde (%53,3). Tablolar bu biçimde hazırlandı.

---

## Kapak + Genel Bilgiler

- **Ne yazılacak**
  - Proje başlığı (yukarıdaki başlık).
  - Proje yürütücüsü / ekip: Yağmur Demirkaya, Toprak Tahir Omaç (öğrenci numaraları proje planındaki gibi).
  - Danışman: ders sorumlusu Özkan Aslan; ders: Doğal Dil İşleme, Afyon Kocatepe Üniversitesi, Güz 2026; konu listesi maddesi 01 "Doğal dille kod arama".
  - Başlangıç–bitiş tarihleri: plan sürümü 26 Ekim 2026; ilk kurulum 30 Ekim 2026; son teslim 22 Aralık 2026.
  - Proje bağlantısı: GitHub deposu (teslimde herkese açık ya da ders sorumlusuyla paylaşılmış olacak).
  - Kısa özet (Türkçe, 150–250 sözcük): problem, veri, yöntemler, ana sonuç (Tablo 3), en önemli sınırlılık (model sızıntısı riski).
- **Kaynak**: CLAUDE.md §1, §9; `README.md`; Tablo 3.
- **Ders kitabı**: —

## 1. Giriş

- **Ne yazılacak**
  - Problem: geliştirici, adını bilmediği bir işlevi kod tabanında doğal dille arar (örnek sorgu: "read a json file into a dict").
  - Girdi: kısa İngilizce doğal dil sorgusu. Çıktı: aday havuzundaki Python fonksiyonlarından ilgiye göre sıralanmış ilk 10.
  - Amaç / araştırma sorusu: sözcük temelli arama (BM25, temel yöntem) ile hazır, önceden eğitilmiş yoğun vektör gösterimleri (dense embeddings) nasıl karşılaştırılır? Model eğitilmez ve ince ayar yapılmaz.
  - Kapsam ve sınırlar: yalnız Python; yalnız fonksiyon düzeyi; İngilizce sorgular (ek deney: Türkçe sorgular); sorgu = docstring'in ilk paragrafı, doğru cevap = o docstring'in fonksiyonu (tek doğru cevap varsayımı).
  - İlgili çalışmalar: CodeSearchNet görevi ve verisi (Husain ve ark., 2019); BM25 ve olasılıksal ilgililik çerçevesi (Robertson & Zaragoza, 2009); BM25 varyantları (Kamphuis ve ark., 2020); Sentence-BERT (Reimers & Gurevych, 2019); UniXcoder (Guo ve ark., 2022); RRF (Cormack ve ark., 2009); çok dilli damıtma (Reimers & Gurevych, 2020; bkz. `references.md` notu).
  - Neden önemli: kod arama, sözcük uyuşmazlığının ("remove" ↔ `delete`) belirgin olduğu bir alan. Sözcük temelli ve anlamsal arama burada farklı davranabilir.
- **Kaynak**: Proje planı (26 Ekim 2026) §1; CLAUDE.md §1; `references.md`.
- **Ders kitabı**: Bölüm 16 (bilgi erişimi: ters dizin, BM25, yoğun erişim); Bölüm 8 (gömmeler); §11.6 (dondurulmuş öznitelik çıkarımı: hazır modeli eğitmeden kullanmak).

## 2. Rapor Döneminde Yapılan Çalışmalar

### 2.1 Veri ve hazırlık

- **Ne yazılacak**
  - Veri: CodeSearchNet Python alt kümesi, Hugging Face `code-search-net/code_search_net` @ `bd0cf261…`. Ham parquet dosyaları SHA-256 ile doğrulandı. Train bölümü kullanılmadı (tek istisna için bkz. 2.6). Valid bölümü tüm ayar ve seçimler için, test bölümü yalnız son koşu için kullanıldı.
  - Sorgu çıkarımı: docstring'in ilk paragrafı; `:param`, `Args:`, `Returns:`, numpy başlıkları, doctest gibi bölümler kesildi; `r"""` önek kalıntısı temizlendi.
  - Belge: docstring'i `ast` ile silinmiş kod. İmza ve fonksiyon adı korundu. Kod hiç çalıştırılmadı, yalnız ayrıştırıldı. Ayrıştırılamayan ~%1'lik kodda (çoğu Python 2) düzenli ifade yedeği kullanıldı.
  - Filtreler ve sayılar: **Tablo 1** (ham 23.107 / 22.176 → son 19.791 / 19.647).
  - Sızıntı kontrolü: sorgu–kod sözcük örtüşmesi silmeden önce 1,000, sonra valid 0,368 / test 0,378. 20 rastgele çiftin elle kontrolü. Sorgusu kendi kodunda (yorum ya da mesaj olarak) tekrar eden 7 / 13 fonksiyon tutuldu.
  - Havuzlar: 1k ⊂ 5k ⊂ tam havuz, tek bir `default_rng(42)` permütasyonunun önekleri.
- **Kaynak**: Tablo 1; `docs/data_stats.md`, `docs/data_prep.md`, `docs/leakage_check.md`; `results/20261105_235821_prepare_data.json`.
- **Ders kitabı**: Bölüm 3 (metin ön işleme, sözcükleme); Bölüm 4 (eğitim / doğrulama / test ayrımı, test kümesini yalnız bir kez kullanma).

### 2.2 Yöntemler

- **Ne yazılacak**
  - BM25 (kendi numpy/scipy uygulamamız, `bm25s` ile çapraz kontrol): robertson IDF = ln((N − n + 0,5)/(n + 0,5)); her farklı sorgu terimi bir kez sayıldı. Üç sözcükleme türü: (a) küçük harf + alfasayısal olmayanlardan bölme, `_` korunur; (b) (a) + snake_case / camelCase bölme; (c) (b) + Python anahtar sözcükleri ve 33 İngilizce durak sözcüğün atılması.
  - Yoğun erişim: all-MiniLM-L6-v2 (genel amaçlı, sentence-transformers) ve UniXcoder (koda özel; yalnız kodlayıcı kipi, ortalama havuzlama, resmî kullanım biçimi). L2 normalizasyonu, kosinüs = iç çarpım, numpy ile tam kaba kuvvet arama. Revizyonlar sabitlendi.
  - Hibrit: BM25 (c) ve MiniLM listelerinin Reciprocal Rank Fusion ile birleştirilmesi (c = 2, derinlik 100; listede olmayan belge 0 katkı verir).
  - Eşit skor kuralı (kötümser): doğru öğenin sırası = 1 + skoru ≥ olan diğer aday sayısı. Bu kural yöntemlerin eşit skorlardan kazanç sağlamasını önler.
  - Yöntem tablosu önerisi: model, revizyon, en çok girdi uzunluğu, havuzlama, lisans, eğitim verisi (`docs/model_notes.md`).
- **Kaynak**: `docs/model_notes.md`, `docs/sources.md`; CLAUDE.md Kararlar günlüğü ("Frozen configuration for the FINAL TEST RUN").
- **Ders kitabı**: Bölüm 3 (sözcükleme türleri); Bölüm 5 (TF-IDF, BM25'in TF-IDF ile ilişkisi); Bölüm 8 (gömmeler); §11.6 (hazır modelden öznitelik çıkarımı); Bölüm 16 (ters dizin, BM25 §16.4.1, yoğun erişim, RRF).

### 2.3 Deney düzeni ve ölçütler

- **Ne yazılacak**
  - Her fonksiyon hem aday hem sorgu; tek doğru cevap. Ölçütler: MRR@10 (birincil), Recall@1/5/10; sıra > 10 ise karşılıklı sıra 0.
  - İstatistik: sorgular üzerinden eşleştirilmiş bootstrap %95 güven aralığı (1.000 yeniden örnekleme, tohum 42) ve Recall@10 isabetleri için kesin McNemar testi.
  - Seçim kuralları her deneyden önce sabitlendi: en yüksek valid MRR@10.
  - Valid üzerindeki seçim: **Tablo 2**. Sözcükleme (a → b → c); k1/b ızgarası ve b = 1,0 uzatması; vektör modellerinde 512 / 256 / 128 token; hibritte c ∈ {2; 10; 60}.
  - Gerçek sorgu değerlendirmesi: 99 sorgu, insan notları (0–3), ortalama not, nDCG@10 (kazanç 2^g − 1), etiketsiz = 0.
  - Süreler: **Tablo 16**.
- **Kaynak**: Tablo 2, Tablo 16; `src/evaluate.py`; CLAUDE.md §3 kurallar 4–6.
- **Ders kitabı**: Bölüm 4 §4.7–4.8 (eşleştirilmiş karşılaştırma, McNemar, eşleştirilmiş bootstrap); Bölüm 16 (erişim ölçütleri: MRR, Recall@k, nDCG; §16.9.1 etiketlenmemiş belgeler).

### 2.4 Uygulama süreci

- **Ne yazılacak**
  - Faz faz kısa anlatım (Faz 0–11) ve kullanılan araçlar: Python 3.11, sabitlenmiş bağımlılıklar (`requirements-lock.txt`), testler (`pytest`), MacBook Air (MPS) ve ikinci makine (Windows, CPU).
  - Güvenlik ve tekrarlanabilirlik kuralları: uzak kod yok, revizyonlar sabit, SHA-256 doğrulaması, pickle yok, `python -m src.run_all` ile tek komutla yeniden üretim. Makineler arası kontrolde işlenmiş veri bayt bayt aynı çıktı, valid ölçütleri 4 ondalığa kadar eşitti.
  - Planlanan ve gerçekleşen iş tablosu: `planned_vs_actual.md` (özet tablo rapora girer).
  - Başarısız denemeler ve plandan sapmalar: `planned_vs_actual.md` §3–4.
- **Kaynak**: `PROJE_GUNLUGU.md`; `planned_vs_actual.md`; `docs/audit.md`.
- **Ders kitabı**: Bölüm 4 (tekrarlanabilirlik, test kümesine tek bakış).

### 2.5 Ek deneyler (isteğe bağlı işler)

- **Ne yazılacak**
  - Hibrit RRF (planda isteğe bağlıydı): yöntem ve seçimi.
  - 99 gerçek sorgu: eşleştirme sorunu ve train araması (**Tablo 8**).
  - Türkçe sorgular: 100 test sorgusu, yapay zekâ taslağı + insan son düzeltmesi, kod karışık Türkçe. Değerlendirme kuralları önceden kaydedildi. Çok dilli MiniLM eklendi.
  - Demo: Streamlit arayüzü, yalnız valid havuzu, yalnız localhost.
- **Kaynak**: `docs/real_queries.md`, `docs/turkish_queries.md`, `docs/turkish_translation_guide.md`, `README.md` (Demo).
- **Ders kitabı**: Bölüm 16 (RRF; nDCG ve etiketlenmemiş belgeler §16.9.1); Bölüm 8 (çok dilli gömmeler).

### 2.6 Kayıtlı istisnalar (dürüst kayıt)

- **Ne yazılacak** (ayrıntı: `planned_vs_actual.md` §4)
  - Faz 7: train bölümü yalnız etiketli fonksiyonları bulmak için indirildi, sonra silindi. Yalnız eşleşen 461 satır tutuldu; train üzerinde hiçbir şey eğitilmedi ya da ayarlanmadı.
  - Faz 8: 100 docstring alıntısı tekrarlanabilirlik için depoya eklendi (kaynak URL'siyle).
  - Faz 8: çeviri yöntemi "yalnız elle" kuralından "yapay zekâ taslağı + insan son düzeltmesi" yöntemine değişti (hiçbir ölçüt hesaplanmadan önce).
  - Faz 9: hata etiketleri "iki bağımsız insan" yerine "yapay zekâ ön etiketli, insan doğrulamalı" (zaman nedeniyle, hiçbir insan etiketi yokken).
- **Kaynak**: CLAUDE.md Kararlar günlüğü; `PROJE_GUNLUGU.md`.
- **Ders kitabı**: Bölüm 4 (veri ayrımı ilkesi ve ihlal riskleri).

## 3. Sonuç

### 3.1 Ana sonuçlar (test, tam havuz)

- **Ne yazılacak**
  - **Tablo 3** ve **Şekil 1**: test sonuçları. MRR@10: BM25 (a) 0,2462; BM25 (c) 0,4404; MiniLM 0,5277; UniXcoder 0,5339; hibrit 0,5462.
  - **Tablo 4**: eşleştirilmiş karşılaştırmalar. Vektör modelleri BM25 (c)'den belirgin biçimde iyi (MiniLM − BM25 (c) ΔMRR@10 +0,0873 [+0,0812; +0,0934]). UniXcoder − MiniLM farkı küçük (+0,0063 [+0,0004; +0,0123]); valid'de iki model istatistiksel olarak berabereydi, sıraları da 256 ve 128 token arasında değişti. Bu nedenle "yakın, testte UniXcoder lehine küçük fark" diye yazılmalı. Test sonucu hiçbir seçimi değiştirmedi.
  - Hibrit: kazanç en çok Recall@5/10'da; Recall@1 MiniLM'den yüksek değil (0,4226 ve 0,4247).
  - Sözcükleme etkisi: BM25 (a) → (c) MRR@10 0,2462 → 0,4404 (koda duyarlı sözcükleme BM25 farkının büyük kısmını açıklıyor; valid ablasyonu Tablo 2).
- **Kaynak**: Tablo 2–4; Şekil 1; `results/20261117_160327_final_test_*`, `results/20261128_223226_hybrid_test_*`.
- **Ders kitabı**: Bölüm 16 (BM25 – yoğun – hibrit karşılaştırması); §4.7–4.8 (anlamlılık).

### 3.2 Havuz büyüklüğü, uzunluk ve kesilme

- **Ne yazılacak**
  - **Tablo 5**, **Şekil 2**: havuz büyüdükçe tüm yöntemler düşer, yöntemlerin sırası her havuzda aynı kalır.
  - **Tablo 6**, **Şekil 3**: uzun sorgular tüm yöntemlere yardım eder. UniXcoder kısa fonksiyonlarda en iyi, uzun fonksiyonlarda vektör modellerinin en zayıfı (betimleyici).
  - **Tablo 7**, **Şekil 4**: 128 token kesilmesi. Belgelerin yaklaşık yarısı kesiliyor. UniXcoder'da Recall@10 kesilmeyen belgelerde 0,815, kesilenlerde 0,682. Kontrol olarak BM25 (c)'de böyle bir düşüş yok, dolayısıyla düşüş UniXcoder'a özgü.
- **Kaynak**: Tablo 5–7; Şekil 2–4.
- **Ders kitabı**: Bölüm 8 / §11.6 (sabit girdi uzunluğu, ortalama havuzlama); Bölüm 16.

### 3.3 Gerçek sorgular ve Türkçe sorgular

- **Ne yazılacak**
  - **Tablo 8–10**, **Şekil 5**: 99 gerçek sorgu. nDCG@10 değerleri: hibrit 0,704, MiniLM 0,680, BM25 (c) ve UniXcoder 0,558. UniXcoder kısa, görev biçimli sorgularda MiniLM'in belirgin biçimde gerisinde (ΔnDCG@10 −0,122 [−0,175; −0,072]); bu bir hipotezdir, test edilmiş bir açıklama değildir. Uyarılar: etiket eşleşmesi %53,3; etiketsiz sonuç ilgisiz sayıldı; ilgili fonksiyonların çoğu train bölümünden (sızıntı riski).
  - **Tablo 11–12**, **Şekil 6**: Türkçe sorgular. Tüm yöntemler Türkçede düşüyor. En çok İngilizce eğitimli vektör modelleri düşüyor; çok dilli model en kararlı ama İngilizcede de zayıf. BM25'in Türkçe isabetleri İngilizce terimlerden geliyor (kod karışık sorgular). n = 100, sonuçlar eğilim olarak okunmalı.
- **Kaynak**: Tablo 8–12; Şekil 5–6; `docs/real_queries.md`, `docs/turkish_queries.md`.
- **Ders kitabı**: Bölüm 16 (nDCG, §16.9.1); Bölüm 8 (çok dilli gömmeler).

### 3.4 Hata analizi ve örnekler

- **Ne yazılacak**
  - Örneklem: BM25 (c) ile MiniLM'in başarı / başarısızlık gruplarından 3 × 20 = 60 örnek (seçim tohumlu, rastgele).
  - Etiketleme: yapay zekâ ön etiketli, insan doğrulamalı. Uyum ve kappa (**Tablo 14**, **Tablo 15**) ve çapalama yanlılığı uyarısı.
  - Dağılım (**Tablo 13**, **Şekil 7**): BM25'in kaybettiği örneklerde sözcük uyuşmazlığı baskın (14/20). MiniLM'in kaybettiği örneklerde baskın bir kategori yok. İkisinin de kaybettiği örneklerde en sık kategori "eşdeğer fonksiyon döndü" (6/20), yani tek doğru cevaplı değerlendirmenin bir sınırı.
  - 6 somut örnek: `docs/error_analysis.md` §5 (sorgu `mask_pii`'den geçirilmiş, depo adıyla atıf; kod gösterilmez).
  - Yorum: `docs/error_analysis.md` §7 (Claude Code taslağı, ekip incelemesi bekliyor).
- **Kaynak**: Tablo 13–15; Şekil 7; `docs/error_analysis.md`; `results/20261210_141203_error_analysis_*`.
- **Ders kitabı**: §3.9 (Cohen's kappa); Bölüm 4 (hata analizi).

### 3.5 Sınırlılıklar

- **Ne yazılacak**
  - Model sızıntısı: her iki vektör modelinin eğitim verisinde CodeSearchNet var. Mutlak skorlar şişkin olabilir ve genel–kod modeli farkı "alan eğitimi" ile açıklanamaz (CLAUDE.md §4, zorunlu cümle).
  - Docstring sorgu ≠ gerçek kullanıcı sorgusu (gerçek sorgular daha kısa; Tablo 8: ortanca 4 ve 9 sözcük).
  - Tek doğru cevap: eşdeğer fonksiyonlar yanlış sayılıyor (hata kategorisi 3).
  - 128 token kesilmesi; dil filtresi Latin alfabeli İngilizce dışı sorguları tutuyor; ~%1 düzenli ifade yedeği.
  - Türkçe sorgular yapay zekâ taslağından düzeltildi (100 satırın 94'ü taslakla aynı); hata etiketleri yapay zekâ ön etiketli; küçük örneklemler (n = 100, n = 60, n = 95).
- **Kaynak**: `README.md` (Limitations); `docs/model_notes.md`; CLAUDE.md Kararlar günlüğü.
- **Ders kitabı**: Bölüm 4 (dış geçerlilik, veri sızıntısı).

### 3.6 Gelecek çalışmalar

- **Ne yazılacak**
  - Kod araması için ince ayar (bu projenin kapsamı dışında bırakıldı); CodeSearchNet'i görmemiş modellerle karşılaştırma.
  - Daha uzun bağlam: parçalara bölme (chunking) ya da uzun girdi alan modeller; yalnız imza + gövde başı gibi girdi seçimleri.
  - Gerçek kullanıcı sorgularıyla daha büyük, tam etiketli bir değerlendirme; çoklu doğru cevap.
  - Türkçe için insan tarafından sıfırdan yazılmış sorgular; çok dilli kod modelleri.
- **Kaynak**: Tablo 7, Tablo 9, Tablo 11, Tablo 13 (gerekçeler).
- **Ders kitabı**: Bölüm 16.

## 4. Çıktılar

- **Ne yazılacak**
  - GitHub deposu: kod (`src/`), testler (`tests/`, son durumda tümü geçiyor), belgeler (`docs/`), sonuç dosyaları (`results/`), proje günlüğü.
  - Arama sistemi ve demo: `app/demo.py` (Streamlit, valid havuzu, localhost). Ekran görüntüsü rapora eklenecek (ekip alacak; görüntüde kod örneği varsa kaynak depo adı görünmeli).
  - Tekrar üretim: `python -m src.run_all` (tam) ve `--quick`.
  - Bu rapor paketi (`docs/report_pack/`).
- **Kaynak**: `README.md`; `docs/audit.md`.
- **Ders kitabı**: —

## 5. Harcama Kalemleri

- **Ne yazılacak**
  - Harcama yapılmadı. Yalnız ücretsiz ve açık kaynak araçlar, ekip üyelerinin kendi bilgisayarları (MacBook Air, Windows dizüstü) ve herkese açık veri / modeller kullanıldı. Proje planındaki yedek seçenek Google Colab'a gerek kalmadı.
  - Kullanılan veri ve modellerin lisansları: `docs/sources.md` (CodeSearchNet kartı "other"; modeller Apache-2.0; github/CodeSearchNet MIT).
- **Kaynak**: `docs/sources.md`; `PROJE_GUNLUGU.md`.
- **Ders kitabı**: —

## Ekler

### Ek A: Üye katkıları

- **Ne yazılacak**
  - Kişi bazında katkılar, günlük ve git geçmişine dayanarak (`README.md` "Team and contributions" ile tutarlı):
    - Yağmur Demirkaya: kurulum ve güvenlik temeli; değerlendirme modülü; veri indirme, hazırlama, sızıntı kontrolleri; valid üzerinde BM25 ve vektör deneyleri; Faz 7 hibrit ve gerçek sorgular; Türkçe sorgu dışa aktarımı, 1–50. satırların son düzeltme incelemesi, Faz 8b koşusu; hata analizi dışa aktarımı ve 30 örneğin doğrulanması; depo sahibi, PR birleştirmeleri.
    - Toprak Tahir Omaç: Faz 6 FINAL TEST RUN (ikinci makine, Windows CPU) ve makineler arası tekrar üretim kontrolü, havuz büyüklüğü deneyi, istatistikler, şekiller; Türkçe sorgularda 51–100. satırların son düzeltmesi (6 satır değişti); 30 hata örneğinin doğrulanması.
    - Ortak: tüm tasarım kararları (CLAUDE.md Kararlar günlüğü); her fazın çıktılarının GitHub dışında incelenmesi (GitHub'ın PR inceleme özelliği kullanılmadı).
  - Planda Kişi A / Kişi B olarak önerilen iş bölümü ile gerçekleşen arasındaki fark (`planned_vs_actual.md`).
- **Kaynak**: `PROJE_GUNLUGU.md` (her girişte "Author"); `git log`; `README.md`.

### Ek B: Üretken yapay zekâ kullanım beyanı

- **Ne yazılacak**: `ai_disclosure_tr.md` metni (rapora olduğu gibi ya da kısaltılarak; CLAUDE.md §8 ile uyumlu kalmalı).
- **Kaynak**: `ai_disclosure_tr.md`; CLAUDE.md §8.

### Ek C: Kaynakça

- **Ne yazılacak**: `references.md`'deki liste (APA 7 biçimi). Veri kümesi, modeller, yazılım ve yeniden kullanılan kod da kaynakçada yer almalı; kod örnekleri kendi depo lisanslarını korur.
- **Kaynak**: `references.md`; `docs/sources.md`; `docs/model_notes.md`.
