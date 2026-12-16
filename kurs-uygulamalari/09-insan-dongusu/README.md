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

`thread_id`, aynı akışa ait durum kayıtlarını bir arada tutar. Bu örnekte hem ilk çağrıda hem de kullanıcı yanıtıyla devam ederken `777` kullanılır. Böylece LangGraph, `checkpoints.sqlite` dosyasında bekleyen adımı bulabilir.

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

Terminalde `Please provide feedback:` sorusunu gördüğünde `approve` yazıp Enter’a bas. Akış `step_3` düğümüne geçtiğinde ekranda `---Step 3---` satırını görürsün.

Diğer yolu denemek için programı yeniden çalıştırıp `reject` yaz. Bu kez grafik `step_3` adımını atlar ve durum geçmişini gösterir. Kod yalnızca tam olarak `approve` yanıtını kabul eder. `Approve` yazmak veya yanıtı boş bırakmak da akışı sonlandırır.

### Neden `---human_feedback---` iki kez görünüyor?

İlk çağrıda düğüm bu satırı yazdırır ve `interrupt(...)` ile durur. Program `Command(resume=user_input)` gönderdiğinde LangGraph aynı düğümü baştan çalıştırır. Bu yüzden satır tekrar görünür. Bu kez `interrupt(...)` girilen yanıtı döndürür ve program yeniden soru sormadan ilerler.

### Kayıtları inceleme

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
