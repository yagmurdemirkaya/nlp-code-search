# Rapor paketi (Faz 11; Faz 12 tabloları 17–18)

Rapor başlığı: **Doğal Dille Kod Arama: BM25 ve Hazır Vektör Modellerinin CodeSearchNet Python Verisinde Karşılaştırılması**

Bu klasör, TÜBİTAK 2209-A formatındaki Türkçe raporun hammaddesidir. Faz 11'de yeni deney yapılmadı; Tablo 17–18 Faz 12 (çeviri-sonra-arama) deneyinden gelir. Tüm sayılar `results/` altındaki kayıtlı sonuç dosyalarından okundu.

## Dosyalar

- `report_outline_tr.md`: rapor bölüm planı (madde işaretleri; metin sonra yazılacak).
- `planned_vs_actual.md`: planlanan ve gerçekleşen işler (26 Ekim 2026 planına göre).
- `references.md`: kaynakça (tek biçim).
- `ai_disclosure_tr.md`: üretken yapay zekâ kullanım beyanı.
- `numbers_check.md`: paketteki her sayının kaynağı ve tutarlılık denetimleri (İngilizce, otomatik üretilir).
- `tables/`: tablolar (CSV: ham değerler, nokta ondalık; MD: Türkçe biçim ve taslak başlık).
- `figures/`: şekiller (300 dpi PNG, Türkçe etiketler).

Bu dosya, `tables/`, `figures/` ve `numbers_check.md`, `python -m src.report_pack` ile yeniden üretilir. Diğer dört dosya elle yazılmıştır ve betik onlara dokunmaz.

Sayı biçimi: Markdown tablolarda ve şekillerde Türkçe biçim kullanıldı (0,5277; 19.647; %53,3). CSV dosyaları ham değerleri (nokta ondalık) içerir.

## Tablolar (taslak başlıklar)

