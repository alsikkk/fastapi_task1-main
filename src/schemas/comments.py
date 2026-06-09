from datetime import datetime

from pydantic import Field, field_validator

from src.schemas.base import Base


class Comment(Base):
    id: int
    text: str = Field(max_length=100)
    author_id: int
    created: datetime = Field(default_factory=datetime.utcnow)
    post_id: int

    @field_validator("text")
    @classmethod
    def validate_text(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Текст комментария не может быть пустым")
        return stripped
