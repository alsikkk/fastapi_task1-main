import logging

from sqlalchemy.exc import IntegrityError

from src.core.exceptions.domain_exceptions import (
    CategoryNotFoundByNameException,
    LocationNotFoundByNameException,
    PermissionDeniedException,
    PostNotFoundByIdException,
    UserNotFoundByIdException,
)
from src.core.utils.db_error import parse_integrity_error
from src.core.utils.post_mapper import post_to_response
from src.infrastructure.database import database
from src.infrastructure.repositories.categories import CategoryRepository
from src.infrastructure.repositories.locations import LocationRepository
from src.infrastructure.repositories.posts import PostRepository
from src.schemas.posts import PostRequest, PostResponse

logger = logging.getLogger(__name__)


class CreatePostUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()
        self._location_repo = LocationRepository()
        self._category_repo = CategoryRepository()

    async def execute(
        self,
        post_data: PostRequest,
        current_user_id: int,
        current_user_name: str,
    ) -> PostResponse:
        async with self._database.session() as session:
            location_id = None
            category_id = None

            if post_data.location_name:
                location = await self._location_repo.get_by_name(
                    session, post_data.location_name
                )
                if not location:
                    error = LocationNotFoundByNameException(
                        location_name=post_data.location_name
                    )
                    logger.error(error.detail)
                    raise error
                location_id = location.id

            if post_data.category_name:
                category = await self._category_repo.get_by_name(
                    session, post_data.category_name
                )
                if not category:
                    error = CategoryNotFoundByNameException(
                        title=post_data.category_name
                    )
                    logger.error(error.detail)
                    raise error
                category_id = category.id

            try:
                post = await self._repo.create(
                    session,
                    title=post_data.title,
                    text=post_data.text,
                    author_id=current_user_id,
                    location_id=location_id,
                    category_id=category_id,
                )
                logger.info(
                    "Пользователь %s создал пост id=%s",
                    current_user_name,
                    post.id,
                )
                return post_to_response(post)
            except IntegrityError as err:
                final_cause = parse_integrity_error(err)
                if final_cause == "author_id":
                    error = UserNotFoundByIdException(id=current_user_id)
                    logger.error(error.detail)
                    raise error from err
                raise


class DeletePostUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(
        self, post_id: int, current_user_id: int
    ) -> None:
        async with self._database.session() as session:
            try:
                post = await self._repo.get_by_id(session, post_id)
            except Exception as err:
                from src.core.exceptions.database_exceptions import PostNotFound

                if isinstance(err, PostNotFound):
                    error = PostNotFoundByIdException(post_id=post_id)
                    logger.error(error.detail)
                    raise error from err
                raise

            if post.author_id != current_user_id:
                error = PermissionDeniedException()
                logger.error(error.detail)
                raise error

            await self._repo.delete(session, post_id)
            logger.info(
                "Пользователь id=%s удалил пост id=%s",
                current_user_id,
                post_id,
            )


class GetAllPostsUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(self) -> list[PostResponse]:
        async with self._database.session() as session:
            posts = await self._repo.get_all(session)
            return [post_to_response(post) for post in posts]


class GetPostByIdUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()

    async def execute(self, post_id: int) -> PostResponse:
        async with self._database.session() as session:
            try:
                post = await self._repo.get_by_id(session, post_id)
                return post_to_response(post)
            except Exception as err:
                from src.core.exceptions.database_exceptions import PostNotFound

                if isinstance(err, PostNotFound):
                    error = PostNotFoundByIdException(post_id=post_id)
                    logger.error(error.detail)
                    raise error from err
                raise


class UpdatePostUseCase:
    def __init__(self):
        self._database = database
        self._repo = PostRepository()
        self._location_repo = LocationRepository()
        self._category_repo = CategoryRepository()

    async def execute(
        self,
        post_id: int,
        post_data: PostRequest,
        current_user_id: int,
    ) -> PostResponse:
        async with self._database.session() as session:
            try:
                post = await self._repo.get_by_id(session, post_id)
            except Exception as err:
                from src.core.exceptions.database_exceptions import PostNotFound

                if isinstance(err, PostNotFound):
                    error = PostNotFoundByIdException(post_id=post_id)
                    logger.error(error.detail)
                    raise error from err
                raise

            if post.author_id != current_user_id:
                error = PermissionDeniedException()
                logger.error(error.detail)
                raise error

            post.title = post_data.title
            post.text = post_data.text

            if post_data.location_name:
                location = await self._location_repo.get_by_name(
                    session, post_data.location_name
                )
                if not location:
                    error = LocationNotFoundByNameException(
                        location_name=post_data.location_name
                    )
                    logger.error(error.detail)
                    raise error
                post.location_id = location.id

            if post_data.category_name:
                category = await self._category_repo.get_by_name(
                    session, post_data.category_name
                )
                if not category:
                    error = CategoryNotFoundByNameException(
                        title=post_data.category_name
                    )
                    logger.error(error.detail)
                    raise error
                post.category_id = category.id

            await session.flush()
            await session.refresh(
                post, attribute_names=["location", "category"]
            )
            return post_to_response(post)
