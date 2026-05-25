from datetime import datetime, timedelta, timezone
from typing import Any

from app.core.config import settings
from app.core.database import get_sessions_collection
from app.utils.codes import generate_room_code


class SessionNotFoundError(Exception):
    pass


class SessionConflictError(Exception):
    pass


def _now_ms() -> int:
    return int(datetime.now(timezone.utc).timestamp() * 1000)


def _expires_at() -> datetime:
    return datetime.now(timezone.utc) + timedelta(days=settings.session_ttl_days)


class SessionRepository:
    def __init__(self) -> None:
        self._col = get_sessions_collection()

    async def create(self, doc: dict[str, Any]) -> dict[str, Any]:
        for _ in range(8):
            code = generate_room_code()
            doc["code"] = code
            try:
                await self._col.insert_one(doc)
                return doc
            except Exception as exc:
                if "duplicate key" in str(exc).lower() or getattr(exc, "code", None) == 11000:
                    continue
                raise
        raise SessionConflictError("Could not allocate a unique room code")

    async def find_by_code(self, code: str) -> dict[str, Any]:
        doc = await self._col.find_one({"code": code.upper()})
        if not doc:
            raise SessionNotFoundError(code)
        return doc

    async def update(self, code: str, updates: dict[str, Any]) -> dict[str, Any]:
        updates["updatedAt"] = datetime.now(timezone.utc)
        result = await self._col.find_one_and_update(
            {"code": code.upper()},
            {"$set": updates},
            return_document=True,
        )
        if not result:
            raise SessionNotFoundError(code)
        return result

    async def merge_answer(self, code: str, idx: int, patch: dict[str, Any]) -> dict[str, Any]:
        key = str(idx)
        set_fields: dict[str, Any] = {"updatedAt": datetime.now(timezone.utc)}
        for field, value in patch.items():
            if value is not None:
                set_fields[f"answers.{key}.{field}"] = value

        result = await self._col.find_one_and_update(
            {"code": code.upper()},
            {"$set": set_fields},
            return_document=True,
        )
        if not result:
            raise SessionNotFoundError(code)
        return result

    async def set_note(self, code: str, idx: int, note: str) -> dict[str, Any]:
        return await self.update(code, {f"notes.{idx}": note})

    async def set_bookmark(self, code: str, idx: int, bookmarked: bool) -> dict[str, Any]:
        return await self.update(code, {f"bookmarks.{idx}": bookmarked})

    async def set_ai_question(self, code: str, idx: int, text: str) -> dict[str, Any]:
        return await self.update(code, {f"aiQuestions.{idx}": text})

    async def set_history(self, code: str, history: list[dict[str, Any]]) -> dict[str, Any]:
        return await self.update(code, {"history": history})

    async def append_history(self, code: str, entry: dict[str, Any]) -> dict[str, Any]:
        result = await self._col.find_one_and_update(
            {"code": code.upper()},
            {
                "$push": {"history": entry},
                "$set": {"updatedAt": datetime.now(timezone.utc)},
            },
            return_document=True,
        )
        if not result:
            raise SessionNotFoundError(code)
        return result

    def new_session_doc(
        self,
        *,
        mode: str,
        name_a: str,
        name_b: str,
        cat_order: list[str],
        timer_sec: int,
        q_list: list[dict[str, str]],
        phase: str,
        a_joined: bool,
        b_joined: bool,
        sd_phase: str | None = None,
    ) -> dict[str, Any]:
        now = _now_ms()
        return {
            "mode": mode,
            "phase": phase,
            "nameA": name_a,
            "nameB": name_b,
            "aJoined": a_joined,
            "bJoined": b_joined,
            "sdPhase": sd_phase,
            "sdAAnswer": "",
            "sdBAnswer": "",
            "catOrder": cat_order,
            "timerSec": timer_sec,
            "totalQ": len(q_list),
            "idx": 0,
            "startedAt": None,
            "qList": q_list,
            "answers": {},
            "notes": {},
            "bookmarks": {},
            "aiQuestions": {},
            "history": [],
            "lastSeenA": now if mode == "separate" else None,
            "lastSeenB": None,
            "leftBy": None,
            "created": now,
            "createdAt": datetime.now(timezone.utc),
            "updatedAt": datetime.now(timezone.utc),
            "expiresAt": _expires_at(),
        }

    async def touch_last_seen(self, code: str, role: str) -> dict[str, Any]:
        field = "lastSeenA" if role == "A" else "lastSeenB"
        return await self.update(code, {field: _now_ms()})
