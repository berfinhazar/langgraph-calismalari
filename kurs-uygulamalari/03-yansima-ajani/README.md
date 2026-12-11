# Yansıma Ajanı (Reflection Agent)

LangGraph yansıma ajanı projesi. Bir tweet'i üretir, eleştirir, eleştiriye göre yeniden üretir ve bunu belirli bir koşula kadar döngüde tekrarlar.

```
__start__ → generate ─(?─> reflect ──> generate  (döngü)
                  └─> __end__   (mesaj sayısı 6'yı geçtiğinde)
```

## Nasıl çalışır

- **`chains.py`** — iki zincir: `generate_chain` tweet üretir, `reflect_chain` tweet'i eleştirir. Her ikisi de `messages` geçmişini modele verir.
- **`main.py`** — `MessageGraph` adlı durum şemasını, iki düğümü (`generate`, `reflect`) ve kenarları tanımlar.

Önemli noktalar:

- `messages: Annotated[list[BaseMessage], add_messages]` — `add_messages` bir *reducer*'dır. Düğüm bir sözlük döndürdüğünde liste değiştirilmez, sonuna eklenir. Yani konuşma geçmişi hiç kaybolmaz.
- `reflection_node` eleştiriyi `HumanMessage` olarak ekler. Böylece model eleştiriyi kullanıcı geri bildirimi gibi görür ve "revizyon" isteğine dönüştürür.
- `should_continue` bir düğüm değil, **koşullu kenar** fonksiyonudur: düğüm adı (veya `END`) döndürür.
- `add_conditional_edges(..., {END: END, REFLECT: REFLECT})` üçüncü argümanı (`path_map`) hocanın videoda düzelttiği kısımdır. Bu olmadan grafik çalışır ama Mermaid diyagramında koşullu kenar görünmez.
- `REFLECT → GENERATE` deterministik kenardır: her eleştiriden sonra yeni bir revizyon üretilir.

Döngü sayısını `should_continue` içindeki `> 6` değeri belirler. Buraya bir LLM koyup "yeterince iyi mi?" diye karar vermesini de sağlayabilirsin.

## Çalıştırma

```bash
uv sync
uv run main.py
```

**API anahtarı:** `.env` dosyasını aç ve `OPENAI_API_KEY=...` satırına kendi OpenAI API anahtarını gir. LangSmith ile izleme istiyorsan `LANGCHAIN_API_KEY` satırına LangSmith anahtarını gir. Anahtarları koda veya README'ye yazma; `.env` git tarafından yok sayılıyor.

Program önce grafiğin Mermaid kodunu ve ASCII şemasını yazdırır, sonra örnek tweet ile grafiği çalıştırır. LLM'e yaklaşık 4 tur istek gittiği için çalışma 15-25 saniye sürebilir.

## Dosyalar

| Dosya | Görev |
| --- | --- |
| `chains.py` | Prompt'lar ve iki zincir |
| `main.py` | Durum şeması, düğümler, kenarlar, örnek çalıştırma |
| `pyproject.toml` | Bağımlılıklar (`grandalf` ASCII çizim için) |

## Not: exFAT disk

Proje exFAT biçimli bir sürücüdeyse `uv sync` bazen `._` uzantılı macOS meta dosyaları yüzünden başarısız olabilir. O durumda:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```

Kaynak: Eden Marco'nun [LangGraph kursu](https://github.com/emarco177/langgraph-course) — `project/reflection-agent` dalı.
