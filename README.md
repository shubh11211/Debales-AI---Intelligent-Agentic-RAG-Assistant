# 🤖 Debales AI Assistant

An AI agent built with **LangGraph** that answers questions about Debales AI using **RAG** (Retrieval-Augmented Generation), and handles general questions using the **SerpAPI** web-search tool.

---

## 📁 Project Structure

```
debales-ai-agent/
│
├── scraper.py        # Step 1 – Scrapes Debales AI website → saves to data/
├── rag.py            # Builds FAISS vector store, exposes retrieve()
├── tools.py          # SerpAPI web-search LangChain tool
├── agent.py          # LangGraph workflow (router → rag/serp → generate)
│
├── cli.py            # Run as a terminal chatbot
├── app.py            # Run as a browser UI (Gradio)
│
├── data/             # Auto-created by scraper.py
│   ├── debales_kb.txt      # Raw scraped text
│   └── faiss_index/        # Vector embeddings (auto-saved)
│
├── requirements.txt
├── .env.example
└── README.md
```

---

## 🧠 How It Works

```
User Question
      │
      ▼
  [Router Node]  ← GPT-4o-mini classifies the query
      │
      ├── "debales" ──────► [RAG Node]  → search Debales AI docs
      │                                          │
      ├── "web" ──────────► [SERP Node] → Google web search
      │                                          │
      └── "both" ──► [RAG Node] → [SERP Node]   │
                                                 ▼
                                        [Generate Node]
                                    GPT-4o-mini writes the
                                    final answer from context
                                                 │
                                                 ▼
                                          Final Answer
```

### What each file does

| File | Purpose |
|---|---|
| `scraper.py` | Downloads text from Debales AI website pages |
| `rag.py` | Splits text into chunks → creates embeddings → stores in FAISS |
| `tools.py` | Wraps SerpAPI into a LangChain tool |
| `agent.py` | The LangGraph brain – routes, retrieves, generates |
| `cli.py` | Terminal interface |
| `app.py` | Browser interface via Gradio |

---

## ⚙️ Setup Instructions

### 1. Prerequisites

- Python 3.10 or 3.11 installed
- A terminal / command prompt

### 2. Clone / Download the project

```bash
# If you have git:
git clone <your-repo-url>
cd debales-ai-agent

# Or just unzip the downloaded folder and open a terminal there.
```

### 3. Create a virtual environment (recommended)

```bash
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

This installs: LangGraph, LangChain, OpenAI SDK, FAISS, BeautifulSoup, SerpAPI, Gradio, and more.

### 5. Set up API keys

Copy `.env.example` to `.env`:

```bash
# Windows:
copy .env.example .env

# Mac/Linux:
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
OPENAI_API_KEY=sk-...          ← from https://platform.openai.com/api-keys
SERP_API_KEY=...               ← from https://serpapi.com/dashboard
```

**How to get keys:**
- **OpenAI:** Go to https://platform.openai.com → API Keys → Create new key
- **SerpAPI:** Go to https://serpapi.com → Sign up (free tier: 100 searches/month) → Dashboard shows your key

### 6. Scrape the Debales AI website

```bash
python scraper.py
```

This downloads content from debales.ai and saves it to `data/debales_kb.txt`. You only need to run this **once**.

---

## 🚀 Running the Chatbot

### Option A – Terminal (CLI)

```bash
python cli.py
```

You'll see a prompt. Type your question and press Enter.

```
You: What does Debales AI do?
Assistant: Debales AI is a company that builds AI-powered sales tools...

You: What is the weather in Paris?
Assistant: (searches the web and answers)

You: exit
```

### Option B – Browser UI (Gradio)

```bash
python app.py
```

Open http://localhost:7860 in your browser. You'll see a chat interface.

---

## 💬 Example Queries

| Query | Route | What happens |
|---|---|---|
| "What does Debales AI do?" | RAG | Searches Debales AI docs |
| "What integrations does Debales AI support?" | RAG | Searches Debales AI docs |
| "Who is the CEO of OpenAI?" | Web | SerpAPI Google search |
| "What is LangGraph?" | Web | SerpAPI Google search |
| "Tell me about Debales AI pricing and compare with competitors" | Both | RAG + SerpAPI |

---

## 🛠 Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` again |
| `openai.AuthenticationError` | Check your `OPENAI_API_KEY` in `.env` |
| `Knowledge base not found` | Run `python scraper.py` first |
| `SERP_API_KEY is not set` | Add your SerpAPI key to `.env` |
| Gradio not opening | Visit http://127.0.0.1:7860 instead |

---

## 📋 Evaluation Checklist

- ✅ **Correct routing** – Router LLM classifies debales / web / both
- ✅ **RAG** – FAISS vector store with OpenAI embeddings
- ✅ **SERP API** – Google search via serpapi library
- ✅ **LangGraph workflow** – Clean node-based graph with conditional edges
- ✅ **No hallucination** – Model only answers from provided context
- ✅ **Two interfaces** – CLI (`cli.py`) and browser UI (`app.py`)
