# -*- coding: utf-8 -*-
"""Business services for LinguaGo: auth, progress, recommendations, community."""

from __future__ import annotations

import difflib
import json
import re
import sqlite3
from datetime import date, datetime, timedelta, timezone
from typing import Dict, List, Optional

from . import content
from .db import Database
from .security import hash_password, verify_password

# ---------------------------------------------------------------------------
# Time helpers
# ---------------------------------------------------------------------------


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def today_str() -> str:
    return date.today().isoformat()


def _weekday_label(day: date) -> str:
    return ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][day.weekday()]


# ---------------------------------------------------------------------------
# Users and authentication
# ---------------------------------------------------------------------------


def _user_row_to_public(row: sqlite3.Row) -> dict:
    level = row["level"]
    return {
        "id": row["id"],
        "username": row["username"],
        "email": row["email"],
        "native_language": row["native_language"],
        "target_language": row["target_language"],
        "target_language_name": content.LANGUAGES.get(row["target_language"], {}).get("name", ""),
        "level": level,
        "level_name": content.level_name(row["target_language"], level)
        if row["target_language"] in content.LANGUAGES
        else level,
        "daily_goal": row["daily_goal"],
        "xp": row["xp"],
        "streak": row["streak"],
        "created_at": row["created_at"],
    }


def get_user_by_id(db: Database, user_id: int) -> Optional[sqlite3.Row]:
    with db.cursor() as cur:
        return cur.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def create_user(
    db: Database,
    username: str,
    email: str,
    password: str,
    target_language: str,
    native_language: str = "zh",
    level: Optional[str] = None,
) -> sqlite3.Row:
    if target_language not in content.LANGUAGES:
        raise ValueError("暂不支持该学习语种")
    level = level or content.LANGUAGES[target_language]["levels"][0]["code"]
    if level not in [item["code"] for item in content.LANGUAGES[target_language]["levels"]]:
        raise ValueError("无效的等级")
    salt, password_hash = hash_password(password)
    with db.cursor() as cur:
        exists = cur.execute(
            "SELECT 1 FROM users WHERE lower(username) = lower(?) OR lower(email) = lower(?)",
            (username, email),
        ).fetchone()
        if exists:
            raise ValueError("用户名或邮箱已被注册")
        cur.execute(
            "INSERT INTO users (username, email, password_hash, salt, native_language, target_language, "
            "level, daily_goal, xp, streak, last_active, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, 20, 0, 0, ?, ?)",
            (username, email, password_hash, salt, native_language, target_language, level, today_str(), utc_now()),
        )
        row = cur.execute("SELECT * FROM users WHERE id = last_insert_rowid()").fetchone()
    return row


def authenticate(db: Database, account: str, password: str) -> Optional[sqlite3.Row]:
    with db.cursor() as cur:
        row = cur.execute(
            "SELECT * FROM users WHERE lower(username) = lower(?) OR lower(email) = lower(?)",
            (account, account),
        ).fetchone()
    if row is None:
        return None
    if not verify_password(password, row["salt"], row["password_hash"]):
        return None
    return row


def update_profile(
    db: Database,
    user_id: int,
    target_language: Optional[str] = None,
    level: Optional[str] = None,
    daily_goal: Optional[int] = None,
) -> sqlite3.Row:
    row = get_user_by_id(db, user_id)
    if row is None:
        raise ValueError("用户不存在")
    language = target_language or row["target_language"]
    if language not in content.LANGUAGES:
        raise ValueError("暂不支持该学习语种")
    if target_language and level is None:
        level = content.LANGUAGES[language]["levels"][0]["code"]
    level = level or row["level"]
    codes = [item["code"] for item in content.LANGUAGES[language]["levels"]]
    if level not in codes:
        raise ValueError("无效的等级")
    goal = daily_goal if daily_goal else row["daily_goal"]
    goal = max(5, min(120, int(goal)))
    with db.cursor() as cur:
        cur.execute(
            "UPDATE users SET target_language = ?, level = ?, daily_goal = ? WHERE id = ?",
            (language, level, goal, user_id),
        )
    return get_user_by_id(db, user_id)


def public_user(row: sqlite3.Row) -> dict:
    return _user_row_to_public(row)


# ---------------------------------------------------------------------------
# Streak / XP
# ---------------------------------------------------------------------------


