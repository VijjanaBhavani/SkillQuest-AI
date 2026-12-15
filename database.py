"""SQLite persistence layer for SkillQuest AI."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional

from jd_data import (
    GENERAL_COMPANY_MODE,
    ROLES,
    get_default_deadlines,
)

DB_PATH = Path(__file__).resolve().parent / "skillquest.db"


@contextmanager
def get_connection(db_path: Path = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Yield a SQLite connection and guarantee commit/rollback and close."""
    conn = sqlite3.connect(str(db_path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db(db_path: Path = DB_PATH) -> None:
    """Initialize all 5 SQLite tables if they do not exist."""
    with get_connection(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                college_year TEXT NOT NULL,
                prep_time TEXT NOT NULL,
                target_role TEXT NOT NULL,
                target_company TEXT NOT NULL,
                xp INTEGER NOT NULL DEFAULT 0,
                streak INTEGER NOT NULL DEFAULT 1,
                readiness_score REAL NOT NULL DEFAULT 0.0,
                boss_hp INTEGER NOT NULL DEFAULT 100,
                boss_defeats INTEGER NOT NULL DEFAULT 0,
                last_loot_date TEXT,
                pomodoro_count INTEGER NOT NULL DEFAULT 0,
                is_demo INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                source_type TEXT NOT NULL,
                full_name TEXT,
                email TEXT,
                phone TEXT,
                github_url TEXT,
                linkedin_url TEXT,
                education_summary TEXT,
                projects_summary TEXT,
                skills_json TEXT NOT NULL,
                skill_levels_json TEXT NOT NULL,
                quest_skills_json TEXT NOT NULL DEFAULT '[]',
                raw_text TEXT,
                ai_mode TEXT NOT NULL DEFAULT 'Deterministic Engine',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS quests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                company TEXT NOT NULL,
                prep_mode TEXT NOT NULL,
                skill_name TEXT NOT NULL,
                jd_weight INTEGER NOT NULL,
                xp_reward INTEGER NOT NULL DEFAULT 100,
                quest_title TEXT NOT NULL,
                quest_description TEXT NOT NULL,
                resource_title TEXT NOT NULL,
                resource_url TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                completed_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS deadlines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                deadline_date TEXT NOT NULL,
                category TEXT NOT NULL,
                link TEXT,
                notes TEXT,
                is_custom INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS interview_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                company TEXT NOT NULL,
                focus_skill TEXT NOT NULL,
                question TEXT NOT NULL,
                student_answer TEXT NOT NULL,
                score INTEGER NOT NULL,
                damage_dealt INTEGER NOT NULL,
                boss_hp_after INTEGER NOT NULL,
                feedback TEXT NOT NULL,
                model_answer TEXT NOT NULL,
                ai_mode TEXT NOT NULL DEFAULT 'Deterministic Engine',
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
            );
            """
        )
        cols = {
            r["name"]
            for r in conn.execute("PRAGMA table_info(resumes)").fetchall()
        }
        if "quest_skills_json" not in cols:
            conn.execute(
                "ALTER TABLE resumes ADD COLUMN quest_skills_json TEXT NOT NULL DEFAULT '[]'"
            )
        conn.commit()


def _now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def create_or_get_user(
    name: str,
    college_year: str,
    prep_time: str,
    target_role: str = ROLES[0],
    target_company: str = GENERAL_COMPANY_MODE,
    is_demo: bool = False,
    db_path: Path = DB_PATH,
) -> Dict[str, Any]:
    """Return existing demo user or create a new user profile and seed default deadlines."""
    init_db(db_path)
    now = _now_iso()
    with get_connection(db_path) as conn:
        if is_demo:
            row = conn.execute(
                "SELECT * FROM users WHERE is_demo = 1 ORDER BY id DESC LIMIT 1"
            ).fetchone()
            if row:
                demo_user = dict(row)
                seed_default_deadlines(demo_user["id"], db_path=db_path)
                return demo_user
        else:
            row = conn.execute(
                "SELECT * FROM users WHERE is_demo = 0 AND LOWER(name) = LOWER(?) ORDER BY id DESC LIMIT 1",
                (name.strip(),),
            ).fetchone()
            if row:
                existing_user = dict(row)
                conn.execute(
                    "UPDATE users SET college_year = ?, prep_time = ?, updated_at = ? WHERE id = ?",
                    (college_year, prep_time, now, existing_user["id"]),
                )
                conn.commit()
                seed_default_deadlines(existing_user["id"], db_path=db_path)
                return get_user(existing_user["id"], db_path=db_path)  # type: ignore[return-value]

        cur = conn.execute(
            """
            INSERT INTO users (
                name, college_year, prep_time, target_role, target_company,
                xp, streak, readiness_score, boss_hp, boss_defeats,
                last_loot_date, pomodoro_count, is_demo, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name.strip(),
                college_year,
                prep_time,
                target_role,
                target_company,
                180 if is_demo else 50,
                4 if is_demo else 1,
                0.0,
                100,
                0,
                None,
                1 if is_demo else 0,
                1 if is_demo else 0,
                now,
                now,
            ),
        )
        user_id = cur.lastrowid
        conn.commit()

    seed_default_deadlines(user_id, db_path=db_path)
    return get_user(user_id, db_path=db_path)  # type: ignore[return-value]


def get_user(user_id: int, db_path: Path = DB_PATH) -> Optional[Dict[str, Any]]:
    """Fetch a single user row by ID."""
    with get_connection(db_path) as conn:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None


def update_user(
    user_id: int,
    db_path: Path = DB_PATH,
    **fields: Any,
) -> Optional[Dict[str, Any]]:
    """Update allowed columns on the user record."""
    if not fields:
        return get_user(user_id, db_path=db_path)

    allowed = {
        "name",
        "college_year",
        "prep_time",
        "target_role",
        "target_company",
        "xp",
        "streak",
        "readiness_score",
        "boss_hp",
        "boss_defeats",
        "last_loot_date",
        "pomodoro_count",
    }
    clean = {k: v for k, v in fields.items() if k in allowed}
    if not clean:
        return get_user(user_id, db_path=db_path)

    clean["updated_at"] = _now_iso()
    assignments = ", ".join(f"{col} = ?" for col in clean)
    values = list(clean.values()) + [user_id]
    with get_connection(db_path) as conn:
        conn.execute(f"UPDATE users SET {assignments} WHERE id = ?", values)
        conn.commit()
    return get_user(user_id, db_path=db_path)


def add_xp(user_id: int, delta_xp: int, db_path: Path = DB_PATH) -> Dict[str, Any]:
    """Atomically increment user XP and return updated user."""
    user = get_user(user_id, db_path=db_path)
    if not user:
        raise ValueError(f"User {user_id} not found")
    new_xp = max(0, int(user["xp"]) + int(delta_xp))
    return update_user(user_id, xp=new_xp, db_path=db_path)  # type: ignore[return-value]


def save_resume(
    user_id: int,
    source_type: str,
    skills: List[str],
    skill_levels: Dict[str, float],
    full_name: str = "",
    email: str = "",
    phone: str = "",
    github_url: str = "",
    linkedin_url: str = "",
    education_summary: str = "",
    projects_summary: str = "",
    raw_text: str = "",
    ai_mode: str = "Deterministic Engine",
    quest_skills: Optional[List[str]] = None,
    db_path: Path = DB_PATH,
) -> int:
    """Persist a parsed or form-built resume snapshot while preserving quest-earned skills."""
    now = _now_iso()
    prior = get_latest_resume(user_id, db_path=db_path)
    completed_from_quests = get_completed_quest_skills(user_id, db_path=db_path)

    merged_quest_skills = list(
        dict.fromkeys(
            (quest_skills if quest_skills is not None else (prior.get("quest_skills", []) if prior else []))
            + completed_from_quests
        )
    )
    merged_skills = list(dict.fromkeys(list(skills) + merged_quest_skills))
    merged_levels = dict(skill_levels)
    for q_sk in merged_quest_skills:
        merged_levels[q_sk] = max(float(merged_levels.get(q_sk, 0.0)), 1.0)

    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO resumes (
                user_id, source_type, full_name, email, phone, github_url,
                linkedin_url, education_summary, projects_summary,
                skills_json, skill_levels_json, quest_skills_json, raw_text, ai_mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                source_type,
                full_name,
                email,
                phone,
                github_url,
                linkedin_url,
                education_summary,
                projects_summary,
                json.dumps(merged_skills),
                json.dumps(merged_levels),
                json.dumps(merged_quest_skills),
                raw_text,
                ai_mode,
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_latest_resume(user_id: int, db_path: Path = DB_PATH) -> Optional[Dict[str, Any]]:
    """Fetch the most recent resume record for a user, deserializing JSON fields."""
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM resumes WHERE user_id = ? ORDER BY id DESC LIMIT 1",
            (user_id,),
        ).fetchone()
        if not row:
            return None
        data = dict(row)
        data["skills"] = json.loads(data.get("skills_json") or "[]")
        data["skill_levels"] = json.loads(data.get("skill_levels_json") or "{}")
        data["quest_skills"] = json.loads(data.get("quest_skills_json") or "[]")
        return data


def sync_quest_skill_to_resume(
    user_id: int,
    skill_name: str,
    db_path: Path = DB_PATH,
) -> None:
    """Automatically add a quest-completed skill to the user's SQLite resume record."""
    latest = get_latest_resume(user_id, db_path=db_path)
    if latest is None:
        user = get_user(user_id, db_path=db_path)
        save_resume(
            user_id=user_id,
            source_type="quest_auto",
            skills=[skill_name],
            skill_levels={skill_name: 1.0},
            full_name=user["name"] if user else "",
            education_summary=f"College Student ({user['college_year']})" if user else "",
            projects_summary="",
            ai_mode="Quest Auto-Sync",
            quest_skills=[skill_name],
            db_path=db_path,
        )
        return

    skills = list(dict.fromkeys(list(latest["skills"]) + [skill_name]))
    quest_skills = list(dict.fromkeys(list(latest.get("quest_skills", [])) + [skill_name]))
    skill_levels = dict(latest["skill_levels"])
    skill_levels[skill_name] = 1.0

    with get_connection(db_path) as conn:
        conn.execute(
            """
            UPDATE resumes
            SET skills_json = ?, skill_levels_json = ?, quest_skills_json = ?
            WHERE id = ?
            """,
            (
                json.dumps(skills),
                json.dumps(skill_levels),
                json.dumps(quest_skills),
                latest["id"],
            ),
        )
        conn.commit()


def replace_quests_for_user(
    user_id: int,
    role: str,
    company: str,
    prep_mode: str,
    quest_items: List[Dict[str, Any]],
    preserve_completed: bool = True,
    db_path: Path = DB_PATH,
) -> List[Dict[str, Any]]:
    """Sync quest roadmap into SQLite for the active role & company."""
    now = _now_iso()
    with get_connection(db_path) as conn:
        existing_completed = set()
        if preserve_completed:
            rows = conn.execute(
                """
                SELECT skill_name FROM quests
                WHERE user_id = ? AND status = 'completed'
                """,
                (user_id,),
            ).fetchall()
            existing_completed = {r["skill_name"] for r in rows}

        conn.execute(
            "DELETE FROM quests WHERE user_id = ? AND role = ? AND company = ?",
            (user_id, role, company),
        )

        for item in quest_items:
            is_done = item["skill_name"] in existing_completed
            conn.execute(
                """
                INSERT INTO quests (
                    user_id, role, company, prep_mode, skill_name, jd_weight,
                    xp_reward, quest_title, quest_description, resource_title,
                    resource_url, status, completed_at, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    user_id,
                    role,
                    company,
                    prep_mode,
                    item["skill_name"],
                    int(item["jd_weight"]),
                    int(item["xp_reward"]),
                    item["quest_title"],
                    item["quest_description"],
                    item["resource_title"],
                    item["resource_url"],
                    "completed" if is_done else "pending",
                    now if is_done else None,
                    now,
                ),
            )
        conn.commit()
    return get_quests(user_id, role=role, company=company, db_path=db_path)


def get_quests(
    user_id: int,
    role: Optional[str] = None,
    company: Optional[str] = None,
    db_path: Path = DB_PATH,
) -> List[Dict[str, Any]]:
    """List quests for a user, optionally filtered by role and company."""
    query = "SELECT * FROM quests WHERE user_id = ?"
    params: List[Any] = [user_id]
    if role:
        query += " AND role = ?"
        params.append(role)
    if company:
        query += " AND company = ?"
        params.append(company)
    query += (
        " ORDER BY CASE status WHEN 'pending' THEN 0 ELSE 1 END, "
        "CASE WHEN quest_title LIKE '%Unlock Gap%' THEN 0 ELSE 1 END, "
        "jd_weight DESC, id ASC"
    )
    with get_connection(db_path) as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_completed_quest_skills(user_id: int, db_path: Path = DB_PATH) -> List[str]:
    """Return distinct skills completed across any quest for the user."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT DISTINCT skill_name FROM quests WHERE user_id = ? AND status = 'completed'",
            (user_id,),
        ).fetchall()
        return [r["skill_name"] for r in rows]


def complete_quest(quest_id: int, user_id: int, db_path: Path = DB_PATH) -> Optional[Dict[str, Any]]:
    """Mark a pending quest completed, award XP, and auto-sync the skill to SQLite resume."""
    now = _now_iso()
    with get_connection(db_path) as conn:
        row = conn.execute(
            "SELECT * FROM quests WHERE id = ? AND user_id = ?",
            (quest_id, user_id),
        ).fetchone()
        if not row:
            return None
        quest = dict(row)
        if quest["status"] == "completed":
            sync_quest_skill_to_resume(user_id, quest["skill_name"], db_path=db_path)
            return quest

        conn.execute(
            "UPDATE quests SET status = 'completed', completed_at = ? WHERE id = ?",
            (now, quest_id),
        )
        conn.commit()

    add_xp(user_id, int(quest["xp_reward"]), db_path=db_path)
    sync_quest_skill_to_resume(user_id, quest["skill_name"], db_path=db_path)
    quest["status"] = "completed"
    quest["completed_at"] = now
    return quest


def seed_default_deadlines(user_id: int, db_path: Path = DB_PATH) -> None:
    """Populate realistic pre-loaded 2027 deadlines and upgrade any legacy 2026 rows."""
    now = _now_iso()
    defaults = get_default_deadlines()
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT id, deadline_date, is_custom FROM deadlines WHERE user_id = ?",
            (user_id,),
        ).fetchall()
        if rows:
            has_legacy_default = any(
                int(r["is_custom"]) == 0 and str(r["deadline_date"]) < "2027-01-01"
                for r in rows
            )
            if not has_legacy_default:
                return
            conn.execute(
                "DELETE FROM deadlines WHERE user_id = ? AND is_custom = 0",
                (user_id,),
            )

        for d in defaults:
            conn.execute(
                """
                INSERT INTO deadlines (
                    user_id, title, company, role, deadline_date,
                    category, link, notes, is_custom, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                """,
                (
                    user_id,
                    d["title"],
                    d["company"],
                    d["role"],
                    d["deadline_date"],
                    d["category"],
                    d["link"],
                    d["notes"],
                    now,
                ),
            )
        conn.commit()


