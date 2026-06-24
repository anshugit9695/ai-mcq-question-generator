import json
import logging
from typing import List, Dict, Any
import google.generativeai as genai
from app.config import settings
from app.schemas import QuestionCreate

logger = logging.getLogger("uvicorn.error")

# Configure Gemini if API key is provided
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
else:
    logger.warning("GEMINI_API_KEY is not set. The application will use simulated mock questions.")

def generate_mock_mcqs(subject: str, difficulty: str, count: int) -> List[QuestionCreate]:
    """
    Generates high-quality mock MCQs based on the requested subject and difficulty.
    Enables immediate local testing without requiring an API key.
    """
    normalized_sub = subject.lower().strip()
    mock_db: List[Dict[str, Any]] = []

    # Mock Data Store
    if "python" in normalized_sub:
        mock_db = [
            {
                "question_text": "What is the correct syntax to output 'Hello World' in Python?",
                "option_a": "echo('Hello World')",
                "option_b": "print('Hello World')",
                "option_c": "p('Hello World')",
                "option_d": "System.out.println('Hello World')",
                "correct_answer": "B",
                "explanation": "Python uses the print() function to output text to the standard output console."
            },
            {
                "question_text": "Which of the following is not a valid variable name in Python?",
                "option_a": "my_var",
                "option_b": "_myvar",
                "option_c": "2myvar",
                "option_d": "myVar",
                "correct_answer": "C",
                "explanation": "In Python, variable names cannot start with a number. They must start with a letter or the underscore character."
            },
            {
                "question_text": "Which of the following data structures in Python is mutable?",
                "option_a": "List",
                "option_b": "Tuple",
                "option_c": "String",
                "option_d": "Frozenset",
                "correct_answer": "A",
                "explanation": "Lists are mutable, meaning their elements can be modified in place. Tuples, strings, and frozensets are immutable."
            },
            {
                "question_text": "What is the purpose of the `__init__` constructor method in Python classes?",
                "option_a": "To finalize and delete the object from memory",
                "option_b": "To compile the class bytecode",
                "option_c": "To initialize the object's state and assign values to its properties",
                "option_d": "To make a class properties private",
                "correct_answer": "C",
                "explanation": "The `__init__` method is called when an instance (object) of a class is created. It initializes the object's properties."
            },
            {
                "question_text": "What does the `pass` statement do in Python?",
                "option_a": "Exits the current loop or function immediately",
                "option_b": "Skips the current iteration of a loop",
                "option_c": "Acts as a null placeholder statement, doing nothing when executed",
                "option_d": "Passes variables to parent scopes",
                "correct_answer": "C",
                "explanation": "`pass` is a null statement. It is used as a placeholder where code is syntactically required but no action is needed."
            }
        ]
    elif "sql" in normalized_sub:
        mock_db = [
            {
                "question_text": "Which SQL keyword is used to retrieve data from a database table?",
                "option_a": "EXTRACT",
                "option_b": "GET",
                "option_c": "SELECT",
                "option_d": "OPEN",
                "correct_answer": "C",
                "explanation": "The SELECT statement is used to query and retrieve records from database tables."
            },
            {
                "question_text": "Which SQL clause is used to filter records after an aggregate function has grouped results?",
                "option_a": "WHERE",
                "option_b": "ORDER BY",
                "option_c": "HAVING",
                "option_d": "GROUP FILTER",
                "correct_answer": "C",
                "explanation": "The HAVING clause filters grouped rows created by the GROUP BY clause. The WHERE clause filters records before grouping."
            },
            {
                "question_text": "What is the difference between inner join and left join in SQL?",
                "option_a": "Inner join returns matching rows; left join returns all rows from the left table and matching rows from the right table.",
                "option_b": "Inner join returns all rows; left join returns only non-matching rows.",
                "option_c": "Left join is faster and performs no validation checks.",
                "option_d": "Inner join can only link tables with matching primary keys.",
                "correct_answer": "A",
                "explanation": "INNER JOIN retrieves only rows that have matching values in both tables. LEFT JOIN retrieves all rows from the left table and matching rows from the right."
            }
        ]
    elif "java" in normalized_sub:
        mock_db = [
            {
                "question_text": "Which access modifier allows a class member to be visible only within its own package and subclasses?",
                "option_a": "private",
                "option_b": "public",
                "option_c": "protected",
                "option_d": "default",
                "correct_answer": "C",
                "explanation": "`protected` scope allows visibility inside the same package and to child classes (subclasses) extending the parent class."
            },
            {
                "question_text": "What is garbage collection in Java?",
                "option_a": "An error logging tool for exceptions",
                "option_b": "Automatic memory management process that frees up unused object allocations",
                "option_c": "A framework to remove syntax warnings",
                "option_d": "A compiler optimization phase",
                "correct_answer": "B",
                "explanation": "Java's Garbage Collector automatically identifies and deletes objects that are no longer referenced, freeing up heap memory."
            }
        ]

    # If the subject is not found, or we need more mock questions than available, we generate generic placeholder templates
    results = []
    db_len = len(mock_db)
    
    for i in range(count):
        if db_len > 0:
            item = mock_db[i % db_len]
            # Create a shallow copy with modifications if count is large to prevent duplicates
            question_suffix = f" (Variant {i // db_len + 1})" if i >= db_len else ""
            results.append(QuestionCreate(
                subject=subject,
                difficulty=difficulty,
                question_text=item["question_text"] + question_suffix,
                option_a=item["option_a"],
                option_b=item["option_b"],
                option_c=item["option_c"],
                option_d=item["option_d"],
                correct_answer=item["correct_answer"],
                explanation=item["explanation"]
            ))
        else:
            # Completely dynamic generic templates
            results.append(QuestionCreate(
                subject=subject,
                difficulty=difficulty,
                question_text=f"Which of the following describes a key best practice for '{subject}' development at a '{difficulty}' level (Question {i + 1})?",
                option_a="Implementing strict code validation and comprehensive unit tests.",
                option_b="Writing monolithic single-file scripts with minimal abstraction.",
                option_c="Hardcoding configuration parameters and bypassing version controls.",
                option_d="Using deprecated legacy libraries without security verification.",
                correct_answer="A",
                explanation=f"Best practices for '{subject}' always emphasize writing modular, testable, and documented code."
            ))
            
    return results

