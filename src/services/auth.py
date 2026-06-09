from typing import Annotated

from fastapi import Depends
from jose import JWTError, jwt

from src.core.config import settings
from src.core.exceptions.auth_exceptions import CredentialException
from src.core.exceptions.database_exceptions import UserNotFound
from src.infrastructure.database import Database, database
from src.infrastructure.repositories.users import UserRepository
from src.resources.auth import oauth2_scheme
from src.schemas.users import LoginUserResponse

AUTH_EXCEPTION_MESSAGE = "Невозможно проверить данные авторизации"


class AuthService:
    @staticmethod
    async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
    ) -> LoginUserResponse:
        db: Database = database
        repo = UserRepository()

        try:
            payload = jwt.decode(
                token=token,
                key=settings.SECRET_KEY_AUTH.get_secret_value(),
                algorithms=[settings.AUTH_ALGORITHM],
            )
            username: str | None = payload.get("sub")
            if username is None:
                raise CredentialException(detail=AUTH_EXCEPTION_MESSAGE)
        except JWTError as err:
            raise CredentialException(
                detail=AUTH_EXCEPTION_MESSAGE
            ) from err

        try:
            async with db.session() as session:
                user = await repo.get_by_username(
                    session=session, username=username
                )
                if user is None:
                    raise CredentialException(
                        detail="Сессия устарела. Пожалуйста, войдите заново."
                    )
                return LoginUserResponse.model_validate(user)
        except UserNotFound as exc:
            raise CredentialException(
                detail=AUTH_EXCEPTION_MESSAGE
            ) from exc
