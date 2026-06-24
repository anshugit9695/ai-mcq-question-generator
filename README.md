# AI-Powered MCQ Quiz Generator

A full-stack, production-ready AI Multiple Choice Question (MCQ) Generator application built using **Python FastAPI**, **MySQL (SQLAlchemy)**, **Tailwind CSS**, and **Vanilla JavaScript**. It leverages Google's Gemini AI to generate unique MCQs, hashes each question using cryptographic SHA-256 to prevent duplicates, and displays them in an interactive, responsive dashboard.

---

## Features
- **AI-Powered Generation**: Instantly creates rich MCQs with questions, multiple options (A, B, C, D), correct answers, and details explanations.
- **MySQL Integration**: Stores all generated questions persistently.
- **Deduplication Engine**: Automatically computes a SHA-256 hash of normalized questions, preventing redundant questions from being saved.
- **Interactive Quiz Interface**: Users can click options on the cards to instantly test their knowledge (green for correct, red for incorrect) and reveal explanations.
- **Flexible Filters**: Search and filter stored questions by Subject/Topic and Difficulty.
- **Mock Generation Fallback**: Works out of the box even without a Gemini API key by generating high-quality simulated questions for Python, SQL, and Java.

---

## Folder Structure
```
AI-Powered MCQ Quiz Generator/
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI entry point and routes mapping
│   ├── config.py          # Environment settings loader using Pydantic Settings
│   ├── database.py        # SQLAlchemy connections and automatic DB creation
│   ├── models.py          # SQLAlchemy schema definition (Question table)
│   ├── schemas.py         # Pydantic validation structures
│   ├── crud.py            # DB operations (insert, check duplicate hash, filter list)
│   ├── services/
│   │   ├── __init__.py
│   │   └── ai_service.py  # Google Gemini API client & Mock fallback service
│   └── templates/
│       └── index.html     # Interactive Tailwind CSS dashboard template
├── scratch/
│   └── check_app.py       # Import & DB validation diagnostic script
├── .env                  # Configured environment variables (ignored by git)
├── .env.template          # Environment setup template
├── requirements.txt       # Dependencies manifest
└── README.md              # Project documentation
```

---

## Setup Instructions

### Prerequisites
1. **Python 3.10+** (Tested on Python 3.12)
2. **MySQL Server** (XAMPP default MySQL running on port 3306 is perfect)

### Installation

1. **Activate Virtual Environment** (Created during setup):
   - Windows PowerShell:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - Windows CMD:
     ```cmd
     .venv\Scripts\activate.bat
     ```

2. **Verify/Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables**:
   Open the `.env` file in the root directory:
   ```env
   DATABASE_URL=mysql+pymysql://root:@localhost:3306/mcq_generator
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   *Note: If `GEMINI_API_KEY` is left blank, the app will run in offline demo mode using structured mock questions.*

4. **Verify Database Connectivity**:
   Run the diagnostics script:
   ```bash
   python scratch/check_app.py
   ```
   This will check your packages and automatically create the database `mcq_generator` and tables in MySQL.

---

## Running the Application

Start the FastAPI application server using Uvicorn with reload active:

```bash
uvicorn app.main:app --reload
```

Once started, open your browser and navigate to:
👉 **[http://127.0.51.1:8000](http://127.0.0.1:8000)** (or `http://localhost:8000`)

---

## API Endpoints Reference

### 1. Generate MCQ Questions
- **Endpoint**: `POST /generate-questions`
- **Request Body**:
  ```json
  {
    "subject": "Python",
    "difficulty": "Easy",
    "num_questions": 10
  }
  ```
- **Description**: Generates unique questions, saves them in the MySQL database, and returns the questions. Automatically deduplicates using `question_hash`.

### 2. Get Questions List
- **Endpoint**: `GET /questions`
- **Query Params**:
  - `subject` (Optional, filter by topic)
  - `difficulty` (Optional: `Easy`, `Medium`, `Hard`)
- **Description**: Retrieves saved questions from MySQL, ordered by creation date.

### 3. Delete Question
- **Endpoint**: `DELETE /questions/{id}`
- **Description**: Deletes a specific question from MySQL by its integer ID.
