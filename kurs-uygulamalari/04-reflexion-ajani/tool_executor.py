from dotenv import load_dotenv

# .env içindeki TAVILY_API_KEY burada kullanılır.
load_dotenv()

from langchain_core.tools import StructuredTool
from langchain_tavily import TavilySearch
from langgraph.prebuilt import ToolNode

from schemas import AnswerQuestion, ReviseAnswer

# max_results=5: her bir arama sorgusu için en fazla 5 sonuç getirir.
tavily_tool = TavilySearch(max_results=5)


def run_queries(search_queries: list[str], **kwargs):
    """Run the generated queries."""
    # batch(): sorguları tek tek değil, eşzamanlı olarak çalıştırır.
    return tavily_tool.batch([{"query": query} for query in search_queries])


# Grafiğin "execute_tools" düğümü. ToolNode, durumdaki son mesajın
# tool_calls alanına bakar ve istenen araçları çalıştırır.
#
# Aynı fonksiyondan iki farklı isimle araç üretiyoruz:
#   - "AnswerQuestion" -> ilk araştırma aşamasında modelin çağırdığı araç
#   - "ReviseAnswer"   -> revizyon aşamasında modelin çağırdığı araç
# İsimler farklı olduğu için LangSmith izinde hangi aşamanın arama yaptığı
# açıkça görünür. İkisi de aynı Tavily aramasını yapar.
execute_tools = ToolNode(
    [
        StructuredTool.from_function(run_queries, name=AnswerQuestion.__name__),
        StructuredTool.from_function(run_queries, name=ReviseAnswer.__name__),
    ]
)
