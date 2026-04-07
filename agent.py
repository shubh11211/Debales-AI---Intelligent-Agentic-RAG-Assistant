"""
agent.py – LangGraph workflow that routes queries to RAG, SERP, or both,
           then generates a final grounded answer.

Graph topology:
  START
    │
    ▼
  [router]  ──── debales ────► [rag_node] ──────────────► [generate]
    │                                                          ▲
    ├─── web ──────────────► [serp_node] ──────────────────────┤
    │                                                          │
    └─── both ─► [rag_node] ──► [serp_node] ──────────────────┘
"""

from __future__ import annotations
import os
from typing import TypedDict, Literal
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from langchain_groq import ChatGroq
import rag
from tools import web_search

load_dotenv()

# ─────────────────────────── State ───────────────────────────

class AgentState(TypedDict):
    query: str
    route: str           # "debales" | "web" | "both"
    rag_context: str
    serp_context: str
    final_answer: str

# ─────────────────────────── LLM ─────────────────────────────

llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0)

# ─────────────────────────── Nodes ───────────────────────────

def router_node(state: AgentState) -> AgentState:
    """
    Classify the query so the graph knows which tools to use.
    Returns route = "debales" | "web" | "both"
    """
    system = """You are a routing assistant. 
Classify the user query into ONE of three categories:
  debales – the query is specifically about Debales AI (company, products, features, pricing, integrations, blog, team, etc.)
  web     – the query has NOTHING to do with Debales AI
  both    – the query involves Debales AI AND needs external/current information

Reply with ONLY the single word: debales, web, or both."""

    resp = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=state["query"]),
    ])
    route = resp.content.strip().lower()
    if route not in ("debales", "web", "both"):
        route = "web"   # safe fallback

    print(f"🔀 Routed to: [{route}]")
    return {**state, "route": route}


def rag_node(state: AgentState) -> AgentState:
    """Retrieve relevant chunks from the Debales AI knowledge base."""
    print("📚 Fetching RAG context…")
    context = rag.retrieve(state["query"])
    return {**state, "rag_context": context}


def serp_node(state: AgentState) -> AgentState:
    """Call the SerpAPI web-search tool."""
    print("🌐 Searching the web…")
    result = web_search.invoke({"query": state["query"]})   # invoke as LangChain tool
    return {**state, "serp_context": result}


def generate_node(state: AgentState) -> AgentState:
    """Generate the final answer using whatever context was gathered."""
    rag_ctx  = state.get("rag_context", "")
    serp_ctx = state.get("serp_context", "")

    context_parts = []
    if rag_ctx:
        context_parts.append(f"[Debales AI Knowledge Base]\n{rag_ctx}")
    if serp_ctx:
        context_parts.append(f"[Web Search Results]\n{serp_ctx}")

    context_block = "\n\n".join(context_parts) if context_parts else "No context available."

    system = """You are the Debales AI assistant.
Answer the user's question using ONLY the provided context.
If the context does not contain enough information to answer, say so honestly – do NOT make things up.
Be concise, helpful, and friendly."""

    resp = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=f"Context:\n{context_block}\n\nQuestion: {state['query']}"),
    ])
    return {**state, "final_answer": resp.content.strip()}

# ─────────────────── Conditional edge ───────────────────────

def route_decision(state: AgentState) -> Literal["rag_node", "serp_node", "both_rag"]:
    r = state.get("route", "web")
    if r == "debales":
        return "rag_node"
    if r == "web":
        return "serp_node"
    return "both_rag"   # "both" → hits RAG first, then SERP

# ─────────────────── Build the graph ─────────────────────────

def build_graph() -> StateGraph:
    g = StateGraph(AgentState)

    # Add nodes
    g.add_node("router",   router_node)
    g.add_node("rag_node", rag_node)
    g.add_node("serp_node", serp_node)
    g.add_node("generate",  generate_node)

    # START → router
    g.add_edge(START, "router")

    # router → conditional branch
    g.add_conditional_edges(
        "router",
        route_decision,
        {
            "rag_node":  "rag_node",
            "serp_node": "serp_node",
            "both_rag":  "rag_node",     # "both" path enters via rag_node
        },
    )

    # rag_node → check if we also need SERP
    def after_rag(state: AgentState):
        return "serp_node" if state.get("route") == "both" else "generate"

    g.add_conditional_edges("rag_node", after_rag, {
        "serp_node": "serp_node",
        "generate":  "generate",
    })

    # serp_node always goes to generate
    g.add_edge("serp_node", "generate")
    g.add_edge("generate",  END)

    return g.compile()


# ─────────────────── Public API ──────────────────────────────

_graph = None

def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def chat(query: str) -> str:
    """Single-turn chat. Returns the assistant's answer as a string."""
    graph = get_graph()
    initial_state: AgentState = {
        "query": query,
        "route": "",
        "rag_context": "",
        "serp_context": "",
        "final_answer": "",
    }
    result = graph.invoke(initial_state)
    return result["final_answer"]
