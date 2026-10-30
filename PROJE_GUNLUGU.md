# Proje Günlüğü — Doğal Dille Kod Arama

NLP dönem projesi (Afyon Kocatepe Üniversitesi). Her aşamanın sonunda bu dosyaya yapılanlar, sonuçlar/kararlar ve sorunlar (başarısız denemeler ve plandan sapmalar dahil) yazılır.

## 2026-10-30 — Aşama 0: Kurulum

**Yazar:** yagmurdemirkaya

**Yapılanlar**
- `CLAUDE.md`, `.gitignore`, `requirements.txt` ve `README.md` oluşturuldu.
- Klasör yapısı kuruldu; `src/` altındaki modüller yalnızca açıklama satırı (docstring) içeren boş dosyalar olarak eklendi. Veri işleme, arama veya değerlendirme kodu yazılmadı.
- `.venv` içinde Python 3.11.16 sanal ortamı oluşturuldu ve bağımlılıklar kuruldu.
- Git deposu başlatıldı, ilk commit atıldı.

**Sonuçlar / kararlar**
- Sürümler: numpy 2.4.6, scipy 1.17.1, pandas 3.1.0, datasets 5.1.0, huggingface_hub 2.4.0, torch 2.15.0, transformers 5.22.1, sentence-transformers 6.2.0, bm25s 0.3.16, matplotlib 3.11.2, tqdm 4.70.1, pytest 9.2.0.
- 12 paketin tamamı sorunsuz içe aktarıldı; `uv pip check` uyumsuzluk bulmadı.
- Torch MPS kullanılabilir durumda; MPS üzerinde basit bir tensör işlemi doğru sonuç verdi.

**Sorunlar / plandan sapmalar**
- Makinede Python 3.11 yüklü değildi (sistem Python'u 3.9.6). Python 3.11 `uv` ile indirildi ve sanal ortam `uv venv` ile oluşturuldu; bu nedenle `.venv` içinde `pip` yoktur, paketler `uv pip` ile kurulur.
- `requirements.txt` yalnızca doğrudan bağımlılıkları sabitler; dolaylı bağımlılıkların sürümleri sabit değildir.
- `pytest` çalıştırıldı ancak henüz test olmadığı için hiçbir test koşmadı.
- `CLAUDE.md` birebir istenen içerikle oluşturulduğu için "Phase status" bölümündeki Aşama 0 kutusu işaretlenmedi.
- Veri indirilmedi; `datasets` 5.x ile CodeSearchNet'in yüklenip yüklenemediği Aşama 1'de sınanacak.
