"""
retriever_agent.py
------------------
Agent 2: Policy Retriever Agent
- Loads the FAISS vector store
- Searches for relevant policy chunks
- Returns citations with content
"""

import json
import warnings
warnings.filterwarnings("ignore")

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

from config import (
    RETRIEVER_PROMPT,
    VECTOR_STORE_DIR,
    EMBEDDING_MODEL,
    TOP_K,
    LLM_MODEL,
    LLM_TEMPERATURE,
    GROQ_API_KEY,
)


class RetrieverAgent:
    def __init__(self):
        self.llm = ChatGroq(
            model=LLM_MODEL,
            temperature=LLM_TEMPERATURE,
            groq_api_key=GROQ_API_KEY,
        )
        self.name = "Policy Retriever Agent"
        self.embeddings   = self._load_embeddings()
        self.vector_store = self._load_vector_store()

    def _load_embeddings(self) -> HuggingFaceEmbeddings:
        return HuggingFaceEmbeddings(
            model_name=EMBEDDING_MODEL,
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True},
        )

    def _load_vector_store(self) -> FAISS:
        return FAISS.load_local(
            VECTOR_STORE_DIR,
            self.embeddings,
            allow_dangerous_deserialization=True,
        )

    def _retrieve_chunks(self, query: str) -> list:
        retriever = self.vector_store.as_retriever(
            search_type="similarity",
            search_kwargs={"k": TOP_K},
        )
        return retriever.invoke(query)

    def _format_chunks_for_prompt(self, chunks: list) -> str:
        formatted = []
        for i, chunk in enumerate(chunks):
            formatted.append(
                f"[Chunk {i+1}]\n"
                f"Source   : {chunk.metadata.get('doc_title', 'Unknown')}\n"
                f"Chunk ID : {chunk.metadata.get('chunk_id', 'unknown')}\n"
                f"Content  : {chunk.page_content}\n"
            )
        return "\n---\n".join(formatted)

    def run(self, summary: str, issue_type: str) -> dict:
        print(f"\n{'='*50}")
        print(f"📚 [{self.name}] Searching policy database...")

        search_query = f"{issue_type}: {summary}"
        raw_chunks   = self._retrieve_chunks(search_query)
        print(f"   🔎 Retrieved {len(raw_chunks)} chunks from vector store")

        formatted_chunks = self._format_chunks_for_prompt(raw_chunks)

        prompt = RETRIEVER_PROMPT.format(
            summary=summary,
            issue_type=issue_type,
            chunks=formatted_chunks,
        )

        response   = self.llm.invoke([HumanMessage(content=prompt)])
        raw_output = response.content.strip()

        try:
            result = json.loads(raw_output)
        except json.JSONDecodeError:
            start  = raw_output.find("{")
            end    = raw_output.rfind("}") + 1
            result = json.loads(raw_output[start:end])

        policy_count = len(result.get("relevant_policies", []))
        print(f"   ✅ Relevant policy sections found: {policy_count}")

        if result.get("policy_found"):
            for policy in result["relevant_policies"]:
                print(f"   📌 Citation: {policy['citation']}")
        else:
            print("   ⚠️  No relevant policy found — agent will abstain")

        return result