import json
import logging
import uuid
from pathlib import Path
from typing import Optional

from src.documents.models import Document
from src.processors.image_processor import ImageProcessor
from src.processors.pdf_processor import PDFProcessor


class DocumentManager:
    def __init__(self, output_dir: str | Path | None = None, logger: Optional[logging.Logger] = None) -> None:
        self.output_dir = Path(output_dir or "data/outputs")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger or logging.getLogger("code_compiler")
        self.processors = {
            ".pdf": PDFProcessor(),
            ".png": ImageProcessor(),
            ".jpg": ImageProcessor(),
            ".jpeg": ImageProcessor(),
        }

    def process_file(self, file_path: str | Path, course: str, session_id: Optional[str] = None) -> Document:
        path = Path(file_path)
        extension = path.suffix.lower()
        if extension not in self.processors:
            raise ValueError(f"Unsupported file type: {extension}")

        processor = self.processors[extension]
        document = processor.process(str(path), course)
        document.metadata.setdefault("session_id", session_id)
        document.metadata["file_name"] = path.name

        output_path = self.save_document(document)
        self.logger.info("Processed %s with %s and saved %s", path.name, processor.name, output_path)
        return document

    def save_document(self, document: Document) -> Path:
        stem = Path(document.source_file).stem
        output_path = self.output_dir / f"{stem}_{uuid.uuid4().hex[:8]}.json"
        output_path.write_text(json.dumps(document.to_dict(), indent=2), encoding="utf-8")
        return output_path