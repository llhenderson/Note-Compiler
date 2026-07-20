import uuid

import tiktoken

from src.documents.models import Document, DocumentChunk


class Chunker:

    def __init__(self,model="gpt-4.1",chunk_size=800,overlap=150,):
        self.encoding = tiktoken.encoding_for_model(model)
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk_document(
        self,
        document: Document,
    ) -> list[DocumentChunk]:

        chunks = []

        for section in document.sections:

            tokens = self.encoding.encode(section.content)

            start = 0

            while start < len(tokens):

                end = start + self.chunk_size

                text = self.encoding.decode(
                    tokens[start:end]
                )

                chunks.append(

                    DocumentChunk(

                        id=str(uuid.uuid4()),

                        course=document.course,

                        source_file=document.source_file,

                        section=section.heading,

                        page=section.page,

                        text=text,

                        metadata={
                            "course": document.course,
                            "source": document.source_file,
                            "page": section.page,
                            "section": section.heading,
                        },
                    )
                )

                start += self.chunk_size - self.overlap

        return chunks
    
    