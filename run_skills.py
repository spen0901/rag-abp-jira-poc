import os
import re
from datetime import datetime
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from fetch_requirement import resolve_requirement

DB_DIR = "./chroma_db"
SKILLS_DIR = "./skills"
OUTPUT_DIR = "./generated_blueprints"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen2.5:3b"  # Switch to qwen2.5:7b if preferred


def load_skill(filename: str) -> str:
    path = os.path.join(SKILLS_DIR, filename)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _section_sort_key(doc) -> tuple:
    sec = str(doc.metadata.get("section", "999")).strip()
    match = re.match(r"^(\d+)(?:\.([a-zA-Z0-9]+))?", sec)
    if match:
        num = int(match.group(1))
        sub = match.group(2) or ""
        return (num, sub)
    return (999, sec)


def get_reference_context(vectorstore: Chroma, topic: str, k: int = 8) -> str:
    docs = vectorstore.similarity_search(topic, k=k)
    seen_ids = set()
    unique_docs = []
    for d in docs:
        uid = d.metadata.get("chunk_id", d.page_content[:80])
        if uid not in seen_ids:
            seen_ids.add(uid)
            unique_docs.append(d)

    docs_sorted = sorted(unique_docs, key=_section_sort_key)
    blocks = []
    for d in docs_sorted:
        bp = d.metadata.get("blueprint_title", "Reference Blueprint")
        sec = d.metadata.get("section", "General")
        blocks.append(f"[{bp} - {sec}]\n{d.page_content}")
    return "\n\n---\n\n".join(blocks)


def verify_section_order(draft_text: str) -> bool:
    expected_headings = [
        "## 1. Objective",
        "## 2. Scope",
        "## 3. Assumptions",
        "## 4. Constraints",
        "## 5. Key Decisions",
        "## 6. Solution Context",
        "### 6.a Current State",
        "### 6.b Target State",
        "## 7. Component Building Blocks",
        "## 8. Data Architecture",
        "## 9. Security Architecture",
        "## 10. Annexure",
    ]
    positions = [draft_text.find(h) for h in expected_headings]
    if any(p == -1 for p in positions):
        return False
    return positions == sorted(positions)


def sanitize_mermaid_blocks(markdown_text: str) -> str:
    pattern = re.compile(r"(```mermaid\s*\n)(.*?)(```)", re.DOTALL)

    def _clean_block(match) -> str:
        header, body, footer = match.group(1), match.group(2), match.group(3)
        # Split glued edge/node statements like "]NextNode -->" or "NodeA]NodeB -->"
        fixed = re.sub(r"(\]|\)|\})\s*([A-Za-z_][A-Za-z0-9_]*\s*-->)", r"\1\n    \2", body)
        lines = [line.strip() for line in fixed.splitlines() if line.strip()]
        if not lines or not lines[0].startswith("flowchart"):
            lines = ["flowchart LR"] + lines
        formatted_body = "\n    ".join([lines[0]] + lines[1:])
        return f"{header}{formatted_body}\n{footer}"

    return pattern.sub(_clean_block, markdown_text)


def run_skill(skill_filename: str, context: str, user_input: str) -> str:
    skill_md = load_skill(skill_filename)
    llm = ChatOllama(model=CHAT_MODEL, temperature=0.1)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "{skill_md}\n\nReference Knowledge Base Excerpts:\n{context}"),
        ("human", "{user_input}"),
    ])
    chain = prompt | llm
    return chain.invoke({
        "skill_md": skill_md,
        "context": context,
        "user_input": user_input,
    }).content


def main():
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    vectorstore = Chroma(
        persist_directory=DB_DIR,
        embedding_function=embeddings,
        collection_name="architecture_blueprints",
    )

    default_requirement = (
        "Create a blueprint for a Partner Webhook & Event Notification Service that consumes "
        "order status events, delivers signed webhooks to external partners, and logs events for analytics."
    )
    requirement, req_source = resolve_requirement(default_requirement)
    print(f"Requirement Source: {req_source}\n")

    ref_context = get_reference_context(vectorstore, requirement, k=8)

    print("Running Skill 1: Architecture Blueprint Generator...")
    draft_bp = run_skill(
        "abp_generator_skill.md",
        context=ref_context,
        user_input=f"Source: {req_source}\n\nDraft an Architecture Blueprint for:\n{requirement}",
    )

    draft_bp = sanitize_mermaid_blocks(draft_bp)

    if verify_section_order(draft_bp):
        print("OK: All 10 blueprint sections verified in exact sequential order.")
    else:
        print("WARNING: One or more sections are missing or out of order in the generated draft.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    draft_path = os.path.join(OUTPUT_DIR, f"draft_abp_{stamp}.md")
    with open(draft_path, "w", encoding="utf-8") as f:
        f.write(draft_bp)
    print(f"Saved draft blueprint: {draft_path}\n")

    print("Running Skill 2: Architecture Blueprint Reviewer...")
    review_report = run_skill(
        "abp_reviewer_skill.md",
        context=ref_context,
        user_input=f"Review this candidate Architecture Blueprint:\n\n{draft_bp}",
    )

    review_path = os.path.join(OUTPUT_DIR, f"review_report_{stamp}.md")
    with open(review_path, "w", encoding="utf-8") as f:
        f.write(review_report)
    print(f"Saved review report: {review_path}\n")
    print("=== REVIEW SUMMARY ===")
    print(review_report)


if __name__ == "__main__":
    main()