import pymupdf
import re

def extract_pdf_pages(uploaded_files):
    """Extract readable text from uploaded PDFs and retain page references."""
    if uploaded_files is None:
        raise ValueError("No PDF documents uploaded.")

    if not isinstance(uploaded_files, (list, tuple)):
        uploaded_files = [uploaded_files]

    all_pages = []

    for index, uploaded in enumerate(uploaded_files):
        if isinstance(uploaded, bytes):
            pdf_bytes = uploaded
            filename = f"document_{index + 1}.pdf"
        else:
            filename = getattr(
                uploaded, "name", f"document_{index + 1}.pdf"
            )
            pdf_bytes = uploaded.getvalue()

        if not pdf_bytes:
            raise ValueError(f"{filename} is empty.")

        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                text = re.sub(r"(?<![A-Za-z])I(?=\s?\d)", "INR ", text)
                if text:
                    all_pages.append(
                        {
                            "text": text,
                            "source": filename,
                            "page": page_number,
                        }
                    )

    if not all_pages:
        raise ValueError(
            "No readable text found. The PDFs may be scanned images; "
            "this version does not include OCR."
        )

    return all_pages
