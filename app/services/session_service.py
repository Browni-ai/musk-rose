from typing import Any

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
from app.repositories.session_repo import (
    SessionConflictError,
    SessionNotFoundError,
    SessionRepository,
    _now_ms,
)


class SessionService:
    def __init__(self) -> None:
        self._repo = SessionRepository()

    async def create(self, body: CreateSessionRequest) -> SessionResponse:
        q_list = [q.model_dump() for q in body.qList]
        if not q_list:
            raise ValueError("qList is required")

        if body.mode == "same_device":
            if not body.nameB:
                raise ValueError("nameB is required for same_device mode")
            doc = self._repo.new_session_doc(
                mode="same_device",
                name_a=body.nameA.strip(),
                name_b=body.nameB.strip(),
                cat_order=body.catOrder,
                timer_sec=body.timerSec,
                q_list=q_list,
                phase="answering",
                a_joined=True,
                b_joined=True,
                sd_phase="A",
            )
            doc["startedAt"] = doc["created"]
        else:
            doc = self._repo.new_session_doc(
                mode="separate",
                name_a=body.nameA.strip(),
                name_b="",
                cat_order=body.catOrder,
                timer_sec=body.timerSec,
                q_list=q_list,
                phase="waiting",
                a_joined=True,
                b_joined=False,
            )

        created = await self._repo.create(doc)
        return SessionResponse.from_doc(created)

    async def join(self, code: str, body: JoinSessionRequest) -> SessionResponse:
        doc = await self._repo.find_by_code(code)
        if doc.get("bJoined"):
            raise SessionConflictError("Room already has two participants")
        if doc.get("mode") != "separate":
            raise ValueError("Only separate-device sessions accept joins")

        updated = await self._repo.update(
            code,
            {
                "nameB": body.nameB.strip(),
                "bJoined": True,
                "leftBy": None,
                "lastSeenB": _now_ms(),
            },
        )
        return SessionResponse.from_doc(updated)

    async def get(self, code: str, role: str | None = None) -> SessionResponse:
        if role in ("A", "B"):
            doc = await self._repo.touch_last_seen(code, role)
        else:
            doc = await self._repo.find_by_code(code)
        return SessionResponse.from_doc(doc)

    async def leave(self, code: str, body: LeaveSessionRequest) -> SessionResponse:
        doc = await self._repo.find_by_code(code)
        if doc.get("mode") != "separate":
            raise ValueError("Leave is only for separate-device sessions")

        updates: dict[str, Any] = {"leftBy": body.role}
        if body.role == "B":
            updates.update(
                {
                    "bJoined": False,
                    "nameB": "",
                    "lastSeenB": None,
                }
            )
        elif body.role == "A":
            updates.update(
                {
                    "aJoined": False,
                    "lastSeenA": None,
                    "phase": "abandoned",
                }
            )

        updated = await self._repo.update(code, updates)
        return SessionResponse.from_doc(updated)

    async def patch(self, code: str, body: PatchSessionRequest) -> SessionResponse:
        updates: dict[str, Any] = {}
        for field in (
            "phase",
            "idx",
            "startedAt",
            "sdPhase",
            "sdAAnswer",
            "sdBAnswer",
            "nameB",
            "bJoined",
            "aJoined",
        ):
            value = getattr(body, field, None)
            if value is not None:
                updates[field] = value

        if not updates:
            return await self.get(code)

        doc = await self._repo.update(code, updates)
        return SessionResponse.from_doc(doc)

    async def put_answer(self, code: str, idx: int, body: PutAnswerRequest) -> SessionResponse:
        patch = body.model_dump(exclude_none=True)
        doc = await self._repo.merge_answer(code, idx, patch)
        return SessionResponse.from_doc(doc)

    async def get_answer(self, code: str, idx: int) -> dict[str, Any]:
        doc = await self._repo.find_by_code(code)
        slot = (doc.get("answers") or {}).get(str(idx), {})
        return {
            "a": slot.get("a", ""),
            "b": slot.get("b", ""),
            "aSub": bool(slot.get("aSub")),
            "bSub": bool(slot.get("bSub")),
        }

    async def put_note(self, code: str, idx: int, body: PutNoteRequest) -> SessionResponse:
        doc = await self._repo.set_note(code, idx, body.note)
        return SessionResponse.from_doc(doc)

    async def get_note(self, code: str, idx: int) -> str:
        doc = await self._repo.find_by_code(code)
        return (doc.get("notes") or {}).get(str(idx), "")

    async def put_bookmark(self, code: str, idx: int, body: PutBookmarkRequest) -> SessionResponse:
        doc = await self._repo.set_bookmark(code, idx, body.bookmarked)
        return SessionResponse.from_doc(doc)

    async def get_bookmark(self, code: str, idx: int) -> bool:
        doc = await self._repo.find_by_code(code)
        return bool((doc.get("bookmarks") or {}).get(str(idx)))

    async def put_history(self, code: str, body: PutHistoryRequest) -> SessionResponse:
        history = [h.model_dump() for h in body.history]
        doc = await self._repo.set_history(code, history)
        return SessionResponse.from_doc(doc)

    async def append_history(self, code: str, body: AppendHistoryRequest) -> SessionResponse:
        doc = await self._repo.append_history(code, body.entry.model_dump())
        return SessionResponse.from_doc(doc)

    async def set_ai(self, code: str, idx: int, text: str) -> SessionResponse:
        doc = await self._repo.set_ai_question(code, idx, text)
        return SessionResponse.from_doc(doc)

    async def get_ai(self, code: str, idx: int) -> str:
        doc = await self._repo.find_by_code(code)
        return (doc.get("aiQuestions") or {}).get(str(idx), "")


session_service = SessionService()