def _touch_user(db: Database, user_row: sqlite3.Row) -> int:
    """Update last_active and streak, return the current streak."""
    today = date.today()
    last = user_row["last_active"]
    streak = int(user_row["streak"] or 0)
    if last == today.isoformat():
        new_streak = max(streak, 1)
    elif last:
        try:
            last_day = date.fromisoformat(last)
        except ValueError:
            last_day = None
        if last_day == today - timedelta(days=1):
            new_streak = streak + 1
        else:
            new_streak = 1
    else:
        new_streak = 1
    with db.cursor() as cur:
        cur.execute(
            "UPDATE users SET last_active = ?, streak = ? WHERE id = ?",
            (today.isoformat(), new_streak, user_row["id"]),
        )
    return new_streak


def _add_xp(db: Database, user_id: int, amount: int) -> int:
    with db.cursor() as cur:
        cur.execute("UPDATE users SET xp = xp + ? WHERE id = ?", (amount, user_id))
        row = cur.execute("SELECT xp FROM users WHERE id = ?", (user_id,)).fetchone()
    return int(row["xp"])


# ---------------------------------------------------------------------------
# Progress statistics
# ---------------------------------------------------------------------------


def progress_map(db: Database, user_id: int) -> Dict[str, dict]:
    with db.cursor() as cur:
        rows = cur.execute(
            "SELECT lesson_id, completed, best_score, attempts, last_at FROM lesson_progress WHERE user_id = ?",
            (user_id,),
        ).fetchall()
    return {
        row["lesson_id"]: {
            "completed": bool(row["completed"]),
            "best_score": row["best_score"],
            "attempts": row["attempts"],
            "last_at": row["last_at"],
        }
        for row in rows
    }


def _lesson_minutes(db: Database, user_id: int) -> int:
    with db.cursor() as cur:
        rows = cur.execute(
            "SELECT detail FROM study_events WHERE user_id = ? AND skill = 'lesson'",
            (user_id,),
        ).fetchall()
    total = 0
    for row in rows:
        try:
            total += int(json.loads(row["detail"] or "{}").get("minutes", 0))
        except (ValueError, TypeError):
            continue
    return total


def build_stats(db: Database, user_row: sqlite3.Row) -> dict:
    user_id = user_row["id"]
    language = user_row["target_language"]
    pm = progress_map(db, user_id)

    completed_total = sum(1 for item in pm.values() if item["completed"])
    target_total = len(content.ordered_themes(language)) if language in content.LANGUAGES else 0
    target_completed = 0
    if language in content.LANGUAGES:
        for code, theme in content.ordered_themes(language):
            if pm.get(content.lesson_id(language, theme), {}).get("completed"):
                target_completed += 1

    with db.cursor() as cur:
        word_rows = cur.execute(
            "SELECT detail FROM study_events WHERE user_id = ? AND skill = 'vocab' AND correct = 1",
            (user_id,),
        ).fetchall()
        skill_rows = cur.execute(
            "SELECT skill, SUM(correct) AS correct, COUNT(*) AS total FROM study_events "
            "WHERE user_id = ? AND skill IN ('vocab','grammar','listening','speaking') GROUP BY skill",
            (user_id,),
        ).fetchall()
    words_learned = len({row["detail"] for row in word_rows if row["detail"]})
    skill_map = {row["skill"]: (int(row["correct"] or 0), int(row["total"] or 0)) for row in skill_rows}
    skills = []
    for key, label in content.SKILLS:
        correct, total = skill_map.get(key, (0, 0))
        skills.append(
            {
                "key": key,
                "label": label,
                "correct": correct,
                "total": total,
                "accuracy": round(correct * 100 / total) if total else 0,
            }
        )

    today = date.today()
    start = today - timedelta(days=6)
    with db.cursor() as cur:
        event_rows = cur.execute(
            "SELECT skill, xp, detail, event_date FROM study_events WHERE user_id = ? AND event_date >= ?",
            (user_id, start.isoformat()),
        ).fetchall()
    buckets: Dict[str, dict] = {
        (start + timedelta(days=i)).isoformat(): {"xp": 0, "minutes": 0, "lessons": 0} for i in range(7)
    }
    for row in event_rows:
        bucket = buckets.get(row["event_date"])
        if bucket is None:
            continue
        bucket["xp"] += int(row["xp"] or 0)
        if row["skill"] == "lesson":
            bucket["lessons"] += 1
            try:
                bucket["minutes"] += int(json.loads(row["detail"] or "{}").get("minutes", 0))
            except (ValueError, TypeError):
                pass
    weekly = []
    for day_str, bucket in buckets.items():
        day = date.fromisoformat(day_str)
        weekly.append(
            {
                "date": day_str,
                "weekday": _weekday_label(day),
                "is_today": day_str == today.isoformat(),
                "xp": bucket["xp"],
                "minutes": bucket["minutes"],
                "lessons": bucket["lessons"],
            }
        )

    levels = []
    if language in content.LANGUAGES:
        for code, themes in content.LEVEL_PLAN[language]:
            done = sum(1 for theme in themes if pm.get(content.lesson_id(language, theme), {}).get("completed"))
            levels.append(
                {
                    "code": code,
                    "name": next(item["name"] for item in content.LANGUAGES[language]["levels"] if item["code"] == code),
                    "completed": done,
                    "total": len(themes),
                    "percent": round(done * 100 / len(themes)) if themes else 0,
                }
            )

    languages = []
    for code, meta in content.LANGUAGES.items():
        total = sum(len(themes) for _, themes in content.LEVEL_PLAN[code])
        done = sum(1 for _, theme in content.ordered_themes(code) if pm.get(content.lesson_id(code, theme), {}).get("completed"))
        languages.append(
            {
                "code": code,
                "name": meta["name"],
                "native_name": meta["native_name"],
                "completed": done,
                "total": total,
                "percent": round(done * 100 / total) if total else 0,
            }
        )

    today_bucket = buckets[today.isoformat()]
    return {
        "xp": int(user_row["xp"]),
        "streak": int(user_row["streak"]),
        "target_language": language,
        "level": user_row["level"],
        "daily_goal": int(user_row["daily_goal"]),
        "lessons_completed": completed_total,
        "lessons_total": target_total,
        "target_completed": target_completed,
        "target_total": target_total,
        "words_learned": words_learned,
        "minutes_total": _lesson_minutes(db, user_id),
        "skills": skills,
        "weekly": weekly,
        "today_xp": today_bucket["xp"],
        "today_minutes": today_bucket["minutes"],
        "levels": levels,
        "languages": languages,
    }


