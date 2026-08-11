from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path


@dataclass(frozen=True)
class IndexManifest:
    embedding_provider: str
    embedding_model: str
    chunk_size: int
    chunk_overlap: int
    document_fingerprint: str
    created_at: str

    @classmethod
    def create(
        cls,
        embedding_provider: str,
        embedding_model: str,
        chunk_size: int,
        chunk_overlap: int,
        docs_dir: Path,
    ) -> "IndexManifest":
        return cls(
            embedding_provider=embedding_provider,
            embedding_model=embedding_model,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            document_fingerprint=fingerprint_documents(docs_dir),
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def save(self, path: Path) -> None:
        path.write_text(json.dumps(asdict(self), indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "IndexManifest | None":
        if not path.exists():
            return None
        try:
            return cls(**json.loads(path.read_text(encoding="utf-8")))
        except Exception:
            return None

    def compatible_with(self, other: "IndexManifest") -> bool:
        return (
            self.embedding_provider == other.embedding_provider
            and self.embedding_model == other.embedding_model
            and self.chunk_size == other.chunk_size
            and self.chunk_overlap == other.chunk_overlap
            and self.document_fingerprint == other.document_fingerprint
        )


def fingerprint_documents(docs_dir: Path) -> str:
    digest = hashlib.sha256()
    if not docs_dir.exists():
        return digest.hexdigest()

    for path in sorted(p for p in docs_dir.rglob("*") if p.is_file()):
        digest.update(str(path.relative_to(docs_dir)).encode("utf-8"))
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
    return digest.hexdigest()
