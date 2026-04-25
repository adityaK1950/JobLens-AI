<div align="center">

# 🎯 JobLens AI

### Stop Applying Blindly. Start Interviewing Confidently.

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
  <img src="https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
  <img src="https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black"/>
  <img src="https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white"/>
  <img src="https://img.shields.io/badge/Groq-LLaMA_3.3_70b-F55036?style=for-the-badge&logo=meta&logoColor=white"/>
  <img src="https://img.shields.io/badge/LangChain-0.2-1C3C3C?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white"/>
  <img src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge"/>
</p>

<p align="center">
  <b>
    🎯 Match Score &nbsp;·&nbsp;
    📊 Skills Gap &nbsp;·&nbsp;
    💬 Interview Questions &nbsp;·&nbsp;
    🗺️ Study Roadmap &nbsp;·&nbsp;
    📝 Resume Tips &nbsp;·&nbsp;
    🤖 AI Chat
  </b>
</p>

<br>

[💡 Why This Exists](#-why-this-exists) &nbsp;·&nbsp;
[🚀 Quick Start](#-quick-start) &nbsp;·&nbsp;
[🧠 How It Works](#-how-it-works) &nbsp;·&nbsp;
[✨ Features](#-features) &nbsp;·&nbsp;
[📊 Scoring](#-scoring-algorithm) &nbsp;·&nbsp;
[🗂️ Structure](#️-project-structure) &nbsp;·&nbsp;
[❓ FAQ](#-faq) &nbsp;·&nbsp;
[👨‍💻 Author](#-author)

</div>

---

## 💡 Why This Exists

> *You spend hours tailoring your resume.*
> *You still don't know if you'll pass the ATS screen.*
> *You prep for interviews without knowing what they'll actually ask.*
> *You apply blindly — and wonder why you don't hear back.*

Sound familiar? **JobLens AI** was built to fix exactly that.

Paste a job description. Upload your resume. In **30 seconds** you get a complete, personalized interview prep kit — powered by the same LLMs that top companies use internally.

```
❌ Before JobLens AI              ✅ After JobLens AI
──────────────────────────        ──────────────────────────────────────
🤷  "Am I even qualified?"    →   🎯  87% match score with full breakdown
📚  Generic interview prep    →   💬  Role-specific questions + ideal answers
❓  No idea what skills to add →  📊  Exact skills gap with priority ranking
⏳  Weeks of scattered prep   →   🗺️  Week-by-week structured study roadmap
📝  Same resume for every job →   ✨  AI-rewritten bullets tailored to the JD
🔇  Silence after applying    →   🤖  Ask the AI anything about the role
```

<!--
---

## 🖥️ Demo

> 📸 **Add a screen recording or GIF here** — record your screen using [ScreenToGif](https://www.screentogif.com/) (free, Windows) and drop the file in an `assets/` folder.

```
Tip: A 30-second GIF showing the full flow (paste JD → analyze → see results)
is the single most impactful thing you can add to this README.
Replace this block with:  ![Demo](assets/demo.gif)
```
-->

### What You Get in 30 Seconds

```
 1. Paste JD          2. Click Analyze       3. Get Your Kit
 ┌────────────┐        ┌────────────┐         ┌─────────────────────┐
 │ Job Desc * │        │            │         │  87% Match Score 🎯 │
 │ ┌────────┐ │  ───▶  │ Analyzing  │  ───▶   │  ─────────────────  │
 │ │  text  │ │        │    ...     │         │  📊 Gap Analysis    │
 │ └────────┘ │        │   ~30s     │         │  💬 8 Questions     │
 │ Resume     │        │            │         │  🗺️ 4-Week Plan     │
 │ (optional) │        └────────────┘         │  📝 Resume Tips     │
 └────────────┘                               │  🤖 Ask AI          │
                                              └─────────────────────┘
```

---

## ✨ Features

<details open>
<summary><b>🎯 AI Match Score</b></summary>
<br>
Not just a number — a transparent, weighted score combining three independent signals: keyword overlap, semantic similarity, and LLM assessment. You see exactly why you scored what you scored, in plain English.
</details>

<details>
<summary><b>📊 Skills Gap Analysis</b></summary>
<br>
Side-by-side breakdown of skills you already have vs. skills the role requires. Prioritized by importance so you know what to focus on first — not just a random list.
</details>

<details>
<summary><b>💬 Interview Questions</b></summary>
<br>
Role-specific questions generated from the actual JD — not generic "tell me about yourself" fluff. Each question comes with difficulty level (Easy/Medium/Hard), category (Technical/Behavioral/Situational), and ideal answer guidance.
</details>

<details>
<summary><b>🗺️ Study Roadmap</b></summary>
<br>
A week-by-week prep plan with specific topics, estimated hours, and resources. Built around the exact skills the role needs — not a generic "learn Python" suggestion.
</details>

<details>
<summary><b>📝 Resume Tips</b></summary>
<br>
AI-rewritten bullet points tailored to the job description. Shows you the original vs. improved version with an explanation of why the new version is stronger.
</details>

<details>
<summary><b>🤖 AI Chat (RAG)</b></summary>
<br>
Ask anything about the role, company, or your fit. Powered by Retrieval-Augmented Generation — the AI answers from the actual job description, not hallucinated context.
</details>

<details>
<summary><b>📋 Session History + Telegram Bot</b></summary>
<br>
Every analysis is saved. Revisit any session from the sidebar. Or run the full flow directly in Telegram — upload your resume, get your score, ask follow-up questions, all without opening a browser.
</details>

---

## 🧠 How It Works

```
📋 Paste Job Description  +  📄 Upload Resume (optional)
                │
                ▼
┌──────────────────────────────────────────────────────────┐
│                    ANALYSIS PIPELINE                      │
│                                                          │
│  ① Embed JD ──────── Chunk + embed → LanceDB            │
│  ② Keyword Score ─── TF-IDF cosine similarity           │
│  ③ Semantic Score ── sentence-transformers embeddings   │
│  ④ Parse Resume ──── Rule-based → LLM fallback          │
│  ⑤ RAG Retrieval ─── Top-k relevant JD chunks          │
│  ⑥ Build Prompt ──── Structured context assembly       │
│  ⑦ LLM Analysis ──── Groq llama-3.3-70b (async)       │
│  ⑧ Final Score ───── Weighted combination              │
│  ⑨ Persist ────────── PostgreSQL + LanceDB             │
└──────────────────────────────────────────────────────────┘
                │
                ▼
    ┌───────────────────────────┐
    │     RESULTS DASHBOARD     │
    │                           │
    │   Score · Gap · Questions │
    │   Roadmap · Tips · Chat   │
    └───────────────────────────┘
```

### System Architecture

```mermaid
graph TB
    User["👤 User (Browser)"] --> Nginx["🌐 nginx\n(reverse proxy)"]
    TG["📱 Telegram"] --> Bot["🤖 Bot Service"]
    Nginx --> Frontend["⚛️ React SPA\n(TypeScript)"]
    Nginx --> Backend["⚡ FastAPI Backend\n(Python 3.11)"]
    Bot --> Backend
    Backend --> Pipeline["🔄 Analysis Pipeline\n(9 steps)"]
    Pipeline --> LLM["🧠 Groq / OpenAI\n(LLaMA 3.3 70b)"]
    Pipeline --> Embedder["🧬 sentence-transformers\n(local)"]
    Pipeline --> VectorDB["📦 LanceDB\n(vector store)"]
    Pipeline --> DB["🗄️ PostgreSQL\n(sessions + chat)"]
    Frontend --> Backend
```

---

## 📊 Scoring Algorithm

The match score is **not a black box**. It's a transparent, weighted combination of three independent signals:

| Signal | Weight | Method | What it captures |
|--------|--------|--------|-----------------|
| 🔑 **Keyword Match** | **40%** | TF-IDF cosine similarity | Do your skills literally appear in the JD? |
| 🧬 **Semantic Match** | **30%** | Sentence-transformer embeddings | Does your experience *mean* the same thing, even with different words? |
| 🤖 **LLM Assessment** | **30%** | Structured LLM evaluation | Would a hiring manager say you're a fit? |

Every score comes with a plain-English explanation:

> *"Your score is 72% because 68% of JD keywords appear in your resume (40% weight), your experience has 71% semantic similarity to the role (30% weight), and the AI assessed your fit at 80% (30% weight)."*

---

## 🛠️ Tech Stack

| Layer | Technology | Why this choice |
|-------|-----------|----------------|
| 🧠 **LLM** | Groq (llama-3.3-70b) + OpenAI | Groq is ~10x faster than GPT-4 for structured output; OpenAI as fallback |
| 🔗 **Orchestration** | LangChain 0.2 | Pipeline chaining, RAG, prompt management |
| 🧬 **Embeddings** | sentence-transformers (local) | Zero API cost, ~50ms per batch, runs fully offline |
| 📦 **Vector DB** | LanceDB | Embedded, zero infra, file-based — no separate server needed |
| ⚡ **Backend** | FastAPI + Python 3.11 | Async-native, auto-docs, type-safe |
| 🗄️ **Database** | PostgreSQL + SQLAlchemy async | Production-grade, connection pooling, Alembic migrations |
| ⚛️ **Frontend** | React 18 + TypeScript + Vite | Type-safe, fast HMR, zero config |
| 🌐 **Proxy** | nginx | Reverse proxy, gzip, static asset caching, security headers |
| 🐳 **Infra** | Docker + Docker Compose | One-command full-stack deployment |
| 🤖 **Bot** | python-telegram-bot v21 | Async, modern Telegram API |

---

## 🗂️ Project Structure

```
joblens-ai/
│
├── 📂 app/                          ← FastAPI backend
│   ├── api/
│   │   ├── analysis.py              ← Core analysis endpoints
│   │   ├── chat.py                  ← RAG chat endpoint
│   │   └── documents.py             ← Document management
│   ├── pipeline/
│   │   ├── analysis_engine.py       ← 9-step pipeline orchestrator
│   │   ├── llm_provider.py          ← Groq / OpenAI abstraction layer
│   │   ├── scoring.py               ← Weighted scoring (40/30/30)
│   │   ├── embedder.py              ← Local sentence-transformer embeddings
│   │   ├── vector_store.py          ← LanceDB read/write operations
│   │   ├── resume_parser.py         ← 3-tier extraction: rules → LLM → raw
│   │   ├── qa_chain.py              ← RAG chat chain
│   │   ├── keyword_scorer.py        ← TF-IDF cosine similarity
│   │   └── steps/                   ← Modular, independently testable steps
│   │       ├── embedding_step.py
│   │       ├── scoring_step.py
│   │       ├── retrieval_step.py
│   │       ├── prompt_builder.py
│   │       ├── llm_step.py
│   │       └── persist_step.py
│   ├── db/
│   │   ├── models.py                ← SQLAlchemy ORM models
│   │   ├── session.py               ← Async session + connection pooling
│   │   └── migrations/              ← Alembic versioned migrations
│   ├── auth.py                      ← Bearer token authentication
│   ├── config.py                    ← Environment-driven configuration
│   ├── rate_limiter.py              ← Per-token + global LLM rate limits
│   └── main.py                      ← FastAPI app entry point + lifespan
│
├── 📂 frontend/                     ← React + TypeScript SPA
│   ├── src/
│   │   ├── components/
│   │   │   ├── AnalysisPanel.tsx    ← Tabbed results dashboard
│   │   │   ├── UploadSection.tsx    ← JD + resume input form
│   │   │   ├── StatusPoller.tsx     ← Async polling with spinner
│   │   │   ├── GapAnalysis.tsx      ← Skills gap visualization
│   │   │   ├── InterviewPrep.tsx    ← Interview questions display
│   │   │   ├── StudyRoadmap.tsx     ← Week-by-week roadmap
│   │   │   ├── ResumeBooster.tsx    ← Resume bullet improvements
│   │   │   ├── ScoreExplanation.tsx ← Transparent score breakdown
│   │   │   ├── ChatWindow.tsx       ← RAG chat interface
│   │   │   └── Sidebar.tsx          ← Session history
│   │   ├── api.ts                   ← Typed API client
│   │   ├── types.ts                 ← Full TypeScript interfaces
│   │   └── App.tsx                  ← Root component + view routing
│   ├── nginx.conf                   ← Production nginx config
│   └── Dockerfile                   ← Multi-stage build (node → nginx)
│
├── 📂 bot/
│   └── main.py                      ← Async Telegram bot
│
├── docker-compose.yml               ← Full stack: postgres + backend + frontend + bot
├── Dockerfile                       ← Backend: non-root, Alembic, 4 workers
├── requirements.txt                 ← Python dependencies
├── alembic.ini                      ← Migration configuration
├── .env.example                     ← Environment variable template
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop) installed and running
- A free API key from [Groq](https://console.groq.com) *(takes 30 seconds to get)*

### Step 1 — Clone
```bash
https://github.com/adityaK1950/JobLens-AI.git
cd JobLens-AI
```

### Step 2 — Configure
```bash
cp .env.example .env
```

Open `.env` and set these three values:
```env
GROQ_API_KEY=your-groq-api-key-here
API_TOKEN=any-random-secret-string-you-choose
POSTGRES_PASSWORD=choose-a-strong-password
```

### Step 3 — Launch
```bash
docker-compose up --build
```

Open **[http://localhost:3000](http://localhost:3000)** 🎉

> ⏱️ First launch takes ~3 minutes to build images. Subsequent starts take ~10 seconds.

---

### Local Development (without Docker)

```bash
# 1. Backend
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# 2. Frontend (new terminal)
cd frontend
npm ci
npm run dev
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |

---

## 🌐 API Reference

All endpoints require `Authorization: Bearer <API_TOKEN>` header (except `/health`).

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analysis/analyze` | Start a new analysis (returns session_id immediately, processes async) |
| `GET` | `/api/analysis/sessions` | List all past sessions |
| `GET` | `/api/analysis/sessions/{id}` | Get full session results |
| `GET` | `/api/analysis/sessions/{id}/score-explanation` | Detailed score breakdown with matched/missing keywords |
| `POST` | `/api/analysis/chat` | RAG chat — ask anything about a session's JD |
| `GET` | `/health` | Health check (no auth required) |

Interactive Swagger docs available at `/docs` when running locally.

---

## ⚙️ Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | Yes* | — | Groq API key (fast, free tier) |
| `OPENAI_API_KEY` | Yes* | — | OpenAI API key (alternative to Groq) |
| `API_TOKEN` | Yes | — | Bearer token for API authentication |
| `POSTGRES_PASSWORD` | Yes | — | PostgreSQL password |
| `POSTGRES_DB` | No | `joblens` | Database name |
| `POSTGRES_USER` | No | `joblens` | Database user |
| `LLM_PROVIDER` | No | `groq` | `groq` or `openai` |
| `LLM_MODEL` | No | auto | Model name override |
| `EMBEDDING_MODEL` | No | `all-MiniLM-L6-v2` | Sentence-transformers model |
| `LLM_TIMEOUT_SECONDS` | No | `30` | LLM call timeout |
| `RATE_LIMIT_RPM` | No | `60` | Requests per minute per token |
| `RATE_LIMIT_LLM_RPH` | No | `100` | Global LLM calls per hour |
| `DEBUG` | No | `false` | Disable auth (dev only) |

*Either `GROQ_API_KEY` or `OPENAI_API_KEY` is required.

---

## ❓ FAQ

<details>
<summary><b>Do I need to upload a resume?</b></summary>
<br>
No — resume is optional. Without it, you still get interview questions, a study roadmap, and a JD summary. With a resume, you additionally get a match score, skills gap analysis, and personalized resume tips.
</details>

<details>
<summary><b>How long does analysis take?</b></summary>
<br>
Typically 20–40 seconds depending on JD length and LLM response time. The UI shows a spinner and polls for completion automatically — you don't need to refresh.
</details>

<details>
<summary><b>Which LLM does it use?</b></summary>
<br>
By default, Groq's llama-3.3-70b — it's ~10x faster than GPT-4 for structured tasks and has a generous free tier. You can switch to OpenAI by setting `LLM_PROVIDER=openai` in your `.env`.
</details>

<details>
<summary><b>Is my data stored anywhere?</b></summary>
<br>
All data is stored locally in your own PostgreSQL database (running in Docker on your machine). Nothing is sent to any third-party service except the LLM API calls (Groq or OpenAI) which receive the JD and resume text for analysis.
</details>

<details>
<summary><b>Can I run this without Docker?</b></summary>
<br>
Yes — see the Local Development section above. You'll need Python 3.11+, Node 20+, and either SQLite (default) or a local PostgreSQL instance.
</details>

<details>
<summary><b>How accurate is the match score?</b></summary>
<br>
The score is a useful signal, not a guarantee. It combines three independent methods (keyword, semantic, LLM) to reduce bias from any single approach. A 70%+ score generally means strong alignment. Below 50% usually means significant skill gaps worth addressing before applying.
</details>

---

<details>
<summary><b>🔑 Key Technical Decisions</b></summary>
<br>

**Why Groq over OpenAI by default?**
Groq's llama-3.3-70b is ~10x faster than GPT-4 for structured output tasks and has a generous free tier — making the app snappy without burning API credits during development.

**Why LanceDB for vectors?**
LanceDB is embedded (no separate server), stores data as files, and has zero operational overhead. Perfect for a self-hosted app where you don't want to manage a Qdrant/Weaviate cluster.

**Why local embeddings (sentence-transformers)?**
Embedding JD chunks with OpenAI's API would add latency and cost. `all-MiniLM-L6-v2` runs locally in ~50ms per batch and produces embeddings good enough for semantic similarity at this scale.

**Why async everywhere?**
The analysis pipeline involves multiple I/O-bound operations (LLM calls, DB writes, vector store ops). FastAPI's async support means the server handles concurrent requests without blocking — critical when LLM calls take 5–15 seconds.

**Why a 9-step pipeline with separate step classes?**
Each step is independently testable, replaceable, and observable. Swapping the LLM provider, scoring algorithm, or persistence layer requires changing one file, not untangling spaghetti.

</details>

<details>
<summary><b>💡 Future Enhancements</b></summary>
<br>

- [ ] 🔥 **Batch analysis** — compare your resume against 10 JDs at once, ranked by fit
- [ ] 📊 **Progress tracking** — track skill improvements across sessions over time
- [ ] 🎙️ **Mock interview mode** — voice-based interview simulation with AI feedback
- [ ] 📄 **PDF export** — download your full prep kit as a formatted PDF
- [ ] 🔔 **Job alerts** — get notified when new matching roles appear
- [ ] 🌍 **Multi-language** — support for non-English job descriptions
- [ ] ☁️ **One-click cloud deploy** — Railway/Render deployment button
- [ ] 🔐 **User accounts** — multi-user support with personal history and analytics

</details>

---

## 🤝 Contributing

Contributions are welcome!

1. **Fork** the repository
2. **Create** your feature branch: `git checkout -b feature/amazing-feature`
3. **Commit** your changes: `git commit -m 'Add amazing feature'`
4. **Push** to the branch: `git push origin feature/amazing-feature`
5. **Open** a Pull Request

---

## 👨‍💻 Author

<div align="center">

**Your Name Here**

📍 Your City &nbsp;·&nbsp; 🎓 Your Degree &nbsp;·&nbsp; AI Engineer & Full-Stack Developer

<br>

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://linkedin.com/in/your-profile)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/your-username)
[![Email](https://img.shields.io/badge/Email-Contact_Me-D14836?style=for-the-badge&logo=gmail&logoColor=white)](mailto:your@email.com)

</div>

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

<br>

> *"Most people prepare for interviews. JobLens AI prepares you for* **the specific interview.***"* 🎯

<br>

⭐ **If this helped you land an interview — star the repo. It helps others find it.**

<br>

![Visitor Count](https://visitor-badge.laobi.icu/badge?page_id=your-username.joblens-ai&left_color=0f172a&right_color=0284c7)

</div>
