# 09 · İnsan Döngüsü ve Kalıcılık

Bu derste LangGraph grafiğini insan yanıtı beklerken duraklatmayı, yanıt geldikten sonra akışı sürdürmeyi ve grafik durumunu SQLite veritabanında saklamayı inceliyoruz.

Grafikte `interrupt`, insan girdisi beklenen noktayı belirtir. `Command`, gelen yanıta göre akışı sonraki düğüme yönlendirir. `SqliteSaver` ise checkpoint’leri `checkpoints.sqlite` dosyasında saklar.

```mermaid
graph LR
    START([START]) --> step_1[step_1]
    step_1 --> human_feedback[human_feedback]
    human_feedback -.->|approve| step_3[step_3]
    human_feedback -.->|diğer yanıtlar| END([END])
    step_3 --> END
```

## Akış

1. `step_1` başlangıç adımı olarak çalışır.
2. `human_feedback`, `interrupt(...)` çağrısıyla grafiği duraklatır ve kullanıcıdan yanıt bekler.
3. Checkpointer mevcut durumu ve devam noktasını SQLite veritabanına kaydeder.
4. Kullanıcı `approve` girerse `Command`, grafiği `step_3` düğümüne yönlendirir.
5. Başka bir yanıt girilirse grafik doğrudan sona gider.
6. Program, `get_state` ve `get_state_history` ile mevcut durumu ve checkpoint geçmişini gösterir.

## Checkpoint ve thread kimliği

`thread_id`, bir grafik çalıştırmasını tanımlayan kimliktir. Bu örnekte `777` kullanılır. Checkpoint’ler `checkpoints.sqlite` dosyasında tutulur; böylece çalıştırma sırasında kaydedilen durumlar incelenebilir.

`inspect_checkpoints.py`, seçilen thread kimliğine ait checkpoint kayıtlarını listeler. Komuta kimlik verilmezse `777` kullanılır.

## Kurulum

Gerekenler: Python 3.13+ ve [uv](https://docs.astral.sh/uv/).

Proje klasöründe bağımlılıkları kur:

```bash
uv sync
```

Bu grafik bir LLM veya arama servisi çağırmaz. OpenAI ya da Tavily API anahtarı gerekmez.

## Çalıştırma

Grafiği başlatmak için:

```bash
uv run main.py
```

Program geri bildirim istediğinde `approve` yazarak `step_3` adımına ilerle. Başka bir yanıt vererek grafiği sonlandırabilirsin.

`777` thread’inin checkpoint kayıtlarını incelemek için:

```bash
uv run inspect_checkpoints.py 777
```

## Dosyalar

| Dosya | Görevi |
| --- | --- |
| `main.py` | StateGraph’i, insan geri bildirimi düğümünü, `Command` yönlendirmesini ve SQLite checkpointer’ını tanımlar |
| `inspect_checkpoints.py` | Seçilen thread kimliğinin checkpoint kayıtlarını listeler |
| `pyproject.toml` | LangGraph, SQLite checkpointer ve geliştirme bağımlılıklarını tanımlar |
| `uv.lock` | Çözümlenmiş paket sürümlerini kaydeder |
| `checkpoints.sqlite` | Çalıştırma sırasında oluşan yerel SQLite veritabanı; Git tarafından yok sayılır |
| `graph.png` | Çalıştırma sırasında oluşturulan grafik görseli; Git tarafından yok sayılır |

## Kaynak


Eden Marco’nun Udemy’deki [LangGraph: Develop LLM powered AI agents with LangGraph](https://www.udemy.com/course/langgraph/) kursunun **Human-in-the-Loop** ve kalıcılık bölümü.

## exFAT disk notu

Proje exFAT biçimli Kingston diskteyse sanal ortamı Mac’in kendi diskinde oluştur:

```bash
mkdir -p "$HOME/.venvs"
export COPYFILE_DISABLE=1
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/09-insan-dongusu"
uv sync
```

Yeni bir Terminal penceresinde çalıştırırken `uv` komutlarından önce `UV_PROJECT_ENVIRONMENT` satırını tekrar çalıştır.