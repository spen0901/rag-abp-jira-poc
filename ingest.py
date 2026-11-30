import os
import glob
import shutil
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

BLUEPRINTS_DIR = "./blueprints"
DB_DIR = "./chroma_db"
EMBED_MODEL = "nomic-embed-text"

def build_index():
    # Reset local DB for clean rebuilds during testing
    if os.path.exists(DB_DIR):
        shutil.rmtree(DB_DIR)

    headers_to_split_on = [
        ("#", "blueprint_title"),
        ("##", "section"),
        ("###", "subsection"),
    ]
    md_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False
    )
    # Fallback splitter if any single section is very long
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    all_chunks = []
    md_files = glob.glob(os.path.join(BLUEPRINTS_DIR, "*.md"))

    if not md_files:
        print("No .md files found in ./blueprints. Add 2-3 blueprints first.")
        return

    for filepath in md_files:
        filename = os.path.basename(filepath)
        with open(filepath, "r", encoding="utf-8") as f:
            raw_text = f.read()

        header_docs = md_splitter.split_text(raw_text)
        split_docs = text_splitter.split_documents(header_docs)

        for idx, doc in enumerate(split_docs):
            doc.metadata["source_file"] = filename
            doc.metadata["blueprint_title"] = doc.metadata.get("blueprint_title", filename)
            doc.metadata["section"] = doc.metadata.get("section", "General")
            doc.metadata["chunk_id"] = f"{filename}::chunk_{idx}"
            all_chunks.append(doc)

    print(f"Loaded {len(md_files)} blueprints -> {len(all_chunks)} structured chunks.")

    embeddings = OllamaEmbeddings(model=EMBED_MODEL)
    Chroma.from_documents(
        documents=all_chunks,
        embedding=embeddings,
        persist_directory=DB_DIR,
        collection_name="architecture_blueprints"
    )
    print(f"Vector index successfully saved to {DB_DIR}")

if __name__ == "__main__":
    build_index()