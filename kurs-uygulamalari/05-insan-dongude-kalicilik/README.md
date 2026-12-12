# 05 · İnsan Döngüsü ve Kalıcılık

Bu derste LangGraph grafiğini insan yanıtı beklerken **duraklatmayı**, yanıt geldikten sonra **kaldığı yerden sürdürmeyi** ve grafiğin durumunu bellek içi ya da SQLite depolamasında saklamayı inceliyoruz.

Örnek grafik LLM çağrısı yapmaz. Küçük bir akışla `interrupt`, `Command` ve checkpointer kavramlarını gösterir:

```mermaid
graph LR
    START([__start__]) --> step_1[step_1]
    step_1 --> human_feedback[human_feedback]
    human_feedback -.->|approve| step_3[step_3]
    human_feedback -.->|reject| END([__end__])
    step_3 --> END
```

## Akış

1. `step_1` başlangıç girdisini ekrana yazar.
2. `human_feedback`, `interrupt(...)` ile grafiği duraklatır. Checkpointer mevcut durumu ve devam edilecek noktayı kaydeder.
3. Kullanıcı `approve` veya `reject` yanıtını verir.
4. `Command(resume=yanıt)` aynı `thread_id` ile çalıştırılır. Kesilen düğüm baştan yürütülür; `interrupt` bu kez insanın yanıtını döndürür.
5. Düğüm `Command(update=..., goto=...)` döndürerek durumu günceller ve hedefi seçer: onay `step_3`'e, ret doğrudan `END`'e gider.

Devam sırasında kesintiden önceki düğüm kodu yeniden çalışabileceğinden, gerçek uygulamalarda bu bölgede tekrarlanması sorun yaratacak yan etkileri hesaba kat.

## Checkpointer seçenekleri

- **`InMemorySaver`** — Kesinti ve devamı aynı çalışan süreç içinde gösterir. Program kapandığında checkpoint'ler kaybolur.
- **`SqliteSaver`** — Checkpoint'leri `checkpoints.sqlite` dosyasına yazar. Programı kapatıp yeniden açtıktan sonra aynı `thread_id` ile devam edebilirsin.

`thread_id`, bir konuşma veya iş kimliği gibi düşünülebilir. Aynı kimlik kayıtlı akıştan devam eder; farklı kimlik ayrı akış oluşturur. `get_state` mevcut snapshot'ı, `get_state_history` geçmiş snapshot'ları gösterir. `inspect` modu SQLite checkpoint listesini okur.

## Kurulum

Gerekenler: Python 3.13+ ve [uv](https://docs.astral.sh/uv/).

```bash
cd kurs-uygulamalari/05-insan-dongude-kalicilik
uv sync
```

Bu örnekte OpenAI, Tavily veya LangSmith API anahtarı gerekmez.

## Bellek içi örnek

```bash
uv run main.py memory
```

Program insan geri bildirimi noktasında durur. Terminalde `approve` veya `reject` gir; boş yanıt `approve` kabul edilir. Ardından son durum ve checkpoint geçmişi yazdırılır.

## SQLite ile kalıcılık

İlk terminal oturumunda grafiği başlatıp checkpoint'i oluştur:

```bash
uv run main.py sqlite --thread demo
```

Program durduktan sonra, aynı thread kimliğiyle yeni bir komutta devam et:

```bash
uv run main.py sqlite --resume --thread demo
```

Geri bildirim istendiğinde `approve` veya `reject` gir. Kaydedilen checkpoint'leri görmek için:

```bash
uv run main.py inspect --thread demo
```

Grafik şemasını tek başına yazdırmak için `uv run main.py graph` kullan.

## Dosyalar

| Dosya | Görevi |
| --- | --- |
| `main.py` | State şeması, üç düğüm, interrupt/Command akışı ve memory/SQLite çalıştırma modları |
| `pyproject.toml` | LangGraph, SQLite checkpointer ve geliştirme bağımlılıkları |
| `uv.lock` | Çözümlenmiş paket sürümleri |
| `checkpoints.sqlite` | SQLite modu çalıştırıldığında oluşturulan yerel durum veritabanı; Git tarafından yok sayılır |

## Kaynak

Eden Marco'nun [LangGraph kursu](https://github.com/emarco177/langgraph-course) ve paylaşılan ders transkriptleri. Örnek, bellek içi checkpoint'ten SQLite ile kalıcı checkpoint'e ilerler.

## exFAT disk notu

Proje exFAT sürücüdeyse macOS `._` meta dosyaları `uv sync` kurulumunu bozabilir. Böyle bir durumda:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```
