import logging

from src.core.exceptions.database_exceptions import (
    CommentNotFound,
    PostNotFound,
    UserNotFound,
)
from src.core.exceptions.domain_exceptions import (
    CommentNotFoundByIdException,
    PermissionDeniedException,
    PostNotFoundByIdException,
    UserNotFoundByIdException,
)
from src.infrastructure.database import database
from src.infrastructure.repositories.comments import CommentRepository
from src.infrastructure.repositories.posts import PostRepository
from src.infrastructure.repositories.users import UserRepository
from src.schemas.comments import Comment

logger = logging.getLogger(__name__)


class CreateCommentUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()
        self._user_repo = UserRepository()
        self._post_repo = PostRepository()

    async def execute(
        self, text: str, author_id: int, post_id: int
    ) -> Comment:
        async with self._database.session() as session:
            try:
                await self._user_repo.get_by_id(session, author_id)
                await self._post_repo.get_by_id(session, post_id)
                comment = await self._repo.create(
                    session, text, author_id, post_id
                )
                logger.info(
                    "Пользователь id=%s создал комментарий id=%s",
                    author_id,
                    comment.id,
                )
                return Comment.model_validate(comment)
            except UserNotFound as err:
                error = UserNotFoundByIdException(id=author_id)
                logger.error(error.detail)
                raise error from err
            except PostNotFound as err:
                error = PostNotFoundByIdException(post_id=post_id)
                logger.error(error.detail)
                raise error from err


class DeleteCommentUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(
        self, comment_id: int, current_user_id: int
    ) -> None:
        async with self._database.session() as session:
            try:
                comment = await self._repo.get_by_id(
                    session, comment_id
                )
            except CommentNotFound as err:
                error = CommentNotFoundByIdException(
                    comment_id=comment_id
                )
                logger.error(error.detail)
                raise error from err

            if comment.author_id != current_user_id:
                error = PermissionDeniedException()
                logger.error(error.detail)
                raise error

            await self._repo.delete(session, comment_id)
            logger.info(
                "Пользователь id=%s удалил комментарий id=%s",
                current_user_id,
                comment_id,
            )


class GetAllCommentsUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self) -> list[Comment]:
        async with self._database.session() as session:
            comments = await self._repo.get_all(session)
            return [
                Comment.model_validate(comment) for comment in comments
            ]


class GetCommentByIdUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()

    async def execute(self, comment_id: int) -> Comment:
        async with self._database.session() as session:
            try:
                comment = await self._repo.get_by_id(
                    session, comment_id
                )
                return Comment.model_validate(comment)
            except CommentNotFound as err:
                error = CommentNotFoundByIdException(
                    comment_id=comment_id
                )
                logger.error(error.detail)
                raise error from err


class GetCommentsByPostUseCase:
    def __init__(self):
        self._database = database
        self._repo = CommentRepository()
        self._post_repo = PostRepository()

    async def execute(self, post_id: int) -> list[Comment]:
        async with self._database.session() as session:
            try:
                await self._post_repo.get_by_id(session, post_id)
                comments = await self._repo.get_by_post(
                    session, post_id
                )
                return [
                    Comment.model_validate(comment)
                    for comment in comments
                ]
            except PostNotFound as err:
                error = PostNotFoundByIdException(post_id=post_id)
                logger.error(error.detail)
                raise error from err
