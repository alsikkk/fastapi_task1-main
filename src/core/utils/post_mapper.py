from src.infrastructure.models.postsModel import Post
from src.schemas.posts import PostResponse


def post_to_response(post: Post) -> PostResponse:
    return PostResponse(
        id=post.id,
        title=post.title,
        text=post.text,
        author_id=post.author_id,
        location_name=post.location.name if post.location else None,
        category_name=post.category.title if post.category else None,
    )
