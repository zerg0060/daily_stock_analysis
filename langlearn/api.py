# -*- coding: utf-8 -*-
"""HTTP API for the LinguaGo platform."""

from __future__ import annotations

import re
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from pydantic import BaseModel, Field

from . import content, services
from .security import create_token, parse_token

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
USERNAME_RE = re.compile(r"^[A-Za-z0-9_\u4e00-\u9fa5]{3,20}$")


class RegisterBody(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: str
    password: str = Field(min_length=6, max_length=64)
    target_language: str = "en"
    native_language: str = "zh"
    level: Optional[str] = None


class LoginBody(BaseModel):
    account: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=64)


class ProfileBody(BaseModel):
    target_language: Optional[str] = None
    level: Optional[str] = None
    daily_goal: Optional[int] = None


class CompleteBody(BaseModel):
    score: int = 0
    minutes: int = 0


class EventBody(BaseModel):
    lesson_id: str
    skill: str
    correct: bool = False
    detail: str = ""


class SpeakingBody(BaseModel):
    expected: str
    recognized: str = ""
    lesson_id: Optional[str] = None


class PlacementSubmitBody(BaseModel):
    language: str
    answers: List[int] = Field(default_factory=list)


class PostBody(BaseModel):
    content: str
    language: str = "all"
    topic: str = "经验分享"


class CommentBody(BaseModel):
    content: str


