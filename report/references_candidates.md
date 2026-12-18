# Kaynak adayları (Faz 13d) — DOĞRULANMADI

Bu eserler bölüm 1.1'i ("Literatür ve boşluk") güçlendirebilir, ancak `report/references.md`'de yoktur ve ekip tarafından doğrulanmamıştır. **Raporda atıf yapılmamıştır**; 1.1 metni bunlar olmadan da tutarlıdır. Künyeler Claude'un bilgisinden yazılmıştır: yazarlar, sayfa, cilt ve DOI yayıncı sayfasından ya da DOI kaydından kontrol edilmelidir. Doğrulanan bir eser `report/references.md`'ye `### anahtar | etiket | verified` biçiminde taşınır, ardından metne `{{cite:anahtar}}` eklenir ve KAYNAKLAR'a `{{ref:anahtar}}` alfabetik sırada konur (`python -m report.check_numbers` (d) denetler).

| Önerilen anahtar | Künye (doğrulanacak) | Önerilen yer (1.1) |
|---|---|---|
| grazia2023 | Grazia, L. D., Pradel, M. 2023. "Code search: A survey of techniques for finding code", ACM Computing Surveys, 55(11), Article 220. DOI: 10.1145/3565971. | Kod arama literatürünün genel çerçevesi; sözcük uyuşmazlığının alan için temel güçlük olduğu cümlesi |
| gu2018 | Gu, X., Zhang, H., Kim, S. 2018. "Deep code search", Proceedings of the 40th International Conference on Software Engineering (ICSE 2018), 933–944. DOI: 10.1145/3180155.3180167. | Sorgu ve kodu ortak bir vektör uzayına gömen ilk derin kod arama çalışmalarından biri |
| karpukhin2020 | Karpukhin, V., Oğuz, B., Min, S., Lewis, P., Wu, L., Edunov, S., Chen, D., Yih, W.-t. 2020. "Dense passage retrieval for open-domain question answering", Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP), 6769–6781. DOI: 10.18653/v1/2020.emnlp-main.550. | Yoğun vektör tabanlı erişimin metin erişiminde BM25'e karşı genel kanıtı |
| lin2021 | Lin, J., Nogueira, R., Yates, A. 2021. Pretrained Transformers for Text Ranking: BERT and Beyond. Synthesis Lectures on Human Language Technologies, Morgan & Claypool. DOI: 10.2200/S01123ED1V01Y202108HLT053. | Önceden eğitilmiş modellerle sıralama ve yoğun erişim üzerine kapsamlı derleme |

Notlar:

- DOI'ler özellikle kontrol edilmelidir (lin2021 kitabı sonradan Springer'da yeniden basılmıştır; hangi DOI'nin kullanılacağı ekip kararıdır).
- Eklenirse 1.1'deki "Bu çalışma yeni bir yöntem önermek yerine …" cümlesinden önce tek bir cümleyle anılması yeterlidir; bölüm 2'de değişiklik gerekmez.
