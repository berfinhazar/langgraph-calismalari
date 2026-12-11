# 04 · Reflexion Ajanı

Kullanıcının sorusuna **kaynaklı, güncel ve ayrıntılı** bir makale yazan; bunu kendi eleştirisinden ve **gerçek web aramasından** geçirerek birkaç turda iyileştiren bir LangGraph ajanı.

Reflexion, Northeastern / MIT / Princeton ortak çalışması olan bir mimaridir: modelin yalnızca hafızasına güvenmek yerine, *"neyi yanlış/eksik söyledim?"* diye kendi kendini denetlemesini ve eksikleri **dış kaynaklarla** kapatmasını sağlar.

03'teki yansıma ajanından farkı tek bir cümlede: **03 düşünüyor, 04 düşünüyor ve araştırıyor.** Yani cevap, modelin eğitim verisindeki bilgiye değil, Tavily'den gelen gerçek sonuçlara dayanıyor ve numaralı kaynaklarla alıntılanıyor.

---

## Şema

```mermaid
graph LR
    START([__start__]) --> draft[draft]
    draft --> execute_tools[execute_tools]
    execute_tools --> revise[revise]
    revise -.->|araç sayısı ≤ MAX_ITERATIONS| execute_tools
    revise -.->|araç sayısı > MAX_ITERATIONS| END([__end__])
```

---

## Adım adım akış

1. **`draft`** — `first_responder` çalışır. Model **tek bir araç çağrısı** döndürür, o da üç parçadan oluşur:
   - `answer` — soruya ≈250 kelimelik yanıt,
   - `reflection` — yanıtın öz eleştirisi (`missing`: ne eksik, `superfluous`: ne gereksiz),
   - `search_queries` — eksikleri kapatmak için 1–3 **arama sorgusu**.
2. **`execute_tools`** — `ToolNode` son mesajdaki `tool_calls` alanına bakar ve `run_queries` fonksiyonunu çağırır. Tavily sorguları **paralel** çalıştırır (`batch`). Sonuçlar `ToolMessage` olarak duruma eklenir. Model bu adımda hiç konuşmaz; yalnızca araç çalışır.
3. **`revise`** — `revisor` çalışır. Elinde şunlar vardır: ilk taslak, ilk eleştiri **ve** arama sonuçları. Yeni bir yanıt üretir:
   - eleştirideki eksikleri kapatır,
   - arama sonuçlarından gelen bilgiyi ekler,
   - gövdeye `[1]`, `[2]` gibi **sayısal atıflar** koyar,
   - sona kelime sınırına sayılmayan bir **References** bölümü ekler,
   - yeni bir eleştiri ve yeni arama sorguları üretir,
   - `references` alanına kaynak URL'lerini yazar.
4. **`event_loop`** — koşullu kenar. Durumdaki `ToolMessage` sayısı `MAX_ITERATIONS`'ı geçtiyse `END`, geçmediyse yeniden `execute_tools`. Böylece döngü, her turda daha iyi bir taslak üretir.

---

## Dosyalar