def build_router() -> APIRouter:
    router = APIRouter(prefix="/api")

    def current_user(request: Request):
        header = request.headers.get("authorization", "")
        if not header.lower().startswith("bearer "):
            raise HTTPException(status_code=401, detail="请先登录")
        user_id = parse_token(header[7:].strip(), request.app.state.secret)
        if user_id is None:
            raise HTTPException(status_code=401, detail="登录状态已失效，请重新登录")
        row = services.get_user_by_id(request.app.state.db, user_id)
        if row is None:
            raise HTTPException(status_code=401, detail="用户不存在")
        return row

    # ------------------------------------------------------------------
    # Auth
    # ------------------------------------------------------------------

    @router.post("/auth/register")
    def register(body: RegisterBody, request: Request):
        if not USERNAME_RE.match(body.username or ""):
            raise HTTPException(status_code=400, detail="用户名需为 3-20 位字母、数字、下划线或中文")
        if not EMAIL_RE.match(body.email or ""):
            raise HTTPException(status_code=400, detail="请输入有效的邮箱地址")
        if body.native_language not in ("zh", "en", "ja", "ko"):
            body.native_language = "zh"
        try:
            row = services.create_user(
                request.app.state.db,
                body.username.strip(),
                body.email.strip(),
                body.password,
                body.target_language,
                body.native_language,
                body.level,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        token = create_token(row["id"], request.app.state.secret)
        return {"token": token, "user": services.public_user(row)}

    @router.post("/auth/login")
    def login(body: LoginBody, request: Request):
        row = services.authenticate(request.app.state.db, body.account.strip(), body.password)
        if row is None:
            raise HTTPException(status_code=401, detail="账号或密码错误")
        token = create_token(row["id"], request.app.state.secret)
        return {"token": token, "user": services.public_user(row)}

    @router.get("/auth/me")
    def me(user=Depends(current_user)):
        return {"user": services.public_user(user)}

    @router.patch("/auth/profile")
    def update_profile(body: ProfileBody, request: Request, user=Depends(current_user)):
        try:
            row = services.update_profile(
                request.app.state.db, user["id"], body.target_language, body.level, body.daily_goal
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"user": services.public_user(row)}

    # ------------------------------------------------------------------
    # Curriculum
    # ------------------------------------------------------------------

    @router.get("/languages")
    def languages():
        return {
            "languages": [
                {
                    "code": code,
                    "name": meta["name"],
                    "native_name": meta["native_name"],
                    "speech": meta["speech"],
                    "levels": meta["levels"],
                    "lesson_count": len(content.ordered_themes(code)),
                }
                for code, meta in content.LANGUAGES.items()
            ]
        }

    @router.get("/courses")
    def courses(request: Request, language: str = Query("en"), user=Depends(current_user)):
        if language not in content.LANGUAGES:
            raise HTTPException(status_code=404, detail="暂不支持该语种")
        pm = services.progress_map(request.app.state.db, user["id"])
        return content.build_curriculum(language, pm)

    @router.get("/lessons/{lesson_id}")
    def lesson_detail(lesson_id: str, request: Request, user=Depends(current_user)):
        parsed = content.parse_lesson_id(lesson_id)
        if parsed is None:
            raise HTTPException(status_code=404, detail="课程不存在")
        payload = content.get_lesson(*parsed)
        pm = services.progress_map(request.app.state.db, user["id"])
        payload["progress"] = pm.get(lesson_id, {"completed": False, "best_score": 0, "attempts": 0})
        return payload

    @router.post("/lessons/{lesson_id}/complete")
    def complete_lesson(lesson_id: str, body: CompleteBody, request: Request, user=Depends(current_user)):
        try:
            result = services.complete_lesson(
                request.app.state.db, user, lesson_id, body.score, body.minutes
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return result

    @router.post("/learn/event")
    def study_event(body: EventBody, request: Request, user=Depends(current_user)):
        try:
            return services.record_study_event(
                request.app.state.db, user, body.lesson_id, body.skill, body.correct, body.detail
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @router.post("/learn/speaking-check")
    def speaking_check(body: SpeakingBody, request: Request, user=Depends(current_user)):
        result = services.check_speaking(body.expected, body.recognized)
        if body.lesson_id:
            payload = services.record_study_event(
                request.app.state.db,
                user,
                body.lesson_id,
                "speaking",
                result["passed"],
                body.recognized[:200],
            )
            result.update({"xp_earned": payload["xp_earned"], "new_achievements": payload["new_achievements"]})
        return result

    # ------------------------------------------------------------------
    # Progress, achievements and recommendations
    # ------------------------------------------------------------------

    @router.get("/progress")
    def progress(request: Request, user=Depends(current_user)):
        stats = services.build_stats(request.app.state.db, user)
        stats["user"] = services.public_user(user)
        return stats

    @router.get("/achievements")
    def achievements(request: Request, user=Depends(current_user)):
        return services.achievements_payload(request.app.state.db, user)

    @router.get("/recommendations")
    def recommendations(request: Request, user=Depends(current_user)):
        return services.build_recommendations(request.app.state.db, user)

    # ------------------------------------------------------------------
    # Placement test
    # ------------------------------------------------------------------

    @router.get("/placement/{language}")
    def placement(language: str):
        if language not in content.LANGUAGES:
            raise HTTPException(status_code=404, detail="暂不支持该语种")
        return {"language": language, "questions": content.build_placement(language)}

    @router.post("/placement/submit")
    def placement_submit(body: PlacementSubmitBody):
        if body.language not in content.LANGUAGES:
            raise HTTPException(status_code=404, detail="暂不支持该语种")
        questions = content.build_placement(body.language)
        correct = 0
        for index, question in enumerate(questions):
            answer = body.answers[index] if index < len(body.answers) else -1
            if answer == question["answer"]:
                correct += 1
        level = content.level_from_placement(body.language, correct)
        return {
            "language": body.language,
            "correct": correct,
            "total": len(questions),
            "level": level,
            "level_name": content.level_name(body.language, level),
        }

    # ------------------------------------------------------------------
    # Community
    # ------------------------------------------------------------------

    @router.get("/community/posts")
    def community_posts(
        request: Request, language: str = Query("all"), user=Depends(current_user)
    ):
        return {"posts": services.list_posts(request.app.state.db, user["id"], language)}

    @router.post("/community/posts")
    def community_create(body: PostBody, request: Request, user=Depends(current_user)):
        try:
            post = services.create_post(
                request.app.state.db, user, body.content, body.language, body.topic
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"post": post}

    @router.post("/community/posts/{post_id}/like")
    def community_like(post_id: int, request: Request, user=Depends(current_user)):
        try:
            return services.toggle_like(request.app.state.db, user["id"], post_id)
        except ValueError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @router.get("/community/posts/{post_id}/comments")
    def community_comments(post_id: int, request: Request, user=Depends(current_user)):
        return {"comments": services.list_comments(request.app.state.db, post_id)}

    @router.post("/community/posts/{post_id}/comments")
    def community_comment(post_id: int, body: CommentBody, request: Request, user=Depends(current_user)):
        try:
            comment = services.create_comment(request.app.state.db, user, post_id, body.content)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        return {"comment": comment}

    @router.get("/community/leaderboard")
    def community_leaderboard(request: Request, user=Depends(current_user)):
        return {"leaders": services.leaderboard(request.app.state.db, user["id"])}

    return router
