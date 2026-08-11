from __future__ import annotations

from pathlib import Path

from bs4 import BeautifulSoup
from langchain_core.documents import Document
from pypdf import PdfReader

from backend.app.core.errors import DocumentIngestionError


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md", ".html", ".htm"}


class DocumentLoaderService:
    def load_directory(self, folder: Path) -> tuple[list[Document], int]:
        folder.mkdir(parents=True, exist_ok=True)
        documents: list[Document] = []
        files_processed = 0

        for path in sorted(folder.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue
            documents.extend(self.load_file(path))
            files_processed += 1

        return documents, files_processed

    def load_file(self, path: Path) -> list[Document]:
        suffix = path.suffix.lower()
        try:
            if suffix == ".pdf":
                return self._load_pdf(path)
            if suffix in {".html", ".htm"}:
                text = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser").get_text("\n")
            else:
                text = path.read_text(encoding="utf-8")
            return [Document(page_content=text, metadata={"source": str(path), "page": None})]
        except Exception as exc:
            raise DocumentIngestionError(f"Failed to read {path}: {exc}") from exc

    @staticmethod
    def _load_pdf(path: Path) -> list[Document]:
        reader = PdfReader(str(path))
        docs: list[Document] = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = (page.extract_text() or "").strip()
            if text:
                docs.append(
                    Document(
                        page_content=text,
                        metadata={"source": str(path), "page": page_number},
                    )
                )
        return docs