# ---------------------------------------------------------------------------
# Achievements
# ---------------------------------------------------------------------------

ACHIEVEMENT_DEFS = [
    {
        "code": "first_lesson",
        "name": "初次启程",
        "description": "完成第一节课程",
        "metric": "lessons",
        "target": 1,
        "tone": "indigo",
    },
    {
        "code": "lessons_5",
        "name": "学习新星",
        "description": "累计完成 5 节课程",
        "metric": "lessons",
        "target": 5,
        "tone": "sky",
    },
    {
        "code": "lessons_15",
        "name": "知识探索者",
        "description": "累计完成 15 节课程",
        "metric": "lessons",
        "target": 15,
        "tone": "violet",
    },
    {
        "code": "streak_3",
        "name": "小有坚持",
        "description": "连续学习 3 天",
        "metric": "streak",
        "target": 3,
        "tone": "amber",
    },
    {
        "code": "streak_7",
        "name": "七日不辍",
        "description": "连续学习 7 天",
        "metric": "streak",
        "target": 7,
        "tone": "orange",
    },
    {
        "code": "words_50",
        "name": "词汇达人",
        "description": "熟记 50 个单词",
        "metric": "words",
        "target": 50,
        "tone": "emerald",
    },
    {
        "code": "xp_500",
        "name": "经验积累",
        "description": "累计获得 500 XP",
        "metric": "xp",
        "target": 500,
        "tone": "teal",
    },
    {
        "code": "xp_1500",
        "name": "学神之路",
        "description": "累计获得 1500 XP",
        "metric": "xp",
        "target": 1500,
        "tone": "rose",
    },
    {
        "code": "perfect_lesson",
        "name": "满分学霸",
        "description": "任意课程取得 100 分",
        "metric": "perfect",
        "target": 1,
        "tone": "gold",
    },
    {
        "code": "community_star",
        "name": "社区新星",
        "description": "在社区发布内容或评论",
        "metric": "community",
        "target": 1,
        "tone": "pink",
    },
]


def _achievement_metrics(db: Database, user_row: sqlite3.Row, stats: Optional[dict] = None) -> Dict[str, int]:
    stats = stats or build_stats(db, user_row)
    with db.cursor() as cur:
        perfect = cur.execute(
            "SELECT COUNT(*) AS c FROM lesson_progress WHERE user_id = ? AND best_score >= 100",
            (user_row["id"],),
        ).fetchone()["c"]
        posts = cur.execute("SELECT COUNT(*) AS c FROM posts WHERE user_id = ?", (user_row["id"],)).fetchone()["c"]
        comments = cur.execute(
            "SELECT COUNT(*) AS c FROM comments WHERE user_id = ?", (user_row["id"],)
        ).fetchone()["c"]
    return {
        "lessons": stats["lessons_completed"],
        "streak": stats["streak"],
        "words": stats["words_learned"],
        "xp": stats["xp"],
        "perfect": int(perfect or 0),
        "community": int(posts or 0) + int(comments or 0),
    }


