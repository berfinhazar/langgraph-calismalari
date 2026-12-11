# 03 · Yansıma Ajanı (Reflection Agent)

Bir tweet'i **üreten**, kendi çıktısını **eleştiren** ve eleştiriye göre **yeniden yazan** küçük bir LangGraph grafiği.

Tek seferlik bir prompt'a "iyi bir tweet yaz" demek yerine, modele önce yazdırıp sonra kendi yazdığını sert biçimde eleştirtiyoruz. Eleştiri tekrar üretim adımına besleniyor ve yeni sürüm isteniyor. Döngü belirlenen sayıda turdan sonra duruyor.

Bu proje, LangGraph'ın üç temel taşını en küçük çalışan örnek üzerinde gösterir: **state** (durum), **node** (düğüm) ve **edge** (kenar).

---

## Şema

```mermaid
graph LR
    START([__start__]) --> generate[generate]
    generate -.->|mesaj sayısı ≤ 6| reflect[reflect]
    generate -.->|mesaj sayısı > 6| END([__end__])
    reflect --> generate
```

Kesikli oklar **koşullu**, düz oklar **deterministik** kenardır. `reflect → generate` kenarı sayesinde grafik döngü kurar; bu, klasik zincir (chain) yaklaşımıyla kurması zor olan şeydir.

---

## Nasıl çalışır

1. Kullanıcı mesajı (`HumanMessage`) `messages` listesine girer.
2. **`generate`** — `generate_chain` çalışır, geçmişin tamamını görür. İlk turda yalnızca kullanıcı isteği vardır; sonraki turlarda önceki tweet ve eleştiriler de vardır. Model yeni sürümü `AIMessage` olarak döndürür.
3. **`should_continue`** — bir düğüm değil, koşullu kenar fonksiyonudur. Mesaj sayısı 6'yı geçtiyse `END`, geçmediyse `"reflect"` döndürür.
4. **`reflect`** — `reflect_chain` çalışır ve tweet'i eleştirir. Gelen eleştiri `HumanMessage` olarak duruma eklenir.
5. Eleştiriden sonra düz kenarla yeniden `generate`'e dönülür. Döngü, mesaj sayısı sınırına çarpana kadar sürer.

---

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `chains.py` | İki prompt şablonu (`generation_prompt`, `reflection_prompt`) ve bunların `| llm` ile bağlanmasıyla oluşan `generate_chain`, `reflect_chain` |
| `main.py` | `MessageGraph` durum şeması, iki düğüm, koşullu kenar, grafiğin derlenmesi ve örnek çalıştırma |
| `pyproject.toml` | Bağımlılıklar: `langchain`, `langchain-openai`, `langgraph`, `python-dotenv`, `grandalf` |
| `.env` | API anahtarları için yer tutucular (git'e girmez) |

---

## Kritik kavramlar

| Kavram | Bu projede karşılığı |
| --- | --- |
| **State** | `MessageGraph(TypedDict)` — tek anahtar: `messages` |
| **Reducer** | `Annotated[list[BaseMessage], add_messages]`. Düğüm `{"messages": [yeni]}` döndürdüğünde liste **değiştirilmez, sonuna eklenir**. Bu yüzden konuşma geçmişi hiç kaybolmaz. `add_messages` yazmayı unutursan her turda geçmiş sıfırlanır. |
| **Node** | `generation_node`, `reflection_node`. Her biri durumu alır, güncelleme sözlüğü döndürür. |
| **Conditional edge** | `should_continue`. Sözlük değil, **düğüm adı** (veya `END`) döndürür. |
| **`path_map`** | `add_conditional_edges(..., {END: END, REFLECT: REFLECT})` üçüncü argümanı. Olmadan grafik çalışır ama Mermaid diyagramında koşullu kenar görünmez. |
| **HumanMessage hilesi** | Eleştiri aslında modelin ürettiği metindir, ama `HumanMessage` olarak eklenir. Böylece model onu **kullanıcı geri bildirimi** sanıp "revizyon" isteği olarak algılar. |
| **Entry point** | `builder.set_entry_point(GENERATE)` — `START → generate` kenarını kurar. |

---

## Kurulum

Gerekenler: **Python 3.13+** ve **uv**.

```bash
cd kurs-uygulamalari/03-yansima-ajani
uv sync
```

### API anahtarı

`.env` dosyasındaki satırı kendi anahtarınla değiştir:

```dotenv
OPENAI_API_KEY=sk-...
```

LangSmith ile çalışmayı izlemek istiyorsan (isteğe bağlı):

```dotenv
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=yansima-ajani
```

> Anahtarları koda veya README'ye yazma. `.env` dosyası `.gitignore` sayesinde depoya girmez.

---

## Çalıştırma

```bash
uv run main.py
```

Program önce grafiğin **Mermaid** kodunu ve **ASCII** şemasını yazdırır, sonra örnek tweet'i işler. LLM'e yaklaşık 4 istek gittiği için çalışma 15–25 saniye sürer.

Beklenen çıktının sonu:

```
--- Son tweet ---
<eleştirilerden geçmiş, yeniden yazılmış tweet>
```

---

## Ayar noktaları

- **Döngü uzunluğu:** `main.py` içindeki `should_continue` fonksiyonunda `len(state["messages"]) > 6` eşiği. Her tur iki mesaj eklediği için (biri AI, biri eleştiri) bu değer yaklaşık 3 tur demektir.
- **Model:** `chains.py` içindeki `ChatOpenAI(model="o4-mini")` satırı. Daha güçlü bir model daha isabetli eleştiri verir.
- **Karakter:** `generation_prompt` ve `reflection_prompt` sistem mesajları. Üslubu değiştirmek için buradaki metinleri düzenle.
- **Akıllı durma:** `> 6` gibi sabit bir sayı yerine, "bu tweet yeterince iyi mi?" diye karar veren bir LLM çağrısı da konabilir.

---

## Sorun giderme

| Belirti | Sebep / çözüm |
| --- | --- |
| `Missing credentials... OPENAI_API_KEY` | `.env` boş veya dosya yüklenmemiş. `load_dotenv()` çağrısı içe aktarmalardan **önce** olmalı. |
| `401 Incorrect API key` | Anahtar hatalı ya da süresi dolmuş. |
| LangSmith `403 Forbidden` uyarısı | `LANGCHAIN_TRACING_V2=true` ama geçerli `LANGCHAIN_API_KEY` yok. İzlemeyi kapat (`false`) veya geçerli anahtar gir. |
| `ImportError: Install grandalf to draw graphs` | `uv sync` yarım kalmış. `grandalf` bağımlılığı `pyproject.toml` içinde var; tekrar `uv sync`. |
| `uv sync` exFAT diskte hata | Aşağıdaki bölüm. |

### exFAT disk notu

Sürücü exFAT ise `uv`, kopyalama sırasında oluşan macOS `._` meta dosyaları yüzünden `RECORD file doesn't match wheel contents` hatası verebilir. Şu şekilde çalıştır:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```

---

## Kaynak

Eden Marco'nun [LangGraph kursu](https://github.com/emarco177/langgraph-course), `project/reflection-agent` dalı. Kod, kursun akışına sadık kalınarak yeniden kurulmuş; Türkçe açıklamalar eklenmiştir.
