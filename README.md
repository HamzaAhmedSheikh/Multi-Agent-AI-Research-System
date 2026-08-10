# 🔎 Multi-Agent AI Research System

The **Multi-Agent AI Research System** is an autonomous AI framework that uses multiple specialized agents to collaboratively research, analyze, and generate structured reports on any topic. It replaces single-model responses with a coordinated system of agents—**Search → Reader → Writer → Critic**—powered by LLMs and LangChain (LCEL).

Built using LangChain LCEL and a shared pipeline architecture, the system enables seamless collaboration between agents to produce accurate and well-structured research outputs. This project demonstrates a production-style agentic AI system designed for real-world research automation and intelligent workflow orchestration.

Run it two ways: a **Streamlit web app** or a simple **command-line pipeline**.

---

## ✨ How it works

The system chains four specialized roles, each handing its output to the next:

| # | Agent / Chain | Role | Tooling |
|---|---------------|------|---------|
| 01 | **Search Agent** | Gathers recent, reliable web information about the topic | Tavily web search |
| 02 | **Reader Agent** | Picks the most relevant URL and scrapes deeper content | `requests` + BeautifulSoup |
| 03 | **Writer Chain** | Drafts a full structured report (Intro, Findings, Conclusion, Sources) | LCEL prompt chain |
| 04 | **Critic Chain** | Reviews and scores the report, listing strengths & improvements | LCEL prompt chain |

The two agents are built with LangChain's `create_agent` (tool-using ReAct agents), while the Writer and Critic are deterministic LCEL chains (`prompt | llm | StrOutputParser`).

---

## 📂 Project structure

```
Multi-agent-research-system/
├── app.py                  # Streamlit web UI (staged progress, report download)
├── pipeline.py             # CLI pipeline — run the four stages from the terminal
├── agents.py               # Agent + chain definitions (Search, Reader, Writer, Critic)
├── tools.py                # LangChain tools: web_search (Tavily), scrape_url
├── .streamlit/config.toml  # App theme (colors, fonts, light/dark modes)
├── requirements.txt        # Python dependencies
├── .env                    # API keys (not committed)
└── README.md
```

---

## 🚀 Setup (with `uv`)

This project uses [**uv**](https://github.com/astral-sh/uv) as the package manager.

### 1. Install `uv` (if you don't have it)

```powershell
# Windows (PowerShell)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. Create a virtual environment

```bash
uv venv
```

Then activate it:

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bash
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
uv pip install -r requirements.txt
```

---

## 🔑 Configuration

Create a `.env` file in the project root with your API keys:

```env
OPENAI_API_KEY=sk-...your key...
TAVILY_API_KEY=tvly-...your key...
```

- **OpenAI** key → used by the `gpt-4o-mini` model (Search, Reader, Writer, Critic). Get one at <https://platform.openai.com>.
- **Tavily** key → used by the web search tool. Get a free key at <https://tavily.com>.

---

## ▶️ Running

### Web app (recommended)

```bash
uv run streamlit run app.py
```

Open the URL it prints (usually <http://localhost:8501>), enter a research topic, and click **Run Research Pipeline**. You'll watch each agent progress, then get the final report (downloadable as `.md`) plus critic feedback.

### Command line

```bash
uv run python pipeline.py
```

You'll be prompted for a topic, and each stage prints its output to the terminal.

---

## 🧠 Tech stack

- **LangChain** — agent orchestration & LCEL chains
- **OpenAI `gpt-4o-mini`** — the LLM behind every agent
- **Tavily** — real-time web search
- **BeautifulSoup + requests** — web scraping
- **Streamlit** — interactive web UI
- **uv** — fast Python package & environment management

---

## 📝 Notes

- All four agents share a single `gpt-4o-mini` model at `temperature=0` for consistent, factual output (see `agents.py`).
- The Reader agent only scrapes the first ~800 chars of search results to choose a URL, and scraping is capped at 3000 chars per page (`tools.py`) to keep token usage bounded.
- The web UI is themed via `.streamlit/config.toml` rather than custom CSS. It defines both light and dark modes, so the appearance toggle in the app menu stays available.
- Streamlit `>=1.57` is required — `app.py` uses newer layout and theming APIs.