!!! attention "Warning"
    This is the documentation of the older version `0.14.0`. See [latest](../../../) for current release.

# Mock HTTPX2 - Version 0.14.0

To mock out `HTTPX2` *and/or* `HTTP Core`, use the `respx2.mock` decorator / context manager.

Optionally configure [built-in assertion](api.md#built-in-assertions) checks and [base URL](api.md#base-url)
with `respx2.mock(...)`.


## Using the Decorator

``` python
import httpx2
import respx2


@respx2.mock
def test_something():
    request = respx2.get("https://foo.bar/", content="foobar")
    response = httpx2.get("https://foo.bar/")
    assert request.called
    assert response.status_code == 200
    assert response.text == "foobar"
```


## Using the Context Manager

``` python
import httpx2
import respx2


with respx2.mock:
    request = respx2.get("https://foo.bar/", content="foobar")
    response = httpx2.get("https://foo.bar/")
    assert request.called
    assert response.status_code == 200
    assert response.text == "foobar"
```

!!! note "NOTE"
    You can also start and stop mocking `HTTPX2` manually, by calling `respx2.start()` and `respx2.stop()`.


## Using the mock Transports

The built-in transports are the base of all mocking and patching in RESPX2.

*In fact*, `respx2.mock` is an actual instance of `MockTransport`.

### MockTransport
``` python
import httpx2
import respx2


mock_transport = respx2.MockTransport()
request = mock_transport.get("https://foo.bar/", content="foobar")

with mock_transport:
    response = httpx2.get("https://foo.bar/")
    assert request.called
    assert response.status_code == 200
    assert response.text == "foobar"
```

### SyncMockTransport

If you don't *need* to patch the original `HTTPX2`/`HTTP Core` transports, then use the `SyncMockTransport` or [`AsyncMockTransport`](#asyncmocktransport) directly, by passing the `transport` *arg* when instantiating your `HTTPX2` client, or alike.

``` python
import httpx2
import respx2


mock_transport = respx2.SyncMockTransport()
request = mock_transport.get("https://foo.bar/", content="foobar")

with httpx2.Client(transport=mock_transport) as client:
    response = client.get("https://foo.bar/")
    assert request.called
    assert response.status_code == 200
    assert response.text == "foobar"
```

### AsyncMockTransport

``` python
import httpx2
import respx2


mock_transport = respx2.AsyncMockTransport()
request = mock_transport.get("https://foo.bar/", content="foobar")

async with httpx2.AsyncClient(transport=mock_transport) as client:
    response = await client.get("https://foo.bar/")
    assert request.called
    assert response.status_code == 200
    assert response.text == "foobar"
```

!!! note "NOTE"
    The mock transports takes the same configuration arguments as the decorator / context manager.


## Global Setup & Teardown

### pytest
``` python
# conftest.py
import pytest
import respx2


@pytest.fixture
def mocked_api():
    with respx2.mock(base_url="https://foo.bar") as respx2_mock:
        respx2_mock.get("/users/", content=[], alias="list_users")
        ...
        yield respx2_mock
```

``` python
# test_api.py
import httpx2


def test_list_users(mocked_api):
    response = httpx2.get("https://foo.bar/users/")
    request = mocked_api["list_users"]
    assert request.called
    assert response.json() == []
```

!!! tip
    Use a **session** scoped fixture `@pytest.fixture(scope="session")` when your fixture contains **multiple**
    endpoints that not necessary gets called by a single test case, or [disable](api.md#built-in-assertions)
    the built-in `assert_all_called` check.


### unittest

``` python
# testcases.py

class MockedAPIMixin:
    def setUp(self):
        self.mocked_api = respx2.mock(base_url="https://foo.bar")
        self.mocked_api.get("/users/", content=[], alias="list_users")
        ...
        self.mocked_api.start()

    def tearDown(self):
        self.mocked_api.stop()
```
``` python
# test_api.py

import unittest
import httpx2

from .testcases import MockedAPIMixin


class MyTestCase(MockedAPIMixin, unittest.TestCase):
    def test_list_users(self):
        response = httpx2.get("https://foo.bar/users/")
        request = self.mocked_api["list_users"]
        assert request.called
        assert response.json() == []
```

!!! tip
    Use `setUpClass` and `tearDownClass` when you mock **multiple** endpoints that not 
    necessary gets called by a single test method, or [disable](api.md#built-in-assertions)
    the built-in `assert_all_called` check.


## Async Support

You can use `respx2.mock` in both **sync** and **async** contexts to mock out `HTTPX2` responses.

### pytest
``` python
@respx2.mock
@pytest.mark.asyncio
async def test_something():
    async with httpx2.AsyncClient() as client:
        request = respx2.get("https://foo.bar/", content="foobar")
        response = await client.get("https://foo.bar/")
        assert request.called
        assert response.text == "foobar"
```
``` python
@pytest.mark.asyncio
async def test_something():
    async with respx2.mock:
        async with httpx2.AsyncClient() as client:
            request = respx2.get("https://foo.bar/", content="foobar")
            response = await client.get("https://foo.bar/")
            assert request.called
            assert response.text == "foobar"
```

**Session Scoped Fixtures**

If a session scoped RESPX2 fixture is used in an async context, you also need to broaden the `pytest-asyncio`
 [event_loop](https://github.com/pytest-dev/pytest-asyncio#event_loop) fixture.
 You can use the `session_event_loop` utility for this. 

``` python
# conftest.py

import pytest
import respx2
from respx2.fixtures import session_event_loop as event_loop  # noqa: F401


@pytest.fixture(scope="session")
async def mocked_api(event_loop):  # noqa: F811
    async with respx2.mock(base_url="https://foo.bar") as respx2_mock:
        ...
        yield respx2_mock
```

### unittest

``` python
import asynctest


class MyTestCase(asynctest.TestCase):
    @respx2.mock
    async def test_something(self):
        async with httpx2.AsyncClient() as client:
            request = respx2.get("https://foo.bar/", content="foobar")
            response = await client.get("https://foo.bar/")
            assert request.called
            assert response.text == "foobar"

    async def test_something(self):
        async with respx2.mock:
            async with httpx2.AsyncClient() as client:
                request = respx2.get("https://foo.bar/", content="foobar")
                response = await client.get("https://foo.bar/")
                assert request.called
                assert response.text == "foobar"
```