def sync_achievements(
    db: Database, user_row: sqlite3.Row, stats: Optional[dict] = None
) -> List[dict]:
    """Unlock any achievements whose condition is met. Returns newly unlocked definitions."""
    metrics = _achievement_metrics(db, user_row, stats)
    with db.cursor() as cur:
        unlocked = {
            row["code"]
            for row in cur.execute("SELECT code FROM achievements WHERE user_id = ?", (user_row["id"],)).fetchall()
        }
        newly: List[dict] = []
        for item in ACHIEVEMENT_DEFS:
            if item["code"] in unlocked:
                continue
            if metrics[item["metric"]] >= item["target"]:
                cur.execute(
                    "INSERT OR IGNORE INTO achievements (user_id, code, unlocked_at) VALUES (?, ?, ?)",
                    (user_row["id"], item["code"], utc_now()),
                )
                newly.append(
                    {
                        "code": item["code"],
                        "name": item["name"],
                        "description": item["description"],
                        "tone": item["tone"],
                    }
                )
    return newly


def achievements_payload(db: Database, user_row: sqlite3.Row, stats: Optional[dict] = None) -> dict:
    stats = stats or build_stats(db, user_row)
    metrics = _achievement_metrics(db, user_row, stats)
    with db.cursor() as cur:
        rows = cur.execute(
            "SELECT code, unlocked_at FROM achievements WHERE user_id = ?", (user_row["id"],)
        ).fetchall()
    unlocked = {row["code"]: row["unlocked_at"] for row in rows}
    items = []
    for item in ACHIEVEMENT_DEFS:
        current = metrics[item["metric"]]
        items.append(
            {
                "code": item["code"],
                "name": item["name"],
                "description": item["description"],
                "tone": item["tone"],
                "target": item["target"],
                "current": min(current, item["target"]),
                "percent": round(min(current, item["target"]) * 100 / item["target"]),
                "unlocked": item["code"] in unlocked,
                "unlocked_at": unlocked.get(item["code"]),
            }
        )
    return {
        "items": items,
        "unlocked_count": sum(1 for item in items if item["unlocked"]),
        "total": len(items),
    }


# ---------------------------------------------------------------------------
# Lessons and study events
# ---------------------------------------------------------------------------


def complete_lesson(
    db: Database, user_row: sqlite3.Row, lesson_id: str, score: int, minutes: int
) -> dict:
    parsed = content.parse_lesson_id(lesson_id)
    if parsed is None:
        raise ValueError("课程不存在")
    language, theme = parsed
    score = max(0, min(100, int(score)))
    minutes = max(0, min(600, int(minutes)))
    lesson = content.get_lesson(language, theme)

    with db.cursor() as cur:
        row = cur.execute(
            "SELECT * FROM lesson_progress WHERE user_id = ? AND lesson_id = ?",
            (user_row["id"], lesson_id),
        ).fetchone()
    first_time = row is None or not row["completed"]
    xp_earned = 25 + round(score * 0.15) if first_time else 8
    best_score = max(score, int(row["best_score"]) if row else 0)
    attempts = (int(row["attempts"]) if row else 0) + 1

    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO lesson_progress (user_id, lesson_id, completed, best_score, attempts, last_at) "
            "VALUES (?, ?, 1, ?, ?, ?) "
            "ON CONFLICT(user_id, lesson_id) DO UPDATE SET completed = 1, "
            "best_score = excluded.best_score, attempts = excluded.attempts, last_at = excluded.last_at",
            (user_row["id"], lesson_id, best_score, attempts, utc_now()),
        )
        cur.execute(
            "INSERT INTO study_events (user_id, skill, lesson_id, correct, xp, detail, event_date, created_at) "
            "VALUES (?, 'lesson', ?, 1, ?, ?, ?, ?)",
            (
                user_row["id"],
                lesson_id,
                xp_earned,
                json.dumps({"score": score, "minutes": minutes}, ensure_ascii=False),
                today_str(),
                utc_now(),
            ),
        )
    streak = _touch_user(db, user_row)
    total_xp = _add_xp(db, user_row["id"], xp_earned)
    refreshed = get_user_by_id(db, user_row["id"])
    stats = build_stats(db, refreshed)
    new_achievements = sync_achievements(db, refreshed, stats)
    return {
        "lesson_id": lesson_id,
        "lesson_title": lesson["title"],
        "score": score,
        "best_score": best_score,
        "first_completion": first_time,
        "xp_earned": xp_earned,
        "total_xp": total_xp,
        "streak": streak,
        "new_achievements": new_achievements,
    }


