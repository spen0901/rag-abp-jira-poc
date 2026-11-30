import base64
import json
import os
import re
from urllib.parse import quote
from urllib.request import Request, urlopen


def _strip_html(html_text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html_text or "")
    return re.sub(r"\s+", " ", text).strip()


def _extract_adf_text(node) -> str:
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return " ".join(part for part in (_extract_adf_text(item) for item in node) if part)
    if isinstance(node, dict):
        if node.get("type") == "text" and isinstance(node.get("text"), str):
            return node["text"]
        content = node.get("content")
        if content is not None:
            return _extract_adf_text(content)
    return ""


def _http_get_json(url: str, email: str, token: str) -> dict:
    auth = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
    req = Request(
        url,
        headers={
            "Authorization": f"Basic {auth}",
            "Accept": "application/json",
        },
    )
    with urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_jira_requirement(issue_key: str) -> str:
    base_url = os.getenv("JIRA_BASE_URL", "").rstrip("/")
    email = os.getenv("JIRA_USER_EMAIL", "")
    token = os.getenv("JIRA_API_TOKEN", "")
    local_file = os.getenv("JIRA_SAMPLE_FILE", "./sample_inputs/jira_issue.json")

    if base_url and email and token and issue_key:
        url = f"{base_url}/rest/api/3/issue/{quote(issue_key)}"
        data = _http_get_json(url, email, token)
        fields = data.get("fields", {})
        summary = fields.get("summary", "")
        desc_obj = fields.get("description")
        if isinstance(desc_obj, dict):
            desc = _extract_adf_text(desc_obj)
        else:
            desc = desc_obj or ""
        return f"[Jira {issue_key}] {summary}\n\nDetails:\n{desc}".strip()

    if os.path.exists(local_file):
        with open(local_file, "r", encoding="utf-8") as f:
            sample = json.load(f)
        return (
            f"[Jira {sample.get('key', issue_key or 'SAMPLE-101')}] "
            f"{sample.get('summary', '')}\n\nDetails:\n{sample.get('description', '')}"
        ).strip()

    return ""


def get_confluence_requirement(page_id: str) -> str:
    base_url = os.getenv("CONFLUENCE_BASE_URL", "").rstrip("/")
    email = os.getenv("CONFLUENCE_USER_EMAIL", "")
    token = os.getenv("CONFLUENCE_API_TOKEN", "")
    local_file = os.getenv("CONFLUENCE_SAMPLE_FILE", "./sample_inputs/confluence_page.md")

    if base_url and email and token and page_id:
        url = f"{base_url}/wiki/rest/api/content/{quote(page_id)}?expand=body.storage,title"
        data = _http_get_json(url, email, token)
        title = data.get("title", f"Page {page_id}")
        html_body = data.get("body", {}).get("storage", {}).get("value", "")
        return f"[Confluence: {title}]\n\n{_strip_html(html_body)}".strip()

    if os.path.exists(local_file):
        with open(local_file, "r", encoding="utf-8") as f:
            return f"[Confluence Sample]\n\n{f.read().strip()}"

    return ""


def resolve_requirement(default_requirement: str) -> tuple[str, str]:
    source = os.getenv("REQ_SOURCE", "default").strip().lower()
    issue_key = os.getenv("JIRA_ISSUE_KEY", "").strip()
    page_id = os.getenv("CONFLUENCE_PAGE_ID", "").strip()

    if source == "jira":
        text = get_jira_requirement(issue_key)
        if text:
            return text, f"Jira ({issue_key or 'local sample'})"
    elif source == "confluence":
        text = get_confluence_requirement(page_id)
        if text:
            return text, f"Confluence ({page_id or 'local sample'})"

    return default_requirement, "Default Prompt"