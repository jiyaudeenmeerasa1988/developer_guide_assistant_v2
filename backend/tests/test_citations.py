from backend.app.schemas import SourceItem
from backend.app.services.citations import CitationService


def _sources():
    return [
        SourceItem(id="S1", source="doc.pdf", page=1, score=0.1, preview="x"),
        SourceItem(id="S2", source="doc.pdf", page=2, score=0.2, preview="y"),
    ]


def test_valid_citations():
    answer, valid = CitationService().sanitize_and_validate("Use this header [S1].", _sources())
    assert valid is True
    assert "[S1]" in answer


def test_invalid_citation_is_removed():
    answer, valid = CitationService().sanitize_and_validate("Claim [S99].", _sources())
    assert valid is False
    assert "[S99]" not in answer
