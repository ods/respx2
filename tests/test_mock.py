import socket
from contextlib import ExitStack as does_not_raise
from unittest import mock

import httpcore2
import httpx2
import pytest

import respx2
from respx2 import ASGIHandler, WSGIHandler
from respx2.mocks import Mocker
from respx2.models import AllMockedAssertionError
from respx2.router import MockRouter


@respx2.mock
async def test_decorating_test(client):
    assert respx2.calls.call_count == 0
    respx2.calls.assert_not_called()
    request = respx2.route(url="https://foo.bar/", name="home").respond(202)
    response = await client.get("https://foo.bar/")
    assert request.called is True
    assert response.status_code == 202
    assert respx2.calls.call_count == 1
    assert respx2.routes["home"].call_count == 1
    respx2.calls.assert_called_once()
    respx2.routes["home"].calls.assert_called_once()


async def test_mock_request_fixture(client, my_mock):
    assert respx2.calls.call_count == 0
    assert my_mock.calls.call_count == 0
    response = await client.get("https://httpx2.mock/")
    request = my_mock.routes["index"]
    assert request.called is True
    assert response.is_error
    assert response.status_code == 404
    assert respx2.calls.call_count == 0
    assert my_mock.calls.call_count == 1


async def test_mock_single_session_fixture(client, mocked_foo):
    current_foo_call_count = mocked_foo.calls.call_count
    response = await client.get("https://foo.api/api/bar/")
    request = mocked_foo.routes["bar"]
    assert request.called is True
    assert response.status_code == 200
    assert mocked_foo.calls.call_count == current_foo_call_count + 1


async def test_mock_multiple_session_fixtures(client, mocked_foo, mocked_ham):
    current_foo_call_count = mocked_foo.calls.call_count
    current_ham_call_count = mocked_ham.calls.call_count

    response = await client.get("https://foo.api/api/")
    request = mocked_foo.routes["index"]
    assert request.called is True
    assert response.status_code == 202

    response = await client.get("https://ham.api/")
    request = mocked_foo.routes["index"]
    assert request.called is True
    assert response.status_code == 200

    assert mocked_foo.calls.call_count == current_foo_call_count + 1
    assert mocked_ham.calls.call_count == current_ham_call_count + 1


