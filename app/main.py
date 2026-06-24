from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app import crud, schemas
from app.services.ai_service import generate_mcqs

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure all tables are created on app startup
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title="AI MCQ Question Generator",
    description="FastAPI, MySQL, and Gemini-based Multiple Choice Question Generator",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration to allow local web testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup Jinja2 templates folder
templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    Renders the HTML Dashboard UI.
    """
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/generate-questions", response_model=List[schemas.QuestionResponse])
async def generate_questions(
    request: schemas.QuestionGenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Generates new MCQs based on subject, difficulty, and count.
    Saves generated unique questions to MySQL, preventing duplicates.
    Returns the list of generated questions.
    """
    # 1. Call AI generator
    mcqs = generate_mcqs(
        subject=request.subject,
        difficulty=request.difficulty,
        count=request.num_questions
    )
    
    if not mcqs:
        raise HTTPException(status_code=500, detail="Failed to generate questions. Please try again.")

    # 2. Add questions to the database (crud functions will check for duplicate hashes)
    saved_questions = []
    for mcq in mcqs:
        saved_q = crud.create_question(db, mcq)
        saved_questions.append(saved_q)

    return saved_questions

@app.get("/questions", response_model=List[schemas.QuestionResponse])
async def get_questions(
    subject: Optional[str] = None,
    difficulty: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Retrieves saved questions with optional filtering by subject or difficulty.
    """
    return crud.get_questions(db, subject=subject, difficulty=difficulty)

@app.get("/subjects", response_model=List[str])
async def get_subjects(db: Session = Depends(get_db)):
    """
    Retrieves all unique subjects stored in the database.
    """
    return crud.get_unique_subjects(db)

@app.delete("/questions/{id}")
async def delete_question(id: int, db: Session = Depends(get_db)):
    """
    Deletes a question by its database ID.
    """
    success = crud.delete_question(db, id)
    if not success:
        raise HTTPException(status_code=404, detail="Question not found")
    return {"status": "success", "message": "Question deleted successfully"}
