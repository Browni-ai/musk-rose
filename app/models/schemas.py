from typing import Any, Literal

from pydantic import BaseModel, Field


class QuestionItem(BaseModel):
    cat: str
    text: str


class AnswerSlot(BaseModel):
    a: str = ""
    b: str = ""
    aSub: bool = False
    bSub: bool = False


class HistoryEntry(BaseModel):
    cat: str
    question: str
    answerA: str = ""
    answerB: str = ""
    nameA: str = ""
    nameB: str = ""
    skipped: bool = False
    note: str = ""
    aiQuestion: str = ""
    bookmarked: bool = False


class CreateSessionRequest(BaseModel):
    mode: Literal["same_device", "separate"] = "separate"
    nameA: str = Field(..., min_length=1, max_length=30)
    nameB: str | None = Field(None, max_length=30)
    catOrder: list[str] = Field(default_factory=list)
    timerSec: int = Field(180, ge=60, le=600)
    qCount: int = Field(0, ge=0)
    qList: list[QuestionItem] = Field(default_factory=list)


class JoinSessionRequest(BaseModel):
    nameB: str = Field(..., min_length=1, max_length=30)


class LeaveSessionRequest(BaseModel):
    role: Literal["A", "B"]


class PatchSessionRequest(BaseModel):
    phase: str | None = None
    idx: int | None = None
    startedAt: int | None = None
    sdPhase: str | None = None
    sdAAnswer: str | None = None
    sdBAnswer: str | None = None
    nameB: str | None = None
    bJoined: bool | None = None
    aJoined: bool | None = None


class PutAnswerRequest(BaseModel):
    a: str | None = None
    b: str | None = None
    aSub: bool | None = None
    bSub: bool | None = None


class PutNoteRequest(BaseModel):
    note: str = ""


class PutBookmarkRequest(BaseModel):
    bookmarked: bool = False


class PutHistoryRequest(BaseModel):
    history: list[HistoryEntry]


class AppendHistoryRequest(BaseModel):
    entry: HistoryEntry


class AiFollowupRequest(BaseModel):
    question: str
    answerA: str
    answerB: str
    nameA: str = "Musk"
    nameB: str = "Rose"


class SessionResponse(BaseModel):
    code: str
    mode: str
    phase: str
    nameA: str
    nameB: str
    aJoined: bool
    bJoined: bool
    sdPhase: str | None = None
    sdAAnswer: str = ""
    sdBAnswer: str = ""
    catOrder: list[str] = Field(default_factory=list)
    timerSec: int = 180
    totalQ: int = 0
    idx: int = 0
    startedAt: int | None = None
    created: int = 0
    qList: list[QuestionItem] = Field(default_factory=list)
    answers: dict[str, AnswerSlot] = Field(default_factory=dict)
    notes: dict[str, str] = Field(default_factory=dict)
    bookmarks: dict[str, bool] = Field(default_factory=dict)
    aiQuestions: dict[str, str] = Field(default_factory=dict)
    history: list[HistoryEntry] = Field(default_factory=list)
    lastSeenA: int | None = None
    lastSeenB: int | None = None
    leftBy: str | None = None

    @classmethod
    def from_doc(cls, doc: dict[str, Any]) -> "SessionResponse":
        answers_raw = doc.get("answers") or {}
        answers: dict[str, AnswerSlot] = {}
        for k, v in answers_raw.items():
            if isinstance(v, dict):
                answers[str(k)] = AnswerSlot(**v)

        q_list = doc.get("qList") or []
        history_raw = doc.get("history") or []

        return cls(
            code=doc["code"],
            mode=doc.get("mode", "separate"),
            phase=doc.get("phase", "waiting"),
            nameA=doc.get("nameA", ""),
            nameB=doc.get("nameB", ""),
            aJoined=bool(doc.get("aJoined")),
            bJoined=bool(doc.get("bJoined")),
            sdPhase=doc.get("sdPhase"),
            sdAAnswer=doc.get("sdAAnswer", ""),
            sdBAnswer=doc.get("sdBAnswer", ""),
            catOrder=doc.get("catOrder") or [],
            timerSec=int(doc.get("timerSec", 180)),
            totalQ=int(doc.get("totalQ", 0)),
            idx=int(doc.get("idx", 0)),
            startedAt=doc.get("startedAt"),
            created=int(doc.get("created", 0)),
            qList=[QuestionItem(**q) for q in q_list],
            answers=answers,
            notes={str(k): v for k, v in (doc.get("notes") or {}).items()},
            bookmarks={str(k): bool(v) for k, v in (doc.get("bookmarks") or {}).items()},
            aiQuestions={str(k): v for k, v in (doc.get("aiQuestions") or {}).items()},
            history=[HistoryEntry(**h) for h in history_raw],
            lastSeenA=doc.get("lastSeenA"),
            lastSeenB=doc.get("lastSeenB"),
            leftBy=doc.get("leftBy"),
        )