def record_study_event(
    db: Database, user_row: sqlite3.Row, lesson_id: str, skill: str, correct: bool, detail: str = ""
) -> dict:
    if skill not in {"vocab", "grammar", "listening", "speaking"}:
        raise ValueError("无效的学习类型")
    if content.parse_lesson_id(lesson_id) is None:
        raise ValueError("课程不存在")
    xp_earned = 0
    if correct:
        xp_earned = 1 if skill == "vocab" else 2
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO study_events (user_id, skill, lesson_id, correct, xp, detail, event_date, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (user_row["id"], skill, lesson_id, 1 if correct else 0, xp_earned, detail, today_str(), utc_now()),
        )
    streak = _touch_user(db, user_row)
    total_xp = _add_xp(db, user_row["id"], xp_earned) if xp_earned else int(user_row["xp"])
    refreshed = get_user_by_id(db, user_row["id"])
    stats = build_stats(db, refreshed)
    new_achievements = sync_achievements(db, refreshed, stats)
    return {
        "xp_earned": xp_earned,
        "total_xp": total_xp,
        "streak": streak,
        "new_achievements": new_achievements,
    }


def _normalize(text: str) -> str:
    return re.sub(r"[\s\W_]+", "", (text or "").lower(), flags=re.UNICODE)


def check_speaking(expected: str, recognized: str) -> dict:
    target = _normalize(expected)
    actual = _normalize(recognized)
    if not actual:
        score = 0
    else:
        score = round(difflib.SequenceMatcher(None, target, actual).ratio() * 100)
    if score >= 90:
        feedback = "发音非常准确，语调也很自然，继续保持！"
    elif score >= 75:
        feedback = "整体很流利，注意个别音节再清晰一些。"
    elif score >= 55:
        feedback = "基本跟上了，多听两遍示范再跟读会更自然。"
    else:
        feedback = "先放慢速度逐词跟读，注意重音和连读。"
    return {"score": int(score), "passed": score >= 70, "feedback": feedback}


# ---------------------------------------------------------------------------
# Recommendations
# ---------------------------------------------------------------------------


def build_recommendations(db: Database, user_row: sqlite3.Row, stats: Optional[dict] = None) -> dict:
    stats = stats or build_stats(db, user_row)
    language = user_row["target_language"]
    pm = progress_map(db, user_row["id"])
    items: List[dict] = []
    ordered = content.ordered_themes(language)
    for code, theme in ordered:
        lid = content.lesson_id(language, theme)
        if not pm.get(lid, {}).get("completed"):
            items.append(
                {
                    "kind": "next",
                    "lesson_id": lid,
                    "title": content.NATIVE_TITLES[language][theme],
                    "title_zh": content.THEMES[theme]["title"],
                    "level": code,
                    "reason": f"沿着 {code} 学习路径继续前进，保持每天一点点",
                    "focus": "综合训练",
                }
            )
        if len(items) >= 2:
            break

    if not items:
        theme = ordered[-1][1]
        items.append(
            {
                "kind": "review",
                "lesson_id": content.lesson_id(language, theme),
                "title": content.NATIVE_TITLES[language][theme],
                "title_zh": content.THEMES[theme]["title"],
                "level": ordered[-1][0],
                "reason": "已完成当前全部课程，回顾高阶内容冲击满分吧",
                "focus": "巩固提升",
            }
        )

    completed = [(lid, item) for lid, item in pm.items() if item["completed"]]
    completed.sort(key=lambda pair: pair[1]["best_score"])
    existing_ids = {item["lesson_id"] for item in items}
    if completed:
        lid, item = completed[0]
        parsed = content.parse_lesson_id(lid)
        if parsed and lid not in existing_ids:
            lang, theme = parsed
            items.append(
                {
                    "kind": "review",
                    "lesson_id": lid,
                    "title": content.NATIVE_TITLES[lang][theme],
                    "title_zh": content.THEMES[theme]["title"],
                    "level": content.level_of(lang, theme),
                    "reason": f"上次得分 {item['best_score']} 分，重练一次可以查漏补缺",
                    "focus": "薄弱巩固",
                }
            )

    weak = min(stats["skills"], key=lambda skill: skill["accuracy"] if skill["total"] else 101)
    focus_skill = weak["label"] if weak["total"] else "词汇"
    return {
        "items": items[:3],
        "focus_skill": focus_skill,
        "daily_goal": stats["daily_goal"],
        "today_xp": stats["today_xp"],
        "today_minutes": stats["today_minutes"],
        "streak": stats["streak"],
        "goal_percent": round(min(100, stats["today_xp"] * 100 / max(1, stats["daily_goal"])))
        if stats["daily_goal"]
        else 0,
    }


