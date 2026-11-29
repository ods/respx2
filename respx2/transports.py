from collections.abc import Callable, Coroutine
from types import TracebackType
from typing import TYPE_CHECKING, Any, Optional, cast
from warnings import warn

import httpx2
from httpx2 import AsyncBaseTransport, BaseTransport

from .models import PassThrough

if TYPE_CHECKING:
    from .router import Router  # pragma: nocover

RequestHandler = Callable[[httpx2.Request], httpx2.Response]
AsyncRequestHandler = Callable[[httpx2.Request], Coroutine[None, None, httpx2.Response]]


class MockTransport(httpx2.MockTransport):
    _router: Optional["Router"]

    def __init__(
        self,
        *,
        handler: RequestHandler | None = None,
        async_handler: AsyncRequestHandler | None = None,
        router: Optional["Router"] = None,
    ):
        if router:
            super().__init__(router.handler)
            self._router = router
        elif handler:
            super().__init__(handler)
            self._router = None
        elif async_handler:
            super().__init__(async_handler)
            self._router = None
        else:
            raise RuntimeError(
                "Missing a MockTransport required handler or router argument"
            )
        warn(
            "MockTransport is deprecated. "
            "Please use `httpx2.MockTransport(respx2_router.handler)`.",
            category=DeprecationWarning,
            stacklevel=2,
        )

    def __exit__(
        self,
        exc_type: type[BaseException] | None = None,
        exc_value: BaseException | None = None,
        traceback: TracebackType | None = None,
    ) -> None:
        if not exc_type and self._router and self._router._assert_all_called:
            self._router.assert_all_called()

    async def __aexit__(self, *args: Any) -> None:
        self.__exit__(*args)


class TryTransport(BaseTransport, AsyncBaseTransport):
    def __init__(self, transports: list[BaseTransport | AsyncBaseTransport]) -> None:
        self.transports = transports

    def handle_request(self, request: httpx2.Request) -> httpx2.Response:
        for transport in self.transports:
            try:
                transport = cast(BaseTransport, transport)
                return transport.handle_request(request)
            except PassThrough:
                continue

        raise RuntimeError()  # pragma: nocover

    async def handle_async_request(self, request: httpx2.Request) -> httpx2.Response:
        for transport in self.transports:
            try:
                transport = cast(AsyncBaseTransport, transport)
                return await transport.handle_async_request(request)
            except PassThrough:
                continue

        raise RuntimeError()  # pragma: nocover
