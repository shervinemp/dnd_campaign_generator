from typing import List, Dict, Any, Optional
from dungeonos.interfaces import VectorDatabase

class IngestionService:
    """
    Service to ingest documents (text, code, manuals) into the Vector Store.
    This enables the 'Tutorial Journey' use case where the world is built from docs.
    """

    def __init__(self, vector_db: VectorDatabase):
        self.vector_db = vector_db

    def ingest_documents(self, documents: List[str], source_name: str = "user_upload"):
        """
        Chunks and stores documents.
        """
        if not documents:
            print("[Ingestion] No documents provided. Skipping.")
            return

        print(f"[Ingestion] Processing {len(documents)} documents from {source_name}...")

        chunks = []
        metadatas = []

        for i, doc in enumerate(documents):
            if not doc or not doc.strip():
                continue

            # Naive chunking for now (split by paragraphs or fixed size)
            # In a real system, we'd use a proper text splitter.
            doc_chunks = self._chunk_text(doc)
            for j, chunk in enumerate(doc_chunks):
                if not chunk.strip():
                    continue
                chunks.append(chunk)
                metadatas.append({
                    "source": source_name,
                    "doc_id": i,
                    "chunk_id": j,
                    "type": "documentation"
                })

        if chunks:
            self.vector_db.add_texts(chunks, metadatas)
        print(f"[Ingestion] Stored {len(chunks)} vectors.")

    def _chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        """Simple chunker."""
        if not text:
            return []

        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            current_chunk.append(word)
            current_length += len(word) + 1
            if current_length >= chunk_size:
                chunks.append(" ".join(current_chunk))
                current_chunk = []
                current_length = 0

        if current_chunk:
            chunks.append(" ".join(current_chunk))

        return chunks
