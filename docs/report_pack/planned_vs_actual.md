# Planlanan ve Gerçekleşen İşler

Karşılaştırmanın kaynakları: `PROJE_GUNLUGU.md` ve CLAUDE.md §10 Kararlar günlüğü. Tarihler günlükteki kayıt tarihleridir. Sayıların kaynağı `numbers_check.md`'de gösterilir.

> Not (13 Aralık 2026, Faz 13b): Depoda yazılı bir proje planı yoktur; "Plan" sütunları depoya konmamış bir taslağa dayanır ve raporda kullanılmaz. Raporun "planlanan" sütunu yalnız CLAUDE.md'nin git geçmişindeki iki faz listesine (`c612f47`, `f3d0599`) dayanır; diğer yerlerde "yazılı plan yok" yazılır.

## 1. Ana karşılaştırma tablosu

| # | Konu | Plan | Gerçekleşen | Neden / kayıt |
|---|---|---|---|---|
| 1 | Problem, girdi, çıktı | İngilizce sorgu → aday havuzundan ilk 10 Python fonksiyonu; yalnız fonksiyon düzeyi; eğitim / ince ayar yok | Aynı | — |
| 2 | Veri kaynağı | Hugging Face `code_search_net` (python); yedek: ham zip / parquet | Hugging Face'teki ham parquet dosyaları, sabit revizyon `bd0cf261…`, SHA-256 doğrulaması; `datasets` kütüphanesi ve yükleme betiği kullanılmadı | Güvenlik kuralları (5 Kasım yeniden başlangıç): uzak kod yok, her indirme sabitlenmiş |
| 3 | Veri alt kümesi | Hesaplama yükü nedeniyle CodeSearchNet'in bir alt kümesi; test havuzundan 1.000 sorgu | Filtrelenmiş valid ve test bölümlerinin tamamı; testte 19.647 fonksiyonun her biri sorgu | Kararlar günlüğü 30 Ekim: alt örneklem yok, benzerlikler parçalar hâlinde hesaplanır; donanım yeterli oldu |
| 4 | Ayar / seçim bölümü | Planda ayrı bir ayar bölümü yok; BM25 için varsayılan k1 = 1,5, b = 0,75 | Tüm ayar ve seçimler valid bölümünde yapıldı; test yalnız "FINAL TEST RUN" fazlarında açıldı | Kararlar günlüğü 30 Ekim; test kümesine tek bakış ilkesi |
| 5 | Sorgu çıkarımı | Docstring'in ilk paragrafı (ya da ilk cümlesi); `:param`, `Args:`, `Returns:` atılır | İlk paragraf; reST / epydoc / Google / numpy bölümleri, doctest, Doxygen `@brief` ve upstream `r"""` önek kalıntısı da temizlendi | Faz 2 incelemesi ve Faz 3 ilk denemesi (bkz. §3) |
| 6 | Docstring silme ve sızıntı | `ast` + düzenli ifade yedeği; 20 rastgele örnek elle kontrol | Aynı; ayrıca yalnız kaydın kendi docstring'i siliniyor, docstring'den hemen sonraki yalın dizgeler de siliniyor, sorgu–kod örtüşme istatistiği hesaplandı | Ayrıştırılamayan kod beklenenden az: valid %1,26, test %1,03 |
| 7 | Filtreler | < 3 sözcük, İngilizce olmayan, birebir kopya | Bunlara ek olarak "boş / kullanılamaz" ve "birden çok fonksiyonda aynı sorgu" filtreleri. Dil filtresi dil tespiti değil, Latin dışı yazı payı (> %15) | Yeni bağımlılık eklememek için (Kararlar günlüğü 5 Kasım). Latin alfabeli İngilizce dışı sorgular kalabiliyor (sınırlılık) |
| 8 | Havuz büyüklüğü deneyi | Aynı 1.000 sorgu 1.000 / 5.000 / ~22.000 fonksiyonluk havuzlarda | İç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647; her havuzun sorguları yalnız kendi fonksiyonlarından (1.000 / 5.000 / 19.647 sorgu); BM25 her havuzda yeniden dizinlendi | CLAUDE.md §3 kural 7: sorgunun doğru cevabı havuzda olmalı |
| 9 | BM25 | `rank_bm25` ya da `bm25s`; iki sözcükleme türü (basit, koda duyarlı) | Kendi numpy/scipy uygulamamız, `bm25s` ile çapraz kontrol; üç sözcükleme türü (a, b, c); k1/b ızgarası valid'de, b = 1,0'a kadar uzatıldı; seçilen ayar: (c), k1 = 1,5, b = 1,0 | Şeffaflık ve ders kitabı formülü; (b) ile (c)'yi ayırmak durak sözcük etkisini ayrıca gösteriyor |
| 10 | Vektör modelleri | sentence-transformers; all-MiniLM-L6-v2 + unixcoder-base ya da jina-embeddings-v2-base-code; seçim 4. haftada; büyük havuzda faiss | all-MiniLM-L6-v2 (sentence-transformers) ve UniXcoder (düz `transformers`, yalnız kodlayıcı kipi, ortalama havuzlama); jina çıkarıldı; faiss gerekmedi (numpy kaba kuvvet) | jina `trust_remote_code` istiyor (güvenlik kuralı). UniXcoder'ın main dalında yalnız pickle `.bin` vardı; Hub'ın safetensors dönüşüm revizyonu kullanıldı (ekip kararı 6 Kasım) |
| 11 | Girdi uzunluğu | Uzun fonksiyonlar 256–512 token sınırında kesilir; etkisi hata analizinde incelenecek | 512, 256 ve (ekip kararıyla eklenen) 128 denendi; ikisi için de 128 seçildi; kesilme etkisi ayrı bir tabloda (Tablo 7) ve hata kategorisi 5'te | 512 en kötü, 128 en iyi çıktı; 64 denenmedi (valid'e aşırı uyum riski, Kararlar günlüğü 6 Kasım) |
| 12 | Sızıntı riski | Model kartları incelenecek, raporda belirtilecek; 99 gerçek sorgu kontrol olacak | Yapıldı: her iki modelin eğitim verisinde CodeSearchNet var (UniXcoder için makaleden, Ek B). 99 sorguda ilgili fonksiyonların 222'si train bölümünden, yani kontrol sızıntıdan arınmış değil | `docs/model_notes.md`; `docs/real_queries.md` |
| 13 | Hibrit (isteğe bağlı) | Zaman kalırsa RRF; "ek deney" | Yapıldı: RRF (BM25 c + MiniLM), c ∈ {2; 10; 60} valid'de, c = 2, derinlik 100; testte tek değerlendirme | Faz 7 |
| 14 | Ölçütler | MRR@10, Recall@1/5/10; sorgu ve dizin süresi; bootstrap ya da eşleştirilmiş test | Aynı ölçütler; bootstrap %95 GA ve kesin McNemar ikisi birden; süreler valid'de ölçüldü (Tablo 16) | Test koşusu ikinci makinede yapıldığı için test süreleri karşılaştırılabilir değil |
| 15 | 99 gerçek sorgu (isteğe bağlı) | Etiketli fonksiyonlar havuza eklenir; nDCG@10 ya da ilk 10 oranı; eşleşme oranı raporlanır | Yapıldı: nDCG@10 ve Recall@10; eşleşme valid + test ile 119 / 2.079 satır (%5,7), train araması ile 1.109 / 2.079 (%53,3) | Düşük eşleşme nedeniyle train bölümü yalnız arama için kullanıldı (kayıtlı istisna, §4) |
| 16 | Hata analizi | Her yöntemin başarısızlarından 40'ar örnek; iki üye elle etiketler; 6 taslak kategori; 4–6 somut örnek | 3 grup × 40 = 120 örnek dışa aktarıldı, zaman nedeniyle 60'a (grup başına 20) indirildi; 7 kategori (6 + "diğer"); etiketler yapay zekâ ön etiketli, insan doğrulamalı; 6 somut örnek | Gruplar BM25 (c) – MiniLM karşılaştırmasına göre tanımlandı ("BM25'in kazanıp vektörün kaybettiği" fikri plandan) |
| 17 | Türkçe sorgular | Planda yok | Ek deney (Faz 8): 100 test sorgusu, Türkçe sürüm, çok dilli MiniLM eklendi; kurallar ölçümden önce kaydedildi | Konu ile ilgili ek soru: Türkçe arayan geliştirici |
| 18 | Arayüz (isteğe bağlı) | Streamlit arama arayüzü | Yapıldı: `app/demo.py`; yalnız valid havuzu ve localhost; kod düz metin, kişisel veri maskeli | Güvenlik kuralı 12; test bölümü demo için de kullanılmadı |
| 19 | Ortam | Python 3.11; gerekirse Google Colab GPU | Python 3.11; MacBook Air (MPS) ve ikinci makine (Windows, CPU) — Colab kullanılmadı | Küçük modeller ve gömme önbelleği yeterli oldu |
| 20 | Tekrarlanabilirlik | Sabit tohum, model adı / sürümü sonuç dosyasında; tek komutla yeniden üretim | Aynı + `requirements-lock.txt`, SHA-256 manifesti; makineler arası kontrol (işlenmiş veri bayt bayt aynı) ve temiz klondan `run_all --quick` | Faz 6 ve Faz 10 |
| 21 | Depo yapısı | Plandaki klasör ve modüller | Aynı yapı; ek modüller: `download_data.py`, `privacy.py`, `data_stats.py`, faz koşucuları, `real_queries.py`, Türkçe sorgu modülleri, `demo_search.py`, `report_pack.py` | CLAUDE.md §7 |
| 22 | Güvenlik kuralları | Planda yok (yalnız "veri depoya yüklenmeyecek") | 13 maddelik güvenlik kuralları (uzak kod yok, sabit revizyonlar, pickle yok, kişisel veri maskeleme, demo yalnız localhost); bağımlılık denetimi (`pip-audit`) | 5 Kasım yeniden başlangıç; Faz 10 denetimi (`docs/audit.md`) |
| 23 | İş bölümü | Kişi A: veri, BM25; Kişi B: vektör modelleri, değerlendirme, grafikler; ortak: hata analizi, README, arayüz, rapor | Günlüğe göre çoğu faz Yağmur Demirkaya tarafından yürütüldü; Toprak Tahir Omaç Faz 6 FINAL TEST RUN'ı (ikinci makine), istatistikleri ve şekilleri yaptı; Türkçe son düzeltme ve hata doğrulaması ikiye bölündü; her fazın çıktıları ekip tarafından GitHub dışında incelendi, GitHub'ın PR inceleme özelliği kullanılmadı | `PROJE_GUNLUGU.md` "Author" alanları; Ek A |
| 24 | Türkçe sorgular için çeviri-sonra-arama | Planda yok | Faz 12 (ek deney): aynı 100 Türkçe sorgu yerel opus-mt-tr-en modeliyle İngilizceye çevrildi, dondurulmuş yöntemlerle arandı; protokol önceden kaydedildi (commit `445ccdd`); demoya "Türkçe (çeviriyle)" seçeneği eklendi | Faz 8'in açık sorusu; `docs/translate_then_search.md`, Tablo 17–18 |