# ---------------------------------------------------------------------------
# Community
# ---------------------------------------------------------------------------


def list_posts(db: Database, user_id: int, language: str = "all", limit: int = 30) -> List[dict]:
    with db.cursor() as cur:
        if language in content.LANGUAGES:
            rows = cur.execute(
                "SELECT p.*, (SELECT COUNT(*) FROM post_likes pl WHERE pl.post_id = p.id) AS likes, "
                "(SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments, "
                "EXISTS(SELECT 1 FROM post_likes pl2 WHERE pl2.post_id = p.id AND pl2.user_id = ?) AS liked "
                "FROM posts p WHERE p.language IN (?, 'all') ORDER BY p.created_at DESC LIMIT ?",
                (user_id, language, limit),
            ).fetchall()
        else:
            rows = cur.execute(
                "SELECT p.*, (SELECT COUNT(*) FROM post_likes pl WHERE pl.post_id = p.id) AS likes, "
                "(SELECT COUNT(*) FROM comments c WHERE c.post_id = p.id) AS comments, "
                "EXISTS(SELECT 1 FROM post_likes pl2 WHERE pl2.post_id = p.id AND pl2.user_id = ?) AS liked "
                "FROM posts p ORDER BY p.created_at DESC LIMIT ?",
                (user_id, limit),
            ).fetchall()
    return [
        {
            "id": row["id"],
            "author_name": row["author_name"],
            "language": row["language"],
            "language_name": content.LANGUAGES.get(row["language"], {}).get("name", "综合"),
            "topic": row["topic"],
            "content": row["content"],
            "created_at": row["created_at"],
            "likes": int(row["likes"]),
            "comments": int(row["comments"]),
            "liked": bool(row["liked"]),
        }
        for row in rows
    ]


def create_post(db: Database, user_row: sqlite3.Row, content_text: str, language: str, topic: str) -> dict:
    content_text = (content_text or "").strip()
    if not content_text:
        raise ValueError("内容不能为空")
    if len(content_text) > 500:
        raise ValueError("内容不能超过 500 字")
    if language not in content.LANGUAGES and language != "all":
        language = "all"
    allowed_topics = ["经验分享", "学习打卡", "提问求助", "资源推荐"]
    if topic not in allowed_topics:
        topic = allowed_topics[0]
    with db.cursor() as cur:
        cur.execute(
            "INSERT INTO posts (user_id, author_name, language, topic, content, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_row["id"], user_row["username"], language, topic, content_text, utc_now()),
        )
        post_id = cur.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    sync_achievements(db, user_row)
    return {
        "id": post_id,
        "author_name": user_row["username"],
        "language": language,
        "topic": topic,
        "content": content_text,
        "created_at": utc_now(),
        "likes": 0,
        "comments": 0,
        "liked": False,
    }


def toggle_like(db: Database, user_id: int, post_id: int) -> dict:
    with db.cursor() as cur:
        post = cur.execute("SELECT id FROM posts WHERE id = ?", (post_id,)).fetchone()
        if post is None:
            raise ValueError("帖子不存在")
        existing = cur.execute(
            "SELECT 1 FROM post_likes WHERE post_id = ? AND user_id = ?", (post_id, user_id)
        ).fetchone()
        if existing:
            cur.execute("DELETE FROM post_likes WHERE post_id = ? AND user_id = ?", (post_id, user_id))
            liked = False
        else:
            cur.execute(
                "INSERT INTO post_likes (post_id, user_id, created_at) VALUES (?, ?, ?)",
                (post_id, user_id, utc_now()),
            )
            liked = True
        likes = cur.execute("SELECT COUNT(*) AS c FROM post_likes WHERE post_id = ?", (post_id,)).fetchone()["c"]
    return {"post_id": post_id, "liked": liked, "likes": int(likes)}


