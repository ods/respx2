<p align="center">
  <strong>RESPX2</strong> <em>- Mock HTTPX2 with awesome request patterns and response side effects.</em>
</p>

---

RESPX2 is a fork of [RESPX](https://lundberg.github.io/respx/), originally published at
the [RESPX repository](https://github.com/lundberg/respx).

## Documentation

Public documentation site: TBD. For now, see the [User Guide](docs/guide.md) and
[API Reference](docs/api.md).

## QuickStart

RESPX2 is a simple, _yet powerful_, utility for mocking out the
[HTTPX2](https://pydantic.dev/docs/httpx2/), _and
[HTTPCore2](https://pydantic.dev/docs/httpx2/httpcore2/)_, libraries.

Start by [patching](docs/guide.md#mock-httpx2) `HTTPX2`, using `respx2.mock`, then add
request [routes](docs/guide.md#routing-requests) to mock
[responses](docs/guide.md#mocking-responses).

```python
import httpx2
import respx2

from httpx2 import Response


@respx2.mock
def test_example():
    my_route = respx2.get("https://example.org/").mock(return_value=Response(204))
    response = httpx2.get("https://example.org/")
    assert my_route.called
    assert response.status_code == 204
```

> Read the [User Guide](docs/guide.md) for a complete walk-through.

### pytest + httpx2

For a neater `pytest` experience, RESPX2 includes a `respx2_mock` _fixture_ for easy
`HTTPX2` mocking, along with an optional `respx2` _marker_ to fine-tune the mock
[settings](docs/api.md#configuration).

```python
import httpx2
import pytest


def test_default(respx2_mock):
    respx2_mock.get("https://foo.bar/").mock(return_value=httpx2.Response(204))
    response = httpx2.get("https://foo.bar/")
    assert response.status_code == 204


@pytest.mark.respx2(base_url="https://foo.bar")
def test_with_marker(respx2_mock):
    respx2_mock.get("/baz/").mock(return_value=httpx2.Response(204))
    response = httpx2.get("https://foo.bar/baz/")
    assert response.status_code == 204
```

## Installation

Install with pip:

```console
$ pip install respx2
```

Requires Python 3.11+ and HTTPX2.
