"""Semantic memory: ChromaDB vector search for document/FAQ retrieval."""
import os
from typing import List, Optional


class SemanticMemory:
    """Stores and retrieves documents using ChromaDB vector search.

    Uses OpenAI embeddings via Chroma's default embedding function.
    """

    def __init__(self, collection_name: str = "faq", persist_dir: str = "data/chroma_db"):
        self.collection_name = collection_name
        self.persist_dir = persist_dir
        self._client = None
        self._collection = None
        self._init_db()

    def _init_db(self) -> None:
        """Initialize ChromaDB client and collection."""
        import chromadb
        from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

        os.makedirs(self.persist_dir, exist_ok=True)
        self._client = chromadb.PersistentClient(path=self.persist_dir)

        # Use OpenAI embeddings if API key is available, else default
        api_key = os.getenv("OPENAI_API_KEY", "")
        if api_key and api_key != "your_openai_api_key_here":
            emb_fn = OpenAIEmbeddingFunction(
                api_key=api_key, model_name="text-embedding-3-small"
            )
        else:
            emb_fn = None  # fallback to default (all-MiniLM-L6-v2)

        self._collection = self._client.get_or_create_collection(
            name=self.collection_name, embedding_function=emb_fn
        )

    def add_documents(self, documents: List[str], ids: Optional[List[str]] = None) -> None:
        """Add documents to the semantic store."""
        if ids is None:
            ids = [f"doc_{i}" for i in range(len(documents))]
        self._collection.add(documents=documents, ids=ids)

    def add_document(self, document: str, doc_id: Optional[str] = None) -> None:
        """Add a single document."""
        if doc_id is None:
            count = self._collection.count()
            doc_id = f"doc_{count}"
        self._collection.add(documents=[document], ids=[doc_id])

    def query(self, query_text: str, n_results: int = 3) -> List[str]:
        """Query semantic memory and return top matching documents."""
        try:
            results = self._collection.query(query_texts=[query_text], n_results=n_results)
        except Exception:
            # Collection may have been recreated externally; re-init
            self._init_db()
            results = self._collection.query(query_texts=[query_text], n_results=n_results)
        docs = results.get("documents", [[]])[0]
        return docs if docs else []

    def get_all(self) -> List[str]:
        """Get all stored documents."""
        results = self._collection.get()
        return results.get("documents", [])

    def clear(self) -> None:
        """Clear all documents from the collection."""
        import chromadb
        from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction

        self._client.delete_collection(name=self.collection_name)

        # Recreate with the same embedding function to avoid conflicts
        api_key = os.getenv("OPENAI_API_KEY", "")
        if api_key and api_key != "your_openai_api_key_here":
            emb_fn = OpenAIEmbeddingFunction(
                api_key=api_key, model_name="text-embedding-3-small"
            )
        else:
            emb_fn = None

        self._collection = self._client.create_collection(
            name=self.collection_name, embedding_function=emb_fn
        )

    def to_prompt_section(self, query: str, n_results: int = 3) -> str:
        """Format semantic retrieval results for prompt injection."""
        hits = self.query(query, n_results=n_results)
        if not hits:
            return "(No relevant documents found)"
        lines = ["Relevant Information:"]
        for i, hit in enumerate(hits, 1):
            lines.append(f"  {i}. {hit}")
        return "\n".join(lines)
