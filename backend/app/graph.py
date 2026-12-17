"""LangGraph workflows.

build_graph()  - the full pipeline with a human-approval interrupt (used by the CLI / tests and for local runs).
step_graph(n)  - the SAME node wrapped as a one-node graph. Serverless hosts (Vercel) cannot keep a process alive for a
                 whole run, so the engine executes the pipeline one agent per request, persisting the shared state."""
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .agents import NODE_FN, NODES, StartupState


def build_graph():
    g = StateGraph(StartupState)
    for name, fn in NODES:
        g.add_node(name, fn)
    names = [n for n, _ in NODES]
    g.add_edge(START, names[0])
    for a, b in zip(names, names[1:]):
        g.add_edge(a, b)
    g.add_edge(names[-1], END)
    return g.compile(checkpointer=MemorySaver(), interrupt_before=["finalize"])


_steps: dict = {}


def step_graph(name: str):
    if name not in _steps:
        g = StateGraph(StartupState)
        g.add_node(name, NODE_FN[name])
        g.add_edge(START, name)
        g.add_edge(name, END)
        _steps[name] = g.compile()
    return _steps[name]
