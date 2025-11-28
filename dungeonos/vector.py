from typing import List, Dict, Any
import numpy as np
import uuid

class VectorDocument:
    def __init__(self, text: str, metadata: Dict[str, Any]):
        self.id = str(uuid.uuid4())
        self.text = text
        self.metadata = metadata

class VectorStoreManager:
    """
    Enhanced in-memory vector store.
    Simulates Collections and Metadata filtering.
    """

    def __init__(self):
        self.documents: List[VectorDocument] = []

    def add_texts(self, texts: List[str], metadatas: List[Dict[str, Any]]):
        for text, meta in zip(texts, metadatas):
            self.documents.append(VectorDocument(text, meta))

    def search(self, query: str, k: int = 3, filter_metadata: Dict[str, Any] = None) -> List[str]:
        """
        Simulates semantic search with TF-IDF like scoring and metadata filtering.
        """
        # 1. Filter
        candidates = self.documents
        if filter_metadata:
            candidates = [
                doc for doc in self.documents
                if all(doc.metadata.get(k) == v for k, v in filter_metadata.items())
            ]

        if not candidates:
            return []

        # 2. Score (Basic Term Overlap / "Bag of Words")
        query_terms = set(query.lower().split())
        scores = []

        for doc in candidates:
            doc_terms = set(doc.text.lower().split())
            # Jaccard Similarityish
            intersection = query_terms.intersection(doc_terms)
            score = len(intersection) / (len(query_terms) + 1) # Simple score
            scores.append((score, doc))

        # 3. Sort and Retrieve
        scores.sort(key=lambda x: x[0], reverse=True)

        results = [item[1].text for item in scores[:k] if item[0] > 0]

        # Fallback for demo if no matches found
        # In a real system, we might return nothing, but for 'smooth' UX in a mock, we return random
        if not results and candidates:
             # Just return top 1 regardless of score if we strictly need results,
             # but better to handle empty if score is 0.
             # However, for 'Tutorial Journey', we want to return SOMETHING if the query is vague.
             return [candidates[0].text]

        return results

    def save_local(self, path: str):
        """Simulate saving to disk."""
        # In a real impl, we'd pickle or use numpy save
        pass

    def load_local(self, path: str):
        """Simulate loading from disk."""
        pass
