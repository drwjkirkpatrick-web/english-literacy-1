#!/usr/bin/env python3
"""
Progress Tracker
SQLite-backed per-student progress with CBE rubric (BE/AE/ME/EE) mapping.

Usage:
    python3 tracker/progress_tracker.py init
    python3 tracker/progress_tracker.py add-student "Wanjiku Muthoni"
    python3 tracker/progress_tracker.py record Wanjiku_Muthoni 1 correct MODELING
    python3 tracker/progress_tracker.py report Wanjiku_Muthoni
    python3 tracker/progress_tracker.py class-report
"""

import sqlite3
import os
import sys
import json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "tracker", "progress.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# CBE Rubric levels
RUBRIC = {
    "BE": (0, 39),    # Below Expectation
    "AE": (40, 59),   # Approaching Expectation
    "ME": (60, 79),   # Meeting Expectation
    "EE": (80, 100),  # Exceeding Expectation
}


def get_rubric_level(accuracy: float) -> str:
    pct = accuracy * 100
    for level, (low, high) in RUBRIC.items():
        if low <= pct <= high:
            return level
    return "BE"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS students")
    c.execute("""
        CREATE TABLE students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            slug TEXT UNIQUE NOT NULL,
            age INTEGER,
            grade TEXT,
            school TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            current_module INTEGER DEFAULT 1,
            total_sessions INTEGER DEFAULT 0,
            total_attempts INTEGER DEFAULT 0,
            total_correct INTEGER DEFAULT 0
        )
    """)
    c.execute("DROP TABLE IF EXISTS sessions")
    c.execute("""
        CREATE TABLE sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_slug TEXT,
            module_id INTEGER,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ended_at TIMESTAMP,
            duration_seconds INTEGER DEFAULT 0,
            accuracy REAL DEFAULT 0.0,
            rubric_level TEXT DEFAULT 'BE',
            final_state TEXT,
            events_json TEXT,
            FOREIGN KEY (student_slug) REFERENCES students(slug)
        )
    """)
    c.execute("DROP TABLE IF EXISTS attempts")
    c.execute("""
        CREATE TABLE attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            student_slug TEXT,
            module_id INTEGER,
            target_text TEXT,
            response_text TEXT,
            error_pattern TEXT,
            is_correct INTEGER,
            scaffold_state TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("DROP TABLE IF EXISTS achievements")
    c.execute("""
        CREATE TABLE achievements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_slug TEXT,
            badge_name TEXT,
            module_id INTEGER,
            awarded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(student_slug, badge_name)
        )
    """)
    conn.commit()
    conn.close()
    print(f"Initialized progress database: {DB_PATH}")


class ProgressTracker:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row

    def add_student(self, name: str, age: int = None, grade: str = None, school: str = None):
        slug = name.replace(" ", "_").lower()
        c = self.conn.cursor()
        try:
            c.execute("""
                INSERT INTO students (name, slug, age, grade, school)
                VALUES (?, ?, ?, ?, ?)
            """, (name, slug, age, grade, school))
            self.conn.commit()
            print(f"Added student: {name} (slug: {slug})")
            return slug
        except sqlite3.IntegrityError:
            print(f"Student '{name}' already exists.")
            return slug

    def record_attempt(self, student_slug: str, module_id: int, target: str, response: str,
                       is_correct: bool, error_pattern: str = None, scaffold_state: str = "UNKNOWN"):
        c = self.conn.cursor()
        # Get latest session
        c.execute("""
            SELECT id FROM sessions
            WHERE student_slug = ? AND module_id = ? AND ended_at IS NULL
            ORDER BY started_at DESC LIMIT 1
        """, (student_slug, module_id))
        row = c.fetchone()
        if row:
            session_id = row[0]
        else:
            # Create new session
            c.execute("""
                INSERT INTO sessions (student_slug, module_id)
                VALUES (?, ?)
            """, (student_slug, module_id))
            session_id = c.lastrowid

        c.execute("""
            INSERT INTO attempts (session_id, student_slug, module_id, target_text, response_text, error_pattern, is_correct, scaffold_state)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (session_id, student_slug, module_id, target, response, error_pattern, int(is_correct), scaffold_state))

        # Update student totals
        c.execute("UPDATE students SET total_attempts = total_attempts + 1 WHERE slug = ?", (student_slug,))
        if is_correct:
            c.execute("UPDATE students SET total_correct = total_correct + 1 WHERE slug = ?", (student_slug,))
        self.conn.commit()

    def end_session(self, student_slug: str, module_id: int, events_json: str = "{}"):
        c = self.conn.cursor()
        c.execute("""
            SELECT COUNT(*) as total, SUM(is_correct) as correct
            FROM attempts
            WHERE student_slug = ? AND module_id = ?
        """, (student_slug, module_id))
        row = c.fetchone()
        total = row[0] or 0
        correct = row[1] or 0
        accuracy = correct / total if total > 0 else 0.0
        rubric = get_rubric_level(accuracy)

        c.execute("""
            UPDATE sessions
            SET ended_at = CURRENT_TIMESTAMP,
                accuracy = ?,
                rubric_level = ?,
                final_state = ?,
                events_json = ?
            WHERE student_slug = ? AND module_id = ? AND ended_at IS NULL
        """, (accuracy, rubric, "COMPLETE", events_json, student_slug, module_id))

        # Update student session count
        c.execute("UPDATE students SET total_sessions = total_sessions + 1 WHERE slug = ?", (student_slug,))

        # Check for promotion
        if rubric in ("ME", "EE"):
            # Count consecutive modules at ME/EE
            c.execute("""
                SELECT COUNT(*) FROM sessions
                WHERE student_slug = ? AND module_id = ? AND rubric_level IN ('ME', 'EE')
            """, (student_slug, module_id))
            count = c.fetchone()[0]
            if count >= 2:
                # Promote to next module
                c.execute("SELECT current_module FROM students WHERE slug = ?", (student_slug,))
                current = c.fetchone()[0]
                if current == module_id:
                    c.execute("UPDATE students SET current_module = current_module + 1 WHERE slug = ?", (student_slug,))
                    self._award_badge(student_slug, f"module_{module_id:02d}_complete", module_id)
        self.conn.commit()
        return {"accuracy": accuracy, "rubric": rubric, "total": total, "correct": correct}

    def _award_badge(self, student_slug: str, badge_name: str, module_id: int):
        c = self.conn.cursor()
        try:
            c.execute("""
                INSERT INTO achievements (student_slug, badge_name, module_id)
                VALUES (?, ?, ?)
            """, (student_slug, badge_name, module_id))
            self.conn.commit()
            print(f"  Badge awarded: {badge_name}")
        except sqlite3.IntegrityError:
            pass  # Already has badge

    def get_student_report(self, student_slug: str) -> dict:
        c = self.conn.cursor()
        c.execute("SELECT * FROM students WHERE slug = ?", (student_slug,))
        student = c.fetchone()
        if not student:
            return {}

        c.execute("""
            SELECT module_id, rubric_level, accuracy, started_at
            FROM sessions
            WHERE student_slug = ?
            ORDER BY module_id
        """, (student_slug,))
        sessions = [dict(r) for r in c.fetchall()]

        c.execute("""
            SELECT badge_name, awarded_at
            FROM achievements
            WHERE student_slug = ?
        """, (student_slug,))
        badges = [dict(r) for r in c.fetchall()]

        # Error pattern summary
        c.execute("""
            SELECT error_pattern, COUNT(*) as count
            FROM attempts
            WHERE student_slug = ? AND error_pattern IS NOT NULL AND error_pattern != 'correct'
            GROUP BY error_pattern
        """, (student_slug,))
        errors = [dict(r) for r in c.fetchall()]

        return {
            "name": student["name"],
            "slug": student["slug"],
            "age": student["age"],
            "current_module": student["current_module"],
            "total_sessions": student["total_sessions"],
            "total_attempts": student["total_attempts"],
            "total_correct": student["total_correct"],
            "accuracy_overall": student["total_correct"] / max(student["total_attempts"], 1),
            "sessions": sessions,
            "badges": badges,
            "error_patterns": errors,
        }

    def class_report(self) -> dict:
        c = self.conn.cursor()
        c.execute("SELECT * FROM students ORDER BY name")
        students = []
        for row in c.fetchall():
            slug = row["slug"]
            c.execute("""
                SELECT COUNT(DISTINCT module_id) as modules_completed,
                       AVG(accuracy) as avg_accuracy,
                       COUNT(*) as total_sessions
                FROM sessions
                WHERE student_slug = ? AND rubric_level IN ('ME', 'EE')
            """, (slug,))
            stats = c.fetchone()
            students.append({
                "name": row["name"],
                "age": row["age"],
                "current_module": row["current_module"],
                "modules_completed": stats["modules_completed"] or 0,
                "avg_accuracy": round(stats["avg_accuracy"] or 0.0, 2),
                "total_sessions": stats["total_sessions"] or 0,
            })
        return {"students": students, "count": len(students)}

    def close(self):
        self.conn.close()


