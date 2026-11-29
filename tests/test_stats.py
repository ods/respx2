import re

import httpx2
import pytest

import respx2
from respx2.router import MockRouter


async def test_named_route():
    async with MockRouter(assert_all_called=False) as respx2_mock:
        request = respx2_mock.get("https://foo.bar/", name="foobar")
        assert "foobar" not in respx2.routes
        assert "foobar" in respx2_mock.routes
        assert respx2_mock.routes["foobar"] is request
        assert respx2_mock["foobar"] is request


@respx2.mock
async def backend_test():
    url = "https://foo.bar/1/"
    respx2.get(re.compile("https://some.thing"))
    respx2.delete("https://some.thing")

    foobar1 = respx2.get(url, name="get_foobar") % dict(status_code=202, text="get")
    foobar2 = respx2.delete(url, name="del_foobar") % dict(text="del")

    assert foobar1.called == False  # noqa: E712
    assert foobar1.call_count == len(foobar1.calls)
    assert foobar1.call_count == 0
    with pytest.raises(IndexError):
        foobar1.calls.last  # noqa: B018
    assert respx2.calls.call_count == len(respx2.calls)
    assert respx2.calls.call_count == 0

    with pytest.raises(AssertionError, match="Expected 'respx2' to have been called"):
        respx2.calls.assert_called_once()

    with pytest.raises(AssertionError, match="Expected '<Route name='get_foobar'"):
        foobar1.calls.assert_called_once()

    async with httpx2.AsyncClient() as client:
        get_response = await client.get(url)
        del_response = await client.delete(url)

    assert foobar1.called == True  # noqa: E712
    assert foobar2.called == True  # noqa: E712
    assert foobar1.call_count == 1
    assert foobar2.call_count == 1
    assert foobar1.calls.call_count == 1

    _request, _response = foobar1.calls[-1]
    assert isinstance(_request, httpx2.Request)
    assert isinstance(_response, httpx2.Response)
    assert foobar1.calls.last.request is _request
    assert foobar1.calls.last.response is _response
    assert _request.method == "GET"
    assert _request.url == url
    assert _response.status_code == get_response.status_code == 202
    assert _response.content == get_response.content == b"get"
    assert tuple(_response.headers.raw) == tuple(get_response.headers.raw)
    assert _response.extensions == get_response.extensions
    assert id(_response) != id(get_response)

    _request, _response = foobar2.calls[-1]
    assert isinstance(_request, httpx2.Request)
    assert isinstance(_response, httpx2.Response)
    assert _request.method == "DELETE"
    assert _request.url == url
    assert _response.status_code == del_response.status_code == 200
    assert _response.content == del_response.content == b"del"
    assert tuple(_response.headers.raw) == tuple(del_response.headers.raw)
    assert _response.extensions == del_response.extensions
    assert id(_response) != id(del_response)

    assert respx2.calls.call_count == 2
    assert respx2.calls[0] == foobar1.calls[-1]
    assert respx2.calls[1] == foobar2.calls[-1]

    assert respx2.mock.calls.call_count == 2
    assert respx2.calls.call_count == 2

    route = respx2.routes["get_foobar"]
    assert route == foobar1
    assert route.name == foobar1.name

    route = respx2.routes["del_foobar"]
    assert route == foobar2
    assert route.name == foobar2.name


def test_asyncio():
    import asyncio

    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(backend_test())
    finally:
        loop.close()


def test_trio():  # pragma: nocover
    import trio

    trio.run(backend_test)