| Dosya | İçerik |
| --- | --- |
| `schemas.py` | `Reflection`, `AnswerQuestion`, `ReviseAnswer` — Pydantic çıktı şemaları |
| `chains.py` | Ortak `actor_prompt_template`, `first_responder` (Actor) ve `revisor` (Revisor) zincirleri |
| `tool_executor.py` | Tavily araması + `ToolNode` (`execute_tools`) |
| `main.py` | Durum, düğümler, kenarlar, döngü sınırı ve örnek çalıştırma |
| `pyproject.toml` | Bağımlılıklar: `langchain`, `langchain-openai`, `langchain-tavily`, `langgraph`, `python-dotenv` |
| `.env` | API anahtarları için yer tutucular (git'e girmez) |

---

## Kritik kavramlar

### 1. Yapılandırılmış çıktı = araç çağrısı

`AnswerQuestion` sınıfı modele **araç** olarak veriliyor ve `tool_choice="AnswerQuestion"` ile model bu aracı çağırmaya **zorlanıyor**. Yani model serbest metin yazamıyor; alanları bizim tanımladığımız bir nesneyi doldurmak zorunda.

Önemli incelik: bu araç **gerçekten çalıştırılmıyor**. Çağrının kendisi cevaptır — `execute_tools` düğümünde "çalıştırılan" şey `tool_calls` içindeki arama sorgularıdır.

### 2. Alan açıklamaları da prompt'tur

```python
search_queries: List[str] = Field(
    description="1-3 search queries for researching improvements..."
)
```

`description` metinleri modele giden komutun parçasıdır. `schemas.py` bu yüzden sadece tip tanımı değil, aynı zamanda **talimat** dosyasıdır.

### 3. `partial` ile prompt yeniden kullanımı

`actor_prompt_template` tektir; `first_instruction` yer tutucusu iki farklı görevle doldurulur:

```python
first_responder = actor_prompt_template.partial(
    first_instruction="Provide a detailed ~250 word answer."
) | llm.bind_tools([AnswerQuestion], tool_choice="AnswerQuestion")

revisor = actor_prompt_template.partial(
    first_instruction=revise_instructions
) | llm.bind_tools([ReviseAnswer], tool_choice="ReviseAnswer")
```

Böylece "eleştir, sert ol, arama sorgusu öner" kısmı iki kez yazılmaz; tek yerde tutulur.

### 4. Dinamik saat

```python
).partial(time=lambda: datetime.datetime.now().isoformat())
```

Lambda sayesinde değer, prompt **her çalıştığında** hesaplanır. Sabit bir string yazsaydık ajan, zamanla ilgili sorularda bayat bilgiyle çalışırdı.

### 5. Aynı fonksiyondan iki araç

`run_queries` tek; ama `StructuredTool.from_function(..., name=...)` ile iki farklı isim altında kaydediliyor: `AnswerQuestion` ve `ReviseAnswer`. İşlev aynı, isimler farklı. Kazanç: LangSmith izinde **hangi aşamanın** (ilk araştırma mı, revizyon araştırması mı) arama yaptığı açıkça görünür.

### 6. `ToolNode` ne yapar

Elle yapılsa şu adımların hepsi gerekirdi: son mesajı bul, `tool_calls` var mı bak, her çağrıyı doğru fonksiyona yönlendir, hatayı yakala, sonucu `ToolMessage` olarak paketle. `ToolNode` bunu hazır yapar ve birden çok çağrıyı **paralel** çalıştırır.

### 7. Döngü sayacının sezgisel olması

`MAX_ITERATIONS = 2` yazmasına rağmen pratikte **3 revizyon turu** çalışır. Sebep: koşullu kenar, `revise` düğümünün durum güncellemesi işlenmeden **önce** çalışır. Bu kodu doğrularken ölçüldü:

| `ToolMessage` sayısı | Karar |
| --- | --- |
| 0 | `execute_tools` |
| 1 | `execute_tools` |
| 2 | `execute_tools` |
| 3 | `__end__` |

Daha sağlam yol: sabit sayı yerine "bu cevap yeterince iyi mi?" diye karar veren bir LLM çağrısı. Kursun bir sonraki bölümü (agentic RAG) tam olarak bunu yapar.

---

## Kurulum

Gerekenler: **Python 3.13+** ve **uv**.

```bash
cd kurs-uygulamalari/04-reflexion-ajani
uv sync
```

### API anahtarları

`.env` dosyasını doldur:

```dotenv
# zorunlu
OPENAI_API_KEY=sk-...
# zorunlu - web araması için
TAVILY_API_KEY=tvly-...

# isteğe bağlı - LangSmith izleme
LANGCHAIN_API_KEY=lsv2_...
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=reflexion-ajani
```

- OpenAI anahtarı: <https://platform.openai.com/api-keys>
- Tavily anahtarı: <https://app.tavily.com> (ücretsiz kota var)
- LangSmith: <https://smith.langchain.com>

> Anahtarları koda yazma. `.env` dosyası `.gitignore` sayesinde depoya girmez.

---

## Çalıştırma

```bash
uv run main.py
```

Program önce grafiğin Mermaid şemasını yazdırır, sonra örnek soruyu çalıştırır ve son cevabı basar:

```
Write about AI-Powered SOC / autonomous soc problem domain,
list startups that do that and raised capital.
```

Beklenen süre: **30–60 saniye**. Sebep: 3 kez LLM çağrısı, her turda 3 Tavily araması — aramalar paralel olsa da ağ gecikmesi var.

LangSmith açıksa izde her düğümü, her araç çağrısını, token maliyetini ve süreleri görebilirsin.

---

## Ayar noktaları

- **Döngü uzunluğu:** `main.py` → `MAX_ITERATIONS`. Yukarıdaki uyarıyı unutma.
- **Arama sayısı:** `tool_executor.py` → `TavilySearch(max_results=5)`.
- **Model:** `chains.py` → `ChatOpenAI(model="gpt-6.2-sol")`.
- **Kelime limiti ve üslup:** `chains.py` → `actor_prompt_template` ve `revise_instructions`.
- **Soru:** `main.py` → `__main__` bloğundaki `content`.

---

## Sorun giderme

| Belirti | Sebep / çözüm |
| --- | --- |
| `Missing credentials... OPENAI_API_KEY` | `.env` doldurulmamış veya `load_dotenv()` içe aktarmalardan önce değil. |
| `401` / `Incorrect API key` | Anahtar hatalı ya da süresi dolmuş. |
| `tavily` ile ilgili `401` / `Unauthorized` | `TAVILY_API_KEY` eksik ya da kotalı. |
| LangSmith `403 Forbidden` | `LANGCHAIN_TRACING_V2=true` ama geçerli anahtar yok. `false` yap veya anahtar gir. |
| Cevapta `[1]`, `[2]` var ama kaynak yok | Tavily sonuç dönmemiş olabilir; `references` alanını ve LangSmith izindeki `execute_tools` çıktısını kontrol et. |
| `ModuleNotFoundError: langchain_tavily` | `uv sync` yarım kalmış; tekrar çalıştır. |
| `uv sync` exFAT diskte hata | Aşağıdaki bölüm. |

### exFAT disk notu

Sürücü exFAT ise `uv`, kopyalama sırasında oluşan macOS `._` meta dosyaları yüzünden `RECORD file doesn't match wheel contents` hatası verebilir:

```bash
export COPYFILE_DISABLE=1
export UV_LINK_MODE=copy
uv sync
```

---

## Kaynak

Eden Marco'nun [LangGraph kursu](https://github.com/emarco177/langgraph-course), `project/reflexion-agent` dalı. Reflexion mimarisi için: Shinn ve ark., *Reflexion: Language Agents with Verbal Reinforcement Learning*.
