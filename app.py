import streamlit as st
from langchain_ollama import OllamaEmbeddings, ChatOllama
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate

DB_DIR = "./chroma_db"
EMBED_MODEL = "nomic-embed-text"
CHAT_MODEL = "qwen2.5:3b"

SYSTEM_PROMPT = """You are an Enterprise Architecture Knowledge Assistant.
Answer the user's question using ONLY the provided Architecture Blueprint excerpts below.

Strict Rules:
1. Cite the exact Blueprint Title and Section for every claim using the format: [Blueprint Title - Section].
2. Do NOT use outside knowledge or assume components/SLAs/tools not explicitly stated in the excerpts.
3. If the provided excerpts do not contain enough information to answer the question, state clearly:
   "The loaded architecture blueprints do not contain information on this topic."
4. Keep answers structured, concise, and practical for an architect.

Blueprint Excerpts:
{context}
"""

@st.cache_resource
def load_vectorstore():
    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    return Chroma(
        persist_directory=DB_DIR,
        embedding_function=embeddings,
        collection_name="architecture_blueprints"
    )

st.set_page_config(page_title="Architecture Knowledge Base (RAG Demo)", layout="wide")
st.title("Architecture Blueprint Knowledge Base")
st.caption("Grounded Q&A with section-level citations across Architecture Blueprints")

vectorstore = load_vectorstore()

# Discover loaded blueprints from metadata for the filter dropdown
all_meta = vectorstore.get(include=["metadatas"])["metadatas"]
blueprint_titles = sorted(list({m.get("blueprint_title", "Unknown") for m in all_meta}))

# Sidebar Controls
with st.sidebar:
    st.header("Retrieval Controls")
    selected_bp = st.selectbox(
        "Scope / Filter by Blueprint",
        options=["All Blueprints"] + blueprint_titles
    )
    top_k = st.slider("Chunks to Retrieve (Top-K)", min_value=2, max_value=8, value=4)
    st.markdown("---")
    st.markdown(f"**Loaded Blueprints ({len(blueprint_titles)}):**")
    for bp in blueprint_titles:
        st.markdown(f"- {bp}")

# Query Input
query = st.text_input(
    "Ask an architecture question:",
    placeholder="e.g., How is authentication handled across these blueprints, and what trade-offs are noted?"
)

if st.button("Ask Knowledge Base", type="primary") and query.strip():
    with st.spinner("Searching blueprints and synthesizing cited answer..."):
        search_kwargs = {"k": top_k}
        if selected_bp != "All Blueprints":
            search_kwargs["filter"] = {"blueprint_title": selected_bp}

        retriever = vectorstore.as_retriever(search_kwargs=search_kwargs)
        docs = retriever.invoke(query)

        if not docs:
            st.warning("No matching blueprint sections found.")
        else:
            # Format context with explicit metadata headers for the LLM
            formatted_chunks = []
            for d in docs:
                bp = d.metadata.get("blueprint_title", "Unknown")
                sec = d.metadata.get("section", "General")
                src = d.metadata.get("source_file", "")
                formatted_chunks.append(
                    f"--- SOURCE: [{bp} | Section: {sec} | File: {src}] ---\n{d.page_content}"
                )
            context_block = "\n\n".join(formatted_chunks)

            llm = ChatOllama(model=CHAT_MODEL, temperature=0.0)
            prompt = ChatPromptTemplate.from_messages([
                ("system", SYSTEM_PROMPT),
                ("human", "{question}")
            ])
            chain = prompt | llm
            response = chain.invoke({"context": context_block, "question": query})

            st.subheader("Synthesized Answer")
            st.markdown(response.content)

            st.markdown("---")
            st.subheader(f"Supporting Blueprint Excerpts ({len(docs)} retrieved)")
            for i, d in enumerate(docs, start=1):
                bp = d.metadata.get("blueprint_title", "Unknown")
                sec = d.metadata.get("section", "General")
                src = d.metadata.get("source_file", "")
                with st.expander(f"{i}. {bp} — Section: {sec} ({src})"):
                    st.markdown(d.page_content)