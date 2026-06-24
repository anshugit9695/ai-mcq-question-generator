from sqlalchemy.orm import Session
import hashlib
from app import models, schemas

def calculate_question_hash(question_text: str) -> str:
    """
    Computes a SHA-256 hash of the normalized question text.
    Collapses whitespace and lowercases to prevent minor duplicate issues.
    """
    normalized = " ".join(question_text.lower().strip().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

def get_questions(db: Session, subject: str = None, difficulty: str = None, skip: int = 0, limit: int = 100):
    """
    Fetches questions from the database with optional filtering.
    """
    query = db.query(models.Question)
    if subject:
        query = query.filter(models.Question.subject.ilike(f"%{subject}%"))
    if difficulty:
        query = query.filter(models.Question.difficulty == difficulty)
    return query.order_by(models.Question.created_at.desc()).offset(skip).limit(limit).all()

def get_question_by_hash(db: Session, question_hash: str):
    """
    Finds a question by its unique SHA-256 hash.
    """
    return db.query(models.Question).filter(models.Question.question_hash == question_hash).first()

def get_unique_subjects(db: Session):
    """
    Retrieves all unique subjects stored in the database.
    """
    results = db.query(models.Question.subject).distinct().all()
    return [r[0] for r in results if r[0]]

def create_question(db: Session, question: schemas.QuestionCreate) -> models.Question:
    """
    Creates a new question in the database, checking for duplicates using hash.
    """
    q_hash = calculate_question_hash(question.question_text)
    
    # Check if a question with this hash already exists
    db_question = get_question_by_hash(db, q_hash)
    if db_question:
        # Returns existing item to avoid duplicate insertion error
        return db_question
        
    db_question = models.Question(
        subject=question.subject,
        difficulty=question.difficulty,
        question_text=question.question_text,
        option_a=question.option_a,
        option_b=question.option_b,
        option_c=question.option_c,
        option_d=question.option_d,
        correct_answer=question.correct_answer,
        explanation=question.explanation,
        question_hash=q_hash
    )
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    return db_question

def delete_question(db: Session, question_id: int) -> bool:
    """
    Deletes a question by its database ID.
    Returns True if deleted, False if not found.
    """
    db_question = db.query(models.Question).filter(models.Question.id == question_id).first()
    if db_question:
        db.delete(db_question)
        db.commit()
        return True
    return False
