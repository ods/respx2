from collections.abc import (
    AsyncIterable,
    Awaitable,
    Callable,
    Iterable,
    Iterator,
    Mapping,
    Sequence,
)
from re import Pattern
from typing import IO, Any, TypeVar

import httpx2

URL = tuple[
    bytes,  # scheme
    bytes,  # host
    int | None,  # port
    bytes,  # path
]
Headers = list[tuple[bytes, bytes]]
Content = str | bytes | Iterable[bytes] | AsyncIterable[bytes]

HeaderTypes = (
    httpx2.Headers
    | dict[str, str]
    | dict[bytes, bytes]
    | Sequence[tuple[str, str]]
    | Sequence[tuple[bytes, bytes]]
)
CookieTypes = dict[str, str] | Sequence[tuple[str, str]]

DefaultType = TypeVar("DefaultType", bound=Any)

URLPatternTypes = str | Pattern[str] | URL | httpx2.URL
QueryParamTypes = (
    bytes | str | list[tuple[str, Any]] | dict[str, Any] | tuple[tuple[str, Any], ...]
)

ResolvedResponseTypes = httpx2.Request | httpx2.Response | None
RouteResultTypes = ResolvedResponseTypes | Awaitable[ResolvedResponseTypes]
CallableSideEffect = Callable[..., RouteResultTypes]
SideEffectListTypes = httpx2.Response | Exception | type[Exception]
SideEffectTypes = (
    CallableSideEffect | Exception | type[Exception] | Iterator[SideEffectListTypes]
)

# Borrowed from HTTPX2's "private" types.
FileContent = IO[bytes] | bytes | str
FileTypes = (
    # file (or bytes)
    FileContent
    # (filename, file (or bytes))
    | tuple[str | None, FileContent]
    # (filename, file (or bytes), content_type)
    | tuple[str | None, FileContent, str | None]
    # (filename, file (or bytes), content_type, headers)
    | tuple[str | None, FileContent, str | None, Mapping[str, str]]
)
RequestFiles = Mapping[str, FileTypes] | Sequence[tuple[str, FileTypes]]
