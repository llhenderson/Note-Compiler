from dataclasses import dataclass, field
from typing import List


@dataclass
class SourceReference:
    source_file: str
    page: int
    section: str


@dataclass
class Concept:
    title: str
    explanation: str
    difficulty: str
    source_refs: List[SourceReference] = field(default_factory=list)


@dataclass
class CodeExample:
    language: str
    code: str
    explanation: str


@dataclass
class Section:
    title: str
    summary: str
    concepts: List[Concept]
    examples: List[str]
    code_examples: List[CodeExample]
    key_takeaways: List[str]


@dataclass
class Chapter:
    title: str
    overview: str
    sections: List[Section]


@dataclass
class Textbook:
    course: str
    title: str
    chapters: List[Chapter]