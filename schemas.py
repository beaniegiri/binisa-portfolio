"""Pydantic v2 validation schemas for API payloads."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CleanModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ContactMessageIn(CleanModel):
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=180)
    inquiry_type: Literal[
        "Recruiting / Role",
        "Research Collaboration",
        "Project Inquiry",
        "Speaking / Event",
        "General Hello",
    ] = "Recruiting / Role"
    subject: str = Field(..., min_length=2, max_length=160)
    message: str = Field(..., min_length=10, max_length=3000)

    @field_validator("email")
    @classmethod
    def check_email(cls, value: str) -> str:
        if "@" not in value or "." not in value.split("@")[-1] or " " in value:
            raise ValueError("Please enter a valid email address.")
        return value.lower()


class MessagePatchIn(CleanModel):
    status: Literal["unread", "read", "archived"]


class ProjectIn(CleanModel):
    slug: str | None = Field(default=None, max_length=100)
    title: str = Field(..., min_length=2, max_length=120)
    subtitle: str = Field(default="", max_length=160)
    category: Literal["mlops", "ml-research", "software"]
    summary: str = Field(..., min_length=10, max_length=600)
    highlights: list[str] = Field(default_factory=list, max_length=10)
    tech_stack: list[str] = Field(default_factory=list, max_length=16)
    impact_metric: str = Field(default="", max_length=80)
    award_badge: str = Field(default="", max_length=80)
    repo_url: str = Field(default="", max_length=300)
    demo_url: str = Field(default="", max_length=300)
    featured: bool = False
    sort_order: int = Field(default=50, ge=0, le=999)

    @field_validator("repo_url", "demo_url")
    @classmethod
    def check_url(cls, value: str) -> str:
        if not value:
            return ""
        if not (value.startswith("https://") or value.startswith("http://") or value.startswith("/")):
            raise ValueError("URL must start with https://, http://, or /")
        return value


class ProjectPatchIn(CleanModel):
    title: str | None = Field(default=None, min_length=2, max_length=120)
    subtitle: str | None = Field(default=None, max_length=160)
    category: Literal["mlops", "ml-research", "software"] | None = None
    summary: str | None = Field(default=None, min_length=10, max_length=600)
    highlights: list[str] | None = Field(default=None, max_length=10)
    tech_stack: list[str] | None = Field(default=None, max_length=16)
    impact_metric: str | None = Field(default=None, max_length=80)
    award_badge: str | None = Field(default=None, max_length=80)
    repo_url: str | None = Field(default=None, max_length=300)
    demo_url: str | None = Field(default=None, max_length=300)
    featured: bool | None = None
    sort_order: int | None = Field(default=None, ge=0, le=999)


class ProfilePatchIn(CleanModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=100)
    headline: str | None = Field(default=None, min_length=2, max_length=160)
    tagline: str | None = Field(default=None, min_length=10, max_length=400)
    bio: str | None = Field(default=None, min_length=10, max_length=1500)
    availability: str | None = Field(default=None, max_length=120)
    location: str | None = Field(default=None, max_length=100)
    email: str | None = Field(default=None, max_length=160)
    github_url: str | None = Field(default=None, max_length=240)
    linkedin_url: str | None = Field(default=None, max_length=240)


class LoginIn(CleanModel):
    username: str = Field(..., min_length=1, max_length=64)
    password: str = Field(..., min_length=1, max_length=128)
