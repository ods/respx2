# User Guide

RESPX2 is a mock router, [capturing](#mock-httpx2) requests sent by `HTTPX2`, [mocking](#mocking-responses) their responses.

Inspired by the flexible query API of the [Django](https://www.djangoproject.com/) ORM, requests are filtered and matched against routes and their request [patterns](api.md#patterns) and [lookups](api.md#lookups).

Request [patterns](api.md#patterns) are *bits* of the request, like `host` `method` `path` etc, 
with given [lookup](api.md#lookups) values, combined using *bitwise* [operators](api.md#operators) to form a `Route`,
i.e. `respx2.route(path__regex=...)`

A captured request, [matching](#routing-requests) a `Route`, resolves to a [mocked](#mock-a-response) `httpx2.Response`, or triggers a given [side effect](#mock-with-a-side-effect).
To skip mocking a specific request, a route can be marked to [pass through](#pass-through).

## Mock HTTPX2

To patch `HTTPX2`, and activate the RESPX2 router,
use the `respx2.mock` decorator/context manager, or the  `respx2_mock` *pytest* fixture.

### Using the Decorator

``` python
import httpx2
import respx2


@respx2.mock
def test_decorator():
    my_route = respx2.get("https://example.org/")
    response = httpx2.get("https://example.org/")
    assert my_route.called
    assert response.status_code == 200
```


### Using the Context Manager

``` python
import httpx2
import respx2


def test_ctx_manager():
    with respx2.mock:
        my_route = respx2.get("https://example.org/")
        response = httpx2.get("https://example.org/")
        assert my_route.called
        assert response.status_code == 200
```

### Using the pytest Fixture

``` python
import httpx2


def test_fixture(respx2_mock):
    my_route = respx2_mock.get("https://example.org/")
    response = httpx2.get("https://example.org/")
    assert my_route.called
    assert response.status_code == 200
```

### Router Settings

The RESPX2 router can be configured with built-in assertion checks and an *optional* [base URL](#base-url).

By configuring, an isolated router is created, and settings are *locally* bound to the routes added.

Either of the decorator, context manager and fixture takes the same configuration arguments. 

> See router [configuration](api.md#configuration) reference for more details.

**Configure the Decorator**

When decorating a test case with configured router settings, the test function will receive the router instance as a `respx2_mock` argument.

``` python
@respx2.mock(...)
def test_something(respx2_mock):
    ...
```

**Configure the Context Manager**

When passing settings to the context manager, the configured router instance will be *yielded*.

``` python
with respx2.mock(...) as respx2_mock:
    ...
```

**Configure the Fixture**

To configure the router when using the `pytest` fixture, decorate the test case with the `respx2` *pytest marker*.

``` python
@pytest.mark.respx2(...)
def test_something(respx2_mock):
    ...
```

#### Base URL

When adding a lot of routes, sharing the same domain/prefix, you can configure the router with a `base_url` to be used for added routes.

``` python
import httpx2
import respx2

from httpx2 import Response


@respx2.mock(base_url="https://example.org/api/")
async def test_something(respx2_mock):
    async with httpx2.AsyncClient(base_url="https://example.org/api/") as client:
        respx2_mock.get("/baz/").mock(return_value=Response(200, text="Baz"))
        response = await client.get("/baz/")
        assert response.text == "Baz"
```

#### Assert all Mocked

By default, asserts that all sent and captured `HTTPX2` requests are routed and mocked.

``` python
@respx2.mock(assert_all_mocked=True)
def test_something(respx2_mock):
    response = httpx2.get("https://example.org/")  # Not mocked, will raise
```

If *disabled*, all non-routed requests will be auto-mocked with status code `200`.

``` python
@respx2.mock(assert_all_mocked=False)
def test_something(respx2_mock):
    response = httpx2.get("https://example.org/")  # Will auto-mock
    assert response.status_code == 200
```

#### Assert all Called

By default, asserts that all added and mocked routes were called when exiting *decorated* test case, *context manager* scope or exiting a text case using the pytest fixture.

``` python
@respx2.mock(assert_all_called=True)
def test_something(respx2_mock):
    respx2_mock.get("https://example.org/")
    respx2_mock.get("https://some.url/")  # Not called, will fail the test

    response = httpx2.get("https://example.org/")
```


``` python
@respx2.mock(assert_all_called=False)
def test_something(respx2_mock):
    respx2_mock.get("https://example.org/")
    respx2_mock.get("https://some.url/")  # Not called, yet not asserted

    response = httpx2.get("https://example.org/")
    assert response.status_code == 200
```

---

## Routing Requests

The easiest way to add routes is to use the [HTTP Method](#http-method-helpers) helpers.

For full control over the request pattern matching, use the [route](#route-api) API.

Routes are matched and routed in *added order*. This means that routes with more specific patterns should to be added earlier than the ones with less "details".

### HTTP Method Helpers

Each HTTP method has a helper function (`get`, `options`, `head`, `post`, `put`, `patch`, `delete`), *shortcutting* the [route](#route-api) API.

``` python
my_route = respx2.get("https://example.org/", params={"foo": "bar"})
response = httpx2.get("https://example.org/", params={"foo": "bar"})
assert my_route.called
assert response.status_code == 200
```
> See [.get(), .post(), ...](api.md#get-post) helpers reference for more details.

### Route API

#### Patterns

With the `route` API, you define a combined pattern to match, capturing a sent request.

``` python
my_route = respx2.route(method="GET", host="example.org", path="/foobar/")
response = httpx2.get("https://example.org/foobar/")
assert my_route.called
assert response.status_code == 200
```
> See [.route()](api.md#route) reference for more details.

#### Lookups
Each [pattern](api.md#patterns) has a *default* lookup. To specify what [lookup](api.md#lookups) to use, add a `__<lookup>` suffix.

``` python
respx2.route(method__in=["PUT", "PATCH"])
```

#### Combining Patterns

For even more flexibility, you can define combined patterns using the [M()](api.md#m) *object*, together with bitwise [operators](api.md#operators) (`&`, `|,` `~`), creating a reusable pattern.

``` python
hosts_pattern = M(host="example.org") | M(host="example.com")
my_route = respx2.route(hosts_pattern, method="GET", path="/foo/")

response = httpx2.get("http://example.org/foo/")
assert response.status_code == 200
assert my_route.called

response = httpx2.get("https://example.com/foo/")
assert response.status_code == 200
assert my_route.call_count == 2
```

!!! note "NOTE"
    ``M(url="//example.org/foobar/")`` is **equal** to ``M(host="example.org") & M(path="/foobar/")``

### Named Routes

Routes can be *named* when added, and later accessed through the `respx2.routes` mapping.

This is useful when a route is added *outside* the test case, *e.g.* access or assert route calls.

``` python
import httpx2
import respx2

# Added somewhere else
respx2.get("https://example.org/", name="home")


@respx2.mock
def test_route_call():
    httpx2.get("https://example.org/")
    assert respx2.routes["home"].called
    assert respx2.routes["home"].call_count == 1

    last_home_response = respx2.routes["home"].calls.last.response
    assert last_home_response.status_code == 200
```

### Reusable Routers

As described under [settings](#router-settings), an isolated router is created when calling `respx2.mock(...)`.

Isolated routers are useful when mocking multiple remote APIs, allowing grouped routes per API, and to be mocked individually or stacked for reuse across tests.

Use the router instance as decorator or context manager to patch `HTTPX2` and activate the routes.

``` python
import httpx2
import respx2

api_mock = respx2.mock(base_url="https://api.foo.bar/", assert_all_called=False)
api_mock.get("/baz/", name="baz").mock(
    return_value=httpx2.Response(200, json={"name": "baz"}),
)
...


@api_mock
def test_decorator():
    response = httpx2.get("https://api.foo.bar/baz/")
    assert response.status_code == 200
    assert response.json() == {"name": "baz"}
    assert api_mock["baz"].called


def test_ctx_manager():
    with api_mock:
        ...
```

!!! tip "Catch-all"
    Add a *catch-all* route last as a fallback for any non-matching request, e.g. `api_mock.route().respond(404)`.
!!! note "NOTE"
    Named routes in a *reusable router* can be directly accessed via `my_mock_router[<route name>]`

### Route with an App

As an alternative one can route and mock responses with an `app` by passing either a `respx2.WSGIHandler` or `respx2.ASGIHandler` as side effect when mocking.

**Sync App Example**

``` python
import httpx2
import respx2

from flask import Flask

app = Flask("foobar")


@app.route("/baz/")
def baz():
    return {"ham": "spam"}


@respx2.mock(base_url="https://foo.bar/")
def test_baz(respx2_mock):
    app_route = respx2_mock.route().mock(side_effect=WSGIHandler(app))
    response = httpx2.get("https://foo.bar/baz/")
    assert response.json() == {"ham": "spam"}
    assert app_route.called
```

**Async App Example**

``` python
import httpx2
import respx2

from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route


async def baz(request):
    return JSONResponse({"ham": "spam"})


app = Starlette(routes=[Route("/baz/", baz)])


@respx2.mock(base_url="https://foo.bar/")
async def test_baz(respx2_mock):
    app_route = respx2_mock.route().mock(side_effect=ASGIHandler(app))
    response = await httpx2.AsyncClient().get("https://foo.bar/baz/")
    assert response.json() == {"ham": "spam"}
    assert app_route.called
```


---

## Mocking Responses

To mock a [route](#routing-requests) response, use `<route>.mock(...)` to either...

* set the `httpx2.Response` to be [returned](#mock-a-response).
* set a [side effect](#mock-with-a-side-effect) to be triggered.

The route's mock interface is inspired by pythons built-in `Mock()` object,
e.g. ``side_effect`` has precedence over ``return_value``, side effects can either be functions, exceptions or an iterable, raising ``StopIteration`` when "exhausted" etc.

### Mock a Response

Create a mocked `HTTPX2` [Response](api.md#response) object and pass it as `return_value`.

``` python
respx2.get("https://example.org/").mock(return_value=Response(204))
```
> See [.mock()](api.md#mock) reference for more details.

You can also use the `<route>.return_value` *setter*.

``` python
route = respx2.get("https://example.org/")
route.return_value = Response(200, json={"foo": "bar"})
```

### Mock with a Side Effect

RESPX2 *side effects* works just like the python `Mock` side effects.

It can either be a [function](#functions) to call,
an [exception](#exceptions) to raise, or an [iterable](#iterable) of responses/exceptions to respond with in order, for repeated requests.

``` python
respx2.get("https://example.org/").mock(side_effect=...)
```

You can also use the `<route>.side_effect` *setter*.

``` python
route = respx2.get("https://example.org/")
route.side_effect = ...
```

#### Functions

Function *side effects* will be called with the *captured* ``request`` argument, and should either...

* return a mocked [Response](api.md#response).
* raise an `Exception` to simulate a request error.
* return `None` to treat the route as a *non-match*, continuing testing further routes.
* return the input `Request` to [pass through](#pass-through).

``` python
import httpx2
import respx2


def my_side_effect(request):
    return httpx2.Response(201)


@respx2.mock
def test_side_effect():
    respx2.post("https://example.org/").mock(side_effect=my_side_effect)

    response = httpx2.post("https://example.org/")
    assert response.status_code == 201
```

Optionally, a side effect can include a `route` argument for cases where call stats,
or modifying the route within the side effect, is needed.

``` python
import httpx2
import respx2


def my_side_effect(request, route):
    return httpx2.Response(201, json={"id": route.call_count + 1})


@respx2.mock
def test_side_effect():
    respx2.post("https://example.org/").mock(side_effect=my_side_effect)

    response = httpx2.post("https://example.org/")
    assert response.json() == {"id": 1}

    response = httpx2.post("https://example.org/")
    assert response.json() == {"id": 2}
```

If any of the route patterns are using a [regex lookup](api.md#regex), containing *named groups*, the regex groups will be passed as *kwargs* to the *side effect*.

``` python
import httpx2
import respx2


def my_side_effect(request, slug):
    return httpx2.Response(200, json={"slug": slug})


@respx2.mock
def test_side_effect_kwargs():
    route = respx2.route(url__regex=r"https://example.org/(?P<slug>\w+)/")
    route.side_effect = my_side_effect

    response = httpx2.get("https://example.org/foobar/")
    assert response.status_code == 200
    assert response.json() == {"slug": "foobar"}
```

A route can even *decorate* the function to be used as *side effect*.

``` python
import httpx2
import rexpx


@respx2.route(url__regex=r"https://example.org/(?P<user>\w+)/", name="user")
def user_api(request, user):
    return httpx2.Response(200, json={"user": user})


@respx2.mock
def test_user_api():
    response = httpx2.get("https://example.org/lundberg/")
    assert response.status_code == 200
    assert response.json() == {"user": "lundberg"}
    assert respx2.routes["user"].called
```

#### Exceptions

To simulate a request error, pass a [httpx2.HTTPError](https://pydantic.dev/docs/httpx2/api/exceptions/#the-exception-hierarchy) *subclass*, or any `Exception`  as *side effect*.

``` python
import httpx2
import respx2


@respx2.mock
def test_connection_error():
    respx2.get("https://example.org/").mock(side_effect=httpx2.ConnectError)

    with pytest.raises(httpx2.ConnectError):
        httpx2.get("https://example.org/")
```

#### Iterable

If the side effect is an *iterable*, each repeated request will get the *next* [Response](api.md#response) returned, or [exception](#exceptions) raised, from the iterable.

``` python
import httpx2
import respx2


@respx2.mock
def test_stacked_responses():
    route = respx2.get("https://example.org/")
    route.side_effect = [
        httpx2.Response(404),
        httpx2.Response(200),
    ]

    response1 = httpx2.get("https://example.org/")
    response2 = httpx2.get("https://example.org/")

    assert response1.status_code == 404
    assert response2.status_code == 200
    assert route.call_count == 2
```

Like python `Mock` side effects, `StopIteration` will be raised once the iterable is *exhausted*. A more practical use case is to have the last entry infinitely repeated, which can be done by utilizing `itertools`.

``` python
from itertools import chain, repeat
import httpx2
import respx2


@respx2.mock
def test_stacked_responses():
    respx2.post("https://example.org/").mock(
        side_effect=chain(
            [httpx2.Response(201)],
            repeat(httpx2.Response(200)),
        )
    )

    response1 = httpx2.post("https://example.org/")
    response2 = httpx2.post("https://example.org/")
    response3 = httpx2.post("https://example.org/")

    assert response1.status_code == 201
    assert response2.status_code == 200
    assert response3.status_code == 200
```

### Shortcuts

#### Respond

For convenience, `<route>.respond(...)` can be used as a shortcut to `return_value`.

``` python
respx2.post("https://example.org/").respond(201)
```
> See [.respond()](api.md#respond) reference for more details.

#### Modulo

For simple mocking, a quick way is to use the python modulo (`%`) operator to mock the response.

The *right-hand* modulo argument can either be ...

An `int` representing the `status_code` to mock:
``` python
respx2.get("https://example.org/") % 204

response = httpx2.get("https://example.org/")
assert response.status_code == 204
```

A `dict` used as *kwargs* to create a mocked `HTTPX2` [Response](api.md#response), with status code `200` by default:
``` python
respx2.get("https://example.org/") % dict(json={"foo": "bar"})

response = httpx2.get("https://example.org/")
assert response.status_code == 200
assert response.json() == {"foo": "bar"}
```

A `HTTPX2` [Response](api.md#response) object:
``` python
respx2.get("https://example.org/") % Response(418)

response = httpx2.get("https://example.org/")
assert response.status_code == httpx2.codes.IM_A_TEAPOT
```

## Rollback

When exiting a [decorated](#using-the-decorator) test case, or [context manager](#using-the-context-manager), the routes and their mocked values, *i.e.* `return_value` and `side_effect`, will be *rolled back* and restored to their initial state.

This means that you can safely modify existing routes, or add new ones, *within* a test case, without affecting other tests that are using the same router.

``` python
import httpx2
import respx2

# Initial routes
mock_router = respx2.mock(base_url="https://example.org")
mock_router.get(path__regex="/user/(?P<pk>\d+)/", name="user") % 404
...


@mock_router
def test_user_exists():
    # This change will be rolled back after this test case
    mock_router["user"].return_value = httpx2.Response(200)

    response = httpx2.get("https://example.org/user/123/")
    assert response.status_code == 200


@mock_router
def test_user_not_found():
    response = httpx2.get("https://example.org/user/123/")
    assert response.status_code == 404
```

---

## Pass Through

If you want a route to *not* capture and mock a request response, use `.pass_through()`.

``` python
import httpx2
import respx2


@respx2.mock
def test_remote_response():
    respx2.route(host="localhost").pass_through()
    response = httpx2.get("http://localhost:8000/")  # response from server
```

> See [.pass_through()](api.md#pass_through) reference for more details.

---

## Mock without patching HTTPX2

If you don't *need* to patch `HTTPX2`, use `httpx2.MockTransport` with a RESPX2 router as handler, when instantiating your client.

``` python
import httpx2
import respx2


router = respx2.Router()
router.post("https://example.org/") % 404


def test_client():
    mock_transport = httpx2.MockTransport(router.handler)
    with httpx2.Client(transport=mock_transport) as client:
        response = client.post("https://example.org/")
        assert response.status_code == 404


def test_client():
    mock_transport = httpx2.MockTransport(router.async_handler)
    with httpx2.AsyncClient(transport=mock_transport) as client:
        ...
```


!!! note "NOTE"
    To assert all routes is called, you'll need to trigger 
    `<router>.assert_all_called()` manually, e.g. in a test case or after yielding the 
    router in a *pytest* fixture, since there's no auto post assertion done like 
    when using [respx2.mock](#assert-all-called).

!!! Hint
    You can use `RESPX2` not only to mock out `HTTPX2`, but actually mock any library using `HTTP Core` transports.

---

## Call History

The `respx2` API includes a `.calls` object, containing captured (`request`, `response`) named tuples and MagicMock's *bells and whistles*, i.e. `call_count`, `assert_called` etc.

### Asserting calls
``` python
assert respx2.calls.called
assert respx2.calls.call_count == 1

respx2.calls.assert_called()
respx2.calls.assert_not_called()
respx2.calls.assert_called_once()
```

### Retrieving mocked calls

A matched and mocked `Call` can be retrieved from call history, by either unpacking...

``` python
request, response = respx2.calls.last
request, response = respx2.calls[-2]  # by call order
```

...or by accessing `request` or `response` directly...

``` python
last_request = respx2.calls.last.request
assert json.loads(last_request.content) == {"foo": "bar"}

last_response = respx2.calls.last.response
assert last_response.status_code == 200
```

### Local route calls

Each `Route` object has its own `.calls`, along with `.called` and `.call_count ` shortcuts.

``` python
import httpx2
import respx2


@respx2.mock
def test_route_call_stats():
    route = respx2.post("https://example.org/baz/") % 201
    httpx2.post("https://example.org/baz/")

    assert route.calls.last.request.url.path == "/baz/"
    assert route.calls.last.response.status_code == 201

    assert route.called
    assert route.call_count == 1

    route.calls.assert_called_once()
```

### Reset History

The call history will automatically *reset* when exiting mocked context, i.e. leaving a [decorated](#using-the-decorator) test case, or [context manager](#using-the-context-manager) scope.

To manually *reset* call stats during a test case, use `respx2.reset()` or `<your_router>.reset()`.

``` python
import httpx2
import respx2


@respx2.mock
def test_reset():
    respx2.post("https://foo.bar/baz/")
    httpx2.post("https://foo.bar/baz/")

    assert respx2.calls.call_count == 1
    respx2.calls.assert_called_once()

    respx2.reset()

    assert len(respx2.calls) == 0
    assert respx2.calls.call_count == 0
    respx2.calls.assert_not_called()
```
