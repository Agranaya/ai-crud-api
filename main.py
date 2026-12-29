import httpx
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base, Note, QA

Base.metadata.create_all(engine)
app = FastAPI()

class NoteIn(BaseModel):
    title: str
    content: str

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def find_note(note_id: int, db: Session):
    note = db.get(Note, note_id)
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found")
    return note

@app.post("/notes")
def create_note(data: NoteIn, db: Session = Depends(get_db)):
    note = Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note

@app.get("/notes")
def list_notes(db: Session = Depends(get_db)):
    return db.query(Note).all()

@app.get("/notes/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    return find_note(note_id, db)

@app.put("/notes/{note_id}")
def update_note(note_id: int, data: NoteIn, db: Session = Depends(get_db)):
    note = find_note(note_id, db)
    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    db.delete(find_note(note_id, db))
    db.commit()
    return {"message": "Note deleted"}

class Question(BaseModel):
    question: str

@app.post("/ai/ask")
def ask_ai(data: Question, db: Session = Depends(get_db)):
    try:
        response = httpx.post(
            "http://127.0.0.1:11434/api/generate",
            json={"model": "llama3.2:1b", "prompt": data.question, "stream": False},
            timeout=120,
        )
        response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=503, detail="Could not get an answer from Ollama")

    record = QA(question=data.question, answer=response.json()["response"])
    db.add(record)
    db.commit()
    db.refresh(record)
    return record

@app.get("/ai/history")
def history(db: Session = Depends(get_db)):
    return db.query(QA).all()
