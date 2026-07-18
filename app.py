from pathlib import Path

import streamlit as st

APP_ROOT = Path(__file__).resolve().parent
UPLOAD_ROOT = APP_ROOT / "data" / "uploads"


def sanitize_course_name(course_name: str) -> str:
    cleaned_name = "".join(
        character if character.isalnum() or character in {"-", "_"} else "_"
        for character in course_name.strip()
    )
    return cleaned_name or "untitled-course"


def save_uploaded_files(uploaded_files, course_name: str) -> list[Path]:
    if not uploaded_files:
        raise ValueError("No files were uploaded.")

    target_dir = UPLOAD_ROOT / sanitize_course_name(course_name)
    target_dir.mkdir(parents=True, exist_ok=True)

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

    return saved_files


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
                saved_files = save_uploaded_files(uploaded_files, course_name)
                target_dir = UPLOAD_ROOT / sanitize_course_name(course_name)
                st.success(f"Saved {len(saved_files)} file(s) to {target_dir}.")

                st.subheader("Uploaded files")
                for saved_file in saved_files:
                    st.write(saved_file.relative_to(APP_ROOT))
            except Exception as exc:
                st.error(f"Upload failed: {exc}")


if __name__ == "__main__":
    main()
