import logging
from pathlib import Path

import fitz

from src.documents.models import Document, DocumentSection
from src.processors.base_processor import BaseProcessor

logger = logging.getLogger("code_compiler")


class PDFProcessor(BaseProcessor):
    name = "PDFProcessor"

    def process(self, file_path: str, course: str) -> Document:
        path = Path(file_path)
        sections: list[DocumentSection] = []

        try:
            document = fitz.open(path)
            for page_number, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if not text:
                    continue
                sections.append(
                    DocumentSection(
                        heading=f"Page {page_number}",
                        content=text,
                        page=page_number,
                    )
                )
            document.close()
        except Exception as exc:  # pragma: no cover - defensive path
            logger.exception("Failed to parse PDF %s", path)
            sections = [
                DocumentSection(
                    heading="Parse error",
                    content=f"Unable to extract text from the PDF. {exc}",
                    page=1,
                )
            ]

        markdown_sections = [f"## {section.heading}\n\n{section.content}" for section in sections]
        markdown = "\n\n".join(markdown_sections) if markdown_sections else "# PDF content"

        return Document(
            course=course,
            source_file=str(path),
            sections=sections,
            metadata={
                "processor": self.name,
                "pages": len(sections),
                "parse_error": "Unable to extract text from the PDF." if len(sections) == 1 and sections[0].heading == "Parse error" else None,
            },
            markdown=markdown,
        )
