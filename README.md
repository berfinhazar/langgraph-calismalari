# LangGraph Çalışmaları

LangGraph öğrenirken derslerle birlikte yaptığım uygulamalar. Her klasör, derste anlatılan kavramı çalışan bir projeye dönüştürüyor; kod İngilizce, açıklamalar Türkçe.

## Kurs uygulamaları

| # | Proje | Ne öğretiyor |
| --- | --- | --- |
| 01 | [Temel ajan](kurs-uygulamalari/01-temel-ajan) | Model ve araç çağrısı döngüsü: bir ajanın en küçük hâli |
| 02 | [İade onayı](kurs-uygulamalari/02-iade-onayi) | İnsan onayı, SQLite ile durum kaydı ve kaldığı yerden devam etme |
| 03 | [Yansıma ajanı](kurs-uygulamalari/03-yansima-ajani) | Üretim + eleştiri düğümleri, koşullu kenar ve döngü |
| 04 | [Reflexion ajanı](kurs-uygulamalari/04-reflexion-ajani) | Yapılandırılmış çıktı, Tavily web araması, kaynaklı revizyon döngüsü |
| 05 | [İnsan döngüsü ve kalıcılık](kurs-uygulamalari/05-insan-dongude-kalicilik) | `interrupt` ile insan girdisi, `Command` ile devam ve InMemory/SQLite checkpoint |

Dersler sırayla ilerliyor: 01'de araç döngüsü, 02'de kesintiye uğrayabilen grafik, 03'te kendini eleştiren grafik, 04'te eleştiriye araştırma ekleyen grafik.

## Uygulama projeleri

Derslerdeki kavramları bir araya getiren daha kapsamlı çalışmalar için ayrılan klasör.

## Çalıştırma

Gerekenler: **Python 3.13 veya üzeri** ve **uv** ([kurulum](https://docs.astral.sh/uv/)).

Her ders kendi bağımsız projesidir:

```bash
cd kurs-uygulamalari/03-yansima-ajani
uv sync
uv run main.py
```

Dersin klasöründeki `.env` dosyasına kendi API anahtarını gir (çoğu ders `OPENAI_API_KEY` ister, 04 ayrıca `TAVILY_API_KEY` ister). Ayrıntılar için ilgili dersin README dosyasına bak.

## Notlar

- **API anahtarları:** `.env` dosyaları `.gitignore` ile depo dışında tutulur. Anahtar asla koda veya README'ye yazılmaz.
- **exFAT sürücü:** Proje exFAT biçimli bir diskte duruyorsa `uv sync` macOS `._` meta dosyaları yüzünden hata verebilir. Her dersin README'sindeki "exFAT disk notu" bölümünde çözümü var.
- **Kaynak:** Ders uygulamalarındaki kod [Eden Marco'nun LangGraph kurs deposundan](https://github.com/emarco177/langgraph-course) alınmıştır. Lisans metni [LICENSE](LICENSE) dosyasındadır.
