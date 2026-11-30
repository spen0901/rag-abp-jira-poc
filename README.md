# RAG-Powered Architecture Blueprint Generator & Reviewer

> **Full Setup & Runbook:** See [SETUP.md](SETUP.md) for step-by-step local Ollama, ChromaDB, Jira Cloud (`cmd.exe`) environment setup, and execution instructions.

Generates 10-section Architecture Blueprints (ABP) from reference blueprints in ChromaDB using local Ollama models (`nomic-embed-text`, `qwen2.5:3b`) and live Jira Cloud requirements.

## Required Environment Variables (cmd.exe)

```cmd
set REQ_SOURCE=jira
set JIRA_BASE_URL=[https://your-site.atlassian.net](https://your-site.atlassian.net)
set JIRA_USER_EMAIL=your-email@example.com
set JIRA_API_TOKEN=your-atlassian-api-token
set JIRA_ISSUE_KEY=KAN-4
```

## Run Pipeline

```cmd
python run_skills.py
```
