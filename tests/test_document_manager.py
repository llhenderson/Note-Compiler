from pathlib import Path

from src.documents.manager import DocumentManager


def test_manager_routes_pdf_and_image(tmp_path: Path) -> None:
    manager = DocumentManager(output_dir=str(tmp_path))

    pdf_path = tmp_path / "sample.pdf"
    pdf_path.write_bytes(b"%PDF-1.4\n")

    image_path = tmp_path / "sample.png"
    image_path.write_bytes(b"fake-image")

    pdf_document = manager.process_file(pdf_path, course="Biology")
    image_document = manager.process_file(image_path, course="Biology")

    assert pdf_document.source_file == str(pdf_path)
    assert image_document.source_file == str(image_path)
    assert pdf_document.metadata["processor"] == "PDFProcessor"
    assert image_document.metadata["processor"] == "ImageProcessor"
