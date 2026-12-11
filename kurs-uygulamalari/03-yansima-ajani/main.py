from typing import Annotated, TypedDict

from dotenv import load_dotenv

# .env dosyasındaki OPENAI_API_KEY ve LANGCHAIN_API_KEY değerlerini ortama yükler.
# Kendi anahtarlarını .env dosyasına gir; anahtarları koda yazma.
load_dotenv()

from langchain_core.messages import BaseMessage, HumanMessage
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages

from chains import generate_chain, reflect_chain

GENERATE = "generate"
REFLECT = "reflect"


# Grafikteki her düğümün okuyup güncellediği veri yapısı (state).
# add_messages: döndürülen yeni mesajları listenin ÜZERİNE YAZMAK yerine SONUNA EKLER.
class MessageGraph(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


def generation_node(state: MessageGraph):
    """Üretim zincirini geçmiş mesajlarla çalıştırır; tweet veya revizyonu döndürür."""
    return {"messages": [generate_chain.invoke({"messages": state["messages"]})]}


def reflection_node(state: MessageGraph):
    """Tweet'i eleştirir. Eleştiriyi HumanMessage olarak ekler ki model bunu
    kullanıcı geri bildirimi gibi görsün ve revizyon isteğine dönüştürsün."""
    res = reflect_chain.invoke({"messages": state["messages"]})
    return {"messages": [HumanMessage(content=res.content)]}


def should_continue(state: MessageGraph):
    """Koşullu kenar: döngüyü bitir mi, yoksa eleştiriye mi gidilsin?"""
    if len(state["messages"]) > 6:
        return END
    return REFLECT


builder = StateGraph(state_schema=MessageGraph)
builder.add_node(GENERATE, generation_node)
builder.add_node(REFLECT, reflection_node)
builder.set_entry_point(GENERATE)

# path_map: olası hedefleri açıkça bildirir; böylece Mermaid diyagramında
# koşullu kenar generate -> {reflect, __end__} olarak görünür.
builder.add_conditional_edges(
    GENERATE,
    should_continue,
    {END: END, REFLECT: REFLECT},
)
# Eleştiriden sonra her zaman yeniden üretime dön (döngü).
builder.add_edge(REFLECT, GENERATE)

graph = builder.compile()

print(graph.get_graph().draw_mermaid())
graph.get_graph().print_ascii()

if __name__ == "__main__":
    inputs = {"messages": [HumanMessage(content="""Make this tweet better:"
@LangChainAI — newly Tool Calling feature is seriously underrated.
After a long wait, it's here- making the implementation of agents across different models with function calling - super easy.
Made a video covering their newest blog post
""")]}

    response = graph.invoke(inputs)

    print("\n--- Son tweet ---")
    print(response["messages"][-1].content)
