# -*- coding: utf-8 -*-
"""API tests for the LinguaGo platform."""

from __future__ import annotations

import os
import tempfile

import pytest
from fastapi.testclient import TestClient

from langlearn.app import create_app


@pytest.fixture()
def client():
    db_dir = tempfile.mkdtemp(prefix="langlearn-test-")
    app = create_app(db_path=os.path.join(db_dir, "test.db"), with_demo=False)
    with TestClient(app) as test_client:
        yield test_client


def register(client, username="learner", language="en", level="A1"):
    response = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": "secret123",
            "target_language": language,
            "level": level,
        },
    )
    assert response.status_code == 200, response.text
    data = response.json()
    return data["token"], data["user"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


def test_register_login_and_profile(client):
    token, user = register(client)
    assert user["username"] == "learner"
    assert user["target_language"] == "en"
    assert user["level"] == "A1"

    duplicate = client.post(
        "/api/auth/register",
        json={
            "username": "learner",
            "email": "other@example.com",
            "password": "secret123",
            "target_language": "en",
        },
    )
    assert duplicate.status_code == 400

    login = client.post("/api/auth/login", json={"account": "learner", "password": "secret123"})
    assert login.status_code == 200
    assert login.json()["token"]

    bad_login = client.post("/api/auth/login", json={"account": "learner", "password": "wrong"})
    assert bad_login.status_code == 401

    me = client.get("/api/auth/me", headers=auth_headers(token))
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "learner@example.com"

    profile = client.patch(
        "/api/auth/profile",
        headers=auth_headers(token),
        json={"target_language": "ja", "level": "N4", "daily_goal": 30},
    )
    assert profile.status_code == 200
    assert profile.json()["user"]["target_language"] == "ja"
    assert profile.json()["user"]["level"] == "N4"
    assert profile.json()["user"]["daily_goal"] == 30


def test_requires_authentication(client):
    assert client.get("/api/progress").status_code == 401
    assert client.get("/api/courses?language=en").status_code == 401
    assert client.post("/api/lessons/en-greetings/complete", json={"score": 80}).status_code == 401


def test_languages_and_curriculum(client):
    token, _ = register(client)
    languages = client.get("/api/languages").json()["languages"]
    assert {item["code"] for item in languages} == {"en", "ja", "ko"}
    assert all(item["lesson_count"] == 12 for item in languages)

    courses = client.get("/api/courses?language=en", headers=auth_headers(token)).json()
    assert len(courses["levels"]) == 3
    assert courses["overall"]["total"] == 12
    first_lesson = courses["levels"][0]["units"][0]["lessons"][0]
    assert first_lesson["id"] == "en-greetings"
    assert first_lesson["completed"] is False


def test_lesson_content_and_exercises(client):
    token, _ = register(client)
    lesson = client.get("/api/lessons/en-greetings", headers=auth_headers(token)).json()
    assert lesson["title"] == "Greetings & Politeness"
    assert len(lesson["vocab"]) == 5
    assert lesson["grammar"]["title"]
    exercises = lesson["exercises"]
    assert len(exercises["vocab"]) == 3
    assert len(exercises["grammar"]) == 2
    assert len(exercises["listening"]) == 2
    assert exercises["speaking"]["sentence"]

    for question in exercises["vocab"] + exercises["grammar"] + exercises["listening"]:
        assert 0 <= question["answer"] < len(question["options"])
        assert question["options"][question["answer"]]


def test_complete_lesson_updates_progress_and_achievements(client):
    token, _ = register(client)
    headers = auth_headers(token)
    result = client.post(
        "/api/lessons/en-greetings/complete", headers=headers, json={"score": 100, "minutes": 12}
    ).json()
    assert result["score"] == 100
    assert result["xp_earned"] > 0
    assert result["streak"] == 1
    assert any(item["code"] == "first_lesson" for item in result["new_achievements"])
    assert any(item["code"] == "perfect_lesson" for item in result["new_achievements"])

    progress = client.get("/api/progress", headers=headers).json()
    assert progress["lessons_completed"] == 1
    assert progress["xp"] == result["xp_earned"]
    assert progress["streak"] == 1

    courses = client.get("/api/courses?language=en", headers=headers).json()
    completed = [
        lesson
        for level in courses["levels"]
        for unit in level["units"]
        for lesson in unit["lessons"]
        if lesson["completed"]
    ]
    assert len(completed) == 1
    assert completed[0]["best_score"] == 100


def test_repeat_lesson_gives_less_xp(client):
    token, _ = register(client)
    headers = auth_headers(token)
    first = client.post("/api/lessons/en-greetings/complete", headers=headers, json={"score": 90, "minutes": 10}).json()
    second = client.post("/api/lessons/en-greetings/complete", headers=headers, json={"score": 95, "minutes": 8}).json()
    assert second["xp_earned"] < first["xp_earned"]
    assert second["first_completion"] is False
    assert second["best_score"] == 95


def test_study_events_and_speaking(client):
    token, _ = register(client)
    headers = auth_headers(token)
    event = client.post(
        "/api/learn/event",
        headers=headers,
        json={"lesson_id": "en-greetings", "skill": "vocab", "correct": True, "detail": "hello"},
    ).json()
    assert event["xp_earned"] == 1

    speaking = client.post(
        "/api/learn/speaking-check",
        headers=headers,
        json={
            "expected": "Hello, my name is Alex.",
            "recognized": "Hello my name is Alex",
            "lesson_id": "en-greetings",
        },
    ).json()
    assert speaking["score"] >= 70
    assert speaking["passed"] is True

    progress = client.get("/api/progress", headers=headers).json()
    vocab = next(skill for skill in progress["skills"] if skill["key"] == "vocab")
    assert vocab["total"] == 1
    assert vocab["accuracy"] == 100
    assert progress["words_learned"] == 1


def test_recommendations_follow_progress(client):
    token, _ = register(client)
    headers = auth_headers(token)
    first = client.get("/api/recommendations", headers=headers).json()
    assert first["items"][0]["lesson_id"] == "en-greetings"
    assert first["items"][0]["kind"] == "next"

    client.post("/api/lessons/en-greetings/complete", headers=headers, json={"score": 90, "minutes": 10})
    second = client.get("/api/recommendations", headers=headers).json()
    assert second["items"][0]["lesson_id"] == "en-introductions"
    assert any(item["kind"] == "review" for item in second["items"])


def test_placement_test(client):
    questions = client.get("/api/placement/en").json()["questions"]
    assert len(questions) == 5
    answers = [question["answer"] for question in questions]
    result = client.post(
        "/api/placement/submit", json={"language": "en", "answers": answers}
    ).json()
    assert result["correct"] == 5
    assert result["level"] == "B1"

    poor = client.post(
        "/api/placement/submit", json={"language": "en", "answers": [0, 0, 0, 0, 0]}
    ).json()
    assert poor["level"] in {"A1", "A2", "B1"}


def test_community_flow(client):
    token, _ = register(client)
    headers = auth_headers(token)
    created = client.post(
        "/api/community/posts",
        headers=headers,
        json={"content": "今天完成了第一节课！", "language": "en", "topic": "学习打卡"},
    ).json()["post"]
    assert created["likes"] == 0

    posts = client.get("/api/community/posts?language=en", headers=headers).json()["posts"]
    assert len(posts) == 1
    assert posts[0]["liked"] is False

    liked = client.post(f"/api/community/posts/{created['id']}/like", headers=headers).json()
    assert liked["liked"] is True
    assert liked["likes"] == 1

    unliked = client.post(f"/api/community/posts/{created['id']}/like", headers=headers).json()
    assert unliked["liked"] is False
    assert unliked["likes"] == 0

    comment = client.post(
        f"/api/community/posts/{created['id']}/comments",
        headers=headers,
        json={"content": "继续加油！"},
    ).json()["comment"]
    assert comment["content"] == "继续加油！"
    comments = client.get(f"/api/community/posts/{created['id']}/comments", headers=headers).json()["comments"]
    assert len(comments) == 1

    achievements = client.get("/api/achievements", headers=headers).json()["items"]
    community_badge = next(item for item in achievements if item["code"] == "community_star")
    assert community_badge["unlocked"] is True


def test_demo_seed_and_leaderboard(client):
    seeded = tempfile.mkdtemp(prefix="langlearn-demo-")
    app = create_app(db_path=os.path.join(seeded, "demo.db"), with_demo=True)
    with TestClient(app) as demo_client:
        login = demo_client.post("/api/auth/login", json={"account": "demo", "password": "demo1234"})
        assert login.status_code == 200
        token = login.json()["token"]
        headers = auth_headers(token)
        progress = demo_client.get("/api/progress", headers=headers).json()
        assert progress["xp"] >= 800
        assert progress["streak"] >= 4
        assert progress["lessons_completed"] >= 5
        leaders = demo_client.get("/api/community/leaderboard", headers=headers).json()["leaders"]
        assert leaders[0]["is_me"] is True
        posts = demo_client.get("/api/community/posts", headers=headers).json()["posts"]
        assert len(posts) >= 3
