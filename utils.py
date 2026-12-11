import hashlib
import os
import re
import sqlite3
import uuid
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

import pymupdf
from docx import Document
from werkzeug.security import check_password_hash, generate_password_hash


DB_PATH = Path(os.getenv("DATABASE_PATH", "ai_interviews.db"))
PRIVATE_UPLOAD_DIR = Path(os.getenv("PRIVATE_UPLOAD_DIR", "private_uploads"))
SUPPORTED_RESUME_TYPES = {"pdf", "docx", "txt"}
MAX_RESUME_BYTES = 5 * 1024 * 1024


def get_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    PRIVATE_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                file_path TEXT,
                extracted_text TEXT NOT NULL,
                extracted_data TEXT,
                uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS interviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                resume_id INTEGER NOT NULL,
                job_role TEXT NOT NULL,
                experience_level TEXT NOT NULL,
                question_count INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Setup',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (resume_id) REFERENCES resumes(id)
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL,
                question_number INTEGER,
                sender TEXT NOT NULL,
                message_text TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (interview_id) REFERENCES interviews(id)
            );
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                interview_id INTEGER NOT NULL UNIQUE,
                overall_score REAL NOT NULL,
                performance_label TEXT NOT NULL,
                strengths TEXT,
                improvements TEXT,
                detailed_feedback TEXT,
                suggested_topics TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (interview_id) REFERENCES interviews(id)
            );
            """
        )


def validate_email(email: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email.strip()))


def create_user(name: str, email: str, password: str) -> Dict[str, Any]:
    email = email.strip().lower()
    with get_db() as db:
        if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
            return {"ok": False, "error": "An account with this email already exists."}
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name.strip(), email, generate_password_hash(password)),
        )
        user_id = cursor.lastrowid
        return {"ok": True, "user": {"id": user_id, "name": name.strip(), "email": email}}


def authenticate_user(email: str, password: str) -> Optional[Dict[str, Any]]:
    with get_db() as db:
        row = db.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()
    if row and check_password_hash(row["password_hash"], password):
        return {"id": row["id"], "name": row["name"], "email": row["email"]}
    return None


def validate_resume_file(file_name: str, mime_type: str, size: int) -> Optional[str]:
    suffix = Path(file_name).suffix.lower().lstrip(".")
    if suffix not in SUPPORTED_RESUME_TYPES:
        return "Unsupported file type. Upload a PDF, DOCX, or TXT file."
    if size <= 0:
        return "The uploaded file is empty."
    if size > MAX_RESUME_BYTES:
        return "Resume is too large. Maximum size is 5 MB."
    if mime_type and mime_type not in {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "application/octet-stream",
    }:
        return "The file format could not be verified."
    return None


def extract_resume_text(file_name: str, file_bytes: bytes) -> str:
    suffix = Path(file_name).suffix.lower()
    if suffix == ".pdf":
        text_parts = []
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            for page in document:
                text_parts.append(page.get_text("text"))
        return "\n".join(text_parts).strip()
    if suffix == ".docx":
        import io

        document = Document(io.BytesIO(file_bytes))
        parts = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text.strip() for cell in row.cells if cell.text.strip()))
        return "\n".join(parts).strip()
    if suffix == ".txt":
        try:
            return file_bytes.decode("utf-8-sig").strip()
        except UnicodeDecodeError:
            return file_bytes.decode("latin-1", errors="ignore").strip()
    return ""


def extract_resume_data(text: str) -> Dict[str, list[str]]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    result = {"candidate_name": [], "skills": [], "education": [], "experience": [], "projects": [], "certifications": [], "tools": []}
    if lines:
        result["candidate_name"].append(lines[0][:80])
    skill_terms = [
        "python", "java", "javascript", "typescript", "react", "node", "sql", "mysql", "postgresql",
        "mongodb", "docker", "kubernetes", "aws", "azure", "gcp", "git", "pandas", "numpy",
        "machine learning", "deep learning", "tensorflow", "pytorch", "django", "flask", "streamlit",
    ]
    lower = text.lower()
    result["skills"] = [term.title() for term in skill_terms if term in lower]
    for line in lines:
        lower_line = line.lower()
        if re.search(r"\b(bachelor|master|b\.?tech|m\.?tech|bsc|msc|diploma|phd)\b", lower_line):
            result["education"].append(line[:240])
        if re.search(r"\b(experience|engineer|developer|analyst|manager|intern)\b", lower_line):
            result["experience"].append(line[:240])
        if "project" in lower_line:
            result["projects"].append(line[:240])
        if "certif" in lower_line:
            result["certifications"].append(line[:240])
    return result


def save_resume(user_id: int, file_name: str, file_bytes: bytes, extracted_text: str) -> Optional[int]:
    safe_name = f"{uuid.uuid4().hex}_{re.sub(r'[^A-Za-z0-9_.-]', '_', Path(file_name).name)}"
    file_path = PRIVATE_UPLOAD_DIR / safe_name
    try:
        file_path.write_bytes(file_bytes)
    except OSError:
        file_path = None
    import json

    extracted_data = json.dumps(extract_resume_data(extracted_text), ensure_ascii=False)
    with get_db() as db:
        cursor = db.execute(
            "INSERT INTO resumes (user_id, file_name, file_path, extracted_text, extracted_data) VALUES (?, ?, ?, ?, ?)",
            (user_id, Path(file_name).name, str(file_path) if file_path else None, extracted_text, extracted_data),
        )
        return cursor.lastrowid


def create_interview(user_id: int, resume_id: int, job_role: str, experience_level: str, question_count: int) -> Optional[int]:
    with get_db() as db:
        resume = db.execute("SELECT id FROM resumes WHERE id = ? AND user_id = ?", (resume_id, user_id)).fetchone()
        if not resume:
            return None
        cursor = db.execute(
            "INSERT INTO interviews (user_id, resume_id, job_role, experience_level, question_count, status) VALUES (?, ?, ?, ?, ?, 'Setup')",
            (user_id, resume_id, job_role.strip(), experience_level, question_count),
        )
        return cursor.lastrowid


def get_interview(interview_id: int, user_id: int) -> Optional[sqlite3.Row]:
    with get_db() as db:
        return db.execute(
            "SELECT i.*, r.extracted_text, r.extracted_data, r.file_name FROM interviews i JOIN resumes r ON r.id = i.resume_id WHERE i.id = ? AND i.user_id = ?",
            (interview_id, user_id),
        ).fetchone()


def get_user_interviews(user_id: int) -> list[sqlite3.Row]:
    with get_db() as db:
        return db.execute(
            """
            SELECT i.*, r.file_name, res.overall_score, res.performance_label
            FROM interviews i
            JOIN resumes r ON r.id = i.resume_id
            LEFT JOIN results res ON res.interview_id = i.id
            WHERE i.user_id = ?
            ORDER BY i.created_at DESC, i.id DESC
            """,
            (user_id,),
        ).fetchall()


def get_messages(interview_id: int) -> list[sqlite3.Row]:
    with get_db() as db:
        return db.execute(
            "SELECT * FROM messages WHERE interview_id = ? ORDER BY question_number, id",
            (interview_id,),
        ).fetchall()


def add_message(interview_id: int, question_number: int, sender: str, text: str) -> None:
    with get_db() as db:
        db.execute(
            "INSERT INTO messages (interview_id, question_number, sender, message_text) VALUES (?, ?, ?, ?)",
            (interview_id, question_number, sender, text),
        )


def update_interview_status(interview_id: int, status: str) -> None:
    with get_db() as db:
        db.execute("UPDATE interviews SET status = ? WHERE id = ?", (status, interview_id))


def get_qa_pairs(interview_id: int) -> list[Dict[str, Any]]:
    messages = get_messages(interview_id)
    pairs: Dict[int, Dict[str, str]] = {}
    for message in messages:
        number = message["question_number"]
        if number is None:
            continue
        pair = pairs.setdefault(number, {})
        pair["question" if message["sender"].lower() == "ai" else "answer"] = message["message_text"]
    return [
        {"question_number": number, "question": pair.get("question", ""), "answer": pair.get("answer", "")}
        for number, pair in sorted(pairs.items())
        if pair.get("question")
    ]


def get_answer_count(interview_id: int, question_limit: int) -> int:
    with get_db() as db:
        row = db.execute(
            """
            SELECT COUNT(DISTINCT question_number) AS count
            FROM messages
            WHERE interview_id = ? 
              AND LOWER(sender) = 'user'
              AND question_number >= 1
              AND question_number <= ?
              AND TRIM(message_text) != ''
            """,
            (interview_id, question_limit),
        ).fetchone()
    return int(row["count"] if row else 0)


def has_answer(interview_id: int, question_number: int) -> bool:
    with get_db() as db:
        row = db.execute(
            """
            SELECT 1
            FROM messages
            WHERE interview_id = ? 
              AND LOWER(sender) = 'user'
              AND question_number = ?
            LIMIT 1
            """,
            (interview_id, question_number),
        ).fetchone()
    return row is not None


def save_result(interview_id: int, result: Dict[str, Any]) -> None:
    import json

    with get_db() as db:
        db.execute(
            """
            INSERT INTO results (interview_id, overall_score, performance_label, strengths, improvements, detailed_feedback, suggested_topics)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(interview_id) DO UPDATE SET
                overall_score=excluded.overall_score,
                performance_label=excluded.performance_label,
                strengths=excluded.strengths,
                improvements=excluded.improvements,
                detailed_feedback=excluded.detailed_feedback,
                suggested_topics=excluded.suggested_topics
            """,
            (
                interview_id,
                float(result["overall_score"]),
                result["performance_label"],
                json.dumps(result["strengths"], ensure_ascii=False),
                json.dumps(result["areas_to_improve"], ensure_ascii=False),
                json.dumps(result["answers"], ensure_ascii=False),
                json.dumps(result["suggested_topics"], ensure_ascii=False),
            ),
        )


def get_result(interview_id: int, user_id: int) -> Optional[Dict[str, Any]]:
    interview = get_interview(interview_id, user_id)
    if not interview:
        return None
    import json

    with get_db() as db:
        row = db.execute("SELECT * FROM results WHERE interview_id = ?", (interview_id,)).fetchone()
    if not row:
        return None
    return {
        "interview": dict(interview),
        "overall_score": row["overall_score"],
        "performance_label": row["performance_label"],
        "strengths": json.loads(row["strengths"] or "[]"),
        "areas_to_improve": json.loads(row["improvements"] or "[]"),
        "answers": json.loads(row["detailed_feedback"] or "[]"),
        "suggested_topics": json.loads(row["suggested_topics"] or "[]"),
    }


def delete_interview(interview_id: int, user_id: int) -> bool:
    interview = get_interview(interview_id, user_id)
    if not interview:
        return False
    with get_db() as db:
        resume_row = db.execute(
            "SELECT resume_id FROM interviews WHERE id = ? AND user_id = ?",
            (interview_id, user_id),
        ).fetchone()
        db.execute("DELETE FROM results WHERE interview_id = ?", (interview_id,))
        db.execute("DELETE FROM messages WHERE interview_id = ?", (interview_id,))
        db.execute("DELETE FROM interviews WHERE id = ? AND user_id = ?", (interview_id, user_id))
        if resume_row:
            resume_id = resume_row["resume_id"]
            remaining = db.execute(
                "SELECT COUNT(*) AS count FROM interviews WHERE resume_id = ?",
                (resume_id,),
            ).fetchone()["count"]
            if remaining == 0:
                resume = db.execute(
                    "SELECT file_path FROM resumes WHERE id = ? AND user_id = ?",
                    (resume_id, user_id),
                ).fetchone()
                if resume and resume["file_path"]:
                    try:
                        Path(resume["file_path"]).unlink(missing_ok=True)
                    except OSError:
                        pass
                db.execute("DELETE FROM resumes WHERE id = ? AND user_id = ?", (resume_id, user_id))
    return True
