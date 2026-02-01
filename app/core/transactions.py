import functools
from collections.abc import Callable
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession


def transactional[F: Callable[..., Any]](func: F) -> F:
    """
    SQLAlchemy AsyncSession 트랜잭션을 자동으로 관리하는 데코레이터입니다.
    클래스 인스턴스에 'session' 속성이 있어야 합니다.
    """

    @functools.wraps(func)
    async def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
        session: AsyncSession = self.session

        if session.in_transaction():
            return await func(self, *args, **kwargs)

        async with session.begin():
            return await func(self, *args, **kwargs)

    return wrapper  # type: ignore
