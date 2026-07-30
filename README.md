# Waypoint — Agentic IT Support System

Waypoint is an intelligent, autonomous IT support case management and orchestration system powered by **LangGraph**, **Groq LLM** (`llama-3.3-70b-versatile`), **FastAPI**, and a **React (Vite)** dashboard.

It processes IT support tickets through a multi-agent workflow:
- **Planner Agent**: Generates tool-tagged execution plans via LLM.
- **Executor Agent**: Runs plan steps using integrated IT tool registries.
- **Exception Agent**: Evaluates execution anomalies to auto-resolve low-risk hiccups or escalate sensitive security requests.
- **Escalation Agent**: Freezes cases requiring human intervention and handles human decision resumes.

---

## 🛠️ Project Structure

```text
Waypoint/
├── app/
│   ├── agents/
│   │   ├── escalation.py     # Human escalation resolution & graph resume
│   │   ├── graph.py          # LangGraph workflow, nodes, and conditional entry point
│   │   └── prompts.py        # Prompts for Planner & Exception LLM agents
│   ├── db.py                 # SQLite database persistence layer
│   ├── main.py               # FastAPI backend endpoints
│   └── tools.py              # IT support tool implementations & registry
├── data/
│   └── schema.sql            # SQLite database schema
├── frontend/                 # React (Vite) dashboard UI
│   ├── src/
│   │   ├── components/       # Queue, Detail panel, Trace timeline, Forms
│   │   ├── api.js            # API client
│   │   ├── App.jsx           # Main application view
│   │   └── App.css           # Styling
│   └── package.json
├── scripts/
│   ├── read_ticket.py        # CLI ticket reader
│   ├── resume_ticket.py      # CLI ticket resolution resume
│   ├── run_graph.py          # Standalone LangGraph execution runner
│   ├── sanity_check_groq.py  # Groq API diagnostic test
│   └── seed.py               # Database seed script with fixed test tickets
├── .env.example              # Environment variables template
├── requirements.txt          # Python dependencies
└── README.md
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- Conda environment or Python virtualenv
- Node.js 18+ (for Frontend)
- Groq API Key

### 2. Environment Setup

Copy `.env.example` to `.env` and fill in your Groq API key:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Backend Setup

Install dependencies:
```bash
pip install -r requirements.txt
```

Seed the SQLite database with test tickets (`TK-HAPPY`, `TK-DUPLICATE`, `TK-ADMIN`, `TK-WILDCARD`):
```bash
python scripts/seed.py
```

Start the FastAPI backend server:
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```
The API server will run at `http://localhost:8000` (API docs at `http://localhost:8000/docs`).

### 4. Frontend Setup

In a new terminal:
```bash
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** in your browser.

---

## 🧪 Testing Scenarios

1. **Happy Path (`TK-HAPPY`)**: Run ticket $\rightarrow$ Planner generates steps $\rightarrow$ Executor completes all steps $\rightarrow$ Ticket closes automatically.
2. **Auto-Resolvable Exception (`TK-DUPLICATE`)**: Run ticket $\rightarrow$ Duplicate detected $\rightarrow$ Exception Agent auto-resolves and closes ticket without human intervention.
3. **Security Escalation & Human Resume (`TK-ADMIN`)**: Run ticket $\rightarrow$ Fails on security signoff $\rightarrow$ Escalated to human $\rightarrow$ Enter human approval in UI $\rightarrow$ Execution resumes from next step to completion.

---

## 📜 License

MIT License.
