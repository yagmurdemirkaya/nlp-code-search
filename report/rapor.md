<!--
Rapor kaynağı (Faz 13a iskeleti). Metin henüz yazılmadı; köşeli parantezler yer tutucudur.
Kurallar: her sayı {{num:<id>}} biçiminde report/numbers.yaml'dan gelir; çıplak rakam yazılmaz
(yıllar, bölüm numaraları, "Tablo n", "Şekil n" ve allowlist hariç). Denetim:
python -m report.check_numbers ; derleme: python -m report.build_report
Atıflar: metinde {{cite:anahtar}} / {{citet:anahtar}}, KAYNAKLAR'da her girdi ayrı paragrafta
{{ref:anahtar}} (anahtarlar report/references.md); atıf yapılan her eser listede, listedeki her
eser metinde olmalı; liste alfabetik.
Bölüm planı: report/outline.md. Resmî başlıklar şablondaki gibi kalır; 2.8 ve 2.9 eklendi.
-->

# [Rapor başlığı] {.center}

# ÖZET (25–450 kelime)

[Özet metni.]

**Anahtar Kelimeler:** [anahtar kelime; anahtar kelime; …]

# 1.1 KONUNUN ÖNEMİ VE ARAŞTIRMA ÖNERİSİNİN BİLİMSEL NİTELİĞİ

**[Kalın paragraf başlığı].** [Paragraf metni.]

# 1.2 AMAÇ VE HEDEFLER

[Paragraf metni.]

**Hedef 1:** [Hedef metni.]

# 2. YÖNTEM

## 2.1 Problem Tanımı, Kapsam ve Araştırma Soruları

[Paragraf metni.]

## 2.2 Veri ve Önişleme

[Paragraf metni. Biçim örneği: CodeSearchNet verisi {{cite:husain2019}}.]

## 2.3 Erişim Yöntemleri

[Paragraf metni.]

## 2.4 Deney Düzeni, Ölçütler ve İstatistiksel Karşılaştırma

[Paragraf metni.] Faz 8b'nin değerlendirme kuralları herhangi bir ölçümden önce, Faz 8a örneklemesiyle aynı commit'te kaydedildi ({{num:git.commit.2136a3c}}); Faz 12'nin protokolü ayrıca tek başına commit edildi ({{num:git.commit.445ccdd}}).

## 2.5 Doğrulama Bölümünde Ayar Seçimi

[Paragraf metni.]

## 2.6 Ek Deneyler

[Paragraf metni.]

## 2.7 Tekrarlanabilirlik, Güvenlik ve Etik

[Paragraf metni.]

## 2.8 Bulgular

[Tablo öncesi açıklama. Aşağıdaki tablo ve şekil yalnız biçim denetimi içindir.]

| Yöntem | MRR@10 | Recall@1 | Recall@5 | Recall@10 |
|---|---|---|---|---|
| BM25 (a) | {{num:test.full.bm25_a.mrr10}} | {{num:test.full.bm25_a.r1}} | {{num:test.full.bm25_a.r5}} | {{num:test.full.bm25_a.r10}} |
| BM25 (c) | {{num:test.full.bm25_c.mrr10}} | {{num:test.full.bm25_c.r1}} | {{num:test.full.bm25_c.r5}} | {{num:test.full.bm25_c.r10}} |
| MiniLM | {{num:test.full.minilm.mrr10}} | {{num:test.full.minilm.r1}} | {{num:test.full.minilm.r5}} | {{num:test.full.minilm.r10}} |
| UniXcoder | {{num:test.full.unixcoder.mrr10}} | {{num:test.full.unixcoder.r1}} | {{num:test.full.unixcoder.r5}} | {{num:test.full.unixcoder.r10}} |
| Hibrit (RRF) | {{num:test.full.hybrid.mrr10}} | {{num:test.full.hybrid.r1}} | {{num:test.full.hybrid.r5}} | {{num:test.full.hybrid.r10}} |

Tablo 4. [Test bölümü, tam havuz ({{num:test.n_queries}} sorgu): yöntemlerin sonuçları — biçim örneği.]

![Şekil 1. [Test bölümünde yöntemlerin ölçütleri — biçim örneği.]](docs/report_pack/figures/sekil_01_test_yontemler.png)

## 2.9 Tartışma ve Sınırlılıklar

[Paragraf metni.]

# 3. PROJE YÖNETİMİ

## 3.1 Çalışma Takvimi

[Tablo öncesi açıklama.]

## 3.2 Risk Yönetimi

[Paragraf veya tablo.]

## 3.3 Araştırma Olanakları

[Paragraf veya tablo.]

# 4. ARAŞTIRMA ÖNERİSİNİN YAYGIN ETKİSİ

[Paragraf veya tablo.]

# 5. BELİRTMEK İSTEDİĞİNİZ DİĞER KONULAR

[Paragraf metni.]

## Görseller

[Görsel ve Small Note açıklaması.]

# 6. EKLER

[Paragraf metni.]

# KAYNAKLAR

{{ref:husain2019}}
