import streamlit as st

from rag.pdf_loader import extract_pdf_pages
from rag.chunker import create_chunks
from rag.rag_engine import DocumentRAG

st.set_page_config(page_title="DocuMind", page_icon="📚", layout="wide")

st.title("📚 DocuMind")
st.caption("Ask questions across your PDFs and compare two documents using Gemini.")

if "assistant" not in st.session_state:
    st.session_state.assistant = None
if "documents" not in st.session_state:
    st.session_state.documents = []
if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Document library")
    uploaded_files = st.file_uploader(
        "Upload PDF documents",
        type=["pdf"],
        accept_multiple_files=True,
    )

    if st.button("Index documents", type="primary", use_container_width=True):
        if not uploaded_files:
            st.error("Upload at least one PDF first.")
        else:
            try:
                with st.spinner("Reading PDFs and building the search index..."):
                    pages = extract_pdf_pages(uploaded_files)
                    chunks = create_chunks(pages)
                    assistant = DocumentRAG()
                    assistant.index_documents(chunks)

                st.session_state.assistant = assistant
                st.session_state.documents = sorted(
                    {page["source"] for page in pages}
                )
                st.session_state.messages = []
                st.success(
                    f"Indexed {len(st.session_state.documents)} PDFs "
                    f"into {len(chunks)} text chunks."
                )
            except Exception as exc:
                st.error(f"Could not index documents: {exc}")

    if st.session_state.documents:
        st.divider()
        st.write("**Indexed PDFs**")
        for filename in st.session_state.documents:
            st.write(f"• {filename}")

if st.session_state.assistant is None:
    st.info("Upload one or more PDFs in the sidebar, then click **Index documents**.")
    st.markdown(
        """
        **Included features**
        1. Ask questions across multiple PDFs.
        2. See the source document and page number for retrieved evidence.
        3. Compare the contents of two selected PDFs.
        """
    )
else:
    ask_tab, compare_tab = st.tabs(["Ask documents", "Compare documents"])

    with ask_tab:
        st.subheader("Ask a question")
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        question = st.chat_input("Ask something from your uploaded PDFs...")
        if question:
            st.session_state.messages.append(
                {"role": "user", "content": question}
            )
            with st.chat_message("user"):
                st.markdown(question)

            with st.chat_message("assistant"):
                try:
                    with st.spinner("Searching your PDFs and preparing an answer..."):
                        result = st.session_state.assistant.ask(question)
                    st.markdown(result["answer"])

                    with st.expander("Sources used"):
                        for source in result["sources"]:
                            st.markdown(
                                f"**{source['source']} — Page {source['page']}**"
                            )
                            st.write(source["text"])
                    st.session_state.messages.append(
                        {"role": "assistant", "content": result["answer"]}
                    )
                except Exception as exc:
                    st.error(f"Could not answer the question: {exc}")

    with compare_tab:
        st.subheader("Compare two PDFs")
        if len(st.session_state.documents) < 2:
            st.info("Upload and index at least two PDFs to use comparison.")
        else:
            left, right = st.columns(2)
            with left:
                doc_a = st.selectbox(
                    "First document",
                    st.session_state.documents,
                    key="compare_doc_a",
                )
            with right:
                alternatives = [
                    name for name in st.session_state.documents if name != doc_a
                ]
                doc_b = st.selectbox(
                    "Second document",
                    alternatives,
                    key="compare_doc_b",
                )

            compare_question = st.text_input(
                "What should be compared?",
                value="Compare the main rules, requirements, and exceptions.",
            )

            if st.button("Compare documents", type="primary"):
                try:
                    with st.spinner("Retrieving passages from both PDFs..."):
                        result = st.session_state.assistant.compare_documents(
                            doc_a, doc_b, compare_question
                        )
                    st.markdown(result["answer"])
                    with st.expander("Source passages used"):
                        for source in result["sources"]:
                            st.markdown(
                                f"**{source['source']} — Page {source['page']}**"
                            )
                            st.write(source["text"])
                except Exception as exc:
                    st.error(f"Could not compare documents: {exc}")