def generate_mcqs(subject: str, difficulty: str, count: int) -> List[QuestionCreate]:
    """
    Generates unique multiple-choice questions for a subject and difficulty.
    Calls Google Gemini API or falls back to mock questions on errors or if API key is missing.
    """
    if not settings.GEMINI_API_KEY:
        logger.info("Using mock MCQ generator (no Gemini API key configured).")
        return generate_mock_mcqs(subject, difficulty, count)

    try:
        # Using gemini-1.5-flash which is widely available and stable
        model = genai.GenerativeModel("gemini-1.5-flash")
        
        prompt = (
            f"Generate {count} unique and high-quality multiple-choice questions (MCQs) for the subject '{subject}' "
            f"at a '{difficulty}' difficulty level.\n"
            f"Each question must include a question statement, four distinct options (option_a, option_b, option_c, option_d), "
            f"the correct option letter (A, B, C, or D), and a helpful explanation.\n"
            f"Do not create repetitive questions. Keep the content challenging and appropriate for '{difficulty}' difficulty."
        )

        generation_config = {
            "response_mime_type": "application/json",
            "response_schema": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "question_text": {"type": "STRING"},
                        "option_a": {"type": "STRING"},
                        "option_b": {"type": "STRING"},
                        "option_c": {"type": "STRING"},
                        "option_d": {"type": "STRING"},
                        "correct_answer": {"type": "STRING"},
                        "explanation": {"type": "STRING"}
                    },
                    "required": ["question_text", "option_a", "option_b", "option_c", "option_d", "correct_answer", "explanation"]
                }
            }
        }

        response = model.generate_content(prompt, generation_config=generation_config)
        data = json.loads(response.text)
        
        questions = []
        for item in data:
            ans = item.get("correct_answer", "A").strip().upper()
            if ans not in ["A", "B", "C", "D"]:
                # If Gemini returned option text instead of A, B, C, D, resolve to A
                ans = "A"
                
            questions.append(QuestionCreate(
                subject=subject.strip(),
                difficulty=difficulty,
                question_text=item.get("question_text", "").strip(),
                option_a=item.get("option_a", "").strip(),
                option_b=item.get("option_b", "").strip(),
                option_c=item.get("option_c", "").strip(),
                option_d=item.get("option_d", "").strip(),
                correct_answer=ans,
                explanation=item.get("explanation", "").strip()
            ))
            
        return questions
        
    except Exception as e:
        logger.error(f"Gemini generation error: {e}. Falling back to mock MCQs.")
        return generate_mock_mcqs(subject, difficulty, count)
