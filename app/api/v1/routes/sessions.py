from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import (
    AppendHistoryRequest,
    CreateSessionRequest,
    JoinSessionRequest,
    LeaveSessionRequest,
    PatchSessionRequest,
    PutAnswerRequest,
    PutBookmarkRequest,
    PutHistoryRequest,
    PutNoteRequest,
    SessionResponse,
)
from app.repositories.session_repo import SessionConflictError, SessionNotFoundError
from app.services.session_service import session_service

router = APIRouter(prefix="/sessions", tags=["sessions"])


def _not_found(exc: SessionNotFoundError) -> HTTPException:
    return HTTPException(status_code=404, detail=f"Session {exc.args[0] if exc.args else 'unknown'} not found")


def _conflict(msg: str) -> HTTPException:
    return HTTPException(status_code=409, detail=msg)


@router.post("", response_model=SessionResponse)
async def create_session(body: CreateSessionRequest) -> SessionResponse:
    try:
        return await session_service.create(body)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except SessionConflictError as exc:
        raise _conflict(str(exc)) from exc


@router.post("/{code}/join", response_model=SessionResponse)
async def join_session(code: str, body: JoinSessionRequest) -> SessionResponse:
    try:
        return await session_service.join(code, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc
    except SessionConflictError as exc:
        raise _conflict(str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/{code}", response_model=SessionResponse)
async def get_session(
    code: str,
    role: Literal["A", "B"] | None = Query(None, description="Poll as this participant; updates lastSeen"),
) -> SessionResponse:
    try:
        return await session_service.get(code, role)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.post("/{code}/leave", response_model=SessionResponse)
async def leave_session(code: str, body: LeaveSessionRequest) -> SessionResponse:
    try:
        return await session_service.leave(code, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/{code}", response_model=SessionResponse)
async def patch_session(code: str, body: PatchSessionRequest) -> SessionResponse:
    try:
        return await session_service.patch(code, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.put("/{code}/answers/{idx}", response_model=SessionResponse)
async def put_answer(code: str, idx: int, body: PutAnswerRequest) -> SessionResponse:
    try:
        return await session_service.put_answer(code, idx, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.get("/{code}/answers/{idx}")
async def get_answer(code: str, idx: int) -> dict:
    try:
        return await session_service.get_answer(code, idx)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.put("/{code}/notes/{idx}", response_model=SessionResponse)
async def put_note(code: str, idx: int, body: PutNoteRequest) -> SessionResponse:
    try:
        return await session_service.put_note(code, idx, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.get("/{code}/notes/{idx}")
async def get_note(code: str, idx: int) -> dict:
    try:
        note = await session_service.get_note(code, idx)
        return {"note": note}
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.put("/{code}/bookmarks/{idx}", response_model=SessionResponse)
async def put_bookmark(code: str, idx: int, body: PutBookmarkRequest) -> SessionResponse:
    try:
        return await session_service.put_bookmark(code, idx, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.get("/{code}/bookmarks/{idx}")
async def get_bookmark(code: str, idx: int) -> dict:
    try:
        bookmarked = await session_service.get_bookmark(code, idx)
        return {"bookmarked": bookmarked}
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.put("/{code}/history", response_model=SessionResponse)
async def put_history(code: str, body: PutHistoryRequest) -> SessionResponse:
    try:
        return await session_service.put_history(code, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.post("/{code}/history", response_model=SessionResponse)
async def append_history(code: str, body: AppendHistoryRequest) -> SessionResponse:
    try:
        return await session_service.append_history(code, body)
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc


@router.get("/{code}/ai/{idx}")
async def get_ai_question(code: str, idx: int) -> dict:
    try:
        text = await session_service.get_ai(code, idx)
        return {"aiQuestion": text}
    except SessionNotFoundError as exc:
        raise _not_found(exc) from exc