def add_deadline(
    user_id: int,
    title: str,
    company: str,
    role: str,
    deadline_date: date,
    category: str,
    link: str = "",
    notes: str = "",
    db_path: Path = DB_PATH,
) -> int:
    """Insert a custom user deadline."""
    now = _now_iso()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO deadlines (
                user_id, title, company, role, deadline_date,
                category, link, notes, is_custom, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
            """,
            (
                user_id,
                title.strip(),
                company,
                role,
                deadline_date.isoformat(),
                category,
                link.strip(),
                notes.strip(),
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_deadlines(user_id: int, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    """Fetch all deadlines sorted by nearest date, upgrading legacy 2026 defaults if needed."""
    with get_connection(db_path) as conn:
        rows = [
            dict(r)
            for r in conn.execute(
                "SELECT * FROM deadlines WHERE user_id = ? ORDER BY deadline_date ASC, id ASC",
                (user_id,),
            ).fetchall()
        ]
    if any(int(r.get("is_custom", 0)) == 0 and str(r.get("deadline_date", "")) < "2027-01-01" for r in rows):
        seed_default_deadlines(user_id, db_path=db_path)
        with get_connection(db_path) as conn:
            rows = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM deadlines WHERE user_id = ? ORDER BY deadline_date ASC, id ASC",
                    (user_id,),
                ).fetchall()
            ]
    return rows


def delete_deadline(deadline_id: int, user_id: int, db_path: Path = DB_PATH) -> None:
    """Delete a deadline owned by the user."""
    with get_connection(db_path) as conn:
        conn.execute(
            "DELETE FROM deadlines WHERE id = ? AND user_id = ?",
            (deadline_id, user_id),
        )
        conn.commit()


def log_interview_turn(
    user_id: int,
    role: str,
    company: str,
    focus_skill: str,
    question: str,
    student_answer: str,
    score: int,
    damage_dealt: int,
    boss_hp_after: int,
    feedback: str,
    model_answer: str,
    ai_mode: str,
    db_path: Path = DB_PATH,
) -> int:
    """Record a Boss Arena interview evaluation in SQLite."""
    now = _now_iso()
    with get_connection(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO interview_logs (
                user_id, role, company, focus_skill, question, student_answer,
                score, damage_dealt, boss_hp_after, feedback, model_answer,
                ai_mode, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                role,
                company,
                focus_skill,
                question,
                student_answer,
                int(score),
                int(damage_dealt),
                int(boss_hp_after),
                feedback,
                model_answer,
                ai_mode,
                now,
            ),
        )
        conn.commit()
        return int(cur.lastrowid)


def get_interview_logs(user_id: int, db_path: Path = DB_PATH) -> List[Dict[str, Any]]:
    """Fetch Boss Arena logs newest first."""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM interview_logs WHERE user_id = ? ORDER BY id DESC",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]


def fetch_table_snapshot(
    table_name: str,
    user_id: Optional[int] = None,
    limit: int = 50,
    db_path: Path = DB_PATH,
) -> List[Dict[str, Any]]:
    """Safely fetch live rows for the SQLite Database Proof Viewer."""
    valid_tables = {"users", "resumes", "quests", "deadlines", "interview_logs"}
    if table_name not in valid_tables:
        raise ValueError(f"Unsupported table: {table_name}")

    with get_connection(db_path) as conn:
        if user_id is not None:
            col = "id" if table_name == "users" else "user_id"
            rows = conn.execute(
                f"SELECT * FROM {table_name} WHERE {col} = ? ORDER BY id DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                f"SELECT * FROM {table_name} ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
