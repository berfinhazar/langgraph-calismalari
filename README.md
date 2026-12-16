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
| 06 | [Agentic RAG](kurs-uygulamalari/06-agentic-rag) | Belge değerlendirme, web araması ve yanıtı kendi kendine denetleyen RAG grafiği |
| 07 | [ReAct ajanı](kurs-uygulamalari/07-react-agent) | Modelin araç seçtiği, sonucu işlediği ve gerekirse döngüyü sürdürdüğü ajan |
| 08 | [Eşzamanlı yürütme](kurs-uygulamalari/08-eszamanli-yurutme) | Paralel düğümler, kolları birleştirme ve koşullu dallanma |
| 09 | [İnsan döngüsü ve kalıcılık](kurs-uygulamalari/09-insan-dongusu) | `interrupt`, `Command` ve SQLite checkpoint’leriyle insan geri bildirimi |

İlk dersler temel araç ve durum akışlarını kurar. 06'da RAG grafiği belgeleri değerlendirip gerektiğinde web aramasına yönelir; 07'de ReAct ajanı araç çağrılarını LangGraph döngüsünde yürütür.

## Uygulama projeleri

Derslerdeki kavramları bir araya getiren daha kapsamlı çalışmalar için ayrılan klasör.

## Çalıştırma

Her ders bağımsız bir projedir. Projelerin Python sürümü, paket yöneticisi ve API anahtarları farklı olabilir; kurulum ve çalıştırma adımları için ilgili klasörün README dosyasına bak.

Örneğin `uv` kullanan bir dersi çalıştırmak için:

```bash
cd kurs-uygulamalari/05-insan-dongude-kalicilik
uv sync
uv run main.py memory
```

07 numaralı ReAct projesi Poetry kullanır; komutları kendi README dosyasında yer alır.

## Notlar

- **API anahtarları:** `.env` dosyaları `.gitignore` ile depo dışında tutulur. Anahtarı asla koda veya README'ye yazma.
- **exFAT sürücü:** Proje exFAT biçimli bir diskte duruyorsa macOS `._` meta dosyaları `uv sync` sırasında sorun çıkarabilir. Her dersin README'sindeki "exFAT disk notu" bölümünde çözüm bulunur.
- **Kaynak:** Ders uygulamalarındaki kod [Eden Marco'nun LangGraph kurs deposundan](https://github.com/emarco177/langgraph-course) alınmıştır. Lisans metni [LICENSE](LICENSE) dosyasındadır.
