from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import subprocess
import shutil
from typing import Any


@dataclass(slots=True)
class PDFPageChunk:
    page: int
    text: str


def pdf_page_count(pdf_path: Path) -> int | None:
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        return None

    result = subprocess.run(
        [pdfinfo, str(pdf_path)],
        check=True,
        capture_output=True,
        text=True,
    )
    for line in result.stdout.splitlines():
        if line.lower().startswith("pages:"):
            try:
                return int(line.split(":", 1)[1].strip())
            except ValueError:
                return None
    return None


def extract_text_with_pypdf(pdf_path: Path) -> list[PDFPageChunk]:
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception as exc:  # pragma: no cover
        raise RuntimeError("pypdf is not installed") from exc

    reader = PdfReader(str(pdf_path))
    chunks: list[PDFPageChunk] = []
    for index, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        chunks.append(PDFPageChunk(page=index, text=text.strip()))
    return chunks


def extract_pdf_document(pdf_path: Path) -> dict[str, Any]:
    pdf_path = pdf_path.expanduser().resolve()
    if not pdf_path.exists():
        raise FileNotFoundError(pdf_path)

    pages = pdf_page_count(pdf_path)
    chunks: list[PDFPageChunk] = []
    extraction_method = "unavailable"

    try:
        chunks = extract_text_with_pypdf(pdf_path)
        extraction_method = "pypdf"
    except Exception:
        chunks = []

    return {
        "path": str(pdf_path),
        "pages": pages,
        "method": extraction_method,
        "chunks": [{"page": chunk.page, "text": chunk.text} for chunk in chunks],
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Extract PDF text for ScanCar")
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--output", type=Path, default=None)
    args = parser.parse_args()

    payload = extract_pdf_document(args.pdf)
    output = json.dumps(payload, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output, encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
