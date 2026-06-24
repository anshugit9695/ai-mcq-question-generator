from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional

class QuestionBase(BaseModel):
    subject: str = Field(..., min_length=1, max_length=100, description="The subject or topic (e.g. Python, Java)")
    difficulty: str = Field(..., pattern="^(Easy|Medium|Hard)$", description="Difficulty level: Easy, Medium, or Hard")
    question_text: str = Field(..., min_length=5, description="The content of the question")
    option_a: str = Field(..., min_length=1, description="Option A")
    option_b: str = Field(..., min_length=1, description="Option B")
    option_c: str = Field(..., min_length=1, description="Option C")
    option_d: str = Field(..., min_length=1, description="Option D")
    correct_answer: str = Field(..., pattern="^(A|B|C|D)$", description="Correct answer option: A, B, C, or D")
    explanation: Optional[str] = Field(None, description="Detailed explanation of the correct answer")

class QuestionCreate(QuestionBase):
    pass

class QuestionResponse(QuestionBase):
    id: int
    question_hash: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class QuestionGenerateRequest(BaseModel):
    subject: str = Field(..., min_length=1, max_length=100, description="The subject to generate MCQs for")
    difficulty: str = Field(..., pattern="^(Easy|Medium|Hard)$", description="Difficulty level")
    num_questions: int = Field(10, ge=1, le=50, description="Number of questions to generate (10, 20, 30, 50)")
