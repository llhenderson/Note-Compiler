from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class DocumentSection:
    heading: str
    content: str
    page: int


@dataclass
class Document:
    course: str
    source_file: str
    sections: list[DocumentSection]
    metadata: Dict[str, Any] = field(default_factory=dict)
    markdown: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "course": self.course,
            "source_file": self.source_file,
            "sections": [
                {"heading": section.heading, "content": section.content, "page": section.page}
                for section in self.sections
            ],
            "metadata": self.metadata,
            "markdown": self.markdown,
        }

@dataclass
class DocumentChunk:
    id: str
    course: str
    source_file: str
    section: str
    page: int
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)