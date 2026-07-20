import json
import logging
import uuid
from pathlib import Path

import streamlit as st

from src.documents.manager import DocumentManager
from src.rag.knowledge_base import KnowledgeBase

APP_ROOT = Path(__file__).resolve().parent
UPLOAD_ROOT = APP_ROOT / "data" / "uploads"
OUTPUT_ROOT = APP_ROOT / "data" / "outputs"
LOGS_DIR = APP_ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOGS_DIR / "app.log", encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("code_compiler")


def sanitize_course_name(course_name: str) -> str:
    cleaned_name = "".join(
        character if character.isalnum() or character in {"-", "_"} else "_"
        for character in course_name.strip()
    )
    return cleaned_name or "untitled-course"


def save_uploaded_files(uploaded_files, course_name: str) -> dict:
    if not uploaded_files:
        raise ValueError("No files were uploaded.")

    course_folder = sanitize_course_name(course_name)
    target_dir = UPLOAD_ROOT / course_folder
    target_dir.mkdir(parents=True, exist_ok=True)

    session_id = uuid.uuid4().hex[:8]
    saved_files: list[Path] = []
    for uploaded_file in uploaded_files:
        destination = target_dir / uploaded_file.name
        counter = 1
        while destination.exists():
            destination = target_dir / f"{destination.stem}_{counter}{destination.suffix}"
            counter += 1

        with destination.open("wb") as file_handle:
            file_handle.write(uploaded_file.getbuffer())

        saved_files.append(destination)

    metadata_dir = target_dir / "metadata"
    metadata_dir.mkdir(parents=True, exist_ok=True)
    metadata_path = metadata_dir / f"{session_id}.json"
    metadata = {
        "session_id": session_id,
        "course_name": course_name.strip(),
        "files": [str(path.relative_to(APP_ROOT)) for path in saved_files],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    logger.info(
        "Saved %s file(s) for course '%s' with session ID %s",
        len(saved_files),
        course_name.strip(),
        session_id,
    )

    return {
        "files": saved_files,
        "session_id": session_id,
        "metadata_path": metadata_path,
    }


def main() -> None:
    st.set_page_config(page_title="Code Compiler", page_icon="📚")

    st.title("Code Compiler 📚")
    st.caption("Turn your scattered notes into an AI textbook.")

    st.header("Upload your course materials")
    course_name = st.text_input("Course name", placeholder="e.g. Biology 101")
    uploaded_files = st.file_uploader(
        "Upload PDFs or images",
        type=["pdf", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
    )

    if st.button("Save uploads", type="primary"):
        if not course_name.strip():
            st.error("Please enter a course name before uploading files.")
        elif not uploaded_files:
            st.error("Please select at least one file to upload.")
        else:
            try:
                upload_result = save_uploaded_files(uploaded_files, course_name)
                target_dir = UPLOAD_ROOT / sanitize_course_name(course_name)
                manager = DocumentManager(output_dir=OUTPUT_ROOT)
                knowledge_base = KnowledgeBase()

                for saved_file in upload_result["files"]:
                    document = manager.process_file(saved_file, course_name, session_id=upload_result["session_id"])
                    knowledge_base.index_document(document)

                st.success(
                    f"Saved {len(upload_result['files'])} file(s) to {target_dir}."
                )
                st.info(f"Session ID: {upload_result['session_id']}")
                st.caption(
                    f"Metadata saved to {upload_result['metadata_path'].relative_to(APP_ROOT)}"
                )
                st.caption(f"Processed output saved to {OUTPUT_ROOT.relative_to(APP_ROOT)}")

                st.subheader("Uploaded files")
                for saved_file in upload_result["files"]:
                    st.write(saved_file.relative_to(APP_ROOT))
            except Exception as exc:
                st.error(f"Upload failed: {exc}")


if __name__ == "__main__":
    main()
