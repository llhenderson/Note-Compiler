import sys
from pathlib import Path

import fitz
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.documents.manager import DocumentManager
from src.rag.knowledge_base import KnowledgeBase


def create_sample_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "Lecture 4: Recursion\n\nRecursion is when a function calls itself. "
        "A recursive function needs a base case to stop. In CS301, recursion is often taught with factorial and Fibonacci examples.",
    )
    doc.save(path)
    doc.close()


st.set_page_config(page_title="RAG Demo", page_icon="🧠")
st.title("Temporary RAG Demo")
st.caption("Process a sample PDF, index it, and retrieve matching chunks.")

if st.button("Run demo"):
    with st.spinner("Processing and retrieving..."):
        root = Path(__file__).resolve().parents[1]
        pdf_path = root / "lecture4.pdf"
        create_sample_pdf(pdf_path)

        manager = DocumentManager(output_dir=root / "data" / "outputs")
        document = manager.process_file(pdf_path, course="CS301")

        knowledge_base = KnowledgeBase()
        knowledge_base.index_document(document)
        results = knowledge_base.search("What is recursion?")

    st.success("Demo completed")
    for result in results:
        st.subheader("Retrieved chunk")
        st.json(result.metadata)
        st.write(result.text[:250])
        st.divider()
