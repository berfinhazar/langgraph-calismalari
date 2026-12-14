# 08 · Eşzamanlı Yürütme

Bu derste LangGraph’ta birbirinden bağımsız düğümlerin **eşzamanlı çalışmasını**, paralel kolların nasıl birleştirildiğini ve durum bilgisine göre koşullu dallanmayı inceliyoruz.

Örneklerde her düğüm bir saniye bekleyip kendi değerini grafiğin durumuna ekler. Böylece düğümlerin çalışma sırasını terminal çıktısından ve oluşturulan grafik görsellerinden takip edebiliriz. Grafikler OpenAI veya arama servisi çağırmaz; API anahtarı gerekmez.

## Kavramlar

- **Dallanma:** Bir düğümden birden fazla düğüme kenar verildiğinde LangGraph bu bağımsız kolları eşzamanlı yürütebilir.
- **Birleştirme:** Birden fazla kolun tamamlanmasını bekleyen sonraki düğüm, gerekli kollar bittikten sonra çalışır.
- **Reducer:** `aggregate` alanındaki `operator.add`, düğümlerin ürettiği listeleri birleştirir. Böylece paralel düğümlerin durum güncellemeleri aynı alanda toplanır.
- **Koşullu kenar:** Yönlendirme işlevi mevcut duruma bakarak hangi düğümlerin çalışacağını seçer.

Düğümler Python’da normal, eşzamanlı olmayan fonksiyonlar olarak yazılmıştır. Bağımsız kolları eşzamanlı yürütmek için ayrıca `async def` veya iş parçacığı kodu yazılmaz; bu örnekte yürütme şeklini grafiğin bağlantıları belirler.

## `async2.py`: paralel kolları birleştirme

```mermaid
graph LR
    START([START]) --> A[a]
    A --> B[b]
    A --> C[c]
    B --> B2[b2]
    B2 --> D[d]
    C --> D
    D --> END([END])
```

1. `a` çalıştıktan sonra `b` ve `c` paralel olarak başlar.
2. `b` tamamlanınca `b2` çalışır.
3. `d`, hem `b2` hem de `c` tamamlandıktan sonra çalışır. Kodda `add_edge(["b2", "c"], "d")` bu bekleme ilişkisini tanımlar.
4. Her düğüm kendi değerini `aggregate` listesine ekler.

Paralel kolların tamamlanma sırası değişebileceğinden, `aggregate` listesindeki değerlerin sırası da çalıştırmadan çalıştırmaya farklılık gösterebilir.

Çalıştırmak için:

```bash
uv run async2.py
```

## `async3.py`: koşullu paralel dallanma

```mermaid
graph LR
    START([START]) --> A[a]
    A -. "which != cd" .-> B[b]
    A -. "which != cd" .-> C1[c]
    A -. "which == cd" .-> C2[c]
    A -. "which == cd" .-> D[d]
    B --> E[e]
    C1 --> E
    C2 --> E
    D --> E
    E --> END([END])
```

Bu örnekte `a` düğümünden sonra `route_bc_or_cd` işlevi, durumdaki `which` değerine bakarak çalışacak kolları seçer:

- `which` değeri `"cd"` ise `c` ve `d` kolları seçilir.
- Diğer değerlerde `b` ve `c` kolları seçilir.
- Seçilen kolların ardından `e` çalışır.

Dosyadaki başlangıç girdisi `which` değerini boş bıraktığı için varsayılan olarak `b` ve `c` kolları çalışır. `c` ve `d` yolunu denemek için dosyanın sonundaki girdiyi `"which": "cd"` olarak değiştir:

```python
{"aggregate": [], "which": "cd"}
```

Ardından çalıştır:

```bash
uv run async3.py
```

## Kurulum

Gerekenler: Python 3.13+ ve [uv](https://docs.astral.sh/uv/).

Proje klasöründe bağımlılıkları kur:

```bash
uv sync
```

Bu örneklerde OpenAI veya Tavily API anahtarı gerekmez. Kod `.env` dosyasını yüklemeyi dener, ancak herhangi bir dış API çağrısı yapmaz.

## LangSmith ile izleme

Çalıştırmaları LangSmith’te görmek istersen `.env` dosyasına kendi LangSmith ayarlarını ekleyebilirsin:

```dotenv
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=buraya-kendi-anahtarin
LANGSMITH_PROJECT=08-eszamanli-yurutme
```

API anahtarı olmadan da grafikler yerel olarak çalışır.

## Dosyalar

| Dosya | Görevi |
| --- | --- |
| `async2.py` | Paralel kolları, reducer ile durum güncellemelerini ve iki kolu bekleyen birleştirmeyi gösterir |
| `async3.py` | Duruma göre paralel kollar arasından seçim yapan koşullu grafiği gösterir |
| `pyproject.toml` | LangGraph, `python-dotenv` ve geliştirme bağımlılıklarını tanımlar |
| `uv.lock` | Çözümlenmiş paket sürümlerini kaydeder |
| `async.png` | Kod çalıştırıldığında oluşturulan grafik görselidir |

## exFAT disk notu

Proje exFAT biçimli Kingston diskteyse macOS’un oluşturduğu `._` meta dosyaları paket kurulumunu bozabilir. Bu durumda sanal ortamı Mac’in kendi diskinde oluştur:

```bash
mkdir -p "$HOME/.venvs"
export COPYFILE_DISABLE=1
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/08-eszamanli-yurutme"
uv sync
```

Yeni bir Terminal penceresinde çalıştırırken `uv` komutlarından önce `UV_PROJECT_ENVIRONMENT` satırını tekrar çalıştır.