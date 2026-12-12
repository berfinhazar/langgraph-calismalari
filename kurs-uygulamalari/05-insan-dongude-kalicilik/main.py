"""LangGraph ile insan geri bildirimi (human-in-the-loop) ve kalıcılık.

Grafik:
    START -> step_1 -> human_feedback -> (onay)  step_3 -> END
                                     \\-> (ret)   END

Üç çalıştırma modu var:

1. `memory` : Bellek içi checkpointer. Grafiği keser ve devam ettirir, ama
              program kapanınca durum kaybolur.
2. `sqlite` : Durum `checkpoints.sqlite` dosyasına yazılır. Program kapanıp
              yeniden açılsa bile aynı `thread_id` ile devam edilebilir.
3. `inspect`: SQLite dosyasındaki checkpoint geçmişini okur.

Örnek:
    uv run main.py graph
    uv run main.py memory
    uv run main.py sqlite
    uv run main.py sqlite --resume
    uv run main.py inspect --thread 1
"""

from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path
from typing import Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

DB_PATH = Path(__file__).with_name("checkpoints.sqlite")


class State(TypedDict):
    """Grafik boyunca taşınan durum.

    input         : kullanıcının başlangıç mesajı
    user_feedback : insan düğümünde toplanan geri bildirim
    decision      : "approve" / "reject"
    """

    input: str
    user_feedback: str
    decision: str


def step_1(state: State) -> State:
    """İlk adım; durumu değiştirmez, yalnızca çalıştığını gösterir."""
    print(f"[step_1] girdi: {state['input']!r}")
    return state


def human_feedback(state: State) -> Command[Literal["step_3", END]]:
    """Kullanıcıdan onay ister.

    `interrupt(...)` grafiği burada durdurur ve soruyu çağırana döndürür.
    Aynı thread ile `Command(resume=...)` gönderildiğinde bu fonksiyon
    **baştan** çalışır; interrupt'ın dönüş değeri kullanıcının yanıtı olur.

    Dönüş değeri bir `Command`: hem durumu günceller (`update`) hem de
    sıradaki düğümü kendisi seçer (`goto`). Bu yüzden buradan çıkan sabit
    bir kenar tanımlamıyoruz; tanımlasaydık ret durumunda da `step_3`
    çalışırdı.
    """
    print("[human_feedback] kullanıcı onayı bekleniyor...")

    answer = interrupt("Bu içeriği onaylıyor musunuz? (approve / reject)")
    answer = str(answer).strip()
    decision = "approve" if answer.lower().startswith("a") else "reject"

    if decision == "approve":
        return Command(
            update={"user_feedback": answer, "decision": decision},
            goto="step_3",
        )

    return Command(
        update={"user_feedback": answer, "decision": decision},
        goto=END,
    )


def step_3(state: State) -> State:
    """Onaydan sonra çalışan son adım."""
    print(f"[step_3] onaylandı. geri bildirim: {state['user_feedback']!r}")
    return state


def build_graph(checkpointer=None):
    builder = StateGraph(State)
    builder.add_node("step_1", step_1)
    builder.add_node("human_feedback", human_feedback)
    builder.add_node("step_3", step_3)

    builder.add_edge(START, "step_1")
    builder.add_edge("step_1", "human_feedback")
    builder.add_edge("step_3", END)

    return builder.compile(checkpointer=checkpointer)


def show_graph() -> None:
    print(build_graph().get_graph().draw_mermaid())


def run_memory() -> None:
    """Bellek içi checkpointer: kes, sor, aynı süreçte devam et."""
    graph = build_graph(checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "1"}}

    print("=== 1) İlk çalıştırma: human_feedback'te durur ===")
    for event in graph.stream({"input": "hello world"}, config, stream_mode="values"):
        print(event)

    snapshot = graph.get_state(config)
    print("\n=== Kesintideki durum ===")
    print("next:", snapshot.next)
    print("values:", snapshot.values)

    answer = input("Geri bildirim (boş bırakırsan approve): ").strip() or "approve"

    print("\n=== 2) Devam: Command(resume=...) ===")
    for event in graph.stream(Command(resume=answer), config, stream_mode="values"):
        print(event)

    print("\n=== Geçmiş (en yeniden eskiye) ===")
    for state in graph.get_state_history(config):
        print("next:", state.next, "| values:", state.values)


def run_sqlite(resume: bool, thread_id: str) -> None:
    """SQLite checkpointer: program kapansa bile durum diskte kalır."""
    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        graph = build_graph(checkpointer=SqliteSaver(connection))
        config = {"configurable": {"thread_id": thread_id}}

        if not resume:
            print(f"=== İlk tur (thread={thread_id!r}): kesip bekleyecek ===")
            for event in graph.stream(
                {"input": "hello world"}, config, stream_mode="values"
            ):
                print(event)

            snapshot = graph.get_state(config)
            print("\nnext:", snapshot.next)
            print("values:", snapshot.values)
            print(
                "\nProgram bitti; durum diskte duruyor. Devam için:\n"
                f"  uv run main.py sqlite --resume --thread {thread_id}"
            )
            return

        snapshot = graph.get_state(config)
        if not snapshot.next:
            print(f"thread={thread_id!r} için bekleyen adım yok.")
            return

        print(f"=== Devam (thread={thread_id!r}) ===")
        answer = input("Geri bildirim (boş bırakırsan approve): ").strip() or "approve"
        for event in graph.stream(Command(resume=answer), config, stream_mode="values"):
            print(event)

        print("\n=== Son geçmiş ===")
        for state in graph.get_state_history(config):
            print("next:", state.next, "| values:", state.values)
    finally:
        connection.close()


def inspect(thread_id: str) -> None:
    """SQLite dosyasındaki checkpoint'leri okur."""
    if not DB_PATH.exists():
        print(f"{DB_PATH.name} bulunamadı. Önce `uv run main.py sqlite` çalıştır.")
        return

    connection = sqlite3.connect(DB_PATH, check_same_thread=False)
    try:
        saver = SqliteSaver(connection)
        writes = saver.list({"configurable": {"thread_id": thread_id}})
        print(f"thread={thread_id!r} checkpoint'leri (en yeniden eskiye):\n")
        for i, checkpoint in enumerate(writes):
            metadata = checkpoint.metadata or {}
            values = checkpoint.checkpoint.get("channel_values", {})
            print(
                f"[{i}] step={metadata.get('step')} "
                f"source={metadata.get('source')} values={values}"
            )
    finally:
        connection.close()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Human-in-the-loop ve kalıcılık örneği"
    )
    parser.add_argument(
        "mode",
        nargs="?",
        default="memory",
        choices=["graph", "memory", "sqlite", "inspect"],
    )
    parser.add_argument(
        "--resume", action="store_true", help="sqlite: kesilen thread'i sürdür"
    )
    parser.add_argument("--thread", default="1", help="thread_id (varsayılan: 1)")
    args = parser.parse_args()

    if args.mode == "graph":
        show_graph()
    elif args.mode == "memory":
        run_memory()
    elif args.mode == "sqlite":
        run_sqlite(args.resume, args.thread)
    else:
        inspect(args.thread)


if __name__ == "__main__":
    main()
