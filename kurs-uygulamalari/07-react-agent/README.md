# 07 · ReAct Ajanı

Bu derste, LangGraph ile **ReAct** yaklaşımını uygulayan bir ajan kuruyoruz. ReAct, modelin önce ne yapacağını değerlendirdiği, gerektiğinde bir araç çağırdığı ve aracın sonucuna göre yeniden karar verdiği döngüdür. Örnek ajan, San Francisco hava durumunu Tavily ile arar ve sıcaklığı `triple` adlı özel araçla üçe katlar.

## Akış

```mermaid
flowchart LR
    START([Başlangıç]) --> agent_reason[agent_reason: soruyu değerlendir]
    agent_reason -->|Araç çağrısı var| act[act: aracı çalıştır]
    act --> agent_reason
    agent_reason -->|Araç çağrısı yok| END([Bitiş ve yanıt])
```

1. `agent_reason`, mesajları `gpt-4o-mini` modeline gönderir.
2. Model araç çağrısı istediyse `should_continue`, grafiği `act` düğümüne yönlendirir.
3. `ToolNode`, Tavily aramasını veya özel `triple` aracını çalıştırır. Araç sonucu tekrar ajana verilir.
4. Model araç çağrısı olmadan yanıt verdiğinde grafik sona erer.

## Kurulum

Gerekenler: Python 3.10+ ve [Poetry](https://python-poetry.org/docs/#installation).

```bash
cd kurs-uygulamalari/07-react-agent
poetry install --no-root
```

`--no-root`, Poetry'nin bağımlılıkları kurmasını sağlar; bu örnek ayrı bir Python paketi olarak dağıtılmadığı için proje paketinin kurulmasını atlar.

Proje kökünde `.env` dosyası oluştur ve gerekli anahtarları ekle:

```env
OPENAI_API_KEY=OpenAI_anahtarın
TAVILY_API_KEY=Tavily_anahtarın
```

LangSmith izleme isteğe bağlıdır:

```env
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=LangSmith_anahtarın
LANGCHAIN_PROJECT=07-react-agent
```

API anahtarlarını `.env` dosyasında tut; Git'e veya README'ye ekleme.

## Ajanı çalıştırma

```bash
poetry run python main.py
```

Örnek soru `main.py` içinde tanımlıdır. Çalıştırma sonunda ajan hava durumu yanıtını ve üçle çarpılmış sıcaklığı Terminal'e yazar. LangSmith izlemesi açıksa adımlar `07-react-agent` projesinde görünür.

## Dosyalar

| Dosya | Görevi |
| --- | --- |
| `main.py` | LangGraph düğümlerini ve koşullu geçişleri bağlar; örnek sorguyu çalıştırır |
| `react.py` | `gpt-4o-mini` modelini, Tavily arama aracını ve `triple` aracını tanımlar |
| `nodes.py` | Ajanın akıl yürütme düğümünü ve araç çalıştırma düğümünü sağlar |
| `pyproject.toml`, `poetry.lock` | Bağımlılıkları ve çözümlenmiş paket sürümlerini tanımlar |

## Kaynak

Örnek, [Eden Marco'nun LangGraph kursundaki ReAct Agent projesine](https://github.com/emarco177/langgraph-course/tree/project/ReAct-agent) dayanır.
