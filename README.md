# Haseeb AI Lab

A privacy-first, local AI chat web application powered by **Ollama** and **Gemma 2B**, built with a **FastAPI** backend and a zero-dependency **HTML, CSS, and JavaScript** frontend.

Designed to run 100% locally with no external API keys, cloud dependencies, or data leaving your machine.

---

## Key Features

- **100% Local LLM Inference** — Connects directly to a local Ollama instance running `gemma:2b`, requiring no external API keys or internet access at runtime.
- **Modern Responsive UI** — Clean, single-page chat interface featuring dark and light themes, an animated welcome screen with starter prompts, typing indicators, one-click message copying, and a collapsible mobile sidebar.
- **Multi-Conversation History** — Create, revisit, and delete chat threads stored locally in browser `localStorage`, automatically passing up to the last 40 messages for multi-turn context.
- **Live Ollama Health Monitoring** — Periodically checks `/api/health` (every 15 seconds) and displays real-time connection and model readiness status in the sidebar.
- **Request Validation & Local Security** — Enforces Pydantic payload limits, restricts hosts via `TrustedHostMiddleware` (`localhost`, `127.0.0.1`, `testserver`), and handles offline or timeout states gracefully.
- **Automated Unit Tests** — Includes offline-safe endpoint tests using FastAPI `TestClient` and `httpx.MockTransport`.

---

## Technology Stack

| Layer | Technologies |
| --- | --- |
| **Backend** | Python, FastAPI, Uvicorn, Pydantic v2, HTTPX (async) |
| **AI Runtime & Model** | Ollama (`gemma:2b` / Gemma 2B) |
| **Frontend** | HTML5, CSS3 (Custom Properties, Responsive Grid/Flexbox), Vanilla JavaScript |
| **Testing** | FastAPI `TestClient`, `httpx.MockTransport`, `unittest.mock` |

---

## Architecture

```text
+---------------------------+        HTTP (JSON)        +-----------------------------+        Local REST API        +----------------------+
|   Browser Frontend        | ------------------------> |   FastAPI Backend           | -------------------------> |   Ollama Runtime     |
|   static/index.html       | <------------------------ |   main.py (127.0.0.1:8000)  | <------------------------- |   127.0.0.1:11434    |
|   - Chat UI & Themes      |   GET  /                  |   - Static File Serving     |   GET  /api/tags           |   - gemma:2b model   |
|   - localStorage History  |   GET  /api/health        |   - Input Validation        |   POST /api/chat           |                      |
|                           |   POST /api/chat          |   - Error Handling          |                            |                      |
+---------------------------+                           +-----------------------------+                            +----------------------+
```

### Project Structure

```text
haseeb-ai-lab/
├── main.py             # FastAPI application, validation models, and Ollama proxy routes
├── static/
│   └── index.html      # Complete single-file frontend (HTML, CSS, and JavaScript)
├── test_main.py        # Unit tests for routes, validation, and offline handling
├── requirements.txt    # Python package dependencies
├── .gitignore          # Git exclusions for venvs, caches, secrets, and model files
└── README.md           # Project documentation
```

### API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Serves the frontend chat interface (`static/index.html`). |
| `GET` | `/api/health` | Verifies Ollama connectivity and checks whether `gemma:2b` is available. |
| `POST` | `/api/chat` | Accepts `{ "messages": [...] }`, forwards to Ollama, and returns `{ "reply": "...", "model": "gemma:2b" }`. |
| `GET` | `/docs` | Interactive FastAPI Swagger UI documentation. |

---

## Installation

### Prerequisites

- **Python 3.10+**
- **[Ollama](https://ollama.com/)** installed locally

### 1. Clone the Repository

```bash
git clone https://github.com/<your-username>/haseeb-ai-lab.git
cd haseeb-ai-lab
```

### 2. Pull the Gemma 2B Model & Start Ollama

Verify Ollama is installed and pull the required model:

```bash
ollama pull gemma:2b
ollama list
```

Start the Ollama desktop application, or run the server manually in a separate terminal:

```bash
ollama serve
```

### 3. Set Up the Python Environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Execution Commands

### Start the Web Server

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

**macOS / Linux:**

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** in your browser (do not open `static/index.html` directly via `file://`). Confirm that the sidebar status displays **Ollama ready**, then start chatting. The first response may take a few extra seconds while Ollama loads `gemma:2b` into memory.

### Run Unit Tests

`test_main.py` mocks Ollama HTTP calls so tests run fast without requiring a live model:

```powershell
# Using pytest (if installed)
pytest -v

# Or directly with the virtual environment Python
.\.venv\Scripts\python.exe -c "import test_main; test_main.test_routes(); test_main.test_offline(); print('All tests passed')"
```

---

## Security & Scope Note

This application is intentionally built for **local-only execution**. It does not include user authentication, response streaming, or server-side database persistence, and is restricted to local hostnames via `TrustedHostMiddleware`. Do not expose this server directly to the public internet without adding authentication and production hardening.
