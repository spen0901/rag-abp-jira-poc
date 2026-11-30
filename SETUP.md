# Setup & Execution Guide: RAG-Powered Architecture Blueprint (ABP) Generator & Reviewer

This guide walks through setting up, configuring, and running the **RAG-Powered Architecture Blueprint (ABP) Generator & Reviewer** on Windows (`cmd.exe`) using local Ollama models, ChromaDB, and live Jira Cloud requirements.

---

## 1. Prerequisites

* **Operating System:** Windows 10/11 (`cmd.exe`)
* **Python:** Python 3.10 or higher
* **Ollama:** Installed locally and running (`ollama serve` or background desktop service)
* **Jira Cloud Account (Optional):** Required only when pulling live requirements via REST API v3; offline sample requirements work out of the box.

---

## 2. Pull Required Ollama Models

Download the local embedding and generation models used by the RAG pipeline:

```cmd
ollama pull nomic-embed-text
ollama pull qwen2.5:3b
```

Verify that both models are installed locally:

```cmd
ollama list
```

---

## 3. Create Virtual Environment & Install Dependencies

Open `cmd.exe`, navigate to the project directory, and activate a dedicated virtual environment:

```cmd
cd /d D:\arch-rag-demo
python -m venv .venv
.venv\Scripts\activate
```

Install the required Python libraries:

```cmd
pip install langchain langchain-community langchain-ollama chromadb requests python-docx
```

*(Note: If you maintain a `requirements.txt` file, you can run `pip install -r requirements.txt` instead.)*

---

## 4. Ingest Reference Architecture Blueprints

Populate the local persistent ChromaDB vector store (`.\chroma_db`) from your reference blueprints directory:

```cmd
python ingest.py
```

Verify that the `.\chroma_db` directory is created in your project root. This folder is excluded from version control via `.gitignore`.

---

## 5. Configure Requirement Source (`cmd.exe`)

### Option A: Live Jira Cloud Integration

Set the required environment variables in your active `cmd.exe` session before running the pipeline. Never hardcode credentials or commit API tokens to Git.

```cmd
set REQ_SOURCE=jira
set JIRA_BASE_URL=https://your-site.atlassian.net
set JIRA_USER_EMAIL=your-email@example.com
set JIRA_API_TOKEN=your-atlassian-api-token
set JIRA_ISSUE_KEY=KAN-4
```

### Option B: Offline / Sample Fallback Mode

To test the pipeline without connecting to Jira Cloud, set `REQ_SOURCE=local` (or leave `REQ_SOURCE` unset) so `fetch_requirement.py` uses the built-in sample requirement payload:

```cmd
set REQ_SOURCE=local
```

---

## 6. Run the ABP Generation & Review Pipeline

Execute the end-to-end workflow (requirement fetch $\rightarrow$ RAG retrieval $\rightarrow$ 10-section ABP generation & Mermaid sanitization $\rightarrow$ automated review report):

```cmd
python run_skills.py
```

### Expected Output Structure

1. **Generated Architecture Blueprint:** Compliant with the 10-section enterprise ABP standard:
   1. Objective
   2. Scope
   3. Assumptions
   4. Constraints
   5. Decisions
   6. Solution Context (`a` / `b`)
   7. Components
   8. Data
   9. Security
   10. Annexure
2. **Automated Review Report:** Validates section ordering, completeness, and sanitized Mermaid diagram syntax.

---

## 7. Security & Git Hygiene Checklist

* **Environment Variables Only:** Store Atlassian API tokens strictly in session environment variables or a local `.env` file excluded by `.gitignore`.
* **Excluded Artifacts:** Confirm `.gitignore` excludes `.env`, `Atlassian API Key.txt`, `.venv/`, `chroma_db/`, and generated blueprint output folders before pushing commits.
* **Token Rotation:** Immediately revoke and rotate your Atlassian API token in your Atlassian security settings if it is ever exposed in logs or commits.