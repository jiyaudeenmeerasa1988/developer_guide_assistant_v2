from langchain_core.documents import Document

from backend.app.services.retriever import RetrievalService


def test_rrf_promotes_document_seen_in_multiple_lists():
    a = Document(page_content="A", metadata={"source": "a", "page": 1})
    b = Document(page_content="B", metadata={"source": "b", "page": 1})
    c = Document(page_content="C", metadata={"source": "c", "page": 1})
    results = RetrievalService.reciprocal_rank_fusion([[a, b], [c, a]])
    assert results[0].document.page_content == "A"
