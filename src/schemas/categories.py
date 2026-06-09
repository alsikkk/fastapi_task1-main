import re

from pydantic import Field, field_validator

from .base import Base


class Category(Base):
    id: int
    title: str = Field(max_length=200)
    description: str | None = Field(default=None, max_length=500)
    slug: str = Field(max_length=200)

    @field_validator("slug")
    @classmethod
    def validate_slug(cls, value: str) -> str:
        if not re.fullmatch(r"[a-z0-9-]+", value):
            raise ValueError(
                "Slug может содержать только строчные латинские буквы, цифры и дефис"
            )
        return value

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Название категории не может быть пустым")
        return stripped
