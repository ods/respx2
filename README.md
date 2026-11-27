<p align="center">
  <a href="https://lundberg.github.io/respx/"><img width="350" height="208" src="https://raw.githubusercontent.com/lundberg/respx/master/docs/img/respx.png" alt='RESPX2'></a>
</p>
<p align="center">
  <strong>RESPX2</strong> <em>- Mock HTTPX2 with awesome request patterns and response side effects.</em>
</p>

---

[![tests](https://img.shields.io/github/actions/workflow/status/lundberg/respx/test.yml?branch=master&label=tests&logo=github&logoColor=white&style=for-the-badge)](https://github.com/lundberg/respx/actions/workflows/test.yml)
[![codecov](https://img.shields.io/codecov/c/github/lundberg/respx?logo=codecov&logoColor=white&style=for-the-badge)](https://codecov.io/gh/lundberg/respx)
[![PyPi Version](https://img.shields.io/pypi/v/respx2?logo=pypi&logoColor=white&style=for-the-badge)](https://pypi.org/project/respx2/)
[![PyPI Downloads](https://img.shields.io/pypi/dm/respx2?style=for-the-badge&logo=pypi&logoColor=white&color=mediumpurple)](https://pypi.org/project/respx2/)
[![Python Versions](https://img.shields.io/pypi/pyversions/respx2?logo=python&logoColor=white&style=for-the-badge)](https://pypi.org/project/respx2/)

## Documentation

Full documentation is available at
[lundberg.github.io/respx](https://lundberg.github.io/respx/)

## QuickStart

RESPX2 is a simple, _yet powerful_, utility for mocking out the
[HTTPX2](https://www.python-httpx.org/), _and
[HTTP Core](https://www.encode.io/httpcore/)_, libraries.

Start by [patching](https://lundberg.github.io/respx/guide/#mock-httpx2) `HTTPX2`, using
`respx2.mock`, then add request
[routes](https://lundberg.github.io/respx/guide/#routing-requests) to mock
[responses](https://lundberg.github.io/respx/guide/#mocking-responses).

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

> Read the [User Guide](https://lundberg.github.io/respx/guide/) for a complete
> walk-through.

### pytest + httpx2

For a neater `pytest` experience, RESPX2 includes a `respx2_mock` _fixture_ for easy
`HTTPX2` mocking, along with an optional `respx2` _marker_ to fine-tune the mock
[settings](https://lundberg.github.io/respx/api/#configuration).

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

Requires Python 3.8+ and HTTPX2 0.25+. See
[Changelog](https://github.com/lundberg/respx/blob/master/CHANGELOG.md) for older HTTPX2
compatibility.