def list_comments(db: Database, post_id: int) -> List[dict]:
    with db.cursor() as cur:
        rows = cur.execute(
            "SELECT id, author_name, content, created_at FROM comments WHERE post_id = ? ORDER BY created_at ASC",
            (post_id,),
        ).fetchall()
    return [
        {
            "id": row["id"],
            "author_name": row["author_name"],
            "content": row["content"],
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def create_comment(db: Database, user_row: sqlite3.Row, post_id: int, text: str) -> dict:
    text = (text or "").strip()
    if not text:
        raise ValueError("评论不能为空")
    if len(text) > 300:
        raise ValueError("评论不能超过 300 字")
    with db.cursor() as cur:
        post = cur.execute("SELECT id FROM posts WHERE id = ?", (post_id,)).fetchone()
        if post is None:
            raise ValueError("帖子不存在")
        cur.execute(
            "INSERT INTO comments (post_id, user_id, author_name, content, created_at) VALUES (?, ?, ?, ?, ?)",
            (post_id, user_row["id"], user_row["username"], text, utc_now()),
        )
        comment_id = cur.execute("SELECT last_insert_rowid() AS id").fetchone()["id"]
    sync_achievements(db, user_row)
    return {
        "id": comment_id,
        "author_name": user_row["username"],
        "content": text,
        "created_at": utc_now(),
    }


def leaderboard(db: Database, user_id: int, limit: int = 10) -> List[dict]:
    with db.cursor() as cur:
        rows = cur.execute(
            "SELECT id, username, xp, streak, level, target_language FROM users WHERE xp > 0 "
            "ORDER BY xp DESC, id ASC LIMIT ?",
            (limit,),
        ).fetchall()
    result = []
    for index, row in enumerate(rows, start=1):
        result.append(
            {
                "rank": index,
                "username": row["username"],
                "xp": int(row["xp"]),
                "streak": int(row["streak"]),
                "level": row["level"],
                "language_name": content.LANGUAGES.get(row["target_language"], {}).get("name", ""),
                "is_me": row["id"] == user_id,
            }
        )
    return result


# ---------------------------------------------------------------------------
# Demo data
# ---------------------------------------------------------------------------


def seed_demo(db: Database) -> None:
    """Populate a demo account and community content on an empty database."""
    with db.cursor() as cur:
        existing = cur.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    if existing:
        return

    today = date.today()
    demo = create_user(db, "demo", "demo@lingugo.app", "demo1234", "en", level="A2")
    _seed_user_progress(db, demo, "en", [92, 95, 88, 100, 90, 96], today)

    yuki = create_user(db, "yuki", "yuki@lingugo.app", "demo1234", "ja", level="N4")
    _seed_user_progress(db, yuki, "ja", [86, 91, 78], today)
    minji = create_user(db, "minji", "minji@lingugo.app", "demo1234", "ko", level="TOPIK 2")
    _seed_user_progress(db, minji, "ko", [88, 84, 93, 79, 90], today)

    with db.cursor() as cur:
        cur.execute(
            "UPDATE users SET xp = 860, streak = 6, daily_goal = 120, last_active = ? WHERE id = ?",
            (today.isoformat(), demo["id"]),
        )
        cur.execute(
            "UPDATE users SET xp = 540, streak = 4, last_active = ? WHERE id = ?", (today.isoformat(), yuki["id"])
        )
        cur.execute(
            "UPDATE users SET xp = 720, streak = 9, last_active = ? WHERE id = ?", (today.isoformat(), minji["id"])
        )

    _seed_activity(db, demo["id"], today)
    _seed_community(db, demo, yuki, minji)

    for row in (get_user_by_id(db, demo["id"]), get_user_by_id(db, yuki["id"]), get_user_by_id(db, minji["id"])):
        sync_achievements(db, row)


def _seed_user_progress(db: Database, user_row: sqlite3.Row, language: str, scores: List[int], today: date) -> None:
    themes = [theme for _, theme in content.ordered_themes(language)][: len(scores)]
    with db.cursor() as cur:
        for theme, score in zip(themes, scores):
            lid = content.lesson_id(language, theme)
            cur.execute(
                "INSERT INTO lesson_progress (user_id, lesson_id, completed, best_score, attempts, last_at) "
                "VALUES (?, ?, 1, ?, 1, ?)",
                (user_row["id"], lid, score, utc_now()),
            )


def _seed_activity(db: Database, user_id: int, today: date) -> None:
    """Backfill a week of study events so charts and stats look alive."""
    daily_xp = [24, 38, 46, 30, 52, 44, 36]
    with db.cursor() as cur:
        for offset, xp in enumerate(daily_xp):
            day = today - timedelta(days=6 - offset)
            cur.execute(
                "INSERT INTO study_events (user_id, skill, lesson_id, correct, xp, detail, event_date, created_at) "
                "VALUES (?, 'lesson', ?, 1, ?, ?, ?, ?)",
                (
                    user_id,
                    "en-a1-greetings",
                    xp,
                    json.dumps({"score": 90, "minutes": 12}, ensure_ascii=False),
                    day.isoformat(),
                    utc_now(),
                ),
            )
        vocab_words = [word[0] for theme in content.THEMES for word in content.WORDS["en"][theme]][:30]
        for index, word in enumerate(vocab_words):
            day = today - timedelta(days=(6 - index % 7))
            cur.execute(
                "INSERT INTO study_events (user_id, skill, lesson_id, correct, xp, detail, event_date, created_at) "
                "VALUES (?, 'vocab', 'en-a1-greetings', 1, 1, ?, ?, ?)",
                (user_id, word, day.isoformat(), utc_now()),
            )
        for skill, total in (("grammar", 14), ("listening", 10), ("speaking", 8)):
            for index in range(total):
                cur.execute(
                    "INSERT INTO study_events (user_id, skill, lesson_id, correct, xp, detail, event_date, created_at) "
                    "VALUES (?, ?, 'en-a1-greetings', ?, 1, '', ?, ?)",
                    (user_id, skill, 1 if index % 5 else 0, today.isoformat(), utc_now()),
                )


def _seed_community(db: Database, demo: sqlite3.Row, yuki: sqlite3.Row, minji: sqlite3.Row) -> None:
    now = datetime.now(timezone.utc)
    posts = [
        (
            None,
            "LinguaGo 官方",
            "all",
            "资源推荐",
            "欢迎来到 LinguaGo 学习社区！这里可以分享学习心得、寻找语伴、记录每日打卡。"
            "建议从「今日推荐」开始，每天 20 分钟，坚持一周就能感受到变化。",
            (now - timedelta(hours=20)).isoformat(timespec="seconds"),
        ),
        (
            demo["id"],
            demo["username"],
            "en",
            "学习打卡",
            "今天完成了 A2 的购物课程，第一次用英语完整说出 How much is this jacket，特别有成就感！"
            "跟读模块的实时评分帮我把重音纠正过来了。",
            (now - timedelta(hours=6)).isoformat(timespec="seconds"),
        ),
        (
            yuki["id"],
            yuki["username"],
            "ja",
            "经验分享",
            "分享一个小技巧：把「～てから」和「～ながら」放在一起对比记忆，"
            "一个表示先后顺序，一个表示同时进行，做题时就不容易混淆了。",
            (now - timedelta(hours=12)).isoformat(timespec="seconds"),
        ),
        (
            minji["id"],
            minji["username"],
            "ko",
            "提问求助",
            "请问大家练习韩语收音有什么好方法吗？ 특히 ㄹ 和 ㄴ 连读的时候总是跟不上。",
            (now - timedelta(hours=3)).isoformat(timespec="seconds"),
        ),
    ]
    with db.cursor() as cur:
        for user_id, author, language, topic, text, created_at in posts:
            cur.execute(
                "INSERT INTO posts (user_id, author_name, language, topic, content, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, author, language, topic, text, created_at),
            )
        first_post = cur.execute("SELECT id FROM posts ORDER BY id ASC LIMIT 1").fetchone()["id"]
        second_post = cur.execute("SELECT id FROM posts ORDER BY id ASC LIMIT 1 OFFSET 1").fetchone()["id"]
        for post_id, uid in ((first_post, demo["id"]), (first_post, yuki["id"]), (second_post, minji["id"])):
            cur.execute(
                "INSERT INTO post_likes (post_id, user_id, created_at) VALUES (?, ?, ?)",
                (post_id, uid, utc_now()),
            )
        cur.execute(
            "INSERT INTO comments (post_id, user_id, author_name, content, created_at) VALUES (?, ?, ?, ?, ?)",
            (first_post, yuki["id"], yuki["username"], "打卡第一天，一起加油！", utc_now()),
        )
        cur.execute(
            "INSERT INTO comments (post_id, user_id, author_name, content, created_at) VALUES (?, ?, ?, ?, ?)",
            (second_post, demo["id"], demo["username"], "同感！跟读评分对口语帮助很大。", utc_now()),
        )
