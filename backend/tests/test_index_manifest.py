from pathlib import Path

from backend.app.services.index_manifest import IndexManifest, fingerprint_documents


def test_document_fingerprint_changes_with_content(tmp_path: Path):
    docs = tmp_path / "docs"
    docs.mkdir()
    file = docs / "a.txt"
    file.write_text("one", encoding="utf-8")
    first = fingerprint_documents(docs)
    file.write_text("two", encoding="utf-8")
    second = fingerprint_documents(docs)
    assert first != second


def test_manifest_compatibility_ignores_creation_time():
    one = IndexManifest("openai", "m", 900, 150, "abc", "t1")
    two = IndexManifest("openai", "m", 900, 150, "abc", "t2")
    assert one.compatible_with(two)
