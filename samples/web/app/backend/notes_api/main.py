from typing import Annotated

from fastapi import Depends, FastAPI, Query, status
from pydantic import BaseModel, ConfigDict, StringConstraints
from sqlalchemy import select
from sqlalchemy.orm import Session

from notes_api.db import get_session
from notes_api.models import MAX_NOTE_LENGTH, Note

app = FastAPI(title="Notes API", version="0.1.0")

SessionDep = Annotated[Session, Depends(get_session)]
NoteBody = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=MAX_NOTE_LENGTH)
]


class NoteCreate(BaseModel):
    body: NoteBody


class NoteRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    body: str


class Health(BaseModel):
    status: str


@app.get("/health", operation_id="getHealth")
def get_health() -> Health:
    return Health(status="ok")


@app.get("/notes", operation_id="listNotes", response_model=list[NoteRead])
def list_notes(session: SessionDep, limit: Annotated[int, Query(ge=1, le=100)] = 50):
    """Newest first."""
    return session.scalars(select(Note).order_by(Note.id.desc()).limit(limit)).all()


@app.post(
    "/notes",
    operation_id="createNote",
    response_model=NoteRead,
    status_code=status.HTTP_201_CREATED,
)
def create_note(note: NoteCreate, session: SessionDep):
    row = Note(body=note.body)
    session.add(row)
    session.commit()
    return row