def main():
    import argparse
    parser = argparse.ArgumentParser(description="English Literacy Progress Tracker")
    parser.add_argument("action", choices=["init", "add-student", "record", "end-session", "report", "class-report", "export-html"])
    parser.add_argument("--name", type=str, help="Student name")
    parser.add_argument("--slug", type=str, help="Student slug")
    parser.add_argument("--age", type=int)
    parser.add_argument("--grade", type=str)
    parser.add_argument("--school", type=str)
    parser.add_argument("--module", type=int)
    parser.add_argument("--target", type=str)
    parser.add_argument("--response", type=str)
    parser.add_argument("--correct", type=int, choices=[0, 1])
    parser.add_argument("--error-pattern", type=str)
    parser.add_argument("--scaffold-state", type=str, default="UNKNOWN")
    parser.add_argument("--events-json", type=str, default="{}")
    args = parser.parse_args()

    if args.action == "init":
        init_db()
    elif args.action == "add-student":
        if not args.name:
            print("--name required")
            return
        tracker = ProgressTracker()
        tracker.add_student(args.name, args.age, args.grade, args.school)
        tracker.close()
    elif args.action == "record":
        if not all([args.slug, args.module, args.target, args.response, args.correct is not None]):
            print("--slug --module --target --response --correct required")
            return
        tracker = ProgressTracker()
        tracker.record_attempt(
            args.slug, args.module, args.target, args.response,
            bool(args.correct), args.error_pattern, args.scaffold_state
        )
        tracker.close()
        print(f"Recorded: {args.target} -> {args.response} (correct={bool(args.correct)})")
    elif args.action == "end-session":
        if not all([args.slug, args.module]):
            print("--slug --module required")
            return
        tracker = ProgressTracker()
        result = tracker.end_session(args.slug, args.module, args.events_json)
        tracker.close()
        print(f"Session ended: accuracy={result['accuracy']:.0%}, rubric={result['rubric']}")
    elif args.action == "report":
        if not args.slug:
            print("--slug required")
            return
        tracker = ProgressTracker()
        report = tracker.get_student_report(args.slug)
        tracker.close()
        print(json.dumps(report, indent=2, default=str))
    elif args.action == "class-report":
        tracker = ProgressTracker()
        report = tracker.class_report()
        tracker.close()
        print(json.dumps(report, indent=2, default=str))
    elif args.action == "export-html":
        # This is handled by teacher_dashboard.py
        print("Use: python3 scripts/teacher_dashboard.py --student Wanjiku_Muthoni")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
