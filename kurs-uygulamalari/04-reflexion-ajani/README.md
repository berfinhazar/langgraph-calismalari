# Reflexion Ajanı

LangGraph ile **Reflexion** ajanı: ilk cevabı yazar, kendini eleştirir, eleştiriye göre web'de arama yapar ve cevabı kaynaklı olarak yeniden yazar. Bu döngü belirli bir tura kadar sürer.

```
__start__ → draft → execute_tools → revise ─┬─> execute_tools (döngü)
                                            └─> __end__
```

Reflection (03) ile farkı: burada ajan **dışarıdan gerçek zamanlı veri** çekiyor. Yani cevap, modelin hafızasındaki bilgiye değil, Tavily'den gelen güncel sonuçlara dayanıyor ve kaynak numaralarıyla alıntılanıyor.

## Akış

1. **`draft`** — `first_responder` çalışır. Tek bir araç çağrısı döndürür: `answer` (≈250 kelime), `reflection` (eksik / gereksiz bilgi eleştirisi), `search_queries` (1-3 arama sorgusu).
2. **`execute_tools`** — `ToolNode` durumdaki `tool_calls`'a bakar, `run_queries` fonksiyonunu çağırır. Tavily sorguları **paralel** çalıştırır (`batch`). Sonuçlar `ToolMessage` olarak duruma eklenir.
3. **`revise`** — `revisor` çalışır. Önceki cevabı, eleştiriyi ve arama sonuçlarını görür; yeni kaynaklı cevabı + yeni eleştiriyi + yeni arama sorgularını üretir.
4. **`event_loop`** — koşullu kenar. `ToolMessage` sayısı `MAX_ITERATIONS`'ı geçtiyse `END`, geçmediyse yeniden `execute_tools`.

## Bu dersteki kritik noktalar

- **Yapılandırılmış çıktı:** `AnswerQuestion` / `ReviseAnswer` Pydantic sınıfları modele *araç* olarak veriliyor. `tool_choice="AnswerQuestion"` ile model bu aracı çağırmak zorunda; böylece serbest metin değil, tam istediğimiz alanlara sahip bir nesne dönüyor. Hiçbir şey gerçekten "çalıştırılmıyor" — çağrının kendisi cevap.
- **Alan açıklamaları prompt'tur:** `Field(description=...)` metinleri de modele gider. `schemas.py` bu yüzden sadece tip tanımı değil, aynı zamanda komuttur.
- **`partial` ile prompt yeniden kullanımı:** `actor_prompt_template` tek; `first_instruction` yer tutucusu iki farklı görevle dolduruluyor (ilk cevap / revizyon talimatı).
- **Dinamik saat:** `time=lambda: ...` — değer prompt her çalıştığında hesaplanır, sabitlenmez.
- **Aynı fonksiyondan iki araç:** `StructuredTool.from_function(run_queries, name=...)` ile `AnswerQuestion` ve `ReviseAnswer` adında iki araç üretiliyor. İşlev aynı, ama isim farklı olduğu için izlemede hangi aşamanın arama yaptığı ayırt edilebiliyor.
- **Sayaç sezgiseli:** `MAX_ITERATIONS = 2` yazmasına rağmen pratikte **3 revizyon turu** çalışır. Sebebi: koşullu kenar, `revise` düğümü durumu güncellemeden önce çalışıyor. Hocanın videoda da belirttiği "benim hatam" dediği kısım bu. Daha iyi yol: bu sayı yerine bir LLM'i karar verici koymak.

## Çalıştırma

```bash
uv sync
uv run main.py
```

**API anahtarları (`.env`):** zorunlu `OPENAI_API_KEY`, zorunlu `TAVILY_API_KEY`, isteğe bağlı `LANGCHAIN_API_KEY` (izleme). Anahtarlarını koda yazma; `.env` git tarafından yok sayılıyor. Anahtarlar geçersizken izleme kapalı olmalı, yoksa LangSmith 403 hatası basar.

Tek tur çalıştırma LLM'e 3, Tavily'ye 6+ istek attığı için ~30-60 saniye sürer.

## Dosyalar

| Dosya | Görev |
| --- | --- |
| `schemas.py` | Pydantic çıktı şemaları (`Reflection`, `AnswerQuestion`, `ReviseAnswer`) |
| `chains.py` | Prompt şablonları, `first_responder`, `revisor` |
| `tool_executor.py` | Tavily araması + `ToolNode` (`execute_tools`) |
| `main.py` | Graf: düğümler, kenarlar, koşullu döngü |

## Not: exFAT disk

Sürücü exFAT ise `uv sync` macOS `._` dosyaları yüzünden hata verebilir:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```

Kaynak: Eden Marco'nun [LangGraph kursu](https://github.com/emarco177/langgraph-course) — `project/reflexion-agent` dalı.
