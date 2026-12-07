import os

from google import genai
from google.genai import types

from rag.vector_store import DocumentVectorStore


class DocumentRAG:
    """PDF retrieval plus Gemini answers grounded in the retrieved passages."""

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY is not set. Add your Gemini API key to the environment."
            )

        self.client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=30000),
        )
        self.model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.vector_store = DocumentVectorStore()

    def index_documents(self, chunks):
        self.vector_store.build(chunks)

    @staticmethod
    def _format_context(retrieved):
        return "\n\n".join(
            f"[Source: {item['source']}, Page: {item['page']}]\n{item['text']}"
            for item in retrieved
        )

    def _generate(self, prompt):
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=2500,
            ),
        )
        return response.text or "The model returned an empty response."

    def ask(self, question):
        if not question.strip():
            raise ValueError("Please enter a question.")

        retrieved = self.vector_store.search(question, top_k=4)
        if not retrieved:
            raise ValueError("No relevant passages were found.")

        context = self._format_context(retrieved)
        prompt = f"""
Compare the two documents using ONLY the retrieved excerpts.

Organize your answer under these headings:
1. Scope
2. Booking and flight rules
3. Accommodation
4. Meals and local transport
5. Claims and deadlines
6. Exceptions and other changes

For every section:
- Explain Document A's rule.
- Explain Document B's rule.
- Clearly state what changed.
- If unchanged, mention that.
- Cite the exact filename and page number.

Do not invent information or repeat points.
If evidence is missing, explicitly say so.

End with at most 5 key changes.
Keep the entire answer under 300 words.
Do not reproduce the source passages.
Do not add a separate "Source passages used" section.
Cite sources inline using filename and page number.

DOCUMENT A: {document_a}
DOCUMENT B: {document_b}

QUESTION: {question}

EXCERPTS:
{context}
"""
        return {"answer": self._generate(prompt), "sources": retrieved}

    def compare_documents(self, document_a, document_b, question):
        if document_a == document_b:
            raise ValueError("Choose two different documents.")

        passages_a = self.vector_store.search(
            question, top_k=3, source=document_a
        )
        passages_b = self.vector_store.search(
            question, top_k=3, source=document_b
        )

        if not passages_a or not passages_b:
            raise ValueError(
                "Could not retrieve enough text from both documents for comparison."
            )

        retrieved = passages_a + passages_b
        context = self._format_context(retrieved)

        prompt = f"""
You compare information in two uploaded documents.

Use only the excerpts below.
- Explain similarities and differences relevant to the user's request.
- Do not assume that one document overrides the other.
- If a detail is missing from one document, say so.
- Cite every important point with the document name and page number.
- Do not invent information.

COMPARISON REQUEST:
{question}

DOCUMENT EXCERPTS:
{context}
"""
        return {"answer": self._generate(prompt), "sources": retrieved}