## 2. Takvim: planlanan ve gerçekleşen

| Hafta (plan) | Planlanan iş | Gerçekleşen (günlük tarihi) |
|---|---|---|
| 1 · 26 Eki–1 Kas | Ortam, depo, veri indirme, alan adları | 30 Ekim: Faz 0 kurulum. 5 Kasım: güvenlik kurallarıyla yeniden başlangıç |
| 2 · 2–8 Kas | Docstring ayıklama, sorgu üretimi, filtreler, havuzlar | 5 Kasım: Faz 1 (değerlendirme modülü), Faz 2 (veri), Faz 3 (hazırlık, sızıntı kontrolü) |
| 3 · 9–15 Kas | BM25 ve değerlendirme modülü | 6 Kasım: Faz 4 (BM25, valid) — plandan önce |
| 4 · 16–22 Kas | Model kartları, model seçimi, vektör araması | 6 Kasım: Faz 5 (vektör, valid) ve yapılandırmanın dondurulması — plandan önce. 17 Kasım: Faz 6 FINAL TEST RUN |
| 5 · 23–29 Kas | Havuz deneyi, grafikler, istatistik, (isteğe bağlı) 99 sorgu ve hibrit | 17 Kasım: havuz deneyi, istatistik, şekiller. 28 Kasım: Faz 7 (hibrit, 99 gerçek sorgu), Faz 8a (Türkçe sorgu dışa aktarımı). Ara hedef "29 Kasım'a kadar tüm sayısal sonuçlar" ana deneyler için tutturuldu |
| 6 · 30 Kas–6 Ara | Hata analizi | 7–9 Aralık: Faz 8 (Türkçe taslaklar, son düzeltme, 8b test koşusu). 9–10 Aralık: Faz 9 (hata analizi) — planın 6. haftasından sonra |
| 7 · 7–13 Ara | Arayüz, README, kod temizliği | 10 Aralık: Faz 10 (README, demo, güvenlik ve tekrar üretim denetimi), Faz 11 (bu rapor paketi) |
| 8 · 14–22 Ara | Rapor yazımı, PDF, teslim | 13 Aralık: Faz 12 (çeviri-sonra-arama; kod dondurulmadan önceki son kod değişikliği). Rapor yazımı yapılacak (son tarih 22 Aralık 2026, 23.59) |

