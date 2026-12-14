# 06 · Agentic RAG

Bu derste, soruya göre yerel belgelerden bilgi alan veya web aramasına yönelen bir **Agentic RAG** grafiği kuruyoruz. Grafik, bulunan belgelerin soruyla ilgili olup olmadığını değerlendiriyor; ürettiği yanıtın kaynaklarla desteklenip desteklenmediğini ve soruyu yanıtlayıp yanıtlamadığını da kontrol ediyor.

## Akış

```mermaid
flowchart LR
    START([Başlangıç]) --> route{Soruyu yönlendir}
    route -->|Yerel belgeler| retrieve[Belgeleri getir]
    route -->|Web araması| web_search[Web'de ara]
    retrieve --> grade_documents[Belgeleri değerlendir]
    grade_documents -->|Belgeler yeterli| generate[Yanıt üret]
    grade_documents -->|Web araması gerekli| web_search
    web_search --> generate
    generate --> review{Yanıtı denetle}
    review -->|Kaynaklarla desteklenmiyor| generate
    review -->|Soruya yanıt vermiyor| web_search
    review -->|Yararlı ve destekli| END([Bitiş])
```

1. `route_question`, soruyu yerel vektör deposuna mı yoksa web aramasına mı göndereceğini seçer.
2. `retrieve`, Chroma'daki belgeleri getirir; `grade_documents`, belgelerin soruyla ilgisini değerlendirir.
3. İlgili belgeler varsa `generate` yanıt taslağı oluşturur. Belgeler yetersizse `web_search` Tavily ile ek bilgi bulur.
4. `hallucination_grader`, yanıtın kaynaklarla desteklenip desteklenmediğini; `answer_grader` ise soruyu yanıtlayıp yanıtlamadığını kontrol eder.
5. Yanıt yeterliyse grafik biter. Desteklenmiyorsa yeniden üretir; soruya yanıt vermiyorsa web araması ekler.

## Kurulum

Gerekenler: Python 3.13+ ve [uv](https://docs.astral.sh/uv/).

```bash
cd kurs-uygulamalari/06-agentic-rag
uv sync
```

Proje kökünde `.env` dosyası oluştur ve anahtarlarını ekle:

```env
OPENAI_API_KEY=OpenAI_anahtarın
TAVILY_API_KEY=Tavily_anahtarın
```

LangSmith izleme isteğe bağlıdır:

```env
LANGCHAIN_API_KEY=LangSmith_anahtarın
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=06-agentic-rag
```

API anahtarlarını `.env` dosyasında tut; Git'e veya README'ye ekleme.

## Belgeleri vektör deposuna ekleme

`ingestion.py`, örnek blog yazılarını indirir, parçalara ayırır ve OpenAI embeddings kullanarak Chroma'ya kaydeder. Yerel vektör deposunu oluşturmak veya yenilemek için:

```bash
uv run ingestion.py
```

Oluşturulan `.chroma/` klasörü yerel veridir ve Git'e eklenmez. İlk çalıştırmada kaynak belgelerin indirilmesi ve gömlemelerin oluşturulması zaman alabilir.

## Grafiği çalıştırma

LangGraph geliştirme sunucusunu başlat:

```bash
uv run langgraph dev
```

Terminalde gösterilen Studio bağlantısını aç, `agent` grafiğine bir soru gönder ve çalıştırma adımlarını incele. Sunucu çalışırken Terminal penceresini açık bırak.

Grafiği doğrudan Python'dan çağırmak için:

```bash
uv run main.py
```

Testleri çalıştırmak için:

```bash
uv run pytest . -s -v
```

## Dosyalar

| Dosya | Görevi |
| --- | --- |
| `ingestion.py` | Kaynak sayfaları indirir, metni parçalara böler ve Chroma vektör deposunu oluşturur |
| `graph/graph.py` | Soru yönlendirme, belge değerlendirme, yanıt üretme ve denetleme akışını kurar |
| `graph/state.py` | Soru, belgeler, web araması ve yanıt için grafik durumunu tanımlar |
| `graph/nodes/` | Belge getirme, değerlendirme, web araması ve yanıt üretme düğümlerini içerir |
| `graph/chains/` | Yönlendirme, belge uygunluğu, yanıt ve halüsinasyon değerlendirme zincirlerini içerir |
| `langgraph.json` | LangGraph sunucusuna `agent` grafiğinin giriş dosyasını bildirir |
| `pyproject.toml`, `uv.lock` | Proje bağımlılıklarını ve çözümlenmiş paket sürümlerini tanımlar |

## Kaynak

Örnek, [Eden Marco'nun LangGraph kursundaki Agentic RAG projesine](https://github.com/emarco177/langgraph-course/tree/project/agentic-rag) dayanır.

## exFAT disk notu

Proje exFAT biçimli bir sürücüdeyse macOS'un `._` meta dosyaları `uv sync` sırasında sorun çıkarabilir. Gerekirse proje klasöründe:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```