- **Tablo 1** (`tables/tablo_01_veri_filtreleri.md`, `.csv`): CodeSearchNet Python doğrulama (valid) ve test bölümlerinde filtreleme adımları: her adımda çıkarılan ve kalan fonksiyon sayısı (filtre sırası CLAUDE.md §3 kural 3).
- **Tablo 2** (`tables/tablo_02_valid_secim.md`, `.csv`): Doğrulama (valid) bölümünde ayar seçimi, tam havuz (19.791 sorgu). Seçim kuralı her deneyden önce sabitlendi: en yüksek valid MRR@10. Test bölümü seçimde hiç kullanılmadı.
- **Tablo 3** (`tables/tablo_03_final_test.md`, `.csv`): Test bölümü, tam havuz (19.647 sorgu ve aday): son yapılandırmaların sonuçları (FINAL TEST RUN). Hibrit c = 2 yalnız valid üzerinde seçildi.
- **Tablo 4** (`tables/tablo_04_eslestirilmis_karsilastirmalar.md`, `.csv`): Test, tam havuz: yöntem çiftleri arasındaki eşleştirilmiş karşılaştırmalar (A − B). ΔMRR@10 için yüzdelik bootstrap %95 güven aralığı (1.000 yeniden örnekleme, tohum 42); Recall@10 isabetleri için kesin McNemar testi.
- **Tablo 5** (`tables/tablo_05_havuz_buyuklugu.md`, `.csv`): Havuz büyüklüğü deneyi (test): iç içe havuzlar 1.000 ⊂ 5.000 ⊂ 19.647 (tohum 42). Bir havuzun sorguları yalnız o havuzdaki fonksiyonlardan gelir.
- **Tablo 6** (`tables/tablo_06_uzunluk_dilimleri.md`, `.csv`): Test, tam havuz: sorgu uzunluğu (boşlukla ayrılmış sözcük) ve kod uzunluğu (boş olmayan satır, docstring'i silinmiş kod) dörde bölünmüş dilimlerine göre MRR@10. Betimleyici analiz; dilim kuralı test koşusundan önce sabitlendi.
- **Tablo 7** (`tables/tablo_07_kesilme.md`, `.csv`): Test, tam havuz: 128 token sınırında kesilen ve kesilmeyen belgelerde başarı. BM25 (c) hiç kesilmez; aynı bölmede kontrol olarak verilmiştir.
- **Tablo 8** (`tables/tablo_08_gercek_sorgular_kurulum.md`, `.csv`): 99 gerçek sorgu (CodeSearchNet insan etiketleri): eşleştirme ve değerlendirme kapsamı.
- **Tablo 9** (`tables/tablo_09_gercek_sorgular.md`, `.csv`): 99 gerçek sorgu: nDCG@10 (kazanç 2^g − 1, etiketsiz fonksiyon = 0) ve Recall@10 (ilgili = ortalama not g ≥ 2). Ek sütunlar: yalnız etiketli sonuçlarla nDCG@10 ve ilk 10'daki ortalama etiketli sonuç sayısı.
- **Tablo 10** (`tables/tablo_10_gercek_sorgular_karsilastirma.md`, `.csv`): 99 gerçek sorgu: eşleştirilmiş bootstrap karşılaştırmaları (A − B; %95 GA, 1.000 yeniden örnekleme, tohum 42). n = 95 (nDCG@10) ve 88 (Recall@10): eğilim olarak okunmalıdır.
- **Tablo 11** (`tables/tablo_11_turkce_sorgular.md`, `.csv`): Türkçe sorgular (test, tam havuz 19.647 aday; aynı 100 sorgu İngilizce (EN) ve Türkçe (TR)). Türkçe sorgular yapay zekâ taslağı + insan son düzeltmesi, kod karışık (İngilizce teknik terimler korundu). n = 100: eğilim olarak okunmalıdır.
- **Tablo 12** (`tables/tablo_12_turkce_sorgular_karsilastirma.md`, `.csv`): Türkçe sorgular: önceden kaydedilmiş eşleştirilmiş bootstrap karşılaştırmaları (A − B; %95 GA, 1.000 yeniden örnekleme, tohum 42; n = 100).
- **Tablo 13** (`tables/tablo_13_hata_kategorileri.md`, `.csv`): Hata analizi: 60 başarısızlık örneğinin (grup başına 20) son kategori dağılımı. Etiketler yapay zekâ ön etiketli, insan doğrulamalı. n = 60: eğilim olarak okunmalıdır; "Tümü" sütunu üç grubu eşit ağırlıklandırır.
- **Tablo 14** (`tables/tablo_14_hata_etiket_uyumu.md`, `.csv`): Hata analizi: Claude ön etiketleri ile insan doğrulamasından sonraki son etiketlerin uyumu. Doğrulayıcılar yapay zekâ etiketini önce gördü (çapalama yanlılığı); bu oranlar bağımsız iki insan arasındaki uyumun üst sınırı gibi okunmalıdır.
- **Tablo 15** (`tables/tablo_15_hata_karisiklik_matrisi.md`, `.csv`): Hata analizi: Claude ön etiketi (satır) ile son etiket (sütun) karışıklık matrisi, 60 örnek. Köşegen dışı 5 hücre doğrulayıcıların değiştirdiği etiketlerdir.
- **Tablo 16** (`tables/tablo_16_sureler.md`, `.csv`): Süreler (valid, tam havuz 19.791 fonksiyon; MacBook Air, Apple Silicon; BM25 CPU, vektör modelleri torch MPS). Tek sorgu = 1.000 rastgele sorgunun ortalaması.
- **Tablo 17** (`tables/tablo_17_ceviri_sonra_arama.md`, `.csv`): Çeviri-sonra-arama (Faz 12; test, tam havuz 19.647 aday; Faz 8'in aynı 100 sorgusu). TR→EN: Türkçe sorgu opus-mt-tr-en ile yerelde İngilizceye çevrildi (açgözlü kod çözme), sonra dondurulmuş İngilizce yöntemlerle arandı. Protokol önceden kaydedildi; n = 100: eğilim olarak okunmalıdır.
- **Tablo 18** (`tables/tablo_18_ceviri_sonra_arama_karsilastirma.md`, `.csv`): Çeviri-sonra-arama: önceden kaydedilmiş eşleştirilmiş karşılaştırmalar (A − B; bootstrap %95 GA, 1.000 yeniden örnekleme, tohum 42; McNemar tam testi, ilk 10 isabeti; n = 100) ve kapanan açık = (TR→EN − TR) / (EN − TR).

## Şekiller (taslak başlıklar)

- **Şekil 1** (`figures/sekil_01_test_yontemler.png`; veri: Tablo 3): Test bölümü, tam havuz (19.647 sorgu): beş yöntemin MRR@10, Recall@1, Recall@5 ve Recall@10 değerleri. Vektör modelleri ve hibrit, ayarlanmış BM25'ten (c) belirgin biçimde yüksektir; hibritin kazancı en çok Recall@5 ve Recall@10'dadır.
- **Şekil 2** (`figures/sekil_02_havuz_buyuklugu.png`; veri: Tablo 5): Havuz büyüklüğüne göre MRR@10 (test; 1.000, 5.000 ve 19.647 fonksiyonluk iç içe havuzlar, logaritmik x ekseni; y ekseni 0,2'den başlar). Havuz büyüdükçe tüm yöntemler düşer; yöntemlerin sırası her havuzda aynıdır.
- **Şekil 3** (`figures/sekil_03_uzunluk_dilimleri.png`; veri: Tablo 6): Sorgu uzunluğu (sol) ve kod uzunluğu (sağ) dörde bölünmüş dilimlerine göre MRR@10 (test, tam havuz). Betimleyici; dilimler test havuzunun çeyrekleridir.
- **Şekil 4** (`figures/sekil_04_kesilme.png`; veri: Tablo 7): 128 token sınırında belgesi kesilen ve kesilmeyen sorgularda Recall@10 (test, tam havuz). Sol: MiniLM'in sözcükleyicisine göre bölme; sağ: UniXcoder'ınkine göre. BM25 (c) hiç kesilmediği için aynı bölmede kontrol olarak gösterilir.
- **Şekil 5** (`figures/sekil_05_gercek_sorgular.png`; veri: Tablo 9): 99 gerçek sorgu (CodeSearchNet insan etiketleri): nDCG@10 (n = 95) ve Recall@10 (n = 88). Etiketsiz sonuçlar ilgisiz sayıldı; etiketlerin yalnız %53,3'ü bir fonksiyonla eşleşti. Ek kontrol olarak okunmalıdır.
- **Şekil 6** (`figures/sekil_06_turkce_sorgular.png`; veri: Tablo 11): Aynı 100 test sorgusunun İngilizce (EN) ve Türkçe (TR) sürümlerinde MRR@10 (tam havuz, 19.647 aday). Türkçe sorgular yapay zekâ taslağı + insan son düzeltmesi ve kod karışıktır. n = 100: eğilim olarak okunmalıdır.
- **Şekil 7** (`figures/sekil_07_hata_kategorileri.png`; veri: Tablo 13): Hata analizi: başarısızlık grubuna göre son hata kategorileri (grup başına 20 örnek; yapay zekâ ön etiketli, insan doğrulamalı). n = 60: eğilim olarak okunmalıdır.

Not: Faz 6 ve Faz 9b'nin özgün (İngilizce etiketli) şekilleri `results/` altında duruyor (`20261117_160327_final_test_fig_*.png`, `20261210_141203_error_analysis_fig_categories_by_group.png`). Bu paketteki şekiller aynı değerlerden Türkçe etiketlerle yeniden çizildi; hibrit yöntem, gerçek sorgular ve Türkçe sorgular için şekiller yenidir.
