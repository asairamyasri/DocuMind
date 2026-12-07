import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


class DocumentVectorStore:
    """Create a FAISS index and retrieve the most similar PDF text chunks."""

    def __init__(self):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2"
        )
        self.index = None
        self.chunks = []

    def build(self, chunks):
        if not chunks:
            raise ValueError("No document chunks to index.")

        self.chunks = chunks
        texts = [chunk["text"] for chunk in chunks]

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        embeddings = np.asarray(embeddings, dtype="float32")

        self.index = faiss.IndexFlatIP(embeddings.shape[1])
        self.index.add(embeddings)

    def search(self, question, top_k=4, source=None):
        if self.index is None:
            raise RuntimeError("Index the PDFs before asking questions.")

        query_embedding = self.model.encode(
            [question],
            convert_to_numpy=True,
            normalize_embeddings=True,
        )
        query_embedding = np.asarray(query_embedding, dtype="float32")

        # When comparing a particular PDF, search all chunks first, then filter.
        search_count = len(self.chunks) if source else min(top_k, len(self.chunks))
        scores, indices = self.index.search(query_embedding, search_count)

        results = []
        for score, index in zip(scores[0], indices[0]):
            if index < 0:
                continue

            chunk = self.chunks[index]
            if source is not None and chunk["source"] != source:
                continue

            item = chunk.copy()
            item["similarity"] = float(score)
            results.append(item)

            if len(results) == top_k:
                break

        return results
