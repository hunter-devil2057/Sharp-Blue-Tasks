import time
import threading
from langgraph.graph import StateGraph, START, END

from classification.services.llm_config import get_llm
from classification.services.rag_pipeline import get_retriever

from .state import ResearchState
from .research_agent import research_agent
from .summarizer_agent import summarizer_agent
from .fact_checker_agent import fact_checker_agent
from .final_writer_agent import final_writer_agent

_graph = None
_graph_lock = threading.Lock()


def build_research_graph(retriever, llm):
    workflow = StateGraph(ResearchState)

    workflow.add_node("research_agent", lambda s: research_agent(s, retriever, llm))
    workflow.add_node("summarizer_agent", lambda s: summarizer_agent(s, llm))
    workflow.add_node("fact_checker_agent", lambda s: fact_checker_agent(s, llm))
    workflow.add_node("final_writer_agent", lambda s: final_writer_agent(s, llm))

    workflow.add_edge(START, "research_agent")
    workflow.add_edge("research_agent", "summarizer_agent")
    workflow.add_edge("summarizer_agent", "fact_checker_agent")
    workflow.add_edge("fact_checker_agent", "final_writer_agent")
    workflow.add_edge("final_writer_agent", END)

    return workflow.compile()


def _get_graph():
    """Build the graph once and reuse it (thread-safe)."""
    global _graph
    if _graph is None:
        with _graph_lock:
            if _graph is None:
                _graph = build_research_graph(get_retriever(k=6), get_llm())
    return _graph


def _print_update(node_name, update, seconds):
    print("\n" + "=" * 70)
    print(f"✅ {node_name} finished in {seconds:.1f}s")
    print("=" * 70)
    for key, value in update.items():
        if key == "documents":
            print(f"[documents] {len(value)} chunks retrieved")
        elif key == "sources":
            print("[sources]")
            for s in value:
                print("   -", s)
        else:
            print(f"[{key}]\n{value}")
    print(flush=True)


def run_multi_agent_rag(question):
    state = {
        "question": question,
        "documents": [],
        "sources": [],
        "research_notes": "",
        "summary": "",
        "fact_check": "",
        "final_answer": "",
    }

    print("\n" + "#" * 70)
    print(f"QUESTION: {question}")
    print("#" * 70, flush=True)

    graph = _get_graph()
    last = time.time()

    for step in graph.stream(state, stream_mode="updates"):
        for node_name, update in step.items():
            now = time.time()
            _print_update(node_name, update, now - last)
            last = now
            state.update(update)

    print("\n🎉 Workflow completed.\n", flush=True)
    return state