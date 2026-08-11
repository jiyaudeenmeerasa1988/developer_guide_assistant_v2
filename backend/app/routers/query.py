from fastapi import APIRouter, Depends

from backend.app.container import AppContainer
from backend.app.dependencies import get_container, verify_api_key
from backend.app.schemas import QueryRequest, QueryResponse

router = APIRouter(prefix="/query", tags=["query"], dependencies=[Depends(verify_api_key)])


@router.post("", response_model=QueryResponse)
def query(payload: QueryRequest, container: AppContainer = Depends(get_container)) -> QueryResponse:
    return container.rag.answer(payload.question.strip(), payload.session_id)


@router.delete("/{session_id}")
def clear_session(session_id: str, container: AppContainer = Depends(get_container)) -> dict:
    container.memory.clear(session_id)
    return {"message": "Session memory cleared", "session_id": session_id}
