from pydantic import Field, field_validator

from .base import Base


class Location(Base):
    id: int
    name: str = Field(max_length=200)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Название локации не может быть пустым")
        if len(stripped) < 2:
            raise ValueError("Название локации должно содержать минимум 2 символа")
        return stripped
