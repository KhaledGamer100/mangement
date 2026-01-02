# Exam Website for Business Management Principles

This project contains a web application that generates random exams from a provided question bank and user-supplied essay questions.

## Features
- **Data Extraction**: Extracts Multiple Choice and True/False questions from `بنك اسئلة.pdf`.
- **AI Processing**: Uses heuristic rules and AI logic to assign answers to the extracted questions.
- **Random Exam Generator**: Generates a unique exam with:
  - 1 Multiple Choice Question.
  - 1 True/False Question.
  - 3 Essay Questions.
- **Grading**: Automatically grades MC and T/F questions.

## How to Run

1.  **Install Dependencies**:
    ```bash
    pip install flask pypdf
    ```

2.  **Run the Data Extraction (Optional)**:
    The questions are already extracted in `questions_db.json`. If you need to re-extract:
    ```bash
    python3 extract_questions.py
    python3 process_questions.py
    ```

3.  **Run the Server**:
    ```bash
    python3 app.py
    ```

4.  **Access the Website**:
    Open your browser and navigate to `http://localhost:5000`.

## Files
- `app.py`: Flask application server.
- `extract_questions.py`: Script to extract questions from PDF.
- `process_questions.py`: Script to clean and answer questions.
- `questions_db.json`: The database of MC/TF questions.
- `essay_questions.json`: The database of Essay questions.
- `templates/index.html`: The frontend user interface.
