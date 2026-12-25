"""
Questions answered from the project's own sources.

Every reply carries the passages it rests on. With a local model installed the reply is
written by the model; without one it is the passages themselves.
"""

import logging
from functools import lru_cache
from typing import List, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import get_db
from app.llm.config import LLMConfig
from app.llm.model import LocalModel
from app.llm.retrieval import find_passages

logger = logging.getLogger(__name__)
router = APIRouter()

INSTRUCTIONS = """Use the following context to answer questions. Copy dates and names exactly, \
and say whose date it is. If the context does not say, answer that the sources do not say.

"""
PASSAGES_USED = 3  # a small model confuses the dates of different events when given more
NOTHING_FOUND = "Nothing in the sources matches that question. Try naming a person, place or event."
HISTORY_USED = 4  # earlier messages given to the model


@lru_cache(maxsize=1)
def get_model() -> LocalModel:
    return LocalModel(LLMConfig())


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(max_length=8000)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_history: List[Message] = Field(default=[], max_length=50)


class Passage(BaseModel):
    number: int
    kind: Literal["event", "king", "verse", "annals"]
    id: int | None
    title: str
    text: str


class ChatResponse(BaseModel):
    answer: str
    written_by: Literal["model", "search"]
    passages: List[Passage]


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest, db: Session = Depends(get_db), model: LocalModel = Depends(get_model)):
    passages = find_passages(db, request.message)
    if not passages:
        return ChatResponse(answer=NOTHING_FOUND, written_by="search", passages=[])

    if model.available:
        context = "\n".join(f"{p['title']}: {p['text']}" for p in passages[:PASSAGES_USED])
        messages = [{"role": "system", "content": INSTRUCTIONS + context}]
        messages += [m.model_dump() for m in request.conversation_history[-HISTORY_USED:]]
        messages.append({"role": "user", "content": request.message})
        try:
            return ChatResponse(answer=model.chat(messages), written_by="model", passages=passages)
        except (RuntimeError, ValueError):  # out of context or memory, or a broken model file
            logger.exception("The language model failed; replying with the passages alone")

    return ChatResponse(answer=_best_passages(passages), written_by="search", passages=passages)


def _best_passages(passages: List[dict]) -> str:
    """Up to two events or kings, or the best verse and entry when there are none, quoted."""
    best = [p for p in passages if p["kind"] in ("event", "king")][:2]
    if not best:
        kinds = {}
        for passage in passages:
            kinds.setdefault(passage["kind"], passage)
        best = list(kinds.values())
    return "\n\n".join(f"{p['title']}: {p['text']} [{p['number']}]" for p in best)


@router.get("/status")
def get_status(model: LocalModel = Depends(get_model)):
    """Whether replies are written by a model or quoted from the sources."""
    return {"available": model.available, "model": model.config.model_file}
