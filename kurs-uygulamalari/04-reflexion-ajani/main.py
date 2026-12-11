from typing import Literal

from dotenv import load_dotenv

# .env dosyasındaki OPENAI_API_KEY, TAVILY_API_KEY ve LANGCHAIN_* değerlerini yükler.
load_dotenv()

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.graph import END, START, MessagesState, StateGraph

from chains import first_responder, revisor
from tool_executor import execute_tools

# Döngünün kaç kez arama yapacağını sınırlar. Hocanın videosunda bu sayı
# "2" olsa da toplamda 3 revizyon turu çalıştığı için sonuç 3 tur olur
# (END kontrolü durum güncellenmeden önce çalışıyor).
MAX_ITERATIONS = 2


def draft_node(state: MessagesState):
    """İlk cevabı üretir: makale + eleştiri + arama sorguları."""
    response = first_responder.invoke({"messages": state["messages"]})
    return {"messages": [response]}


def revise_node(state: MessagesState):
    """Arama sonuçlarına ve önceki eleştiriye göre cevabı revize eder."""
    response = revisor.invoke({"messages": state["messages"]})
    return {"messages": [response]}


def event_loop(state: MessagesState) -> Literal["execute_tools", END]:
    """Koşullu kenar: devam mı, bitir mi?

    Her LLM cevabı bir araç çağrısı içerir. Araç düğümünün ürettiği
    ToolMessage'ları sayarak kaç tur arama yapıldığını anlıyoruz.
    """
    count_tool_visits = sum(isinstance(item, ToolMessage) for item in state["messages"])
    num_iterations = count_tool_visits

    if num_iterations > MAX_ITERATIONS:
        return END
    return "execute_tools"


builder = StateGraph(MessagesState)

builder.add_node("draft", draft_node)
builder.add_node("execute_tools", execute_tools)
builder.add_node("revise", revise_node)

builder.add_edge(START, "draft")
builder.add_edge("draft", "execute_tools")
builder.add_edge("execute_tools", "revise")

# Üçüncü argüman (olası hedefler listesi) Mermaid diyagramında koşullu
# kenarın görünmesini sağlar.
builder.add_conditional_edges("revise", event_loop, ["execute_tools", END])

graph = builder.compile()

print(graph.get_graph().draw_mermaid())

if __name__ == "__main__":
    res = graph.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Write about AI-Powered SOC / autonomous soc problem domain,"
                    " list startups that do that and raised capital.",
                }
            ]
        }
    )

    # Son mesaj bir araç çağrısı içeren AI mesajıdır; cevabı args içinden alıyoruz.
    last_message = res["messages"][-1]
    if isinstance(last_message, AIMessage) and last_message.tool_calls:
        print(last_message.tool_calls[0]["args"]["answer"])