## 3. Başarısız denemeler ve düzeltilen hatalar

| Faz | Ne oldu | Nasıl çözüldü |
|---|---|---|
| 0 | Makinede Python 3.11 yoktu; ilk ortam `uv` ile kuruldu, sonra Homebrew Python 3.11 ve standart `venv` ile yeniden kuruldu | 5 Kasım yeniden başlangıç |
| 0 | `.env.example` için izin istisnası Claude Code kurallarıyla ifade edilemedi (deny kuralları önce uygulanıyor) | Geniş `.env.*` yasağı tutuldu; dosya kabuktan oluşturuldu |
| 1 | `bm25s` robertson skoru bizimkinden farklı çıktı (D1: 0,3059 ve 0,6729) | Neden bulundu: `bm25s` (k1 + 1) çarpanını atlıyor, sıralama aynı; test bunu kayda geçiriyor |
| 2 | Python 2 işaretleyici düzenli ifadesi 5.359 ayrıştırılabilir fonksiyonu yanlışlıkla işaretledi (reST ters tırnakları, ondalık sayılar) | Desen düzeltildi; hatalı istatistik dosyası commit'ten önce silindi |
| 3 | İlk kuru koşuda 950 valid satırı "kullanılamaz" çıktı (Doxygen `@brief`, satır başındaki reST rolleri) | Ayrıştırma düzeltildi, 462'ye indi |
| 3 | Docstring'i fonksiyonun gövdesinin ortasında olan 21 / 22 satır | "Kullanılamaz" filtresine alındı (`ast_none`) |
| 3 | %30 dil kuralı, URL'deki Latin harfleri yüzünden bazı Çince sorguları tuttu | Ekip kararı: URL'ler çıkarıldı, eşik %15, yazı sistemi listesi |
| 4 | En iyi BM25 ayarı ızgaranın kenarında çıktı (b = 0,9) | Ekip kararıyla b = 1,0 eklendi (valid); b'nin üst sınırı |
| 5 | 512 token iki modelde de 256'dan kötü; en iyi değer yine ızgaranın kenarında | 128 eklendi; 64 denenmedi (gerekçe Kararlar günlüğünde) |
| 5 | Valid'de iki vektör modelinin sırası 256 ve 128 arasında değişti | Raporda "valid'de berabere" diye yazılacak |
| 6 | İlk şekillerde lejant ve etiket çakışması | Şekiller kayıtlı CSV'lerden yeniden çizildi (test ikinci kez değerlendirilmedi) |
| 6 | Windows'ta Store `python` taslağı bir komutu askıda bıraktı | Bir şey değişmeden durduruldu |
| 7 | URL eşleşmesi yalnız valid + test ile %5,7'de kaldı | Faz durduruldu, ekibe soruldu; karar: train yalnız arama için (§4) |
| 7 | Aynı (sorgu, fonksiyon) çiftine birden çok ve çelişen not | Ekip kararı: ortalama not (resmî `relevanceeval.py` gibi) |
| 7 | `CHOSEN_C` geçici olarak 60 yazılmıştı | Hiçbir şey çalışmadan `None`'a döndürüldü, seçimden sonra 2 yapıldı |
| 8 | "100 rows" mesajlı commit (ff423a4) hiçbir çeviri içermiyordu ve bir `query_en` hücresini yanlışlıkla değiştirmişti | Hücre geri alındı; markdown tabanlı son düzeltme akışı ve doğrulama betiği eklendi |
| 9a | İlk dışa aktarım günlüğünde sağlama toplamları yoktu | Çıktılar paylaşılmadan silindi, yeniden koşuldu (bayt bayt aynı) |
| 9b | İlk şekilde x ekseni etiketleri çakıştı | Etiketler sarıldı, yeniden üretildi (sayılar aynı) |
| 9b | Örnek seçimindeki eşitlik kuralı önce "sonradan eklendi" diye düzeltildi, sonra git geçmişi incelenince düzeltme geri çekildi | Her iki kayıt da günlükte (ekleme yapılan günlük); hiçbir sayıyı etkilemiyor |
| 10 | Playwright ile tarayıcı kontrolü yapılamadı (Chrome yok); geçici klon klasörü izin kuralları nedeniyle silinemedi | Streamlit `AppTest` ile kontrol edildi; klasör elle silinecek |
| 10 | `pip-audit` filelock 4.2.9'da 30 uyarı buldu | Ekip onayıyla 4.3.0'a yükseltildi; sonuçlar değişmedi |

