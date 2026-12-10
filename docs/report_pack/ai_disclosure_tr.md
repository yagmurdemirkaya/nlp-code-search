# Üretken Yapay Zekâ Kullanım Beyanı

Bu metin, CLAUDE.md §8'deki ve Kararlar günlüğündeki (10 Aralık 2026) beyanın Türkçe karşılığıdır. Rapora "Ek B" olarak olduğu gibi ya da kısaltılarak eklenebilir. Kısaltılırsa, aşağıdaki "Kısa beyan" paragrafının anlamı korunmalıdır.

## Kısa beyan (rapor ve README için)

Bu projede kod **ve belge taslakları** (`docs/` klasörü, proje günlüğü `PROJE_GUNLUGU.md`, `docs/error_analysis.md` §7'deki taslak hata analizi yorumu ve `docs/report_pack/` altındaki rapor paketi), Türkçe sorgu taslakları ve hata analizi ön etiketleri Claude Code (Anthropic) yardımıyla üretildi. Tasarım kararları, doğrulama, son düzeltme ve tüm metinlerin son okuması ekip (Yağmur Demirkaya, Toprak Tahir Omaç) tarafından yapıldı.

## Ayrıntılı beyan

1. **Kod.** `src/`, `tests/` ve `app/` altındaki kod Claude Code yardımıyla yazıldı. Her fazdaki kurallar (sabit deney kuralları, güvenlik kuralları, seçim kuralları) ekip tarafından konuldu ve CLAUDE.md'de kayıtlıdır. Kod testlerle (`pytest`) ve her fazın sonundaki insan doğrulama listesiyle kontrol edildi; birleştirme (merge) kararları ekibe aittir.
2. **Belge taslakları.** `docs/` altındaki belgeler, proje günlüğü, `docs/error_analysis.md` §7'deki yorum ve bu rapor paketi (`report_outline_tr.md`, `planned_vs_actual.md`, `references.md`, bu beyan, tablolar, şekil başlıkları) Claude Code ile taslak olarak hazırlandı. Ekip bu taslakları okuyup düzeltir. Raporun nihai metni ekip tarafından yazılır ve kontrol edilir.
3. **Türkçe sorgular (Faz 8).** 100 test sorgusunun Türkçe sürümleri **yapay zekâ taslağı + insan son düzeltmesi** yöntemiyle hazırlandı. Taslakları Claude yazdı. 1–50. satırları Yağmur Demirkaya, 51–100. satırları Toprak Tahir Omaç okudu ve düzeltti. 100 satırın 94'ü taslakla aynı kaldı, 6'sı değiştirildi. Bu nedenle Türkçe deney, bağımsız olarak insan tarafından yazılmış sorguları değil, bir anadil konuşurunun kabul ettiği yapay zekâ taslaklarını ölçer.
4. **Hata analizi etiketleri (Faz 9).** 60 başarısızlık örneğinin hepsi önce Claude tarafından etiketlendi. Ardından her ekip üyesi 30 örneği doğruladı (Yağmur 30, Toprak 30). Son etiketlerin Claude etiketleriyle uyumu 55/60, Cohen's kappa 0,895. Doğrulayıcılar yapay zekâ etiketini önce gördü (çapalama yanlılığı); bu nedenle uyum, bağımsız iki insan arasındaki uyumun üst sınırı gibi okunmalıdır.
5. **Yapay zekâ kullanılmayan işler.** Deney tasarımı ve seçim kuralları, model ve veri seçimi, tüm onaylar (bağımlılık değişiklikleri, istisnalar), Türkçe sorguların son düzeltmesi, hata etiketlerinin doğrulanması ve sonuçların yorumlanmasına ilişkin son karar ekibe aittir. Sonuç dosyalarındaki sayılar yapay zekâ tarafından yazılmadı; kayıtlı betiklerin çıktısıdır ve `numbers_check.md` ile kaynağına bağlanır.
6. **Sonuçlara etkisi.** Yapay zekâ hiçbir ölçütü elle değiştirmedi; tüm sayılar `results/` altındaki dosyalardan gelir ve `python -m src.run_all` ile yeniden üretilebilir. Türkçe sorgular ve hata etiketleri ise doğrudan yapay zekâ çıktısından etkilenir (madde 3 ve 4); rapor bunu sınırlılık olarak belirtir.

> Ekip notu: Raporun nihai metni yazılırken de yapay zekâ yardımı kullanılırsa, bu beyana "rapor metninin taslakları" ifadesi eklenmelidir. Beyan CLAUDE.md §8 ve README ile aynı kalmalıdır.
