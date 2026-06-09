from datetime import datetime, timedelta, timezone

from jose import jwt

from src.core.config import settings
from src.core.exceptions.domain_exceptions import (
    UserNotFoundByUsernameException,
    WrongPasswordException,
)
from src.infrastructure.database import database
from src.infrastructure.repositories.users import UserRepository
from src.resources.auth import verify_password
from src.schemas.users import LoginUserResponse

import logging

logger = logging.getLogger(__name__)


class AuthenticateUseCase:
    def __init__(self) -> None:
        self._database = database
        self._repo = UserRepository()

    async def execute(
        self, username: str, password: str
    ) -> LoginUserResponse:
        async with self._database.session() as session:
            user = await self._repo.get_by_username(session, username)

            if not user:
                error = UserNotFoundByUsernameException(username=username)
                logger.error(error.detail)
                raise error

            if not verify_password(password, user.password):
                error = WrongPasswordException()
                logger.error(error.detail)
                raise error

            logger.info("Пользователь %s успешно аутентифицирован", username)
            return LoginUserResponse.model_validate(user)


class CreateAccessTokenUseCase:
    def __init__(
        self,
        token_expire_minutes: int | None = None,
    ) -> None:
        self._token_expire_minutes = (
            token_expire_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    async def execute(
        self, username: str, expires_delta: timedelta | None = None
    ) -> str:
        to_encode = {"sub": username}
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(
                minutes=self._token_expire_minutes
            )

        to_encode.update({"exp": expire})
        return jwt.encode(
            claims=to_encode,
            key=settings.SECRET_KEY_AUTH.get_secret_value(),
            algorithm=settings.AUTH_ALGORITHM,
        )