## 4. Kayıtlı istisnalar ve yöntem değişiklikleri

| Konu | Kural / plan | Ne yapıldı | Ne zaman, kim karar verdi | Raporda nasıl yazılmalı |
|---|---|---|---|---|
| Train araması (Faz 7) | CLAUDE.md §2: train bölümü kullanılmaz, indirilmez | Train parquet'i sabit revizyonda geçici klasöre indirildi, SHA-256 doğrulandı, silindi; yalnız etiketli URL'lerle eşleşen 461 satır tutuldu | 28 Kasım, ekip kararı (eşleşme %5,7'de kalınca) | "Train bölümü yalnız etiketli fonksiyonları bulmak için kullanıldı; hiçbir şey eğitilmedi ya da ayarlanmadı." İlgili fonksiyonların çoğu train'den geldiği için sızıntı uyarısı |
| Docstring alıntıları (Faz 8) | §2: veri yeniden dağıtılmaz | Türkçe deneyin 100 sorgusu (kısa docstring alıntıları) depoya eklendi; her satırda fonksiyonun GitHub URL'si | 28 Kasım, ekip kararı | Tekrarlanabilirlik için kayıtlı istisna; alıntılar kaynak deponun lisansını korur |
| Türkçe çeviri yöntemi (Faz 8) | Faz 8a rehberi: yalnız elle çeviri, makine çevirisi / büyük dil modeli yok | Claude 100 taslak yazdı; Yağmur 1–50 (değişiklik yok), Toprak 51–100 (6 satır değişti) son düzeltmeyi yaptı | 7 Aralık (yöntem), 9 Aralık (iki kişi); hiçbir Faz 8 ölçütü yokken | "Yapay zekâ taslağı, insan son düzeltmesi"; 100 satırın 94'ü taslakla aynı (düzeltme yanlılığı); sorgular kod karışık |
| Hata analizi etiketleme (Faz 9) | Plan: iki üye bağımsız, elle; 9 Aralık tasarımı: kör iki etiketleyici ve kappa | Claude 60 örneğin hepsini ön etiketledi; Yağmur 30, Toprak 30 örneği doğruladı | 10 Aralık, zaman nedeniyle, hiçbir insan etiketi yokken | "Yapay zekâ ön etiketli, insan doğrulamalı"; uyum 55/60, kappa 0,895; çapalama yanlılığı |
| Test bölümü (Faz 12) | §2: test bölümü yalnız istemi "FINAL TEST RUN" içeren fazda | Faz 12 istemi bu ifadeyi içermiyordu; ön kayıt commit'inden sonra, koşmadan önce soruldu, Yağmur tek bir FINAL TEST RUN'a izin verdi | 13 Aralık, Yağmur | Ön kayıtlı tek test koşusu; hiçbir ayar seçilmedi |
| Hata analizi örneklemi (Faz 9) | Plan: 40'ar örnek | 120 dışa aktarıldı, 60'ı etiketlendi (grup başına tohumlu çekiliş sırasındaki ilk 20) | 9–10 Aralık, etiketlemeden önce | Sonuçlar eğilim olarak |
| Hata analizi dosyaları | — | Tam üçüncü taraf kodu içeren `results/error_analysis.csv` ve `_cases.md` depoya eklenmedi; yalnız SHA-256 kayıtlı | 9 Aralık, ekip kararı | Depo herkese açılacağı için |
| Test bölümüne erişim | §2: test yalnız "FINAL TEST RUN" fazında | Faz 6 (ana sonuçlar), Faz 7 (hibrit + gerçek sorgular) ve Faz 8b (Türkçe) yetkili FINAL TEST RUN'lardı; Faz 9 kayıtlı test sıralarını yalnız okudu | Her fazın isteminde | Test sonuçları hiçbir ayarı değiştirmedi |
| UniXcoder ağırlıkları | Kural 4: önce safetensors, gerekirse Hub'ın dönüşüm revizyonu | SFconvertbot dönüşümü `558aa506` (`refs/pr/8`) kullanıldı; model kartındaki örnek benzerlikler birebir üretildi | 6 Kasım, ekip kararı | Kural kapsamında; istisna değil ama raporda belirtilmeli |
