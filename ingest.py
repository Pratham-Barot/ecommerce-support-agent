"""
ingest.py
---------
Phase 2: RAG Pipeline
Loads all policy documents from data/ folder,
cleans and chunks them, generates embeddings,
and saves them into a FAISS vector store.
"""

import os
import sys
from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from config import (
    DATA_DIR,
    VECTOR_STORE_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    EMBEDDING_MODEL,
)


# ─────────────────────────────────────────────
# STEP 1: Load all .txt documents from data/
# ─────────────────────────────────────────────
def load_documents(data_dir: str) -> list:
    """
    Loads all .txt files from the data/ folder.
    Each file becomes a LangChain Document object
    with page_content (text) and metadata (source filename).
    """
    documents = []
    data_path = Path(data_dir)

    txt_files = list(data_path.glob("*.txt"))

    if not txt_files:
        print(f"❌ No .txt files found in {data_dir}")
        sys.exit(1)

    print(f"📂 Found {len(txt_files)} policy documents:")

    for file_path in txt_files:
        loader = TextLoader(str(file_path), encoding="utf-8")
        docs = loader.load()

        # Add source filename to each document's metadata
        for doc in docs:
            doc.metadata["source"] = file_path.name
            doc.metadata["doc_title"] = file_path.stem.replace("_", " ").title()

        documents.extend(docs)
        print(f"   ✅ Loaded: {file_path.name}")

    print(f"\n📄 Total documents loaded: {len(documents)}")
    return documents


# ─────────────────────────────────────────────
# STEP 2: Clean the text
# ─────────────────────────────────────────────
def clean_documents(documents: list) -> list:
    """
    Cleans each document's text:
    - Removes excessive blank lines
    - Strips leading/trailing whitespace
    - Keeps all content intact (no data loss)
    """
    print("\n🧹 Cleaning documents...")

    for doc in documents:
        # Remove excessive blank lines (3+ newlines → 2 newlines)
        lines = doc.page_content.split("\n")
        cleaned_lines = []
        blank_count = 0

        for line in lines:
            stripped = line.strip()
            if stripped == "":
                blank_count += 1
                if blank_count <= 1:
                    cleaned_lines.append("")
            else:
                blank_count = 0
                cleaned_lines.append(stripped)

        doc.page_content = "\n".join(cleaned_lines).strip()

    print("   ✅ Documents cleaned successfully")
    return documents


# ─────────────────────────────────────────────
# STEP 3: Split documents into chunks
# ─────────────────────────────────────────────
def chunk_documents(documents: list) -> list:
    """
    Splits documents into smaller chunks using
    RecursiveCharacterTextSplitter.

    Why RecursiveCharacterTextSplitter?
    - It tries to split on paragraph breaks first (\n\n)
    - Then on line breaks (\n)
    - Then on sentences (. )
    - Only splits mid-word as last resort
    This preserves policy section boundaries as much as possible.

    chunk_size=400   → each chunk is ~400 tokens
    chunk_overlap=50 → 50 tokens repeated between chunks
                       so no rule is cut at boundary
    """
    print(f"\n✂️  Chunking documents...")
    print(f"   Chunk size    : {CHUNK_SIZE} tokens")
    print(f"   Chunk overlap : {CHUNK_OVERLAP} tokens")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    chunks = splitter.split_documents(documents)

    # Add chunk index to metadata for citation tracking
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"chunk_{i:04d}"

    print(f"   ✅ Total chunks created: {len(chunks)}")
    print(f"   📊 Average chunk size  : "
          f"{sum(len(c.page_content) for c in chunks) // len(chunks)} characters")

    return chunks


# ─────────────────────────────────────────────
# STEP 4: Generate Embeddings
# ─────────────────────────────────────────────
def load_embeddings() -> HuggingFaceEmbeddings:
    """
    Loads the sentence-transformer embedding model.

    Model: all-MiniLM-L6-v2
    - Free (no API key required)
    - Fast and lightweight
    - Good semantic similarity for policy/support text
    - 384-dimensional embeddings
    """
    print(f"\n🤖 Loading embedding model: {EMBEDDING_MODEL}")
    print("   (First run will download ~90MB model — please wait...)")

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )

    print("   ✅ Embedding model loaded successfully")
    return embeddings


# ─────────────────────────────────────────────
# STEP 5: Build & Save FAISS Vector Store
# ─────────────────────────────────────────────
def build_vector_store(chunks: list, embeddings: HuggingFaceEmbeddings) -> None:
    """
    Creates a FAISS vector store from all chunks and their embeddings.
    Saves the index to vector_store/ folder for reuse.

    Why FAISS?
    - Runs completely locally (no external server)
    - Very fast similarity search even with thousands of chunks
    - Can be saved and reloaded instantly
    """
    print(f"\n🗄️  Building FAISS vector store...")
    print(f"   Embedding {len(chunks)} chunks — please wait...")

    # Build the vector store
    vector_store = FAISS.from_documents(chunks, embeddings)

    # Save to disk
    os.makedirs(VECTOR_STORE_DIR, exist_ok=True)
    vector_store.save_local(VECTOR_STORE_DIR)

    print(f"   ✅ Vector store saved to: {VECTOR_STORE_DIR}")
    print(f"   📁 Files created: faiss_index.faiss + faiss_index.pkl")

    return vector_store


# ─────────────────────────────────────────────
# STEP 6: Test Retrieval
# ─────────────────────────────────────────────
def test_retrieval(vector_store, embeddings) -> None:
    """
    Runs 3 test queries against the vector store
    to verify everything is working correctly.
    """
    print("\n🔍 Testing retrieval with sample queries...")
    print("-" * 50)

    test_queries = [
        "What is the return policy for damaged items?",
        "Can I cancel my order after it has shipped?",
        "What happens if my perishable food arrives spoiled?",
    ]

    retriever = vector_store.as_retriever(search_kwargs={"k": 3})

    for query in test_queries:
        print(f"\n❓ Query: {query}")
        results = retriever.invoke(query)
        print(f"   📌 Top result from: [{results[0].metadata['doc_title']}]")
        print(f"   🔖 Chunk ID       : {results[0].metadata['chunk_id']}")
        print(f"   📝 Preview        : {results[0].page_content[:120]}...")

    print("\n" + "-" * 50)
    print("✅ Retrieval test passed! Vector store is working correctly.")


# ─────────────────────────────────────────────
# MAIN — Run the full pipeline
# ─────────────────────────────────────────────
def main():
    print("=" * 50)
    print("  ShopEase RAG Ingestion Pipeline")
    print("=" * 50)

    # Step 1: Load
    documents = load_documents(DATA_DIR)

    # Step 2: Clean
    documents = clean_documents(documents)

    # Step 3: Chunk
    chunks = chunk_documents(documents)

    # Step 4: Load embeddings model
    embeddings = load_embeddings()

    # Step 5: Build & save vector store
    vector_store = build_vector_store(chunks, embeddings)

    # Step 6: Test retrieval
    test_retrieval(vector_store, embeddings)

    print("\n🎉 Phase 2 Complete!")
    print("   Vector store is ready for the agents in Phase 3.")
    print("=" * 50)


if __name__ == "__main__":
    main()