import base64
import os
from pathlib import Path
from typing import Any

from openai import OpenAI

from src.documents.models import Document, DocumentSection
from src.processors.base_processor import BaseProcessor


class ImageProcessor(BaseProcessor):
    name = "ImageProcessor"

    def process(self, file_path: str, course: str) -> Document:
        path = Path(file_path)
        suffix = path.suffix.lower()
        mime_type = "image/png" if suffix == ".png" else "image/jpeg"
        image_bytes = path.read_bytes()
        encoded_image = base64.b64encode(image_bytes).decode("utf-8")

        prompt = (
            "Convert this image into clean Markdown. Preserve headings, bullets, "
            "equations, and code blocks. Return only Markdown."
        )

        markdown = self._call_openai(prompt, encoded_image, mime_type)
        section = DocumentSection(heading="Image content", content=markdown, page=1)

        return Document(
            course=course,
            source_file=str(path),
            sections=[section],
            metadata={
                "processor": self.name,
                "mime_type": mime_type,
                "api_used": bool(os.getenv("OPENAI_API_KEY")),
            },
            markdown=markdown,
        )

    def _call_openai(self, prompt: str, encoded_image: str, mime_type: str) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return (
                "# Image content\n\n"
                "Unable to process image automatically because OPENAI_API_KEY is not configured."
            )

        client = OpenAI(api_key=api_key)
        response = client.responses.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4.1-mini"),
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {
                            "type": "input_image",
                            "image_url": f"data:{mime_type};base64,{encoded_image}",
                        },
                    ],
                }
            ],
        )

        output_text = getattr(response, "output_text", "")
        if output_text:
            return output_text.strip()

        for item in getattr(response, "output", []):
            for content_piece in getattr(item, "content", []):
                if getattr(content_piece, "type", None) == "output_text":
                    text = getattr(content_piece, "text", "")
                    if text:
                        return text.strip()

        return "# Image content\n\nUnable to extract markdown from the image response."
