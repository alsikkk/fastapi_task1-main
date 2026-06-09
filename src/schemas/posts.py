from pydantic import Field, field_validator

from .base import Base


class PostRequest(Base):
    title: str = Field(max_length=200)
    text: str = Field(max_length=2000)
    location_name: str | None = None
    category_name: str | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Заголовок поста не может быть пустым")
        return stripped

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        stripped = value.strip()
        if len(stripped) < 10:
            raise ValueError("Текст поста должен содержать минимум 10 символов")
        return stripped


class PostResponse(Base):
    id: int
    title: str
    text: str
    author_id: int
    location_name: str | None = None
    category_name: str | None = None