def test_global_sync_decorator():
    @respx2.mock
    def test():
        assert respx2.calls.call_count == 0
        request = respx2.get("https://foo.bar/") % httpx2.Response(202)
        response = httpx2.get("https://foo.bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 1

    assert respx2.calls.call_count == 0
    test()
    assert respx2.calls.call_count == 0


async def test_global_async_decorator(client):
    @respx2.mock
    async def test():
        assert respx2.calls.call_count == 0
        request = respx2.get("https://foo.bar/") % httpx2.Response(202)
        response = await client.get("https://foo.bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 1

    assert respx2.calls.call_count == 0
    await test()
    assert respx2.calls.call_count == 0


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
def test_local_sync_decorator(using):
    @respx2.mock(using=using)
    def test(respx2_mock):
        assert respx2.calls.call_count == 0
        request = respx2_mock.get("https://foo.bar/") % 202
        response = httpx2.get("https://foo.bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 0
        assert respx2_mock.calls.call_count == 1

        with pytest.raises(AllMockedAssertionError):
            httpx2.post("https://foo.bar/")

    assert respx2.calls.call_count == 0
    test()
    assert respx2.calls.call_count == 0


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
async def test_local_async_decorator(client, using):
    @respx2.mock(using=using)
    async def test(respx2_mock):
        assert respx2.calls.call_count == 0

        stream = httpx2.ByteStream(b"foobar")
        request = respx2_mock.get("https://foo.bar/").mock(
            return_value=httpx2.Response(202, stream=stream)
        )

        response = await client.get("https://foo.bar/")
        assert request.called is True
        assert response.status_code == 202
        assert response.content == b"foobar"
        assert respx2.calls.call_count == 0
        assert respx2_mock.calls.call_count == 1

        with pytest.raises(AllMockedAssertionError):
            httpx2.post("https://foo.bar/")

    assert respx2.calls.call_count == 0
    await test()
    assert respx2.calls.call_count == 0


def test_local_decorator_with_reference():
    router = respx2.mock()

    @router
    def test(respx2_mock):
        assert respx2_mock is router

    test()


def test_local_decorator_without_reference():
    router = respx2.mock()
    route = router.get("https://foo.bar/") % 202

    @router
    def test():
        assert respx2.calls.call_count == 0
        response = httpx2.get("https://foo.bar/")
        assert route.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 0
        assert router.calls.call_count == 1

    assert router.calls.call_count == 0
    assert respx2.calls.call_count == 0
    test()
    assert respx2.calls.call_count == 0


async def test_global_contextmanager(client):
    with respx2.mock:
        assert respx2.calls.call_count == 0
        request = respx2.get("https://foo/bar/") % 202
        response = await client.get("https://foo/bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 1

    async with respx2.mock:
        assert respx2.calls.call_count == 0
        request = respx2.get("https://foo/bar/") % 202
        response = await client.get("https://foo/bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 1

    assert respx2.calls.call_count == 0


async def test_local_contextmanager(client):
    with respx2.mock() as respx2_mock:
        assert respx2_mock.calls.call_count == 0
        request = respx2_mock.get("https://foo/bar/") % 202
        response = await client.get("https://foo/bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 0
        assert respx2_mock.calls.call_count == 1

    async with respx2.mock() as respx2_mock:
        assert respx2_mock.calls.call_count == 0
        request = respx2_mock.get("https://foo/bar/") % 202
        response = await client.get("https://foo/bar/")
        assert request.called is True
        assert response.status_code == 202
        assert respx2.calls.call_count == 0
        assert respx2_mock.calls.call_count == 1

    assert respx2.calls.call_count == 0


async def test_nested_local_contextmanager(client):
    with respx2.mock() as respx2_mock_1:
        get_request = respx2_mock_1.get("https://foo/bar/") % 202

        with respx2.mock() as respx2_mock_2:
            post_request = respx2_mock_2.post("https://foo/bar/") % 201
            assert len(respx2_mock_1.routes) == 1
            assert len(respx2_mock_2.routes) == 1

            response = await client.get("https://foo/bar/")
            assert get_request.called is True
            assert response.status_code == 202
            assert respx2.calls.call_count == 0
            assert respx2_mock_1.calls.call_count == 1
            assert respx2_mock_2.calls.call_count == 0

            response = await client.post("https://foo/bar/")
            assert post_request.called is True
            assert response.status_code == 201
            assert respx2.calls.call_count == 0
            assert respx2_mock_1.calls.call_count == 1
            assert respx2_mock_2.calls.call_count == 1

    assert len(respx2.routes) == 0


async def test_nested_global_contextmanager(client):
    with respx2.mock:
        get_request = respx2.get("https://foo/bar/") % 202
        assert len(respx2.routes) == 1

        with respx2.mock:
            post_request = respx2.post("https://foo/bar/") % 201
            assert len(respx2.routes) == 2

            response = await client.get("https://foo/bar/")
            assert get_request.called is True
            assert response.status_code == 202
            assert respx2.calls.call_count == 1

            response = await client.post("https://foo/bar/")
            assert post_request.called is True
            assert response.status_code == 201
            assert respx2.calls.call_count == 2

        assert len(respx2.routes) == 1

    assert len(respx2.routes) == 0


async def test_configured_decorator(client):
    @respx2.mock(assert_all_called=False, assert_all_mocked=False)
    async def test(respx2_mock):
        assert respx2_mock.calls.call_count == 0
        request = respx2_mock.get("https://foo.bar/")
        response = await client.get("https://some.thing/")

        assert response.status_code == 200
        assert response.headers == httpx2.Headers()
        assert response.text == ""

        assert request.called is False
        assert respx2.calls.call_count == 0
        assert respx2_mock.calls.call_count == 1

        _request, _response = respx2_mock.calls.last
        assert _request is not None
        assert _response is not None
        assert respx2_mock.calls.last.request is _request
        assert respx2_mock.calls.last.response is _response
        assert _request.url == "https://some.thing/"

    await test()
    assert respx2.calls.call_count == 0


@respx2.mock(base_url="https://foo.bar")
async def test_configured_decorator_with_fixture(respx2_mock, client):
    respx2_mock.get("/")
    response = await client.get("https://foo.bar/")
    assert response.status_code == 200


async def test_configured_router_reuse(client):
    router = respx2.mock()
    route = router.get("https://foo/bar/") % 404

    assert len(router.routes) == 1
    assert router.calls.call_count == 0

    with router:
        route.return_value = httpx2.Response(202)
        response = await client.get("https://foo/bar/")
        assert route.called == True  # noqa: E712
        assert response.status_code == 202
        assert router.calls.call_count == 1
        assert respx2.calls.call_count == 0

    assert len(router.routes) == 1
    assert route.called == False  # noqa: E712
    assert router.calls.call_count == 0

    async with router:
        assert router.calls.call_count == 0
        response = await client.get("https://foo/bar/")
        assert route.called == True  # noqa: E712
        assert response.status_code == 404
        assert router.calls.call_count == 1
        assert respx2.calls.call_count == 0

    assert len(router.routes) == 1
    assert route.called == False  # noqa: E712
    assert router.calls.call_count == 0
    assert respx2.calls.call_count == 0


async def test_router_return_type_misuse():
    router = respx2.mock(assert_all_called=False)
    route = router.get("https://hot.dog/")

    with pytest.raises(TypeError):
        route.return_value = "not-a-httpx2-response"  # type: ignore[assignment]


@respx2.mock(base_url="https://ham.spam/")
async def test_nested_base_url(respx2_mock):
    request = respx2_mock.patch("/egg/") % dict(content="yolk")
    async with respx2.mock(base_url="https://foo.bar/api/") as foobar_mock:
        request1 = foobar_mock.get("/baz/") % dict(content="baz")
        request2 = foobar_mock.post(path__regex=r"(?P<slug>\w+)/?$") % dict(text="slug")
        request3 = foobar_mock.route() % dict(content="ok")
        request4 = foobar_mock.patch("http://localhost/egg/") % 204

        async with httpx2.AsyncClient(base_url="https://foo.bar/api") as client:
            response = await client.get("/baz/")
            assert request1.called is True
            assert response.text == "baz"

            response = await client.post("/apa/")
            assert request2.called is True
            assert response.text == "slug"

            response = await client.put("/")
            assert request3.called is True
            assert response.text == "ok"

            response = await client.patch("http://localhost/egg/")
            assert request4.called is True
            assert response.status_code == 204

            response = await client.patch("https://ham.spam/egg/")
            assert request.called is True
            assert response.text == "yolk"


def test_leakage(mocked_foo, mocked_ham):
    # NOTE: Including session fixtures, since they are pre-registered routers
    assert len(respx2.routes) == 0
    assert len(respx2.calls) == 0
    assert len(Mocker.registry["httpcore2"].routers) == 2


async def test_start_stop(client):
    url = "https://start.stop/"
    request = respx2.get(url) % 202

    try:
        respx2.start()
        response = await client.get(url)
        assert request.called == True  # noqa: E712
        assert response.status_code == 202
        assert response.text == ""
        assert respx2.calls.call_count == 1

        respx2.stop(clear=False, reset=False)
        assert len(respx2.routes) == 1
        assert respx2.calls.call_count == 1
        assert request.called == True  # noqa: E712

        respx2.reset()
        assert len(respx2.routes) == 1
        assert respx2.calls.call_count == 0
        assert request.called == False  # noqa: E712

        respx2.clear()
        assert len(respx2.routes) == 0

    finally:  # pragma: nocover
        respx2.stop()  # Cleanup global state on error, to not affect other tests


@pytest.mark.parametrize(
    ("assert_all_called", "do_post", "raises"),
    [
        (
            True,
            False,
            pytest.raises(AssertionError, match="some routes were not called"),
        ),
        (True, True, does_not_raise()),
        (False, True, does_not_raise()),
        (False, False, does_not_raise()),
    ],
)
async def test_assert_all_called(client, assert_all_called, do_post, raises):
    with raises:
        async with MockRouter(assert_all_called=assert_all_called) as respx2_mock:
            request1 = respx2_mock.get("https://foo.bar/1/") % 404
            request2 = respx2_mock.post("https://foo.bar/") % 201

            await client.get("https://foo.bar/1/")
            if do_post:
                await client.post("https://foo.bar/")

            assert request1.called is True
            assert request2.called is do_post


@pytest.mark.parametrize(
    ("assert_all_mocked", "raises"),
    [(True, pytest.raises(AllMockedAssertionError)), (False, does_not_raise())],
)
async def test_assert_all_mocked(client, assert_all_mocked, raises):
    with raises:
        with MockRouter(assert_all_mocked=assert_all_mocked) as respx2_mock:
            response = httpx2.get("https://foo.bar/")
            assert respx2_mock.calls.call_count == 1
            assert response.status_code == 200
    with raises:
        async with MockRouter(assert_all_mocked=assert_all_mocked) as respx2_mock:
            response = await client.get("https://foo.bar/")
            assert respx2_mock.calls.call_count == 1
            assert response.status_code == 200
    assert respx2_mock.calls.call_count == 0


def test_add_remove_targets():
    from respx2.mocks import HTTPCoreMocker

    target = "httpcore2._sync.connection.HTTPConnection"
    assert HTTPCoreMocker.targets.count(target) == 1
    HTTPCoreMocker.add_targets(target)
    assert HTTPCoreMocker.targets.count(target) == 1

    pre_add_count = len(HTTPCoreMocker.targets)
    try:
        HTTPCoreMocker.add_targets(
            "httpx2._transports.asgi.ASGITransport",
            "httpx2._transports.wsgi.WSGITransport",
        )
        assert len(HTTPCoreMocker.targets) == pre_add_count + 2

        HTTPCoreMocker.remove_targets("foobar")
        assert len(HTTPCoreMocker.targets) == pre_add_count + 2
    finally:
        HTTPCoreMocker.remove_targets(
            "httpx2._transports.asgi.ASGITransport",
            "httpx2._transports.wsgi.WSGITransport",
        )
        assert len(HTTPCoreMocker.targets) == pre_add_count


@pytest.mark.parametrize("proxy_url", ["http://1.1.1.1:1", "https://1.1.1.1:1"])
async def test_proxies(proxy_url):
    with respx2.mock:
        respx2.get("https://foo.bar/") % dict(json={"foo": "bar"})
        with httpx2.Client(proxy=proxy_url) as client:
            response = client.get("https://foo.bar/")
        assert response.json() == {"foo": "bar"}

    async with respx2.mock:
        respx2.get("https://foo.bar/") % dict(json={"foo": "bar"})
        async with httpx2.AsyncClient(proxy=proxy_url) as client:
            response = await client.get("https://foo.bar/")
        assert response.json() == {"foo": "bar"}

    with respx2.mock:
        route = respx2.route().pass_through()
        with mock.patch(
            "socket.create_connection", side_effect=socket.error("test request blocked")
        ) as connect:
            with httpx2.Client(proxy=proxy_url) as client:
                with pytest.raises(httpx2.NetworkError):  # pragma: no branch
                    client.get("https://foo.bar/")
        assert connect.called is True
        assert route.called is True
        assert route.calls.last.request.method == "CONNECT"

    async with respx2.mock:
        route = respx2.route().pass_through()
        with mock.patch(
            "anyio.connect_tcp",
            side_effect=ConnectionRefusedError("test request blocked"),
        ) as open_connection:
            async with httpx2.AsyncClient(proxy=proxy_url) as client:
                with pytest.raises(httpx2.NetworkError):  # pragma: no branch
                    await client.get("https://foo.bar/")
        assert open_connection.called is True
        assert route.called is True
        assert route.calls.last.request.method == "CONNECT"

    with respx2.mock:
        connect_route = respx2.route(
            method="CONNECT", url=f"{proxy_url}/"
        ).pass_through()
        route = respx2.get("https://foo.bar/").pass_through()
        with mock.patch(
            "socket.create_connection", side_effect=socket.error("test request blocked")
        ) as connect:
            with httpx2.Client(proxy=proxy_url) as client:
                with pytest.raises(httpx2.NetworkError):  # pragma: no branch
                    client.get("https://foo.bar/")
        assert connect.called is True
        assert connect_route.called is True
        assert route.called is True

    async with respx2.mock:
        connect_route = respx2.route(
            method="CONNECT", url=f"{proxy_url}/"
        ).pass_through()
        route = respx2.get("https://foo.bar/").pass_through()
        with mock.patch(
            "anyio.connect_tcp",
            side_effect=ConnectionRefusedError("test request blocked"),
        ) as open_connection:
            async with httpx2.AsyncClient(proxy=proxy_url) as client:
                with pytest.raises(httpx2.NetworkError):  # pragma: no branch
                    await client.get("https://foo.bar/")
        assert open_connection.called is True
        assert connect_route.called is True
        assert route.called is True

    with respx2.mock:
        connect_route = respx2.route(method="CONNECT", url=f"{proxy_url}/").mock(
            return_value=httpx2.Response(407)
        )
        respx2.get("https://foo.bar/").pass_through()
        with httpx2.Client(proxy=proxy_url) as client:
            with pytest.raises(httpx2.ProxyError):
                client.get("https://foo.bar/")
        assert connect_route.called is True

    async with respx2.mock:
        connect_route = respx2.route(method="CONNECT", url=f"{proxy_url}/").mock(
            return_value=httpx2.Response(407)
        )
        respx2.get("https://foo.bar/").pass_through()
        async with httpx2.AsyncClient(proxy=proxy_url) as client:
            with pytest.raises(httpx2.ProxyError):
                await client.get("https://foo.bar/")
        assert connect_route.called is True


async def test_uds():
    async with respx2.mock:
        uds = httpx2.AsyncHTTPTransport(uds="/tmp/foobar.sock")
        async with httpx2.AsyncClient(transport=uds) as client:
            request = respx2.get("https://foo.bar/") % 202
            response = await client.get("https://foo.bar/")
            assert request.called is True
            assert response.status_code == 202


async def test_mock_using_none():
    @respx2.mock(using=None)
    async def test(respx2_mock):
        respx2_mock.get("https://example.org/") % 204
        transport = httpx2.MockTransport(respx2_mock.handler)
        async with httpx2.AsyncClient(transport=transport) as client:
            response = await client.get("https://example.org/")
            assert response.status_code == 204

    await test()


async def test_router_using__none():
    router = respx2.MockRouter(using=None)
    router.get("https://example.org/") % 204

    @router
    async def test():
        transport = httpx2.MockTransport(router.handler)
        async with httpx2.AsyncClient(transport=transport) as client:
            response = await client.get("https://example.org/")
            assert response.status_code == 204

    await test()


def test_router_using__invalid():
    with pytest.raises(ValueError, match="using"):
        respx2.MockRouter(using=123).using  # type: ignore[arg-type]


def test_mocker_subclass():
    with pytest.raises(TypeError, match="unique name"):

        class Foobar(Mocker):
            name = "httpcore2"

    class Hamspam(Mocker):
        pass

    assert not hasattr(Hamspam, "routers")


def test_sync_httpx2_mocker():
    class TestTransport(httpx2.BaseTransport):
        def handle_request(self, *args, **kwargs):
            raise RuntimeError("would pass through")

    client = httpx2.Client(transport=TestTransport())

    @respx2.mock(using="httpx2")
    def test(respx2_mock):
        mock_route = respx2_mock.get("https://example.org/") % 204
        pass_route = respx2_mock.get(host="pass-through").pass_through()

        with client:
            response = client.get("https://example.org/")
            assert response.status_code == 204
            assert mock_route.call_count == 1

            with pytest.raises(RuntimeError, match="would pass through"):
                client.get("https://pass-through/")
            assert pass_route.call_count == 1

            with pytest.raises(AllMockedAssertionError):
                client.get("https://not-mocked/")

    with respx2.mock(using="httpx2"):  # extra registered router
        test()


async def test_async_httpx2_mocker():
    class TestTransport(httpx2.AsyncBaseTransport):
        async def handle_async_request(self, *args, **kwargs):
            raise RuntimeError("would pass through")

    client = httpx2.AsyncClient(transport=TestTransport())

    @respx2.mock
    @respx2.mock(using="httpx2")
    async def test(respx2_mock):
        respx2.get(host="foo.bar")

        async def streaming_side_effect(request):
            async def content():
                yield b'{"foo"'
                yield b':"bar"}'

            return httpx2.Response(204, content=content())

        mock_route = respx2_mock.get("https://example.org/")
        mock_route.side_effect = streaming_side_effect
        pass_route = respx2_mock.get(host="pass-through").pass_through()

        async with client:
            response = await client.get("https://example.org/")
            assert response.status_code == 204
            assert response.json() == {"foo": "bar"}
            assert mock_route.call_count == 1

            with pytest.raises(RuntimeError, match="would pass through"):
                await client.get("https://pass-through/")
            assert pass_route.call_count == 1

            with pytest.raises(AllMockedAssertionError):
                await client.get("https://not-mocked/")

    async with respx2.mock(using="httpx2"):  # extra registered router
        await test()


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
async def test_async_side_effect(client, using):
    async def effect(request, slug):
        assert request.extensions.get("timeout", {}).get("read") == 44.0
        return httpx2.Response(204, text=slug)

    async with respx2.mock(using=using) as respx2_mock:
        mock_route = respx2_mock.get(
            "https://example.org/", path__regex=r"/(?P<slug>\w+)/"
        ).mock(side_effect=effect)
        response = await client.get("https://example.org/hello/", timeout=44.0)
        assert response.status_code == 204
        assert response.text == "hello"
        assert mock_route.called


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
async def test_async_side_effect__exception(client, using):
    async def effect(request):
        raise httpx2.ConnectTimeout("X-P", request=request)

    async with respx2.mock(using=using) as respx2_mock:
        mock_route = respx2_mock.get("https://example.org/").mock(side_effect=effect)
        with pytest.raises(httpx2.ConnectTimeout):
            await client.get("https://example.org/")
        assert mock_route.called


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
async def test_async_app_route(client, using):
    from starlette.applications import Starlette
    from starlette.responses import JSONResponse
    from starlette.routing import Route

    async def baz(request):
        return JSONResponse({"ham": "spam"})

    app = Starlette(routes=[Route("/baz/", baz)])

    async with respx2.mock(using=using, base_url="https://foo.bar/") as respx2_mock:
        app_route = respx2_mock.route().mock(side_effect=ASGIHandler(app))
        response = await client.get("https://foo.bar/baz/")
        assert response.json() == {"ham": "spam"}
        assert app_route.called

    async with respx2.mock:
        respx2.route(host="foo.bar").mock(side_effect=ASGIHandler(app))
        response = await client.get("https://foo.bar/baz/")
        assert response.json() == {"ham": "spam"}


@pytest.mark.parametrize("using", ["httpcore2", "httpx2"])
def test_sync_app_route(using):
    from flask import Flask

    app = Flask("foobar")

    @app.route("/baz/")
    def baz():
        return {"ham": "spam"}

    with respx2.mock(using=using, base_url="https://foo.bar/") as respx2_mock:
        app_route = respx2_mock.route().mock(side_effect=WSGIHandler(app))
        response = httpx2.get("https://foo.bar/baz/")
        assert response.json() == {"ham": "spam"}
        assert app_route.called

    with respx2.mock:
        respx2.route(host="foo.bar").mock(side_effect=WSGIHandler(app))
        response = httpx2.get("https://foo.bar/baz/")
        assert response.json() == {"ham": "spam"}


@pytest.mark.parametrize(
    ("url", "port"),
    [
        ("https://foo.bar/", None),
        ("https://foo.bar:443/", 443),
    ],
)
async def test_httpcore2_request(url, port):
    async with MockRouter(using="httpcore2") as router:
        router.get(url) % dict(text="foobar")

        request = httpcore2.Request(
            b"GET",
            httpcore2.URL(scheme=b"https", host=b"foo.bar", port=port, target=b"/"),
        )

        with httpcore2.ConnectionPool() as http:
            response = http.handle_request(request)
            body = response.read()
            assert body == b"foobar"

        async with httpcore2.AsyncConnectionPool() as http:
            response = await http.handle_async_request(request)
            body = await response.aread()
            assert body == b"foobar"


async def test_route_rollback():
    respx2_mock = respx2.mock()

    def example(request, route):
        route.mock(return_value=httpx2.Response(404))
        return httpx2.Response(202)

    route = respx2_mock.delete("https://example.org/foobar/")
    route.side_effect = example

    with respx2_mock:
        async with httpx2.AsyncClient(base_url="https://example.org/") as client:
            response = await client.delete("/foobar/")
            assert response.status_code == 202

            response = await client.delete("/foobar/")
            assert response.status_code == 404

    with respx2_mock:
        async with httpx2.AsyncClient(base_url="https://example.org/") as client:
            response = await client.delete("/foobar/")
            assert response.status_code == 202
