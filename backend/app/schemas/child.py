"""
app/schemas/child.py — Pydantic schemas for child profile endpoints.
"""
from typing import Literal, Optional
from pydantic import BaseModel, Field


class ChildCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    age: int = Field(..., ge=3, le=18)
    preferred_language: Literal["en", "hi", "gu", "te"] = "en"
    avatar_emoji: str = Field(default="🧒", max_length=10)


class ChildUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age: Optional[int] = Field(None, ge=3, le=18)
    preferred_language: Optional[Literal["en", "hi", "gu", "te"]] = None
    avatar_emoji: Optional[str] = Field(None, max_length=10)


class ChildResponse(BaseModel):
    id: str
    name: str
    age: int
    preferred_language: str
    avatar_emoji: str
    level: int
    total_xp: int
    current_streak: int
    longest_streak: int

    class Config:
        from_attributes = True
